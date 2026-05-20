# Job Scraper

This is the first draft of Job Scraper. It was almost completely vibe coded using Antigravity off the spec job_searcher_spec.md, which itself was AI generated.

It currently uses the https://www.openwebninja.com/ JSearch API to find and retrieve jobs. Unfortunately the number of jobs available via JSearch is limited relative to Indeed or LinkedIn. Perhaps I will find another solution but at the moment it does what I need which is download around 100 or so jobs for testing.

One problem is that since I have not written this code it instantly becomes legacy code.

## Install requirements:

`pip install -r requirements.txt`

## To run project locally:

Create or update the openwebninja api key if necessary in the .env file.

`source venv/bin/activate`

`python -m job_searcher.main "Software Engineer" --location "San Francisco" --limit 20 --verbose`

## To run project in Docker container: (Not Tested)

`export SERPER_API_KEY="your_actual_api_key_here"`

`docker-compose run job-searcher "Data Scientist" --location "San Francisco" --limit 15`

## Run the tests

`pytest -q`
