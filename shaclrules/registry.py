import pkgutil
import importlib
import shaclrules.plugins
from shaclrules.base import RuleBase


class PluginRegistry:
    def __init__(self, plugins_package):
        self.plugins_package = plugins_package
        self.rules = {}

    def __iter__(self) -> tuple[str, RuleBase]:
        return iter(self.rules)

    def iter_namespace(self, ns_pkg):
    # Specifying the second argument (prefix) to iter_modules makes the
    # returned name an absolute name instead of a relative one. This allows
    # import_module to work without having to do additional modification to
    # the name.
        return pkgutil.iter_modules(ns_pkg.__path__, ns_pkg.__name__ + ".")
    
    def plugin_exists(self, plugin_name):
        return plugin_name in self.rules.keys()

    def load_plugins(self):
        self.rules = {
            (name.rpartition('.')[2], self.rule_class(name)())
            for finder, name, ispkg
            in self.iter_namespace(shaclrules.plugins)
        }
    def rule_class(self, plugin):
        mod = __import__(plugin, fromlist=['rule'])
        mod_file = getattr(mod, 'rule')
        return getattr(mod_file, 'Rule')

    def run_plugins(self):
        # Run all loaded plugins
        import pprint
        pprint.pprint(self.rules)
        for rule in self.rules.values():
            
            inst = rule()
            #pprint.pprint(dir(inst))
            #pprint.pprint(inst)
            
