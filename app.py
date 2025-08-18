#!/usr/bin/env python
from rdflib import Graph
from rdflib.namespace import Namespace

from pprint import pprint

from pyshacl.rdfutil import clone_graph
from pyshacl.shapes_graph import ShapesGraph
from pyshacl.entrypoints import meta_validate

import argparse

from shaclrules.registry import PluginRegistry

parser = argparse.ArgumentParser(
                    prog='SHACL-AP',
                    description='Generates a set of validation rules to validate an model derived from an application profile with. This assures consistency with the appliction profile.',
                    epilog='')
parser.add_argument('--foo', help='foo help', required=True)
#parser.print_help()

kernel = PluginRegistry(plugins_package='plugins')
kernel.load_plugins()  # Load plugins dynamically from the plugins package
kernel.run_plugins() 


source_profile = Graph()
source_profile.parse("dcat-ap-SHACL.ttl")

# Make sure the SHACL model is valid.
#meta_report = meta_validate(source_profile)
#conforms, results_graph, results_text = meta_report
#if not conforms:
#        print("The provided SHACL ontology contains errors, so the validations rules can't be generated.")
#        print(results_text)
#        exit(1)

# Clone graph (pySHACL expects this for internal safety)
source_profile_shapes = ShapesGraph(clone_graph(source_profile))

# Extract all NodeShapes
node_shapes = list(source_profile_shapes.shapes)

# Print their identifiers
for shape in list(source_profile_shapes.shapes):
    if shape.is_property_shape:
        continue
    targets = list(shape.target_classes())
    if len(targets) == 0:
        print(f"The NodeShape {shape} doesn't have a class target defined. Only explicit class targets are supported at the moment.")
    if len(targets) > 1:
        print(f"The NodeShape {shape} has multiple class targets defined. Only one explicit class target is supported at the moment.")
    target = targets.pop()
    print("---")
    pprint(shape)
    pprint(target)
    
    # Do one for testing
    
    #for prop in shape.property_shapes():
    #    print("prop:")
    #    pprint(prop)
    #break



#SHACL = Namespace("http://www.w3.org/ns/shacl#")
#parent.bind("sh", SHACL) # must bind ns after parsing

#infer_property_nodes = """
#CONSTRUCT {
#  ?property a sh:PropertyShape
#}
#WHERE {
#    ?node a sh:NodeShape .
#    ?node sh:property ?property .
#}"""

#for triple in parent.query(infer_property_nodes):
#    parent.add(triple)

#catalog = EntityRepository(parent)
#shapes = catalog.getNodeShapes()
#import pprint
#pprint.pprint(shapes)
