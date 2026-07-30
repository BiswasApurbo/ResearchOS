from .base import BaseParsedObject
from .enums import ObjectType


class Caption(BaseParsedObject):
    ObjectType: ObjectType = ObjectType.CAPTION
    text: str = ""
    target_id: str = ""
