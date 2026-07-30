from .base import BaseParsedObject
from .enums import ObjectType


class Footer(BaseParsedObject):
    ObjectType: ObjectType = ObjectType.FOOTER
    text: str = ""
