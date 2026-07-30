import time
from collections.abc import Callable
from functools import wraps
from typing import Any

import psutil


def track_metrics(engine_name: str) -> Callable:
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs) -> dict[str, Any]:
            process = psutil.Process()
            mem_before = process.memory_info().rss
            start_time = time.perf_counter()
            
            try:
                result = func(*args, **kwargs)
                status = "SUCCESS"
            except Exception as e:
                result = {"error": str(e)}
                status = "FAILED"
                
            end_time = time.perf_counter()
            mem_after = process.memory_info().rss
            
            return {
                "engine": engine_name,
                "status": status,
                "runtime_seconds": end_time - start_time,
                "memory_delta_mb": (mem_after - mem_before) / (1024 * 1024),
                "peak_memory_mb": mem_after / (1024 * 1024),
                "result": result
            }
        return wrapper
    return decorator
