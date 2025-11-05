from rdflib import Graph
import os
from shaclrules.pluginregistry import MockPluginRegistry
from shaclrules.rulebase import RuleBase
from pyshacl import validate

from shaclrules.profileguard import ProfileGuard

class PluginTest:
    _profileguard : ProfileGuard
    _target_model : Graph
    _conformity_checked: bool = False
    _conforms : bool
    #_validation_graph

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
            self._conforms, self._validation_graph, report_text = validate(self._derived_profile, self._target_model)

        return self
    
    def conforms(self):
        if not self._conformity_checked:
            raise Exception("Conformity not (yet) checked.")
        return self._conforms

    def __enter__(self):
        return self

    def __exit__(self, type, value, traceback):
        pass