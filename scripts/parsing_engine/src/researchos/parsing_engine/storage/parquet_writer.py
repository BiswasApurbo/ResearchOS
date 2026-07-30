import json
import os
import shutil
import tempfile
from pathlib import Path

import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq


class ParquetWriter:
    def write_objects(self, objects: list, target_path: Path):
        if not objects:
            return
            
        data = []
        for obj in objects:
            d = json.loads(obj.model_dump_json())
            d["ObjectType"] = obj.ObjectType.value
            d["Metadata"] = json.dumps(d.get("Metadata", {}))
            data.append(d)
            
        df = pd.DataFrame(data)
        
        # Atomic write
        fd, temp_path = tempfile.mkstemp(suffix=".parquet")
        os.close(fd)
        
        try:
            table = pa.Table.from_pandas(df)
            pq.write_table(table, temp_path, compression="snappy")
            # Atomic move
            shutil.move(temp_path, target_path)
        except Exception as e:
            if os.path.exists(temp_path):
                os.remove(temp_path)
            raise e
