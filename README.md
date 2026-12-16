# FightCHat

A web app for chatting with AI models using your own API key. Create an account, add your key and start a conversation, with responses appearing as they are generated. API keys are stored encrypted in the database.

Gemini models are currently supported.

**Tech stack:** FastAPI, SQLAlchemy, PostgreSQL, Docker, HTML and JavaScript.

## Getting started

You need Docker.

1. Copy the environment file:

   ```bash
   cp .env.example .env.docker
   ```

2. Fill in `SECRET` and `ENCRYPTION_KEY` in `.env.docker`. Generate a separate value for each:

   ```bash
   python3 -c "import base64, os; print(base64.urlsafe_b64encode(os.urandom(32)).decode())"
   ```

3. Start the app:

   ```bash
   docker compose up --build
   ```

4. Open http://localhost:8000. The API docs are at http://localhost:8000/docs.

## Environment variables

| Variable | Description |
|---|---|
| `DATABASE_URL` | Database connection URL |
| `SECRET` | Signs login tokens |
| `ENCRYPTION_KEY` | Encrypts users' API keys. If you change it, saved keys can no longer be decrypted |

Model API keys are added in the app after logging in, not in this file.
