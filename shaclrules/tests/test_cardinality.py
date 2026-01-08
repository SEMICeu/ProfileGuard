from shaclrules.tests.testbase import PluginTest, ValidationResult

# Test specific import
from shaclrules.plugins.cardinality.rule import Rule
 
def test_cardinality():
    
    with PluginTest(Rule, "cardinality_source_ap", "cardinality_target_ap") as test:
        test.run()
        
        assert not test.conforms()

        result : ValidationResult = next(iter(test.report))
        assert "Value is not <= Literal(\"1\", datatype=xsd:integer)" in result.resultMessage