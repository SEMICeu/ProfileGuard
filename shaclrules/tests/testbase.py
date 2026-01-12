from rdflib import Graph, BNode, SH
import os
from shaclrules.pluginregistry import MockPluginRegistry
from pyshacl import validate
from queue import Queue

from shaclrules.profileguard import ProfileGuard

class ValidationReport:
    def __init__(self, validation_graph : Graph, conforms : bool ):
        self.conforms = conforms
        self.validation_graph = validation_graph
        self.results = []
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

class ValidationResult:
    resultMessage : str
    def __init__(self, report_id : BNode, validation_result : Graph):
        for s, p, o in validation_result.triples((report_id, None, None)):
            match p:
                case SH.focusNode:
                    self.focusNode = o
                case SH.resultMessage:
                    self.resultMessage = o
                case SH.resultPath:
                    self.resultPath = o
    def __repr__(self):
        return f"ValidationResult(fn:{self.focusNode}, rp:{self.resultPath}, msg:{self.resultMessage})"

class PluginTest:
    _profileguard : ProfileGuard
    _target_model : Graph
    report : ValidationReport

    def __init__(self, plugin, source_profile, derived_profile=None) -> None:
        ROOT_DIR = os.path.dirname(os.path.abspath(__file__))

        if derived_profile:
            self._derived_profile = Graph().parse(f"{ROOT_DIR}/assets/{derived_profile}.ttl", format="text/turtle")
        
        graph = Graph().parse(f"{ROOT_DIR}/assets/{source_profile}.ttl", format="text/turtle")
        self._profileguard = ProfileGuard(graph, MockPluginRegistry(plugin))

    def run(self):
        self._profileguard.process()
        self._target_model = self._profileguard.target_model.serialize()
        if self._derived_profile:
            self._conformity_checked = True
            conforms, validation_graph, report_text = validate(
                data_graph = self._derived_profile,
                shacl_graph = self._target_model,
                advanced = True # Allow execution of SPARQL functions
            )
            self.report = ValidationReport(validation_graph, conforms)

        return self

    def conforms(self):
        if not self.report:
            raise Exception("Conformity not (yet) checked.")
        return self.report.conforms

    def __enter__(self):
        return self

    def __exit__(self, type, value, traceback):
        pass