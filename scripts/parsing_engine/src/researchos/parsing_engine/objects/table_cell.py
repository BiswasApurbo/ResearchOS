from .base import BaseParsedObject
from .enums import ObjectType


class TableCell(BaseParsedObject):
    ObjectType: ObjectType = ObjectType.TABLE_CELL
    row_index: int = 0
    col_index: int = 0
    text: str = ""
    is_header: bool = False
