from .base import BaseParsedObject
from .enums import ObjectType


class TextBlock(BaseParsedObject):
    ObjectType: ObjectType = ObjectType.TEXT_BLOCK
    text: str = ""
