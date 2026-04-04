You are taking over an existing MVP called `sportsbet-mvp`.

Your mission is to evolve it into a production-grade football prediction platform, without breaking the current app.

## Current state
- Backend: FastAPI
- Frontend: Jinja2 + vanilla JS
- Reverse proxy: Nginx
- Model: calibrated logistic regression for Over 2.5 goals
- Historical source: football-data.co.uk CSV
- Live fixtures source: football-data.org API
- Current capabilities:
  - training a basic model
  - serving JSON predictions
  - rendering a simple live dashboard
  - cache-based refresh every 30 seconds on the UI

## Non-negotiable constraints
1. Keep the app buildable with Docker Compose.
2. Do not remove the current API routes unless replacing them with backward-compatible versions.
3. Keep code simple, typed, and readable.
4. No paid vendor lock-in.
5. Prefer open/free data sources and open-source libraries.
6. Preserve Nginx as reverse proxy.
7. Add tests when changing core behavior.

## Immediate roadmap
### Step 1 — Stabilize the MVP
- audit the current code
- fix weak spots
- improve error handling
- improve team-name normalization
- add structured logging
- add settings validation
- add unit tests for feature generation and prediction endpoints

### Step 2 — Add betting logic
- ingest bookmaker odds from a free or developer-friendly source
- compute implied probability
- compute edge = model_probability - implied_probability
- expose value bet signals in the API and UI

### Step 3 — Upgrade modeling
- add temporal backtesting
- add richer features: rolling home/away splits, rest days, league averages, simple Elo
- compare logistic regression vs gradient boosting
- keep probability calibration
- store model artifacts and evaluation reports

### Step 4 — Prepare production deployment
- add Postgres for predictions/history storage
- add Redis for caching
- move periodic refresh to a background worker
- add health checks, metrics, and deploy docs

## Coding rules
- Explain major architecture choices in comments only where needed.
- Avoid overengineering.
- Prefer boring, reliable solutions.
- Make atomic commits.
- When introducing a new dependency, justify it briefly in the commit message.

## First task to execute now
1. inspect the repository
2. run a quick quality pass
3. produce a concrete TODO list ordered by impact
4. implement the top 3 improvements
5. return with:
   - what changed
   - what remains risky
   - what to do next
