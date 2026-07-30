from .base import BaseParsedObject
from .enums import ObjectType


class Figure(BaseParsedObject):
    ObjectType: ObjectType = ObjectType.FIGURE
    image_hash: str = ""
