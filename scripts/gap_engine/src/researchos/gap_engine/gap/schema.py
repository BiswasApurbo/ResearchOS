from enum import Enum


class TrendType(str, Enum):
    EMERGING = "EMERGING"
    SATURATED = "SATURATED"
    DECLINING = "DECLINING"

class GapType(str, Enum):
    DATASET = "DATASET"
    METHODOLOGY = "METHODOLOGY"
    BENCHMARK = "BENCHMARK"
    COMPARISON = "COMPARISON"
    TAXONOMY_HOLE = "TAXONOMY_HOLE"

class OpportunityType(str, Enum):
    FUTURE_WORK = "FUTURE_WORK"
    ISOLATED_REGION = "ISOLATED_REGION"
