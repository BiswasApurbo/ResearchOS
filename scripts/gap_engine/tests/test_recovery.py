import unittest
from pathlib import Path

from researchos.gap_engine.pipeline.context import GapContext
from researchos.gap_engine.pipeline.stages import LoadContextStage


class TestGapRecovery(unittest.TestCase):
    def test_missing_upstream_files_graceful_degradation(self):
        context = GapContext(
            EvidenceParquetPaths=[Path("/tmp/does_not_exist_evidence.parquet")],
            EntityParquetPath=Path("/tmp/does_not_exist_entities.parquet"),
            GraphEdgesPath=Path("/tmp/does_not_exist_edges.parquet"),
            TaxonomyNodesPath=Path("/tmp/does_not_exist_taxonomy.parquet")
        )
        stage = LoadContextStage()
        context = stage.run(context)
        
        self.assertEqual(len(context.RawEvidence), 0)
        self.assertEqual(len(context.RawEntities), 0)
        self.assertEqual(len(context.RawGraphEdges), 0)
        self.assertEqual(len(context.RawTaxonomyNodes), 0)
        
if __name__ == "__main__":
    unittest.main()
