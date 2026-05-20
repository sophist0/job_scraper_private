import unittest
from unittest.mock import MagicMock, patch
import requests
from job_searcher.api_client import SerperApiClient

class TestSerperApiClient(unittest.TestCase):
    def setUp(self):
        self.api_key = "test_key"
        self.client = SerperApiClient(self.api_key)

    @patch('requests.Session.get')
    def test_fetch_jobs_success(self, mock_get):
        # Mock successful response
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"data": [{"job_title": "Dev", "job_apply_link": "https://example.com"}]}
        mock_get.return_value = mock_response

        result = self.client.fetch_jobs("query", "location")
        
        self.assertEqual(result["data"][0]["job_title"], "Dev")
        mock_get.assert_called_once()

    @patch('requests.Session.get')
    def test_fetch_jobs_retry_on_429(self, mock_get):
        # Mock 429 followed by 200
        mock_response_429 = MagicMock()
        mock_response_429.status_code = 429
        mock_response_429.raise_for_status.side_effect = requests.exceptions.HTTPError(response=mock_response_429)
        
        mock_response_200 = MagicMock()
        mock_response_200.status_code = 200
        mock_response_200.json.return_value = {"data": []}
        
        mock_get.side_effect = [mock_response_429, mock_response_200]

        result = self.client.fetch_jobs("query")
        
        self.assertEqual(mock_get.call_count, 2)
        self.assertEqual(result["data"], [])

    @patch('requests.Session.get')
    def test_fetch_jobs_no_retry_on_401(self, mock_get):
        # Mock 401 Unauthorized
        mock_response_401 = MagicMock()
        mock_response_401.status_code = 401
        mock_response_401.raise_for_status.side_effect = requests.exceptions.HTTPError(response=mock_response_401)
        mock_get.return_value = mock_response_401

        # Because tenacity's retry is patched dynamically, it will be executed.
        # But we must verify that it raises HTTPError immediately with 1 call only.
        with self.assertRaises(requests.exceptions.HTTPError):
            self.client.fetch_jobs("query")
        
        self.assertEqual(mock_get.call_count, 1)

if __name__ == '__main__':
    unittest.main()
