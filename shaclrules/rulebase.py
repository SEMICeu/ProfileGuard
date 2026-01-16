from rdflib import URIRef
from shaclrules.sourcemodel import SourceNodeShape, SourcePropertyShape
from shaclrules.targetmodel import ValidationModel


class RuleBase:
    def weight(self):
        return 0

    def applies(self):
        return True

    def nodeShapeRules(
            self,
            targetModel: ValidationModel,
            target,
            nodeshape: SourceNodeShape
            ):
        pass

    def propertyShapeRules(
            self, targetModel: ValidationModel,
            target_class: URIRef,
            nodeshape: SourceNodeShape,
            propertyshape: SourcePropertyShape
            ):
        pass
