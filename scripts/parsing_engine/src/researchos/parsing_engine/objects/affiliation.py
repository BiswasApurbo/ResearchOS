from .base import BaseParsedObject
from .enums import ObjectType


class Affiliation(BaseParsedObject):
    ObjectType: ObjectType = ObjectType.AFFILIATION
    institution: str = ""
    department: str = ""
