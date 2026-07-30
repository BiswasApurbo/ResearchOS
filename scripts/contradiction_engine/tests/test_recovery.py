import unittest
from pathlib import Path

from researchos.contradiction_engine.pipeline.context import ContradictionContext
from researchos.contradiction_engine.pipeline.stages import LoadContextStage


class TestContradictionRecovery(unittest.TestCase):
    def test_missing_evidence_files_graceful_degradation(self):
        # Even if Parquet paths are missing, context should load without crashing
        context = ContradictionContext(
            EvidenceParquetPaths=[Path("/tmp/does_not_exist_evidence.parquet")],
            EntityParquetPath=Path("/tmp/does_not_exist_entities.parquet"),
            GraphEdgesPath=Path("/tmp/does_not_exist_edges.parquet")
        )
        stage = LoadContextStage()
        context = stage.run(context)
        
        self.assertEqual(len(context.RawEvidence), 0)
        self.assertEqual(len(context.RawEntities), 0)
        self.assertEqual(len(context.RawGraphEdges), 0)
        
if __name__ == "__main__":
    unittest.main()
