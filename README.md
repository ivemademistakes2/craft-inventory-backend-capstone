# Craft Inventory Backend

Backend API for tracking craft supplies and projects.

## Setup (Local Python)

Install Python 3.x.

1. **Clone the repository**

   ```bash
   git clone https://github.com/ivemademistakes2/craft-inventory-backend-capstone.git
   cd craft-inventory-backend-capstone
   ```

2. Create a virtual environment
```bash
python3 -m venv .venv
```

3. **Activate the virtual environment (macOS / Linux)**
```bash
source .venv/bin/activate
```

4. **Install dependencies**
```bash
pip install -r requirements.txt
```

**Environment variables**

This project uses a `.env` file for local configuration.

- `.env` is **ignored by Git** and should never be committed.
- `.env.example` is tracked in the repo and lists all required variables.

1. **Create your local env file from the template:**

   ```bash
   cp .env.example .env
   ```

2. **Open `.env` and fill in values for at least:**

   - `DATABASE_URL`  
     - For local Python dev, you can use: `sqlite:///dev.db`  
     - When running with Docker Compose, `DATABASE_URL` is provided by `docker-compose.yml` and points at the Postgres `db` service.
   - `JWT_SECRET`  
     - A long, random secret key used to sign JWT tokens.

Make sure `.env` exists before you run the app, either locally or with Docker Compose.


## Running with Docker Compose

Make sure you have created a `.env` file from `.env.example` first (see Environment variables above).

When running with Docker, `DATABASE_URL` is provided by `docker-compose.yml`, but `JWT_SECRET` (and any other secrets) must still be set in `.env`.

### Prerequisites

- Docker and Docker Compose installed and running.

### Start the app and database

Build and start the containers (use `--build` the first time or after changing dependencies or the Dockerfile):

```bash
docker compose up --build
```

For later runs when no image rebuild is needed:

```bash
docker compose up
```

The API will be available at http://localhost:8000.

### Apply database migrations

With the containers running, apply the database migrations to PostgreSQL:

```bash
docker compose exec web flask db upgrade
```

### Verify the API

1. **Check the health endpoint:**

```bash
curl -i http://localhost:8000/health
```

2. **Register a user (a fresh database starts empty):**

```bash
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username": "your-username", "password": "your-password"}'
```


3. **Log in to get a JWT:**

```bash
TOKEN=$(curl -s -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username": "your-username", "password": "your-password"}' | jq -r '.access_token')
```

4. **Create an item using the token:**

```bash
curl -X POST http://localhost:8000/items \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"name": "Worsted Yarn", "quantity": 3}'
```

5. **Fetch your items to confirm it was saved:**

```bash
curl http://localhost:8000/items \
  -H "Authorization: Bearer $TOKEN"
```

6. **Verify data persists across restarts:**

```bash
docker compose down
docker compose up
```

Then repeat step 3 (GET /items ) and confirm your previously created item is still returned.


## Git Workflow Rules

Keep main clean
• main should always be in a runnable, known-good state.
• No half-done features or broken experiments go directly on main.
Use feature branches for each unit of work
• Create a new branch from main for each unit or feature (for example: readme-touchup, unit-1-setup).
• Do all related changes for that work on the feature branch.
• Merge back into main only when the branch is in a good, working state.
Practice good commit hygiene
• Each commit should represent one focused change.
• Avoid mixing unrelated changes (for example: code, docs, and config all at once).
• Do not commit generated or local-only files (like SQLite .db files).
Write why-based commit messages
• Explain why the change was made, not just "what" changed.
• Bad examples: update, fix, more changes.
• Better examples:
• "Add initial README to explain project purpose"
• "Set up Flask app factory for API bootstrap"
• "Document local dev setup in README"
Merge in a way that keeps history readable
• Keep main up to date before merging a feature branch.
• Prefer merges that keep the branch history visible (non-fast-forward / merge commits), so it's clear where feature work happened.
• After a feature branch is merged and pushed, delete the branch locally and on the remote to keep the branch list clean.