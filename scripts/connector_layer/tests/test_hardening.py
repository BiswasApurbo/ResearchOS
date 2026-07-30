import os
import tempfile

from researchos.connector_layer.models import UnifiedPaperRecord
from researchos.connector_layer.processors.validator import Validator
from researchos.connector_layer.writers.csv_writer import CSVWriter


def test_validator_drops_bad_records():
    validator = Validator()
    records = [
        UnifiedPaperRecord(GlobalID="PPR-123", Title="Valid", Year="2020"),
        UnifiedPaperRecord(GlobalID="BAD-123", Title="Invalid Prefix", Year="2020"),
        UnifiedPaperRecord(GlobalID="PPR-456", Title="", Year="2020"), # Missing Title
        UnifiedPaperRecord(GlobalID="PPR-789", Title="Bad Year", Year="9999")
    ]
    valid, failed = validator.validate(records)
    assert len(valid) == 1
    assert len(failed) == 3
    assert valid[0].GlobalID == "PPR-123"

def test_atomic_writer_safety():
    writer = CSVWriter()
    records = [UnifiedPaperRecord(GlobalID="PPR-123", Title="Test", Year="2020")]
    
    with tempfile.NamedTemporaryFile(delete=False) as tf:
        temp_path = tf.name
        
    try:
        writer.write(records, temp_path)
        assert os.path.exists(temp_path)
        # Verify read idempotency
        read_back = writer.read_historical_records(temp_path)
        assert len(read_back) == 1
        assert read_back[0].GlobalID == "PPR-123"
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)

def test_global_idempotency(tmp_path):
    output_path = str(tmp_path / "PaperMetadata.csv")
    writer = CSVWriter()
    
    # Run 1
    records1 = [UnifiedPaperRecord(GlobalID="PPR-1", Title="A", DOI="10.1/1")]
    writer.write(records1, output_path)
    
    # Load historical
    history = writer.read_historical_records(output_path)
    assert len(history) == 1
    
    # Run 2: exact same record
    records2 = [UnifiedPaperRecord(GlobalID="PPR-1", Title="A", DOI="10.1/1")]
    
    from researchos.connector_layer.processors.deduplicator import Deduplicator
    deduper = Deduplicator()
    final = deduper.process(history + records2)
    
    assert len(final) == 1
    writer.write(final, output_path)
    
    # File should still only have 1 record
    history_after = writer.read_historical_records(output_path)
    assert len(history_after) == 1
