
from pprint import pprint


from shaclrules.tests.testbase import PluginTest


# Test specific import
from shaclrules.plugins.cardinality.rule import Rule


 
def test_cardinality():
    
    with PluginTest(Rule, "cardinality_source_ap", "cardinality_target_ap") as test:
        test.run()
        print(test._target_model.serialize(format="text/turtle"))
        assert test.conforms() == True
        
    
  

def inputModel():
    return """



"""