from shaclrules.tests.testbase import PluginTest, ValidationResult
# from shaclrules._PG import PG

# Test specific import
from shaclrules.plugins.nodekind.rule import Rule


# Test that cardinality can only be tightend.
def test_node_kind():
    with PluginTest(
            Rule,
            "nodekind/source",
            "nodekind/target"
            ) as test:
        test.run()
        assert not test.conforms()

        result: ValidationResult = next(iter(test.report))
        expected = "Value is not of Node Kind sh:BlankNode"
        assert expected in result.resultMessage
