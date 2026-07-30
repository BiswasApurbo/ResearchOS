from .base import BaseParsedObject
from .enums import ObjectType


class Equation(BaseParsedObject):
    ObjectType: ObjectType = ObjectType.EQUATION
    latex: str = ""
    is_inline: bool = False
