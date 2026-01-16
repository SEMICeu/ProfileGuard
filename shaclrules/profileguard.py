from shaclrules.sourcemodel import SourceModel
from shaclrules.targetmodel import ValidationModel
# plugins
from shaclrules.pluginregistry import PluginRegistryBase


class ProfileGuard:
    def __init__(
            self,
            sourceModel,
            pluginRegistry: PluginRegistryBase
            ) -> None:

        self.source_model = SourceModel(sourceModel)
        self.target_model = ValidationModel()

        self.plugin_registry = pluginRegistry

    # Allow each plugin to create constraints in the target model.
    def process(self):
        for class_target, node_shape in self.source_model:
            # Apply every plugin to every node shape in the source model
            for plugin_name, plugin in self.plugin_registry:
                plugin.nodeShapeRules(
                    self.target_model,
                    class_target,
                    node_shape
                    )

            # Apply every plugin to every property shape in the source model
            for path, property_shape in node_shape:
                for plugin_name, plugin in self.plugin_registry:
                    plugin.propertyShapeRules(
                        self.target_model,
                        class_target,
                        node_shape,
                        property_shape)
