from .base import BaseParsedObject
from .enums import ObjectType


class ListItem(BaseParsedObject):
    ObjectType: ObjectType = ObjectType.LIST_ITEM
    text: str = ""
    order_index: int = 0
