# Specification: Job Searcher

## Objective
Develop a command-line tool, `job_searcher`, that retrieves full job listings from **Google Jobs** via the **Serper.dev API**. The project is split into local development (Phase 1) and containerization (Phase 2).

---

## Phase 1: Core CLI Development

### Architecture & Components

| Component | Responsibility | Libraries & Techniques |
| :--- | :--- | :--- |
| **CLI Interface** | Entry point; parses `query`, `location`, and `limit`. | `argparse`; input validation logic. |
| **Config Manager** | Securely loads `SERPER_API_KEY`. | `python-dotenv`; `os.getenv` with fallback error handling. |
| **API Client** | Executes POST requests to `google-jobs` endpoint. | `requests.Session` for connection pooling; `tenacity` for **Exponential Backoff**. |
| **Data Models** | Defines the structure of a Job and the API response. | `pydantic.BaseModel` for strict typing and automatic JSON parsing. |
| **Data Extractor** | Maps raw API JSON to `Job` objects. | List comprehensions; Pydantic's `.parse_obj()`. |
| **Pagination Logic** | Handles the `page` or `start` offset to fetch 100 jobs. | `for` or `while` loop with index tracking (10 jobs per page). |
| **File Manager** | Manages the `./job_results` directory and naming. | `pathlib.Path.mkdir`; `datetime` for timestamps; `os.path.exists` for versioning. |
| **Output Formatter** | Converts `Job` objects into a human-readable text block. | String templating (f-strings) for consistent report layout. |
| **Orchestrator** | Main loop; handles global error state and logging. | `logging.basicConfig`; `try-except-finally` blocks for cleanup. |

### Technical Implementation Techniques
- **Exponential Backoff:** Use `tenacity.retry` with `wait_exponential(multiplier=1, min=4, max=10)` to handle HTTP 429 errors gracefully.
- **Atomic File Writing:** Ensure directories exist before writing using `pathlib`'s `parents=True, exist_ok=True`.
- **Schema Enforcement:** Use Pydantic to filter out incomplete job listings (e.g., missing descriptions).
- **Environment Isolation:** Use a `.env` file for development and standard env vars for Docker.

### Core Features
1.  **Full Descriptions:** Capture the complete, unabridged job description.
2.  **Pagination:** Iterate through API pages to retrieve up to 100 jobs per run.
3.  **Resilience:** Automatically retry on rate limits (HTTP 429) and connection errors.
4.  **Versioned Output:** Save to `./job_results/YYYY-MM-DD_vX.txt`.

### Security Requirements
- API Key must be stored in a `.env` file (local) or passed via environment variables.
- The `.env` file must be added to `.gitignore`.

### Implementation Roadmap (Phase 1)

To ensure a stable build, components will be implemented in the following order:

1.  **Foundation & Config:**
    - Initialize project structure and `.gitignore`.
    - Implement `Config Manager` to handle `.env` and API key loading.
2.  **Data Modeling:**
    - Define Pydantic `Job` and `SearchResponse` models.
3.  **Core API Client:**
    - Implement the `API Client` with `requests.Session`.
    - Integrate `tenacity` for exponential backoff.
4.  **Data Extraction & Pagination:**
    - Build the `Data Extractor` to map JSON to Pydantic models.
    - Implement `Pagination Logic` to loop through multiple API pages.
5.  **File & Output Management:**
    - Create the `File Manager` for versioned directory/file creation.
    - Build the `Output Formatter` for text report generation.
6.  **CLI & Orchestration:**
    - Develop the `CLI Interface` using `argparse`.
    - Assemble the `Orchestrator` to connect all components into a functional tool.
7.  **Verification:**
    - Run end-to-end tests to ensure 100 jobs are retrieved and saved correctly.

---

## Phase 2: Dockerization

### Objective
Ensure consistent execution and easy deployment via containerization.

### Requirements
1.  **Dockerfile:**
    - Base: `python:3.9-slim`.
    - Non-root user for security.
    - Minimal production dependencies.
2.  **Environment Management:**
    - `SERPER_API_KEY` passed at runtime (`-e`).
3.  **Data Persistence:**
    - Use Docker Volumes to map `./job_results` to the host machine.
4.  **Orchestration:**
    - `docker-compose.yml` for simplified volume and environment configuration.

---

## Technical Success Criteria
- Retrieve 100 jobs with full descriptions in under 60 seconds.
- Zero secrets hardcoded in the source.
- Automated retry logic survives temporary API rate limits.
- Clean, versioned file output regardless of how many times the tool is run per day.
