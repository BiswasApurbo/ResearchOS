from enum import Enum


class ConflictType(str, Enum):
    SEMANTIC = "SEMANTIC"
    NUMERICAL = "NUMERICAL"
    METHODOLOGICAL = "METHODOLOGICAL"
    DATASET = "DATASET"
    METRIC = "METRIC"

class Polarity(str, Enum):
    AGREEMENT = "AGREEMENT"
    CONTRADICTION = "CONTRADICTION"
