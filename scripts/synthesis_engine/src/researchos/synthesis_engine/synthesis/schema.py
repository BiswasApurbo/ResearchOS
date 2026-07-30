from enum import Enum


class ThemeCategory(str, Enum):
    METHODOLOGY = "Methodology"
    DATASET = "Dataset"
    MODEL_ARCHITECTURE = "ModelArchitecture"
    EVALUATION = "Evaluation"
    APPLICATION = "Application"
    GENERAL = "General"

class ConsensusLevel(str, Enum):
    HIGH = "High"
    MEDIUM = "Medium"
    LOW = "Low"
    CONFLICTED = "Conflicted"

class ConflictImpact(str, Enum):
    MAJOR = "Major"
    MINOR = "Minor"
    NEGLIGIBLE = "Negligible"
