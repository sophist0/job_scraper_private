import argparse
import logging
import sys
from .config import ConfigManager
from .api_client import SerperApiClient
from .logic import JobOrchestrator
from .io_utils import FileManager, OutputFormatter

def main():
    parser = argparse.ArgumentParser(description="Search for jobs using Serper.dev Google Jobs API.")
    parser.add_argument("query", help="The job search query (e.g., 'Software Engineer')")
    parser.add_argument("--location", help="Location for the job search (e.g., 'New York')")
    parser.add_argument("--limit", type=int, default=100, help="Maximum number of jobs to retrieve (default: 100)")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose logging")

    args = parser.parse_args()

    # Configure logging
    log_level = logging.DEBUG if args.verbose else logging.INFO
    logging.basicConfig(
        level=log_level,
        format="%(asctime)s - %(levelname)s - %(message)s",
        stream=sys.stdout
    )

    try:
        # 1. Load Config
        config = ConfigManager()
        
        # 2. Initialize Components
        client = SerperApiClient(config.api_key)
        orchestrator = JobOrchestrator(client)
        file_manager = FileManager()
        
        # 3. Fetch Jobs
        jobs = orchestrator.get_jobs(args.query, args.location, args.limit)
        
        if not jobs:
            logging.info("No jobs found matching your criteria.")
            return

        # 4. Format and Save
        from pathlib import Path
        formatted_report = OutputFormatter.format_jobs(jobs)
        output_txt_file = Path(file_manager.get_next_filename())
        output_json_file = output_txt_file.with_suffix(".json")
        
        # Save TXT report
        with open(output_txt_file, "w", encoding="utf-8") as f:
            f.write(formatted_report)
            
        # Save JSON data
        import json
        jobs_json = [job.model_dump(by_alias=True) for job in jobs]
        with open(output_json_file, "w", encoding="utf-8") as f:
            json.dump(jobs_json, f, indent=2, ensure_ascii=False)
            
        logging.info(f"Successfully saved {len(jobs)} jobs to {output_txt_file} and {output_json_file}")

    except Exception as e:
        logging.error(f"An error occurred: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
