#!/usr/bin/env python
from rdflib import Graph,  URIRef
from rdflib.term import _is_valid_uri

from pyshacl.rdfutil import clone_graph
from pyshacl.shapes_graph import ShapesGraph
from pyshacl.entrypoints import meta_validate

import argparse

# log
import logging
logger = logging.getLogger("ProfileGuard")
handler = logging.StreamHandler()
formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
handler.setFormatter(formatter)
logger.addHandler(handler)

# plugins
from shaclrules.registry import PluginRegistry
registry = PluginRegistry(plugins_package='plugins')
registry.load_plugins()

def main():
     # Load plugins dynamically from the plugins package
    parser = argparse.ArgumentParser(
                        prog='ProfileGuard',
                        description='Generates a set of validation rules from an application profile. These rules validate implementation models (or derived APs) for consistency.',
                        epilog='')

    parser.add_argument('ap_shapes', metavar='ap-shapes', help='The SHACL shapes of the application profile', type=validGraphFromFile)
    parser.add_argument('--skip-check', help='Skips checking conformance of the AP to the SHACL specification.', action="store_true")
    parser.add_argument('--target-class', help='Limits generation to specific target classes. Argument can be repeated.', type=targetUris, action='append')
    parser.add_argument('--list-targets', help='Outputs the target classes validated by the application profile', action="store_true")
    parser.add_argument('--plugin', help='Limits generation to specific plugins. Argument can be repeated.', type=validPlugin, action='append')
    parser.add_argument('--list-plugins', help='Outputs the plugins available that generate validation rules.', action="store_true")
    parser.add_argument('-v', '--verbose', action="count", help="verbosity level... repeat up to three times.")
    
    args = parser.parse_args()

    set_log_level_to_verbosity(logger, args.verbose)

    source_profile = args.ap_shapes

    # Clone graph (pySHACL expects this for internal safety)
    source_profile_shapes = ShapesGraph(clone_graph(source_profile))

     # Make sure the SHACL model is valid.
    if not args.skip_check:
        meta_report = meta_validate(source_profile)
        conforms, results_graph, results_text = meta_report
        if not conforms:
            print("The provided SHACL model contains errors, validations rules can't be generated.")
            print(results_text)
            exit(1)

    # Build a list of target classes to process.
    target_classes_full = {}
    target_classes_to_process = {}
    for shape in list(source_profile_shapes.shapes):
        if shape.is_property_shape:
            continue
        node_targets = list(shape.target_classes())
        if len(node_targets) == 0:
            logger.error(f"The NodeShape {shape} doesn't have a class target defined. Only explicit class targets are supported at the moment.")
        if len(node_targets) > 1:
            logger.error(f"The NodeShape {shape} has multiple class targets defined. Only one explicit class target is supported at the moment.")
        target = node_targets.pop()
        target_classes_full[target] = shape
        # @todo Move this to processing!
        if args.target_class != None:
            if target in args.target_class:
                logger.info(f"Including <{target}> for processing")
            else:
                logger.debug(f"Skipping <{target}> as not in provided target list.")
                continue
        target_classes_to_process[target] = shape

    if args.list_targets:
        print(f"Classes validated by the provided application profile:")
        for item in sorted(target_classes_full):
            print("\t" + item)
        exit(1)

    if args.list_plugins:
        print(f"Plugins defined:")
        for item in sorted(registry.rules.keys()):
            print("\t" + item)
        exit(1)

def validPlugin(plugin_name):
    if not registry.plugin_exists(plugin_name):
        raise argparse.ArgumentTypeError(f"Plugin {plugin_name} is not defined.")
    return plugin_name

def validGraphFromFile(arg):
    try:
        graph = Graph().parse(arg)
    except OSError as e:
        raise argparse.ArgumentTypeError(e)
    return graph

def targetUris(uri_str):
    if not _is_valid_uri(uri_str):
        raise argparse.ArgumentTypeError(f"Target class {uri_str} is an invalid uri.")
    return URIRef(uri_str)

def set_log_level_to_verbosity(logger, verbositylevel):
    if not verbositylevel:
        logger.setLevel('ERROR')
    elif verbositylevel == 1:
        logger.setLevel('WARNING')
    elif verbositylevel == 2:
        logger.setLevel('INFO')
    else:
        logger.setLevel('DEBUG')

if __name__ == '__main__':
    main()