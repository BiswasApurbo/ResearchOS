from enum import Enum


class EntityType(str, Enum):
    METHOD = "Method"
    MODEL = "Model"
    ARCHITECTURE = "Architecture"
    DATASET = "Dataset"
    BENCHMARK = "Benchmark"
    METRIC = "Metric"
    LOSS_FUNCTION = "Loss Function"
    OPTIMIZER = "Optimizer"
    ALGORITHM = "Algorithm"
    TASK = "Task"
    APPLICATION = "Application"
    DOMAIN = "Domain"
    FRAMEWORK = "Framework"
    PROGRAMMING_LANGUAGE = "Programming Language"
    LIBRARY = "Library"
    HARDWARE = "Hardware"
    THREAT_MODEL = "Threat Model"
    PRIVACY_MECHANISM = "Privacy Mechanism"
