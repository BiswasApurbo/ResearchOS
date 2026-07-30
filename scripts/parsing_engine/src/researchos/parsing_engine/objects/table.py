from .base import BaseParsedObject
from .enums import ObjectType


class Table(BaseParsedObject):
    ObjectType: ObjectType = ObjectType.TABLE
    num_rows: int = 0
    num_cols: int = 0
