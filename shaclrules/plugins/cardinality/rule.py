from shaclrules.base import RuleBase

from rdflib import RDF, URIRef, SH

from shaclrules.generator import Ruleset

class Rule(RuleBase):
    def __init__(self):
        #print("loaded")
        pass
    def nodeShapeRules(self, ruleset, target, nodeshape):

        import pprint

        #pprint.pprint(nodeshape)
  

    def propertyShapeRules(self, ruleset : Ruleset, target, nodeshape, propertyshape):
        import pprint
        #print("\n")
        #pprint.pprint(target)
        
        graph = propertyshape.graph
        for s, p, o in graph.triples((None,  SH.maxCount, None)):
            target = ruleset.getTarget(target, propertyshape.path, SH.maxCount)    
            property = target.addProperty(SH.maxCount)
            property.addConstraint(SH.maxInclusive, o)

        for s, p, o in graph.triples((None,  SH.minCount, None)):
            target = ruleset.getTarget(target, propertyshape.path, SH.minCount)    
            property = target.addProperty(SH.minCount)
            property.addConstraint(SH.minInclusive, o)
            
        
      