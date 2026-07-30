from .base import BaseParsedObject
from .enums import ObjectType


class Subsection(BaseParsedObject):
    ObjectType: ObjectType = ObjectType.SUBSECTION
    title: str = ""
    level: int = 2
