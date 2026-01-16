from shaclrules.rulebase import RuleBase
from shaclrules.targetmodel import ValidationModel
from shaclrules.sourcemodel import SourceNodeShape
from rdflib import SH


class Rule(RuleBase):
    def nodeShapeRules(
            self,
            targetModel: ValidationModel,
            target_class,
            nodeshape: SourceNodeShape
            ):
        # @todo: Refactor as to hide internals of pyshacl
        graph = nodeshape.shape.sg.graph

        import pprint
        #pprint.pprint(nodeshape.node)
        #pprint.pprint(nodeshape.shape.sg.graph.serialize(format="turtle"))

        for s, p, o in graph.triples((nodeshape.node, SH.nodeKind, None)):
            pprint.pprint(o)
            match o:
                case SH.BlankNode:
                    target = targetModel.getTarget(
                        target_class, SH.nodeKind)
                    property = target.addProperty(SH.nodeKind)
                    # @todo Add complexer logic here...
                    property.addConstraint(SH.nodeKind, o)
                    targetModel.setTarget(
                        target_class, target, SH.nodeKind)
