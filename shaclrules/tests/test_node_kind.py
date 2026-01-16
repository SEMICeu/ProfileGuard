from shaclrules.tests.testbase import PluginTest
# from shaclrules._PG import PG

# Test specific import
from shaclrules.plugins.nodekind.rule import Rule
from rdflib import URIRef


# Test that cardinality can only be tightend.
def test_node_kind():
    with PluginTest(
            Rule,
            "nodekind/source",
            "nodekind/target"
            ) as test:
        test.run()
        assert not test.conforms()

        result = test.report.selectReport(URIRef("http://data.europa.eu/semic/ns/profileguard/tests/node_shape1"))
        expected = "Value is not of Node Kind sh:BlankNode"

        assert expected in result.resultMessage
