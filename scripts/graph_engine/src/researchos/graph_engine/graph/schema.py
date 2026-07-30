from enum import Enum


class NodeType(str, Enum):
    PROJECT = "Project"
    PAPER = "Paper"
    PDF = "PDF"
    SECTION = "Section"
    SENTENCE = "Sentence"
    EVIDENCE = "Evidence"
    CANONICAL_ENTITY = "CanonicalEntity"
    CLAIM_CANDIDATE = "ClaimCandidate"
    TAXONOMY_NODE = "TaxonomyNode"
    GAP = "Gap"
    TREND = "Trend"
    CONTRADICTION = "Contradiction"

class EdgeType(str, Enum):
    MENTIONS = "MENTIONS"
    SUPPORTS = "SUPPORTS"
    USES = "USES"
    EVALUATES = "EVALUATES"
    IMPLEMENTS = "IMPLEMENTS"
    TRAINED_ON = "TRAINED_ON"
    TESTED_ON = "TESTED_ON"
    MEASURED_BY = "MEASURED_BY"
    CITES = "CITES"
    CONTRADICTS = "CONTRADICTS"
    SIMILAR_TO = "SIMILAR_TO"
    BELONGS_TO = "BELONGS_TO"
    INSTANCE_OF = "INSTANCE_OF"
    PART_OF = "PART_OF"
    DERIVED_FROM = "DERIVED_FROM"
