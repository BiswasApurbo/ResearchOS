from .base import BaseParsedObject
from .enums import ObjectType


class List(BaseParsedObject):
    ObjectType: ObjectType = ObjectType.LIST
    is_ordered: bool = False
