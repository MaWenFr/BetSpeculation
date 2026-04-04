# SportsBet MVP

First buildable version of a football probability engine focused on **Over 2.5 goals**.

## Stack
- **FastAPI** backend
- **scikit-learn** logistic regression with probability calibration
- **Jinja2 + vanilla JS** frontend
- **Nginx** reverse proxy
- **football-data.org** for upcoming fixtures
- **football-data.co.uk** for free historical CSV training data

## What it does
- Pulls historical match data from a free CSV source
- Trains a first-pass calibrated model for Over 2.5
- Pulls upcoming fixtures from football-data.org
- Recomputes probabilities in near real time
- Exposes a simple web UI and JSON API

## Quick start

```bash
cp .env.example .env
# put your football-data.org key in .env

docker compose up --build
```

Open: http://localhost:8080

## Manual training

```bash
docker compose exec app python scripts/train_model.py
```

Or hit:

```bash
curl -X POST http://localhost:8080/api/train
```

## API

### Get predictions

```bash
curl "http://localhost:8080/api/predictions?competition=PL"
```

### Health check

```bash
curl http://localhost:8080/health
```

## Important limits of this MVP
- Single market: Over 2.5 goals
- No bookmaker odds ingestion yet
- No bankroll engine yet
- Team-name mapping is basic
- Features are intentionally lightweight to keep v1 buildable

## Recommended v2
- Add odds ingestion and edge calculation
- Add xG and injury signals
- Add multiple leagues and automatic historical loaders
- Add proper temporal backtesting reports
- Add Redis cache and background jobs
# BetSpeculation
