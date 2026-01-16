from shaclrules.tests.testbase import PluginTest, ValidationResult
from shaclrules._PG import PG

# Test specific import
from shaclrules.plugins.cardinality.rule import Rule


# Test that cardinality can only be tightend.
def test_cardinality_maxcount():
    with PluginTest(
            Rule,
            "cardinality/maxcount_source",
            "cardinality/maxcount_target"
            ) as test:
        test.run()
        assert not test.conforms()

        result: ValidationResult = test.report.selectReport()
        expected = "Value is not <= Literal(\"1\", datatype=xsd:integer)"
        assert expected in result.resultMessage


def test_cardinality_mincount():
    with PluginTest(
            Rule,
            "cardinality/mincount_source",
            "cardinality/mincount_target"
            ) as test:
        test.run()

        assert not test.conforms()
        result: ValidationResult = test.report.selectReport()
        expected = "Value is not >= Literal(\"2\", datatype=xsd:integer)"
        assert expected in result.resultMessage


def test_property_optional():
    with PluginTest(
            Rule,
            "cardinality/optional_source",
            "cardinality/optional_target"
            ) as test:
        test.run()
        assert test.conforms()


def test_property_non_optional():
    with PluginTest(
            Rule,
            "cardinality/non_optional_source",
            "cardinality/non_optional_target"
            ) as test:
        test.run()

        assert not test.conforms()
        result: ValidationResult = test.report.selectReport()
        assert result.focusNode == PG.requiredpropertynotfound
