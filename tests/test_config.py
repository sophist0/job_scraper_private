import unittest
import os
from unittest.mock import patch
from job_searcher.config import ConfigManager

class TestConfigManager(unittest.TestCase):
    @patch.dict(os.environ, {"SERPER_API_KEY": "secret_key"})
    def test_api_key_loading(self):
        with patch('job_searcher.config.load_dotenv'):
            config = ConfigManager()
            self.assertEqual(config.api_key, "secret_key")

    @patch.dict(os.environ, {}, clear=True)
    def test_api_key_missing(self):
        # We need to ensure load_dotenv doesn't find a real .env during tests
        with patch('job_searcher.config.load_dotenv'):
            config = ConfigManager()
            with self.assertRaises(EnvironmentError):
                _ = config.api_key

if __name__ == '__main__':
    unittest.main()
