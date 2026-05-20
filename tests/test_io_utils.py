import unittest
import os
import shutil
from pathlib import Path
from job_searcher.io_utils import FileManager, OutputFormatter
from job_searcher.models import JobModel

class TestIOUtils(unittest.TestCase):
    def setUp(self):
        self.test_dir = "test_results"
        self.file_manager = FileManager(self.test_dir)

    def tearDown(self):
        if os.path.exists(self.test_dir):
            shutil.rmtree(self.test_dir)

    def test_file_manager_versioning(self):
        # Create a file manually to force v2
        path = self.file_manager.get_next_filename()
        path.touch()
        
        next_path = self.file_manager.get_next_filename()
        self.assertIn("_v2.txt", str(next_path))

    def test_output_formatter(self):
        jobs = [
            JobModel(
                jobId="1", title="T1", company="C1", location="L1", 
                description="D1", via="V1", applyLink="http://link"
            )
        ]
        report = OutputFormatter.format_jobs(jobs)
        self.assertIn("T1", report)
        self.assertIn("C1", report)
        self.assertIn("http://link", report)
        self.assertIn("Total Jobs Found: 1", report)

if __name__ == '__main__':
    unittest.main()
