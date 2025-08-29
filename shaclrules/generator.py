import os
from pyshacl import ShapesGraph, Shape
from pyshacl.rdfutil import clone_graph

from rdflib import RDF, BNode, Graph, Literal, Node,  URIRef, SH
from shaclrules._PG import PG
import uuid
import hashlib

import logging
logger = logging.getLogger(__name__)
"""
  Holds the validation model.
"""
class Ruleset:
    targets = {}

    #def __iter__(self):
    #    return iter(self.targets)

    def getTarget(self, target_class : URIRef, property_path : URIRef, predicate : URIRef) -> 'PropertyShapeTarget':
        if not isinstance(target_class, URIRef):
            raise Exception('Not good')
        rule = (target_class, property_path, predicate)
        if rule in self.targets:
            return self.targets[rule]

        self.targets[rule] = PropertyShapeTarget(target_class, property_path, predicate)
        return self.targets[rule]
    
    def serialize(self):
        path = os.path.join(os.path.dirname(__file__), 'assets/shaclfunctions.ttl')
        graph = Graph(bind_namespaces="rdflib").parse(path)
        graph.bind("pg", PG)
        for rule_id, target in self.targets.items():
            target.serialize(graph)
        return graph

class PropertyShapeTarget:
    target_class : URIRef
    property_path : URIRef
    predicate : URIRef
    properties : list['Property'] = []
    identity : URIRef
    target_id : URIRef
    required : bool

    def __init__(self, target_class : URIRef, property_path : URIRef, predicate : URIRef):
        self.target_class = target_class
        self.properties = []
        self.property_path = property_path
        self.predicate = predicate
        
        self.target_id = BNode()
        self.required = False

    def setRequired(self, required = True):
        self.required = required

    def addProperty(self, path : URIRef):
        property = Property(path)

        # Technically not needed, but this helps debug SHACL report errors.
        property.addConstraint(PG.hasTargetClass, self.target_class)
        property.addConstraint(PG.hasPath, self.property_path)
        property.addConstraint(PG.hasPredicate, self.predicate)

        # If the source profile defines a property, the derived profile must too
        # @fixme This chould only be added if a property is required
        property.addConstraint(SH.minCount, Literal(1))


        self.properties.append(property)
        return property

    def serialize(self, graph : Graph):
        seed = str(self.target_class) + str(self.property_path) + str(self.predicate)
        h = hashlib.shake_256(seed.encode())
        identity = URIRef(f"http://data.europa.eu/semic/ns/profileguard#{h.hexdigest(20)}")
        """
        [] a shacl:NodeShape ;
            shacl:target [
		        a pg:properyShapeByTargetAndPathAndPredicate ;
		        pg:hasTargetClass $targetClass ;
                pg:hasPath $path ;
                pg:hasPredicate $predicate ;
	        ] ;
        """
        # NodeShape


        graph.add((identity, RDF.type, SH.NodeShape))

        # target
        graph.add((identity, SH.target, self.target_id))
        if self.required:
            graph.add((self.target_id, RDF.type, PG.properyShapeByTargetAndPathAndPredicateRequired))
        else:
            graph.add((self.target_id, RDF.type, PG.properyShapeByTargetAndPathAndPredicate))
        graph.add((self.target_id, PG.hasTargetClass, self.target_class))
        graph.add((self.target_id, PG.hasPath, self.property_path))
        graph.add((self.target_id, PG.hasPredicate, self.predicate))

        # property
        """
        shacl:property [
            pg:hasIdentifier "e73b7a1d-98e2-47dc-8c24-daa5b600e990" ;
            shacl:path shacl:maxCount ;
            shacl:minCount 1 ; # static, property should always be there.
            shacl:maxInclusive 1 ;
        ] .
        """
        for property in self.properties:
            graph.add((identity, SH.property, property.identity))
            property.serialize(graph)

class Property:
    constraints = []
    identity : URIRef

    def __init__(self, path : URIRef):
        self.identity = BNode()
        self.constraints = []
        self.constraints.append((SH.path, path))
        self.constraints.append((URIRef("http://example.com/identifier"), Literal(uuid.uuid4())))

    def addConstraint(self, predicate : URIRef, object : Node):
        self.constraints.append((predicate, object))

    def serialize(self, graph : Graph):
        for predicate, object in self.constraints:
            graph.add((self.identity, predicate, object))


class ApplicationProfile:
    shape_graph : ShapesGraph
    node_shape_list = {}

    def __init__(self, shape_graph : Graph):
        self.shape_graph = ShapesGraph(clone_graph(shape_graph))
        for shape in list(self.shape_graph.shapes):
            if shape.is_property_shape:
                continue
            node_shape = NodeShape.createFromPySHACLShape(shape)

            if node_shape.getTargetClass() in self.node_shape_list:
                logger.error(f"Multiple NodeShapes apply to the same targetClass <{node_shape.getTargetClass()}>. This is not supported.")
                exit(1)

            property_shapes = self.shape_graph.shapes_from_uris(shape.property_shapes())
            
            for property_shape in property_shapes:
                node_shape.addPropertyShape(PropertyShape.createFromPySHACLShape(property_shape))
      
            self.node_shape_list[node_shape.getTargetClass()] = node_shape
    
    def __iter__(self) -> tuple[URIRef, 'NodeShape']:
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

class NodeShape(Shape):
    target_class : URIRef
    property_shapes = {}
    # Factory to hide interals of PySHACL implementation...
    def createFromPySHACLShape(node_shape : Shape ) -> 'NodeShape':
        node_targets = list(node_shape.target_classes())
        if len(node_targets) == 0:
            logger.error(f"The NodeShape {node_shape} doesn't define a class target. Only explicit class targets are supported.")
            exit(1)
        if len(node_targets) > 1:
            logger.error(f"The NodeShape {node_shape} has multiple class targets defined. Only one explicit class target is supported.")
            exit(1)
        target_class = node_targets.pop()
        
        return NodeShape(target_class)
    
    def __init__(self, target_class):
        self.target_class = target_class
        self.property_shapes = {}

    def __iter__(self):
        return iter(self.property_shapes.items())

    def __repr__(self):
        shapes = ', '.join(list(self.property_shapes.keys()))
        return f"NodeShape(target_class='{self.target_class}', property_shapes='{shapes}')"

    def getTargetClass(self):
        return self.target_class
    
    def addPropertyShape(self, property_shape : 'PropertyShape'):
        # Merge graph... Is this ok? This is unelegant, needs cleaning
        if property_shape.path in self.property_shapes:
            # Internal exposure, fix this
            self.property_shapes[property_shape.path].p_o_list.update(property_shape.p_o_list)
        else:
            self.property_shapes[property_shape.path] = property_shape


class PropertyShape(Shape):
    path : URIRef
    p_o_list = {}
    required = False

    def __init__(self, path : URIRef, p_o_list):
        self.path = path
        self.p_o_list = p_o_list

        # Mark property as required
        for p, o in self.p_o_list:
            if p == SH.minCount:
                self.required = True

    def createFromPySHACLShape(property_shape : Shape ) -> 'PropertyShape':
        p_o_list = property_shape.sg.predicate_objects(property_shape.node)
        
        # @todo It could be that things are further nested... recurse?
        return PropertyShape(property_shape.path(), set(p_o_list))

    def getGraph(self):
        return Shape._p_o_toGraph(self.p_o_list)
    
    def __repr__(self):
          return str(self.path)

