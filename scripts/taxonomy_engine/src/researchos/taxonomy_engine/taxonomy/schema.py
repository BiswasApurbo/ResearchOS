from enum import Enum


class TaxonomyNodeType(str, Enum):
    ROOT = "Root"
    CATEGORY = "Category"
    SUBCATEGORY = "Subcategory"
    METHOD_FAMILY = "Method Family"
    ARCHITECTURE_FAMILY = "Architecture Family"
    DATASET_FAMILY = "Dataset Family"
    METRIC_FAMILY = "Metric Family"
    APPLICATION_DOMAIN = "Application Domain"
    TASK = "Task"

class TaxonomyEdgeType(str, Enum):
    HAS_CHILD = "HAS_CHILD"
    BELONGS_TO = "BELONGS_TO"
    GENERALIZES = "GENERALIZES"
    SPECIALIZES = "SPECIALIZES"
    INSTANCE_OF = "INSTANCE_OF"
    RELATED_TO = "RELATED_TO"
