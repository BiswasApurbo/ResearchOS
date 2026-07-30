from pathlib import Path

from pypdf import PdfReader


class IntegrityValidator:
    """
    Validates a downloaded binary file against ResearchOS strict integrity checks.
    """
    
    @staticmethod
    def validate(file_path: Path) -> tuple[bool, str, int]:
        """
        Returns (is_valid, reason/status, page_count)
        """
        if not file_path.exists():
            return False, "Failed_Missing", 0
            
        # 1. Minimum File Size (>10KB)
        size_bytes = file_path.stat().st_size
        if size_bytes < 10240:
            return False, "Failed_TooSmall", 0
            
        # 2. Magic Bytes Check & HTML Rejection
        try:
            with open(file_path, "rb") as f:
                header = f.read(1024).decode('utf-8', errors='ignore').lower()
                if "<html" in header or "<!doctype" in header or "login" in header:
                    return False, "Failed_HTML_Login", 0
                if "%pdf-" not in header:
                    return False, "Failed_InvalidHeader", 0
        except Exception:
            pass # Fall back to strict parser
            
        # 3. Readability & Page Count via pypdf
        try:
            reader = PdfReader(file_path)
            pages = len(reader.pages)
            if pages == 0:
                return False, "Failed_EmptyPages", 0
            return True, "Passed", pages
        except Exception as e:
            return False, f"Failed_Corrupted_{str(e)[:20]}", 0
