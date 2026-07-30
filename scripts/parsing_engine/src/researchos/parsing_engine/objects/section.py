from .base import BaseParsedObject
from .enums import ObjectType


class Section(BaseParsedObject):
    ObjectType: ObjectType = ObjectType.SECTION
    title: str = ""
    level: int = 1
