import os
import subprocess
import time
import uuid
from datetime import datetime
from pathlib import Path

import psutil
from researchos.runner.runner.manifest import (
    EngineExecutionRecord,
    UnifiedExecutionManifest,
)


def run_engine_isolated(engine_dir: str, script_path: str, engine_name: str) -> EngineExecutionRecord:
    process = psutil.Process()
    mem_before = process.memory_info().rss
    start_time = time.perf_counter()
    
    cmd = ["uv", "run", "python", script_path]
    print(f"[{datetime.utcnow().isoformat()}] Running {engine_name}...")
    
    try:
        result = subprocess.run(cmd, cwd=engine_dir, capture_output=True, text=True, check=True)
        status = "SUCCESS"
        errors = []
    except subprocess.CalledProcessError as e:
        status = "FAILED"
        errors = [e.stderr]
        print(f"Error in {engine_name}:\n{e.stderr}")
        
    end_time = time.perf_counter()
    mem_after = process.memory_info().rss
    
    record = EngineExecutionRecord(
        EngineName=engine_name,
        Status=status,
        RuntimeSeconds=end_time - start_time,
        MemoryDeltaMB=(mem_after - mem_before) / (1024 * 1024),
        PeakMemoryMB=mem_after / (1024 * 1024),
        OutputPaths=[],
        Errors=errors
    )
    return record

def main():
    manifest = UnifiedExecutionManifest(RunID=str(uuid.uuid4()))
    
    engines = [
        # ("../connector_layer", "tests/benchmark.py", "ConnectorEngine"), # If it exists
        ("../pdf_engine", "tests/benchmark.py", "PdfEngine"),
        ("../parsing_engine", "tests/benchmark.py", "ParsingEngine"),
        ("../evidence_engine", "tests/benchmark.py", "EvidenceEngine"),
        ("../entity_engine", "tests/benchmark.py", "EntityEngine"),
        ("../graph_engine", "tests/benchmark.py", "GraphEngine"),
        ("../taxonomy_engine", "tests/benchmark.py", "TaxonomyEngine"),
        ("../contradiction_engine", "tests/benchmark.py", "ContradictionEngine"),
        ("../gap_engine", "tests/benchmark.py", "GapEngine"),
        ("../synthesis_engine", "tests/benchmark.py", "SynthesisEngine"),
        ("../citation_engine", "tests/benchmark.py", "CitationEngine"),
        ("../writing_engine", "tests/benchmark.py", "WritingEngine"),
        ("../reviewer_engine", "tests/benchmark.py", "ReviewerEngine"),
        ("../query_engine", "tests/benchmark.py", "QueryEngine"),
    ]
    
    overall_start = time.perf_counter()
    peak_mem = 0
    
    for engine_dir, script, name in engines:
        # Check if benchmark script exists
        full_script_path = Path(__file__).parent.parent.parent.parent.parent.parent / engine_dir[3:] / script
        if not full_script_path.exists():
            print(f"Skipping {name} (No benchmark.py found at {full_script_path})")
            continue
            
        record = run_engine_isolated(str(Path(__file__).parent.parent.parent.parent.parent.parent / engine_dir[3:]), script, name)
        manifest.EngineRecords.append(record)
        
        peak_mem = max(peak_mem, record.PeakMemoryMB)
            
        if record.Status == "FAILED":
            manifest.SystemStatus = "FAILED"
            break
            
    if manifest.SystemStatus != "FAILED":
        manifest.SystemStatus = "SUCCESS"
        
    manifest.EndTime = datetime.utcnow().isoformat() + "Z"
    manifest.TotalRuntimeSeconds = time.perf_counter() - overall_start
    manifest.PeakMemoryMB = peak_mem
    
    # Calculate storage roughly (tests/test_storage in all engines)
    total_bytes = 0
    for root, _, files in os.walk(str(Path(__file__).parent.parent.parent.parent.parent.parent)):
        if "test_storage" in root or "output" in root:
            for f in files:
                if f.endswith(".parquet") or f.endswith(".json") or f.endswith(".csv"):
                    try:
                        total_bytes += os.path.getsize(os.path.join(root, f))
                    except:
                        pass
    manifest.TotalStorageMB = total_bytes / (1024 * 1024)
    
    output_path = Path("../../UnifiedExecutionManifest.json")
    with open(output_path, "w") as f:
        f.write(manifest.model_dump_json(indent=4))
        
    print(f"Pipeline finished with status: {manifest.SystemStatus}")
    print(f"Total Runtime: {manifest.TotalRuntimeSeconds:.2f}s")
    print(f"Peak Memory: {manifest.PeakMemoryMB:.2f}MB")
    print(f"Total Storage Footprint: {manifest.TotalStorageMB:.2f}MB")

if __name__ == "__main__":
    main()
