from shaclrules.generator import NodeShape, PropertyShape
class RuleBase:
    def __init__(self):
        print("All about the base")
        
    def weight():
        return 0

    def applies():
        return True
    
    def nodeShapeRules(self, ruleset, target, nodeshape : NodeShape):
        pass

    def propertyShapeRules(self, ruleset, target, nodeshape, propertyshape : PropertyShape):
        pass