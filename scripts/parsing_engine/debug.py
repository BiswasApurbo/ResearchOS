import json

import pandas as pd
import pyarrow as pa
from researchos.parsing_engine.objects import BoundingBox, Paragraph

bbox = BoundingBox(x0=0, y0=0, x1=10, y1=10)
para = Paragraph(
    ObjectID="OBJ1",
    PDF_ID="pdf123",
    PageNumber=1,
    BoundingBox=bbox,
    Confidence=0.9,
    ParserVersion=1,
    text="Test"
)
d = json.loads(para.model_dump_json())
print(d)
df = pd.DataFrame([d])
print(df.dtypes)
table = pa.Table.from_pandas(df)
print(table.schema)
