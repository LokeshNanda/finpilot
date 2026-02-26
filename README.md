# FinPilot

**Local-first, open-source AI Financial Analyst** for Indian salaried professionals.

FinPilot is not a budgeting app — it's an **analyst**. It surfaces insights, runs FIRE simulations, and tells you what your numbers mean. All data stays on your machine. No cloud, no accounts, no telemetry.

<!-- Screenshot placeholder: Add docs/screenshot.png -->

## Features

- **PDF Statement Parsing** — Upload HDFC bank statements (more banks coming)
- **Rule-based Categorization** — Salary, EMI, food, groceries, utilities, investment, UPI, ATM, transfers
- **Optional AI Enhancement** — OpenAI/Gemini for smarter categorization (requires API key)
- **Dashboard** — Net worth, income vs expense, top spending categories
- **Transaction View** — Filterable, sortable transaction list
- **Indian Finance** — Lakhs/crores formatting, paise precision

## One-Command Run

```bash
# Create data directory
mkdir -p ~/.finpilot

# Run FinPilot with Docker
docker run -d \
  -v ~/.finpilot:/data \
  -p 80:80 \
  --name finpilot \
  --restart unless-stopped \
  finpilot:latest

# Open in browser
open http://localhost
```

Or with Docker Compose:

```bash
docker-compose up -d
open http://localhost
```

## Development Setup

### Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:3000. The frontend proxies `/api/*` to the backend.

### Database

SQLite is used by default. The database file is created at `./finpilot.db` (backend) or `/data/finpilot.db` (Docker).

Run migrations:

```bash
cd backend
alembic upgrade head
```

## Architecture

```
Docker Container (single)
├── Nginx (port 80)
│   ├── /api/* → FastAPI (port 8000)
│   └── /*     → Next.js (port 3000)
├── FastAPI backend (Python)
├── Next.js frontend (TypeScript)
└── /data/finpilot.db (SQLite, Docker volume)
```

## Adding a New Bank Parser

1. Create `backend/app/services/parser/{bank_name}_parser.py`
2. Extend `BaseBankParser` from `base_parser.py`
3. Implement `can_parse(text)` and `parse(filepath, password)`
4. Add test fixture PDF (anonymized) to `backend/tests/fixtures/`
5. Register in `PARSERS` list in `parser_factory.py`
6. Document the bank's statement format in comments

See `parser.mdc` for the full parser spec.

## Roadmap

### Phase 1 (MVP) — Current
- [x] HDFC parser
- [x] Rule-based categorization
- [x] Statement upload
- [x] Dashboard + transaction view
- [ ] ICICI, SBI parsers

### Phase 2
- [ ] FIRE simulator
- [ ] Goal planner
- [ ] AI-enhanced insights
- [ ] Monthly report generator

### Phase 3
- [ ] EPF/NPS integration
- [ ] Tax slab awareness
- [ ] Multi-currency support

## License

MIT
