import pytest
import json
from unittest.mock import patch, MagicMock
from researchos.api.worker.tasks import run_pipeline_task

@patch('researchos.api.worker.tasks.subprocess.Popen')
@patch('researchos.api.worker.tasks.redis_client')
def test_run_pipeline_task_success(mock_redis, mock_popen):
    # Setup mock subprocess
    process_mock = MagicMock()
    process_mock.returncode = 0
    process_mock.stdout.readline.side_effect = [
        "Starting...",
        "Evidence Engine initialized",
        "Graph Engine running",
        "Synthesis Engine final phase",
        ""
    ]
    process_mock.wait.return_value = 0
    mock_popen.return_value = process_mock

    # Run the task
    result = run_pipeline_task(job_id="job123", project_id=1)
    
    # Assertions
    assert result == {"status": "SUCCESS", "job_id": "job123"}
    assert mock_redis.publish.called

@patch('researchos.api.worker.tasks.subprocess.Popen')
@patch('researchos.api.worker.tasks.redis_client')
def test_run_pipeline_task_failure(mock_redis, mock_popen):
    process_mock = MagicMock()
    process_mock.returncode = 1
    process_mock.stdout.readline.side_effect = [
        "Starting...",
        "Error occurred",
        ""
    ]
    process_mock.wait.return_value = 1
    mock_popen.return_value = process_mock

    # Expected to raise Exception and retry
    with patch("researchos.api.worker.tasks.run_pipeline_task.retry") as mock_retry:
        mock_retry.side_effect = Exception("Retrying")
        with pytest.raises(Exception):
            run_pipeline_task(job_id="job123", project_id=1)
