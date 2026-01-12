from shaclrules.tests.testbase import PluginTest, ValidationResult

# Test specific import
from shaclrules.plugins.cardinality.rule import Rule

# Test that cardinality can only be tightend.
 
def test_cardinality_maxcount():
    
    with PluginTest(Rule, "cardinality/maxcount_source", "cardinality/maxcount_target") as test:
        test.run()
        
        assert not test.conforms()

        result : ValidationResult = next(iter(test.report))
        assert "Value is not <= Literal(\"1\", datatype=xsd:integer)" in result.resultMessage

def test_cardinality_mincount():
    
    with PluginTest(Rule, "cardinality/mincount_source", "cardinality/mincount_target") as test:
        test.run()
        
        assert not test.conforms()

        result : ValidationResult = next(iter(test.report))
        assert "Value is not <= Literal(\"1\", datatype=xsd:integer)" in result.resultMessage

def test_property_optional():
    with PluginTest(Rule, "cardinality/optional_source", "cardinality/optional_target") as test:
        test.run()
        result : ValidationResult = next(iter(test.report))
        import pprint
        pprint.pprint(test.report.graphForPrint())
        assert "Value is not <= Literal(\"1\", datatype=xsd:integer)" in result.resultMessage
        assert test.conforms()