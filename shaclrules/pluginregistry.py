import pkgutil
import shaclrules.plugins
from shaclrules.rulebase import RuleBase
from typing import Iterator

import pprint

class PluginRegistryBase():
    def __iter__(self) -> Iterator[tuple[str, RuleBase]]:
        return iter(self.rules)

class PluginRegistry(PluginRegistryBase):
    def __init__(self, plugins_package):
        self.plugins_package = plugins_package
        self.rules = {
            (name.rpartition('.')[2], self._rule_class(name)())
            for finder, name, ispkg
            in self._iter_namespace(shaclrules.plugins)
        }    

    def _iter_namespace(self, ns_pkg):
    # Specifying the second argument (prefix) to iter_modules makes the
    # returned name an absolute name instead of a relative one. This allows
    # import_module to work without having to do additional modification to
    # the name.
        return pkgutil.iter_modules(ns_pkg.__path__, ns_pkg.__name__ + ".")
    
    def plugin_exists(self, plugin_name):
        return plugin_name in self.rules.keys()

    def _rule_class(self, plugin):
        mod = __import__(plugin, fromlist=['rule'])
        mod_file = getattr(mod, 'rule')
        return getattr(mod_file, 'Rule')

    def run_plugins(self):
        # Run all loaded plugins
        for rule in self.rules.values():
            
            inst = rule()
            #pprint.pprint(dir(inst))
            #pprint.pprint(inst)
            

class MockPluginRegistry(PluginRegistryBase):

    def __init__(self, class_ref) -> None:
        self.rules = {
            ('pluginUnderTest', class_ref())
        }
        