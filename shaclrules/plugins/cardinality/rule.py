from shaclrules.rulebase import RuleBase
from rdflib import URIRef, SH
from shaclrules.targetmodel import TargetModel
from shaclrules.sourcemodel import SourceNodeShape, SourcePropertyShape


class Rule(RuleBase):
    def propertyShapeRules(
            self,
            targetModel: TargetModel,
            target_class: URIRef,
            nodeshape: SourceNodeShape,
            propertyshape: SourcePropertyShape
            ):
        graph = propertyshape.getGraph()

        for s, p, o in graph.triples((None,  SH.maxCount, None)):
            target = targetModel.getTarget(
                target_class, propertyshape.path, SH.maxCount)
            property = target.addProperty(SH.maxCount)
            property.addConstraint(SH.maxInclusive, o)
            targetModel.setTarget(
                target_class, propertyshape.path, SH.maxCount, target)

        for s, p, o in graph.triples((None,  SH.minCount, None)):
            target = targetModel.getTarget(
                target_class, propertyshape.path, SH.minCount)
            # Mark properery as required: different SPARQL function.
            target.setRequired()
            property = target.addProperty(SH.minCount)
            property.addConstraint(SH.minInclusive, o)
