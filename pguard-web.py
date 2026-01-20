from rdflib import Graph,  SH

from shaclrules.pluginregistry import PluginRegistry
from shaclrules.profileguard import ProfileGuard

import streamlit as st
import streamlit_scrollable_textbox as stx

from pandas import DataFrame
from rdflib.plugins.sparql.processor import SPARQLResult


from pyshacl import validate

import argparse

# log
import logging
logger = logging.getLogger("shaclrules")
handler = logging.StreamHandler()
formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
handler.setFormatter(formatter)
logger.addHandler(handler)

plugin_registry = PluginRegistry(plugins_package='plugins')


def main():
    # Load plugins dynamically from the plugins package
    parser = argparse.ArgumentParser(
                        prog='ProfileGuard',
                        description='Generates a set of validation rules from an application profile. These rules validate implementation models (or derived APs) for consistency.',
                        epilog='')

    parser.add_argument('-v', '--verbose', action="count", help="verbosity level... repeat up to three times.")

    args = parser.parse_args()

    set_log_level_to_verbosity(logger, args.verbose)
    st.set_page_config(layout="wide")

    uploaded_file = st.file_uploader("Upload a reference Application Profile (eg. DCAT-AP)")

    if uploaded_file is not None:
        shape_graph = Graph().parse(uploaded_file.getvalue())

        profile_guard = ProfileGuard(shape_graph, plugin_registry)

        # Process
        profile_guard.process()

        validation_graph = profile_guard.target_model.serialize()
        stx.scrollableTextbox(validation_graph.serialize(format='turtle'))

        derived_model_file = st.file_uploader("Upload a derived Application Profile (eg. GeoDCAT-AP)")
        if derived_model_file is not None:
            derived_model_graph = Graph(bind_namespaces="rdflib").parse(derived_model_file.getvalue())
            derived_model_graph.bind("sh", SH)
            conforms, report_graph, report_text = validate(
                data_graph=derived_model_graph,
                shacl_graph=validation_graph,
                advanced=True  # Allow execution of SPARQL functions
            )
            if not isinstance(report_graph, Graph):
                raise Exception("Error: Could not validate.")
            report = report_graph.query(report_query())
            df = sparql_results_to_df(report)
            st.write(df)
            st.write(report_text)


def validGraphFromFile(arg):
    try:
        graph = Graph().parse(arg)
    except OSError as e:
        raise argparse.ArgumentTypeError(e)
    return graph


def set_log_level_to_verbosity(logger, verbositylevel):
    if not verbositylevel:
        logger.setLevel('ERROR')
    elif verbositylevel == 1:
        logger.setLevel('WARNING')
    elif verbositylevel == 2:
        logger.setLevel('INFO')
    else:
        logger.setLevel('DEBUG')


###
# Taken from https://github.com/RDFLib/sparqlwrapper/issues/125#issuecomment-704291308 resp. https://github.com/RDFLib/rdflib/issues/1179#issuecomment-704299074 .
#
# Posted by [Daniel Himmelstein](https://github.com/dhimmel)
###
def sparql_results_to_df(results: SPARQLResult) -> DataFrame:
    """
    Export results from an rdflib SPARQL query into a `pandas.DataFrame`,
    using Python types. See https://github.com/RDFLib/rdflib/issues/1179.
    """
    return DataFrame(
        data=([None if x is None else x.toPython() for x in row] for row in results),
        columns=[str(x) for x in results.vars],
    )


def report_query():
    return """
    PREFIX sh: <http://www.w3.org/ns/shacl#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

    SELECT
    ?focusNode
    (COALESCE(?pathLabel, STR(?path)) AS ?property)
    ?value
    (STRAFTER(STR(?severity), "#") AS ?severityLevel)
    ?message
    WHERE {
    ?report a sh:ValidationReport ;
            sh:result ?result .

    ?result sh:focusNode ?focusNode ;
            sh:resultSeverity ?severity ;
            sh:resultMessage ?message .

    OPTIONAL {
        ?result sh:resultPath ?path .
        OPTIONAL { ?path rdfs:label ?pathLabel }
    }
    OPTIONAL { ?result sh:value ?value }
    }
    ORDER BY ?focusNode ?property
    """


if __name__ == '__main__':
    main()
