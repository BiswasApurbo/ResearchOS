from .base import BaseParsedObject
from .enums import ObjectType


class Paragraph(BaseParsedObject):
    ObjectType: ObjectType = ObjectType.PARAGRAPH
    text: str = ""
