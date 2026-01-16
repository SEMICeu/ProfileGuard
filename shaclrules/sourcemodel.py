from pyshacl.shapes_graph import ShapesGraph
from pyshacl import Shape as PyShaclShape
from pyshacl.rdfutil.clone import clone_graph
from pyshacl.entrypoints import meta_validate

from rdflib import BNode, Graph, URIRef, SH

from typing import Iterator

import logging
logger = logging.getLogger(__name__)


class SourceModel:
    def __init__(self, shape_graph: Graph):
        self.node_shape_list = {}
        self._raw_soure_graph = shape_graph
        self.source_graph = ShapesGraph(clone_graph(shape_graph))
        for shape in list(self.source_graph.shapes):
            if shape.is_property_shape:
                continue
            node_shape = SourceNodeShape.createFromPySHACLShape(shape)

            if node_shape.getTargetClass() in self.node_shape_list:
                tc = node_shape.getTargetClass()
                logger.error(
                    "Multiple NodeShapes apply to the same targetClass"
                    + f"<{tc}>. This is not supported.")
                exit(1)

            property_shapes = self.source_graph.shapes_from_uris(
                shape.property_shapes()
                )

            for property_shape in property_shapes:
                node_shape.addPropertyShape(
                    SourcePropertyShape.createFromPySHACLShape(property_shape)
                )

            self.node_shape_list[node_shape.getTargetClass()] = node_shape

    def validate_input(self):
        meta_report = meta_validate(self._raw_soure_graph)
        conforms, results_graph, results_text = meta_report
        if not conforms:
            logger.info("The provided SHACL model contains errors, validations rules can't be generated.")
            logger.error(results_text)
            exit(1)

    def __iter__(self) -> Iterator[tuple[URIRef, 'SourceNodeShape']]:
        return iter(self.node_shape_list.items())

    def filterTargets(self, targets):
        filtered = {}
        for target in self.node_shape_list.keys():
            if target in targets:
                logger.info(f"Including <{target}> for processing")
                filtered[target] = self.node_shape_list[target]
            else:
                logger.debug(f"Skipping <{target}> as not in provided target list.")
        self.node_shape_list = filtered


# Decoupling the rest of the code from the pySHACL internals...
# Abstract base
class Shape:
    def _p_o_toGraph(p_o_list) -> Graph:
        graph = Graph()
        b_node = BNode()
        for p, o in p_o_list:
            graph.add((b_node, p, o))
        return graph


class SourceNodeShape(Shape):
    # Factory to hide interals of PySHACL implementation...
    @classmethod
    def createFromPySHACLShape(
            cls,
            node_shape: PyShaclShape
            ) -> 'SourceNodeShape':
        node_targets = list(node_shape.target_classes())
        if len(node_targets) == 0:
            logger.error(
                f"The NodeShape {node_shape} doesn't define"
                + " a class target. "
                + "Only explicit class targets are supported.")
            exit(1)
        if len(node_targets) > 1:
            logger.error(
                f"The NodeShape {node_shape} has multiple "
                + "class targets defined. Only one explicit "
                + "class target is supported.")
            exit(1)
        target_class = node_targets.pop()
        return SourceNodeShape(node_shape, node_shape.node, target_class)

    def __init__(self, shape, node, target_class):
        self.shape = shape
        self.node = node
        self.target_class = target_class
        self.property_shapes = {}

    def __iter__(self):
        return iter(self.property_shapes.items())

    def __repr__(self):
        shapes = ', '.join(list(self.property_shapes.keys()))
        return f"NodeShape(target_class='{self.target_class}', property_shapes='{shapes}')"

    def getTargetClass(self):
        return self.target_class

    def addPropertyShape(
            self,
            property_shape: 'SourcePropertyShape'
            ):
        # Merge graph... Is this ok? This is unelegant, needs cleaning
        if property_shape.path in self.property_shapes:
            # Internal exposure, fix this
            self.property_shapes[property_shape.path].p_o_list.update(
                property_shape.p_o_list)
        else:
            self.property_shapes[property_shape.path] = property_shape


class SourcePropertyShape(Shape):
    def __init__(self, path: URIRef | BNode | None, p_o_list):
        if not isinstance(path, URIRef):
            raise Exception(f"Path should be of type URI, {type(path)} given.")
        self.path = path
        self.p_o_list = p_o_list

        # Mark property as required
        for p, o in self.p_o_list:
            if p == SH.minCount:
                self.required = True

    @classmethod
    def createFromPySHACLShape(
            cls,
            property_shape: PyShaclShape
            ) -> 'SourcePropertyShape':
        p_o_list = property_shape.sg.predicate_objects(property_shape.node)

        # @todo It could be that things are further nested... recurse?
        return SourcePropertyShape(property_shape.path(), set(p_o_list))

    def getGraph(self):
        return Shape._p_o_toGraph(self.p_o_list)

    def __repr__(self):
        return str(self.path)
