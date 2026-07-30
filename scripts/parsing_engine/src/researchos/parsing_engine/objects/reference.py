from .base import BaseParsedObject
from .enums import ObjectType


class Reference(BaseParsedObject):
    ObjectType: ObjectType = ObjectType.REFERENCE
    raw_text: str = ""
    resolved_doi: str = ""
