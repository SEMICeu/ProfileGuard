from rdflib import URIRef
from shaclrules.sourcemodel import SourceNodeShape, SourcePropertyShape
from shaclrules.targetmodel import TargetModel


class RuleBase:
    def weight(self):
        return 0

    def applies(self):
        return True

    def nodeShapeRules(
            self,
            targetModel: TargetModel,
            target,
            nodeshape: SourceNodeShape
            ):
        pass

    def propertyShapeRules(
            self, targetModel: TargetModel,
            target_class: URIRef,
            nodeshape: SourceNodeShape,
            propertyshape: SourcePropertyShape
            ):
        pass
