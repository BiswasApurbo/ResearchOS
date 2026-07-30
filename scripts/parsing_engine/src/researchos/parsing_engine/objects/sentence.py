from .base import BaseParsedObject
from .enums import ObjectType


class Sentence(BaseParsedObject):
    ObjectType: ObjectType = ObjectType.SENTENCE
    text: str = ""
    order_index: int = 0
