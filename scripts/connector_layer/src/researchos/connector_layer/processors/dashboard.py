import json
import os

import pandas as pd


class DashboardGenerator:
    def __init__(self, output_dir: str = "outputs/dashboard"):
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)
        
    def generate(self, df: pd.DataFrame):
        total_papers = len(df)
        
        if total_papers == 0:
            metrics = {"total_unique_papers": 0}
        else:
            missing_doi = df['DOI'].eq("").sum() if 'DOI' in df.columns else total_papers
            missing_abstract = df['Abstract'].eq("").sum() if 'Abstract' in df.columns else total_papers
            
            # Safe year calculation
            years = pd.to_numeric(df['Year'], errors='coerce').dropna()
            avg_year = years.mean() if not years.empty else 0
            
            venues = df['Venue'].value_counts().head(5).to_dict() if 'Venue' in df.columns else {}
            publishers = df['Publisher'].value_counts().head(5).to_dict() if 'Publisher' in df.columns else {}
            
            # Remove empty strings from top counts
            venues.pop("", None)
            publishers.pop("", None)
            
            metrics = {
                "total_unique_papers": total_papers,
                "missing_doi_percentage": round(float(missing_doi / total_papers * 100), 2),
                "missing_abstract_percentage": round(float(missing_abstract / total_papers * 100), 2),
                "average_publication_year": round(float(avg_year), 1),
                "top_venues": venues,
                "top_publishers": publishers
            }
            
        filepath = os.path.join(self.output_dir, "ProjectMetrics.json")
        try:
            with open(filepath, "w", encoding="utf-8") as f:
                json.dump(metrics, f, indent=2)
        except Exception as e:
            print(f"Failed to write dashboard metrics: {e}")
