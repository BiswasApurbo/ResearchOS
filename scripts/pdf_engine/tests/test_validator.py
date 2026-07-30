import os
import tempfile
from pathlib import Path

from researchos.pdf_engine.processors.validator import IntegrityValidator


def test_validator_missing_file():
    validator = IntegrityValidator()
    valid, status, pages = validator.validate(Path("does_not_exist.pdf"))
    assert not valid
    assert status == "Failed_Missing"

def test_validator_too_small():
    validator = IntegrityValidator()
    with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tf:
        tf.write(b"Too small")
        temp_path = Path(tf.name)
        
    valid, status, pages = validator.validate(temp_path)
    assert not valid
    assert status == "Failed_TooSmall"
    os.unlink(temp_path)

def test_validator_html_detection():
    validator = IntegrityValidator()
    with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tf:
        tf.write(b"<!DOCTYPE html><html><body>Login here</body></html>")
        # Pad to pass minimum size
        tf.write(b" " * 10240)
        temp_path = Path(tf.name)
        
    valid, status, pages = validator.validate(temp_path)
    assert not valid
    assert status == "Failed_HTML_Login"
    os.unlink(temp_path)
