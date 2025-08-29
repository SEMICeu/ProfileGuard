from shaclrules.base import RuleBase

from rdflib import RDF, URIRef, SH

from shaclrules.generator import Ruleset

class Rule(RuleBase):

    def propertyShapeRules(self, ruleset : Ruleset, target_class: URIRef, nodeshape, propertyshape):
        graph = propertyshape.getGraph()

        for s, p, o in graph.triples((None,  SH.maxCount, None)):
            target = ruleset.getTarget(target_class, propertyshape.path, SH.maxCount)
            property = target.addProperty(SH.maxCount)
            property.addConstraint(SH.maxInclusive, o)

        for s, p, o in graph.triples((None,  SH.minCount, None)):
            target = ruleset.getTarget(target_class, propertyshape.path, SH.minCount)
            # Mark properery as required: different SPARQL function.
            target.setRequired()
            property = target.addProperty(SH.minCount)
            property.addConstraint(SH.minInclusive, o)
            
        
      