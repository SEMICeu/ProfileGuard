from shaclrules.generator import NodeShape, PropertyShape
class RuleBase:
        
    def weight():
        return 0

    def nodeShapeRules(self, ruleset, target, nodeshape : NodeShape):
        pass

    def propertyShapeRules(self, ruleset, target, nodeshape, propertyshape : PropertyShape):
        pass