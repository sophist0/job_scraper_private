import os
import datetime
from pathlib import Path
from typing import List
from .models import JobModel

class FileManager:
    """Manages the creation of versioned output files."""
    
    def __init__(self, base_dir: str = "job_results"):
        self.base_dir = Path(base_dir)
        self.base_dir.mkdir(parents=True, exist_ok=True)

    def get_next_filename(self) -> Path:
        """Generates the next available versioned filename: YYYY-MM-DD_vX.txt."""
        today = datetime.date.today().isoformat()
        version = 1
        while True:
            filename = f"{today}_v{version}.txt"
            file_path = self.base_dir / filename
            if not file_path.exists():
                return file_path
            version += 1

class OutputFormatter:
    """Formats job data into a readable text report."""
    
    @staticmethod
    def format_jobs(jobs: List[JobModel]) -> str:
        """Converts a list of jobs into a formatted string."""
        report = []
        report.append(f"Job Search Results - {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append(f"Total Jobs Found: {len(jobs)}")
        report.append("=" * 50 + "\n")

        for i, job in enumerate(jobs, 1):
            report.append(f"{i}. {job.title}")
            report.append(f"   Company:  {job.company}")
            report.append(f"   Location: {job.location}")
            report.append(f"   Source:   {job.via}")
            if job.posted_at:
                report.append(f"   Posted:   {job.posted_at}")
            if job.apply_link:
                report.append(f"   Apply:    {job.apply_link}")
            report.append("-" * 30)
            indented_desc = "\n".join(f"      {line}" for line in job.description.splitlines())
            report.append(f"   Description:\n{indented_desc}")
            report.append("\n" + "=" * 50 + "\n")

        return "\n".join(report)
