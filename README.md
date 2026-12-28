# ChaiCraft API

Ask a tea guide for brewing times, pairings and recipes.

[![CI](https://github.com/Sohail-AI-Architect/fastapi-groq-backend/actions/workflows/ci.yml/badge.svg)](https://github.com/Sohail-AI-Architect/fastapi-groq-backend/actions/workflows/ci.yml) ![Python 3.12](https://img.shields.io/badge/Python%203.12-155e75?style=flat-square) ![FastAPI](https://img.shields.io/badge/FastAPI-374151?style=flat-square)

[Open live demo](https://fast-api-one-phi.vercel.app) · [Check runs](https://github.com/Sohail-AI-Architect/fastapi-groq-backend/actions) · [Report an issue](https://github.com/Sohail-AI-Architect/fastapi-groq-backend/issues)

## How it works

FastAPI validates chat requests, applies a per-process sliding quota and calls Groq. Failures return an opaque reference. Only explicitly configured browser origins receive CORS permission.

## Run locally

Use Python 3.12 and a fresh virtual environment.

~~~sh
git clone https://github.com/Sohail-AI-Architect/fastapi-groq-backend.git
cd fastapi-groq-backend
python -m pip install ruff==0.14.10 pytest==8.4.2 -r requirements.txt httpx
cp .env.example .env
uvicorn main:app --reload
~~~

## Configuration

Use the blank [environment template](.env.example) for local settings. Keep credentials outside Git.

| Variable | Value |
| --- | --- |
| `GROQ_API_KEY` | |
| `GROQ_MODEL` | |
| `ALLOWED_ORIGINS` | |

Set GROQ_API_KEY and optionally GROQ_MODEL. Separate exact ALLOWED_ORIGINS with commas. Open /docs to try POST /chat. Each process allows ten requests per client and 300 overall per minute. Use shared gateway limits across replicas. CORS does not authenticate clients.

## Verify changes

~~~sh
ruff check .
python -m compileall -q .
python -m pytest -q tests
~~~
