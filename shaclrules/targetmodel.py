import os
from pyshacl.rdfutil.clone import clone_graph
from pyshacl.entrypoints import meta_validate

from rdflib import RDF, BNode, IdentifiedNode, Graph, Literal, Node,  URIRef, SH
from shaclrules._PG import PG
import uuid
import hashlib

from typing import Iterator

import logging
logger = logging.getLogger(__name__)
"""
  Holds the validation model.
"""
class TargetModel:
    targets = {}
    _is_serialized = False
    _serialized_graph : Graph

    #def __iter__(self):
    #    return iter(self.targets)

    def getTarget(self, target_class : URIRef, property_path : URIRef, predicate : URIRef) -> 'TargetPropertyShape':
        if not isinstance(target_class, URIRef):
            raise Exception('Not good')
        rule = (target_class, property_path, predicate)
        if rule in self.targets:
            return self.targets[rule]

        self.targets[rule] = TargetPropertyShape(target_class, property_path, predicate)
        return self.targets[rule]
    
    def setTarget(self, target_class : URIRef, property_path : URIRef, predicate : URIRef, target : 'TargetPropertyShape'):
        if self._is_serialized:
            raise Exception("Trying to set target on model that is already serialized.")
        rule = (target_class, property_path, predicate)
        self.targets[rule] = target
    
    def serialize(self) -> Graph:
        if self._is_serialized:
            return self._serialized_graph
        self._is_serialized = True
        path = os.path.join(os.path.dirname(__file__), 'assets/shaclfunctions.ttl')
        self._serialized_graph = Graph(bind_namespaces="rdflib").parse(path)
        self._serialized_graph.bind("pg", PG)
        for rule_id, target in self.targets.items():
            target.serialize(self._serialized_graph)
        return self._serialized_graph

class TargetPropertyShape:
    target_class : URIRef
    property_path : URIRef
    predicate : URIRef
    properties : list['Property'] = []
    identity : URIRef
    target_id : IdentifiedNode
    required : bool

    def __init__(self, target_class : URIRef, property_path : URIRef, predicate : URIRef):
        self.target_class = target_class
        self.properties = []
        self.property_path = property_path
        self.predicate = predicate
        
        self.target_id = BNode()
        self.required = False

    def setRequired(self, required = True):
        print(f"Setting rea to {required}")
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
            print(f"req: {identity}" )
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
    identity : IdentifiedNode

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


