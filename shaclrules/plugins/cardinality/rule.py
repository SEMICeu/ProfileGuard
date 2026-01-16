from shaclrules.rulebase import RuleBase
from rdflib import URIRef, SH
from shaclrules.targetmodel import ValidationModel
from shaclrules.sourcemodel import SourceNodeShape, SourcePropertyShape


class Rule(RuleBase):
    def propertyShapeRules(
            self,
            targetModel: ValidationModel,
            target_class: URIRef,
            nodeshape: SourceNodeShape,
            propertyshape: SourcePropertyShape
            ):
        graph = propertyshape.getGraph()

        for s, p, o in graph.triples((None,  SH.maxCount, None)):
            target = targetModel.getTarget(
                target_class, SH.maxCount, propertyshape.path,)
            property = target.addProperty(SH.maxCount)
            property.addConstraint(SH.maxInclusive, o)
            targetModel.setTarget(
                target_class, target, SH.maxCount, propertyshape.path)

        for s, p, o in graph.triples((None,  SH.minCount, None)):
            target = targetModel.getTarget(
                target_class, SH.minCount, propertyshape.path)
            # Mark properery as required: different SPARQL function.
            target.setRequired()
            property = target.addProperty(SH.minCount)
            property.addConstraint(SH.minInclusive, o)
