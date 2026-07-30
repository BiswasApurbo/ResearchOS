from .base import BaseParsedObject
from .enums import ObjectType


class Author(BaseParsedObject):
    ObjectType: ObjectType = ObjectType.AUTHOR
    name: str = ""
    email: str = ""
