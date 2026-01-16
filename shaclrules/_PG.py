from rdflib.namespace import DefinedNamespace, Namespace
from rdflib.term import URIRef


class PG(DefinedNamespace):
    """
    DESCRIPTION_EDIT_ME_!

    Generated from: SOURCE_RDF_FILE_EDIT_ME_!
    Date: 2026-01-15 13:17:43.232178
    """

    _NS = Namespace("http://data.europa.eu/semic/ns/profileguard#")

    NodeShape: URIRef  # A node shape is a shape that specifies constraint that need to be met with respect to focus nodes.
    PropertyShape: URIRef  # A property shape is a shape that specifies constraints on the values of a focus node for a given property or path.
    Shape: URIRef  # A shape is a collection of constraints that may be targeted for certain nodes.
    hasIdentifier: URIRef  # A unique ID to find back the right PropertyShape in case of missing property errors.
    hasPath: URIRef  # The path.
    hasPredicate: URIRef  # The predicate target.
    hasTargetClass: URIRef  # The taget class.
    nodeShapeByTargetAndPredicate: URIRef  # The class of constraint components.
    nodeShapeByTargetAndPredicateRequired: URIRef  # The class of constraint components.
    properyShapeByTargetAndPathAndPredicate: URIRef  # The class of constraint components.
    properyShapeByTargetAndPathAndPredicateRequired: URIRef  # The class of constraint components.
    requiredpropertynotfound: URIRef  # Indicated a mandatory property is missing in the derived AP.
