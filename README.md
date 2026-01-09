# PolyProfil - Polymarket Profile Analyzer

A comprehensive data-driven analytics tool that analyzes Polymarket trader behavior through detailed redemption patterns, selling behavior, position sizing, and drawdown recovery analysis.

## Tech Stack

- **Backend**: Python + FastAPI
- **Database**: PostgreSQL + Redis
- **Frontend**: Next.js (React) + Recharts
- **Deployment**: Docker + GitHub Actions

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

## Getting Started

See documentation in `/docs` for setup instructions.
