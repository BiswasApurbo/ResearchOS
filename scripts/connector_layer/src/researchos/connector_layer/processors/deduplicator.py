
import pandas as pd

from ..logger import get_logger
from ..models import UnifiedPaperRecord

logger = get_logger("Deduplicator")

class Deduplicator:
    """
    Executes the 3-pass deduplication waterfall defined in ResearchOS Phase 15.
    Now supports Global Idempotency by merging historical and new records via Pandas.
    """
    def process_with_history(self, new_records: list[UnifiedPaperRecord], history_df: pd.DataFrame) -> pd.DataFrame:
        logger.info(f"Globally Deduplicating {len(new_records)} new records with {len(history_df)} historical records...")
        
        if new_records:
            new_df = pd.DataFrame([r.model_dump(exclude={"source_payload"}) for r in new_records])
        else:
            new_df = pd.DataFrame(columns=history_df.columns if not history_df.empty else [])
            
        if history_df.empty and new_df.empty:
            return pd.DataFrame()
            
        combined = pd.concat([history_df, new_df], ignore_index=True)
        combined.fillna("", inplace=True)
        
        has_doi = combined[combined['DOI'] != ""]
        no_doi = combined[combined['DOI'] == ""]
        
        def merge_group(df):
            df = df.sort_values(by=['ReviewRelevanceScore', 'ScreeningStatus'], ascending=[False, False])
            res = df.iloc[0].copy()
            sources = df['DatabaseSource'].unique()
            res['DatabaseSource'] = ";".join(filter(None, sources))
            return res

        # Pass 1: DOI
        dedup_doi = has_doi.groupby('DOI', as_index=False).apply(merge_group).reset_index(drop=True) if not has_doi.empty else pd.DataFrame()
        
        # Pass 2: arXiv ID
        has_arxiv = no_doi[no_doi['Provenance_ArxivId'] != ""]
        no_arxiv = no_doi[no_doi['Provenance_ArxivId'] == ""]
        dedup_arxiv = has_arxiv.groupby('Provenance_ArxivId', as_index=False).apply(merge_group).reset_index(drop=True) if not has_arxiv.empty else pd.DataFrame()
        
        # Pass 3: S2 ID
        has_s2 = no_arxiv[no_arxiv['Provenance_S2Id'] != ""]
        no_s2 = no_arxiv[no_arxiv['Provenance_S2Id'] == ""]
        dedup_s2 = has_s2.groupby('Provenance_S2Id', as_index=False).apply(merge_group).reset_index(drop=True) if not has_s2.empty else pd.DataFrame()
        
        # Pass 4: OpenAlex ID
        has_oa = no_s2[no_s2['Provenance_OpenAlexId'] != ""]
        no_oa = no_s2[no_s2['Provenance_OpenAlexId'] == ""]
        dedup_oa = has_oa.groupby('Provenance_OpenAlexId', as_index=False).apply(merge_group).reset_index(drop=True) if not has_oa.empty else pd.DataFrame()
        
        # Pass 5: Title + Year
        if not no_oa.empty:
            no_oa['MergeKey'] = no_oa['Title'].str.lower().str.strip() + "|" + no_oa['Year'].astype(str)
            dedup_title = no_oa.groupby('MergeKey', as_index=False).apply(merge_group).reset_index(drop=True)
            dedup_title.drop(columns=['MergeKey'], inplace=True)
        else:
            dedup_title = pd.DataFrame()
            
        final_df = pd.concat([dedup_doi, dedup_arxiv, dedup_s2, dedup_oa, dedup_title], ignore_index=True)
        logger.info(f"Deduplication complete. {len(combined) - len(final_df)} duplicates removed. {len(final_df)} unique records remain.")
        return final_df
