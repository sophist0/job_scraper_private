import unittest
from unittest.mock import MagicMock
from job_searcher.logic import JobOrchestrator
from job_searcher.models import JobModel

class TestJobOrchestrator(unittest.TestCase):
    def setUp(self):
        self.mock_client = MagicMock()
        self.orchestrator = JobOrchestrator(self.mock_client)

    def test_get_jobs_pagination(self):
        # Mock two pages of results
        page1 = {"data": [{"job_id": f"job{i}", "job_title": f"Job {i}", "employer_name": "Co", "job_description": "D", "job_apply_link": f"https://example.com/job{i}"} for i in range(10)]}
        page2 = {"data": [{"job_id": f"job{i}", "job_title": f"Job {i}", "employer_name": "Co", "job_description": "D", "job_apply_link": f"https://example.com/job{i}"} for i in range(10, 15)]}

        self.mock_client.fetch_jobs.side_effect = [page1, page2]

        jobs = self.orchestrator.get_jobs("query", limit=15)

        self.assertEqual(len(jobs), 15)
        self.assertEqual(self.mock_client.fetch_jobs.call_count, 2)

    def test_get_jobs_limit(self):
        # Mock 10 jobs, but limit to 5
        page1 = {"data": [{"job_id": f"job{i}", "job_title": f"Job {i}", "employer_name": "Co", "job_description": "D", "job_apply_link": f"https://example.com/job{i}"} for i in range(10)]}
        self.mock_client.fetch_jobs.return_value = page1

        jobs = self.orchestrator.get_jobs("query", limit=5)

        self.assertEqual(len(jobs), 5)
        self.assertEqual(self.mock_client.fetch_jobs.call_count, 1)

    def test_get_jobs_empty(self):
        self.mock_client.fetch_jobs.return_value = {"data": []}
        jobs = self.orchestrator.get_jobs("query")
        self.assertEqual(len(jobs), 0)

    def test_get_jobs_individual_filtering(self):
        # Mock a page where 1 out of 3 jobs has a missing job_description
        page = {
            "data": [
                {"job_id": "job1", "job_title": "Job 1", "employer_name": "Co", "job_description": "D", "job_apply_link": "https://example.com/job1"},
                {"job_id": "job2", "job_title": "Job 2", "employer_name": "Co", "job_apply_link": "https://example.com/job2"}, # missing job_description
                {"job_id": "job3", "job_title": "Job 3", "employer_name": "Co", "job_description": "D", "job_apply_link": "https://example.com/job3"},
            ]
        }
        self.mock_client.fetch_jobs.return_value = page

        jobs = self.orchestrator.get_jobs("query", limit=2)
        print(jobs)
        self.assertEqual(len(jobs), 2)

        self.assertEqual(jobs[0].job_id, "job1")
        self.assertEqual(jobs[1].job_id, "job3")

    def test_get_jobs_propagates_exception(self):
        # Mock self.mock_client raising a ConnectionError
        self.mock_client.fetch_jobs.side_effect = Exception("API connection dropped")

        with self.assertRaises(Exception) as context:
            self.orchestrator.get_jobs("query")

        self.assertIn("API connection dropped", str(context.exception))

if __name__ == '__main__':
    unittest.main()
