# PolyProfil - Polymarket Profile Analyzer

A comprehensive data-driven analytics tool that analyzes Polymarket trader behavior through detailed redemption patterns, selling behavior, position sizing, and drawdown recovery analysis.

## Tech Stack

- **Backend**: Python 3.11 + FastAPI + SQLAlchemy
- **Database**: PostgreSQL 15 + Redis 7
- **Frontend**: Next.js 14 + React 18 + TailwindCSS + Recharts
- **Deployment**: Docker + Docker Compose + GitHub Actions

## Core Features

1. **Full Profile Timeline**: Fetch all activity for a wallet in a selected date range
2. **Win/Loss Analysis**: Overall win rate, average win/loss, profit factor, best/worst trades
3. **Redeem vs Sell Behavior**: Stats on how often user redeems vs actively sells
4. **Drawdown Recovery Analysis**: How often positions that drop recover and win
5. **Position Sizing Analytics**: Distribution of bet sizes, correlation with loss rate
6. **Portfolio-Relative Sizing**: Normalize positions as % of estimated portfolio size
7. **Loss Redemption Analysis**: Detect redeems at near-zero value
8. **Category & Keyword Filters**: Filter by category and custom topics
9. **Per-Market Drilldown**: Full trade ladder for any market
10. **Report & Export**: Generate summary reports (JSON/CSV/PDF)

## Quick Start

### Using Docker (Recommended)

```bash
# Clone the repository
git clone https://github.com/yourusername/polyprofil.git
cd polyprofil

# Start all services
docker-compose up -d

# Access the application
# Frontend: http://localhost:3001
# Backend API: http://localhost:8000
# API Docs: http://localhost:8000/docs
```

### Development Setup

#### Backend

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy environment file
cp .env.example .env

# Start PostgreSQL and Redis (or use Docker)
docker-compose up -d postgres redis

# Run the application
uvicorn app.main:app --reload
```

#### Frontend

```bash
cd frontend

# Install dependencies
npm install

# Copy environment file
cp .env.example .env.local

# Run development server
npm run dev
```

## Project Structure

```
polyprofil/
├── backend/
│   ├── app/
│   │   ├── api/routes/       # API endpoints
│   │   ├── core/             # Config, database, redis
│   │   ├── models/           # SQLAlchemy models
│   │   ├── schemas/          # Pydantic schemas
│   │   └── services/         # Business logic
│   ├── migrations/           # Database migrations
│   ├── tests/                # Pytest tests
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── app/              # Next.js pages
│   │   ├── components/       # React components
│   │   ├── hooks/            # Custom hooks
│   │   ├── lib/              # Utilities
│   │   └── types/            # TypeScript types
│   └── package.json
├── docker-compose.yml
└── README.md
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/profiles/analyze` | Start analysis for a wallet |
| GET | `/api/profiles/{wallet}/analytics` | Get computed analytics |
| GET | `/api/profiles/{wallet}/activities` | Get activities with filters |
| GET | `/api/profiles/{wallet}/positions` | Get position lifecycle data |
| GET | `/api/profiles/jobs/{id}` | Get job status |
| POST | `/api/reports/generate` | Generate report |
| GET | `/api/reports/{id}` | Get report status |
| GET | `/api/reports/{id}/download` | Download report |

## Environment Variables

### Backend

| Variable | Description | Default |
|----------|-------------|---------|
| `DATABASE_URL` | PostgreSQL connection string | `postgresql+asyncpg://postgres:postgres@localhost:5432/polyprofil` |
| `REDIS_URL` | Redis connection string | `redis://localhost:6379/0` |
| `DEBUG` | Enable debug mode | `false` |
| `CORS_ORIGINS` | Allowed CORS origins | `["http://localhost:3000"]` |

### Frontend

| Variable | Description | Default |
|----------|-------------|---------|
| `NEXT_PUBLIC_API_URL` | Backend API URL | `http://localhost:8000/api` |

## Testing

```bash
# Backend tests
cd backend
pytest tests/ -v

# Frontend build
cd frontend
npm run build
npm run lint
```

## License

MIT
