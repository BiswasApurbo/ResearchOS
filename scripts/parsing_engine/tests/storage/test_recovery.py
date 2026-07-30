
import pytest
from researchos.parsing_engine.models import ParseManifestRecord, ParseStatus
from researchos.parsing_engine.objects import Paragraph
from researchos.parsing_engine.storage.manager import StorageManager


@pytest.fixture
def temp_storage_dir(tmp_path):
    global_manifest = tmp_path / "GlobalParseManifest.csv"
    global_manifest.touch()
    return tmp_path

def test_recovery_missing_manifest(temp_storage_dir):
    manager = StorageManager(base_dir=temp_storage_dir, parser_version=1)
    output_dir = temp_storage_dir / "pdf123_v1"
    output_dir.mkdir()
    (output_dir / "Paragraph.parquet").touch()
    
    report = manager.recover("pdf123", 1)
    
    assert report.RecoverySuccessful
    assert "Missing local manifest" in report.DetectedIssues
    assert not output_dir.exists() # Purged

def test_recovery_missing_artifact(temp_storage_dir):
    manager = StorageManager(base_dir=temp_storage_dir, parser_version=1)
    
    # Save legitimate objects
    para = Paragraph(ObjectID="OBJ1", PDF_ID="pdf123", PageNumber=1, Confidence=0.9, ParserVersion=1, text="Test")
    manifest = ParseManifestRecord(PDF_ID="pdf123", ParserVersion=1, Status=ParseStatus.SUCCESS, ParseTime=1.0, Pages=1, OCRUsed=False, Figures=0, Tables=0, Equations=0, References=0, Warnings="", Checksum="", FailureReason="", ParserHash="")
    manager.save_parsed_objects("pdf123", [para], manifest)
    
    output_dir = temp_storage_dir / "pdf123_v1"
    
    # Delete the artifact
    (output_dir / "Paragraph.parquet").unlink()
    
    report = manager.recover("pdf123", 1)
    
    assert report.RecoverySuccessful
    assert "Missing artifact Paragraph" in report.DetectedIssues
    assert not output_dir.exists() # Purged

def test_recovery_checksum_mismatch(temp_storage_dir):
    manager = StorageManager(base_dir=temp_storage_dir, parser_version=1)
    
    para = Paragraph(ObjectID="OBJ1", PDF_ID="pdf123", PageNumber=1, Confidence=0.9, ParserVersion=1, text="Test")
    manifest = ParseManifestRecord(PDF_ID="pdf123", ParserVersion=1, Status=ParseStatus.SUCCESS, ParseTime=1.0, Pages=1, OCRUsed=False, Figures=0, Tables=0, Equations=0, References=0, Warnings="", Checksum="", FailureReason="", ParserHash="")
    manager.save_parsed_objects("pdf123", [para], manifest)
    
    output_dir = temp_storage_dir / "pdf123_v1"
    
    # Corrupt the parquet file by appending bytes
    with open(output_dir / "Paragraph.parquet", "ab") as f:
        f.write(b"corruption")
        
    report = manager.recover("pdf123", 1)
    
    assert report.RecoverySuccessful
    assert "Checksum mismatch for Paragraph" in report.DetectedIssues
    assert not output_dir.exists() # Purged

def test_recovery_all_valid(temp_storage_dir):
    manager = StorageManager(base_dir=temp_storage_dir, parser_version=1)
    
    para = Paragraph(ObjectID="OBJ1", PDF_ID="pdf123", PageNumber=1, Confidence=0.9, ParserVersion=1, text="Test")
    manifest = ParseManifestRecord(PDF_ID="pdf123", ParserVersion=1, Status=ParseStatus.SUCCESS, ParseTime=1.0, Pages=1, OCRUsed=False, Figures=0, Tables=0, Equations=0, References=0, Warnings="", Checksum="", FailureReason="", ParserHash="")
    manager.save_parsed_objects("pdf123", [para], manifest)
    
    output_dir = temp_storage_dir / "pdf123_v1"
    
    report = manager.recover("pdf123", 1)
    
    assert report.RecoverySuccessful
    assert not report.DetectedIssues
    assert output_dir.exists() # Not purged
