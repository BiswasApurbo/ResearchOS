from .base import BaseParsedObject
from .enums import ObjectType


class Page(BaseParsedObject):
    ObjectType: ObjectType = ObjectType.PAGE
    width: float = 0.0
    height: float = 0.0
