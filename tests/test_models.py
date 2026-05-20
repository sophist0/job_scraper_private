import unittest
from job_searcher.models import JobModel, SearchResponse

class TestModels(unittest.TestCase):
    def test_job_model_parsing(self):
        data = {
            "jobId": "abc-123",
            "title": "Software Engineer",
            "company": "Tech Corp",
            "location": "Remote",
            "description": "A great job.",
            "via": "via LinkedIn",
            "postedAt": "2 hours ago",
            "applyLink": "https://example.com/apply"
        }
        job = JobModel.model_validate(data)
        self.assertEqual(job.job_id, "abc-123")
        self.assertEqual(job.title, "Software Engineer")
        self.assertEqual(job.posted_at, "2 hours ago")

    def test_search_response_parsing(self):
        data = {
            "jobs": [
                {
                    "jobId": "1",
                    "title": "Job 1",
                    "company": "C1",
                    "location": "L1",
                    "description": "D1",
                    "via": "V1"
                }
            ]
        }
        response = SearchResponse.model_validate(data)
        self.assertEqual(len(response.jobs), 1)
        self.assertEqual(response.jobs[0].title, "Job 1")

if __name__ == '__main__':
    unittest.main()
