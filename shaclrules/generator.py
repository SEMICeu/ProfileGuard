import os
from pyshacl import ShapesGraph, Shape
from pyshacl.rdfutil import clone_graph

from rdflib import BNode, Graph, Literal, Node,  URIRef, SH
import uuid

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
        rule = (target_class, property_path, predicate)
        if rule in self.targets:
            return self.targets[rule]
        self.targets[rule] = PropertyShapeTarget(target_class, property_path, predicate)
        return self.targets[rule]
    
    def serialize(self):
        path = os.path.join(os.path.dirname(__file__), 'assets/shaclfunctions.ttl')
        graph = Graph().parse(path)

        return graph

class PropertyShapeTarget:
    target_class : URIRef
    property_path : URIRef
    predicate : URIRef
    properties = []

    def __init__(self, target_class : URIRef, property_path : URIRef, predicate : URIRef):
        self.target_class = target_class
        self.property_path = property_path
        self.predicate = predicate
        
    def addProperty(self, path : URIRef):
        property = Property(path)
        self.properties.append(property)
        return property
        

class Property:
    constraints = []

    def __init__(self, path : URIRef):
        self.constraints.append((SH.path, path))
        self.constraints.append((URIRef("http://example.com/identifier"), uuid.uuid4()))
        
        # If the source profile defines a property, the derived profile must too (Always the case???)
        self.constraints.append((SH.minCount, Literal(1)))

    def addConstraint(self, predicate : URIRef, object : Node):
        self.constraints.append((predicate, object))
        pass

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
    property_shapes = []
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

    def __iter__(self):
        return iter(self.property_shapes)
    def __repr__(self):
        return f"NodeShape(target_class='{self.target_class}', property_shapes={str(self.property_shapes)})"

    def getTargetClass(self):
        return self.target_class
    
    def addPropertyShape(self, property_shape : 'PropertyShape'):
        self.property_shapes.append(property_shape)

class PropertyShape(Shape):
    path : URIRef
    graph : Graph

    def __init__(self, path, graph):
        self.path = path
        self.graph = graph

    def createFromPySHACLShape(property_shape : Shape ) -> 'PropertyShape':
        p_o_list = property_shape.sg.predicate_objects(property_shape.node)
        # @todo It could be that things are further nested... recurse?
        return PropertyShape(property_shape.path(), Shape._p_o_toGraph(p_o_list))
    
    def __repr__(self):
        return str(self.path)

