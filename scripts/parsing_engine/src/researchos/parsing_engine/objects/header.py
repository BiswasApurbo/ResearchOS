from .base import BaseParsedObject
from .enums import ObjectType


class Header(BaseParsedObject):
    ObjectType: ObjectType = ObjectType.HEADER
    text: str = ""
