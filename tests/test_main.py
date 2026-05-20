import unittest
from unittest.mock import patch, MagicMock
import sys
from job_searcher.main import main

class TestMain(unittest.TestCase):
    @patch('job_searcher.main.ConfigManager')
    @patch('job_searcher.main.SerperApiClient')
    @patch('job_searcher.main.JobOrchestrator')
    @patch('job_searcher.main.FileManager')
    @patch('job_searcher.main.OutputFormatter')
    def test_main_flow(self, mock_formatter, mock_file_mgr, mock_orch, mock_client, mock_config):
        # Setup mocks
        from job_searcher.models import JobModel
        mock_config.return_value.api_key = "test_key"
        mock_orch.return_value.get_jobs.return_value = [
            JobModel(
                jobId="abc-123",
                title="Software Engineer",
                company="Tech Corp",
                location="San Francisco",
                description="A great job.",
                via="linkedin.com",
                applyLink="https://linkedin.com/job/1"
            )
        ]
        mock_file_mgr.return_value.get_next_filename.return_value = "test_output.txt"
        mock_formatter.format_jobs.return_value = "report content"

        # Mock sys.argv
        with patch.object(sys, 'argv', ['main.py', 'Software Engineer', '--limit', '5']):
            # Use a mock for open to avoid creating real files
            with patch('builtins.open', unittest.mock.mock_open()) as mocked_file:
                main()
                
                from pathlib import Path
                mock_orch.return_value.get_jobs.assert_called_with('Software Engineer', None, 5)
                mocked_file.assert_any_call(Path("test_output.txt"), "w", encoding="utf-8")
                mocked_file.assert_any_call(Path("test_output.json"), "w", encoding="utf-8")

    @patch('job_searcher.main.ConfigManager')
    @patch('job_searcher.main.SerperApiClient')
    @patch('job_searcher.main.JobOrchestrator')
    def test_main_no_jobs(self, mock_orch, mock_client, mock_config):
        mock_config.return_value.api_key = "test_key"
        mock_orch.return_value.get_jobs.return_value = []

        with patch.object(sys, 'argv', ['main.py', 'NonExistentJob']):
            with patch('logging.info') as mock_log:
                main()
                mock_log.assert_any_call("No jobs found matching your criteria.")

if __name__ == '__main__':
    unittest.main()
