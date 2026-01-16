from rdflib import Graph, BNode, SH, URIRef
import os
from shaclrules.pluginregistry import MockPluginRegistry
from pyshacl import validate
from queue import Queue
from typing import Optional, List

from shaclrules.profileguard import ProfileGuard


class ValidationReport:
    def __init__(
            self,
            validation_graph: Graph,
            conforms: bool
            ):
        self.conforms = conforms
        self.validation_graph = validation_graph
        self.results: List[ValidationResult] = []
        results = validation_graph.query("""
        SELECT ?result
        WHERE {
            ?report a sh:ValidationReport .
            ?report sh:result ?result
        }
        """)
        queue = Queue(20)
        for result in results:
            resultgraph = Graph()
            queue.put(result.result)
            # Use queue for recursive bnode expansion
            while not queue.empty():
                bnode = queue.get(False)
                for s, p, o in validation_graph.triples((bnode, None, None)):
                    if isinstance(o, BNode):
                        queue.put(o)
                    resultgraph.add((s, p, o))
            self.results.append(ValidationResult(result.result, resultgraph))

    def __iter__(self):
        return iter(self.results)

    def graphForPrint(self):
        return self.validation_graph.serialize(format='turtle')

    def selectReport(
            self,
            focusNode: Optional[URIRef] = None
            ) -> "ValidationResult":
        selected_results = []
        for result in self.results:
            if result.focusNode == focusNode:
                continue
            selected_results.append(result)
        reports_count = len(selected_results)
        if reports_count != 1:
            raise Exception((
                "Exactly one report result should be selected. " +
                f"Got {reports_count}"))
        return selected_results.pop()


class ValidationResult:
    def __init__(self, report_id: BNode, validation_result: Graph):
        for s, p, o in validation_result.triples((report_id, None, None)):
            match p:
                case SH.focusNode:
                    self.focusNode = o
                case SH.resultMessage:
                    self.resultMessage: str = str(o)
                case SH.resultPath:
                    self.resultPath = o

    def __repr__(self):
        return (
            f"ValidationResult(fn:{self.focusNode}, rp:{self.resultPath}, "
            + f"msg:{self.resultMessage})"
            )


class PluginTest:
    def __init__(self, plugin, source_profile, derived_profile=None) -> None:
        ROOT_DIR = os.path.dirname(os.path.abspath(__file__))

        if derived_profile:
            self._derived_profile = Graph().parse(
                f"{ROOT_DIR}/assets/{derived_profile}.ttl",
                format="text/turtle"
                )

        graph = Graph().parse(
            f"{ROOT_DIR}/assets/{source_profile}.ttl",
            format="text/turtle"
            )
        self._profileguard = ProfileGuard(graph, MockPluginRegistry(plugin))

    def run(self):
        self._profileguard.process()
        self._target_model = self._profileguard.target_model.serialize()
        if self._derived_profile:
            self._conformity_checked = True
            conforms, self._validation_graph, report_text = validate(
                data_graph=self._derived_profile,
                shacl_graph=self._target_model,
                advanced=True  # Allow execution of SPARQL functions
            )
            if not isinstance(self._validation_graph, Graph):
                raise Exception("Error: Could not validate.")
            self.report = ValidationReport(self._validation_graph, conforms)

        return self

    def debugSave(self):
        self._derived_profile.serialize(
            format="turtle",
            destination="test_data.ttl"
            )
        self._target_model.serialize(
            format="turtle",
            destination="test_shapes.ttl"
            )
        if isinstance(self._validation_graph, Graph):
            self._validation_graph.serialize(
                format="turtle",
                destination="test_validation_report.ttl"
                )
        print("Run: pyshacl -d -a -s test_shapes.ttl test_data.ttl")

    def conforms(self):
        if not self.report:
            raise Exception("Conformity not (yet) checked.")
        return self.report.conforms

    def getTargetModel(self):
        return self._target_model.serialize(format="turtle")

    def __enter__(self):
        return self

    def __exit__(self, type, value, traceback):
        pass
