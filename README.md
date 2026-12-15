# voting_check_api

Age Eligibility Check API: tells a member of the public whether the age they entered is eligible to vote.

## Requirements

- Python 3.13
- [uv](https://docs.astral.sh/uv/)

## Install

```bash
uv sync
```

## Run

```bash
cp .env.example .env
uv run voting-check-api
```

## Test, lint and format

```bash
uv run pytest
uv run ruff check .
uv run ruff format --check .
```
