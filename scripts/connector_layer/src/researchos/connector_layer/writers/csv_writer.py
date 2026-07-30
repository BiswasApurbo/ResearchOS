import os
import tempfile

import pandas as pd

from ..logger import get_logger

logger = get_logger("CSVWriter")

class CSVWriter:
    HEADERS = [
        "GlobalID", "DOI", "Title", "Authors", "Year", "Venue", "Publisher",
        "DatabaseSource", "URL", "PDFStatus", "Language", "Keywords", 
        "CitationCount", "Abstract", "ResearchDomain", "ReviewRelevanceScore",
        "ScreeningStatus", "DuplicateStatus", "Notes",
        "Provenance_OpenAlexId", "Provenance_S2Id", "Provenance_ArxivId",
        "Provenance_Connector", "Provenance_Timestamp", "Provenance_APIVersion",
        "Provenance_PayloadHash"
    ]

    def read_historical_df(self, filepath: str) -> pd.DataFrame:
        """Loads historical records directly into a Pandas DataFrame for memory efficiency."""
        if not os.path.exists(filepath):
            return pd.DataFrame(columns=self.HEADERS)
            
        try:
            df = pd.read_csv(filepath, dtype=str)
            df.fillna("", inplace=True)
            logger.info(f"Loaded {len(df)} historical records from {filepath}")
            return df
        except Exception as e:
            logger.error(f"Failed to read historical CSV: {e}")
            return pd.DataFrame(columns=self.HEADERS)

    def write_df(self, df: pd.DataFrame, output_path: str):
        if df.empty:
            logger.warning("No records to write.")
            return
            
        try:
            fd, temp_path = tempfile.mkstemp(suffix=".csv", dir=os.path.dirname(output_path), text=True)
            # Ensure columns match HEADERS order and missing are filled
            for col in self.HEADERS:
                if col not in df.columns:
                    df[col] = ""
                    
            df.to_csv(temp_path, index=False, columns=self.HEADERS, encoding="utf-8")
            os.replace(temp_path, output_path)
            logger.info(f"Atomically saved {len(df)} records to {output_path}")
        except Exception as e:
            logger.error(f"Atomic write failed. Original file is intact: {e}")
            if 'temp_path' in locals() and os.path.exists(temp_path):
                os.remove(temp_path)
            raise
