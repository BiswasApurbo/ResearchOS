from enum import Enum


class CitationStyle(str, Enum):
    BIBTEX = "BibTeX"
    IEEE = "IEEE"
    APA = "APA"
    ACM = "ACM"
    SPRINGER = "Springer"
    ELSEVIER = "Elsevier"
