from .base import BaseParsedObject
from .enums import ObjectType


class Document(BaseParsedObject):
    ObjectType: ObjectType = ObjectType.DOCUMENT
    title: str = ""
    doi: str = ""
