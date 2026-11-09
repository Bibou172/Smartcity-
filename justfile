set dotenv-load := true

# ── Installation ───────────────────────────────────────────────
install:
    uv sync --all-packages

# ── Développement ──────────────────────────────────────────────
dev-backend:
    uv run --package backend uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000

dev-frontend:
    uv run --package frontend streamlit run packages/frontend/src/frontend/app.py --server.port 8501

# Lance les deux (ouvrir 2 terminaux recommandé)
dev:
    @echo "→ Terminal 1 : just dev-backend"
    @echo "→ Terminal 2 : just dev-frontend"

# ── Qualité ────────────────────────────────────────────────────
fmt:
    uv run ruff format .

lint:
    uv run ruff check .

lint-fix:
    uv run ruff check --fix .

# ── Tests ──────────────────────────────────────────────────────
test:
    uv run pytest -q

test-v:
    uv run pytest -v

# ── Seed (optionnel) ──────────────────────────────────────────
seed:
    uv run --package backend python -m backend.scripts.seed_all

# ── Docker (bases de données) ─────────────────────────────────
db-up:
    docker compose up -d

db-down:
    docker compose down

db-reset:
    docker compose down -v
    docker compose up -d

# ── Distribution étudiante ────────────────────────────────────
# Prévisualiser les blocs qui seront retirés
strip-dry:
    python3 scripts/strip_solutions.py

# Générer la copie étudiante SQL+NoSQL (Poitiers : Postgres + Mongo + Neo4j)
strip-sql-nosql:
    python3 scripts/strip_solutions.py --edition sql-nosql --output dist/smartcity-sql-nosql

# Générer la copie étudiante 100% NoSQL (Rouen BDTN : Mongo + Neo4j)
strip-nosql:
    python3 scripts/strip_solutions.py --edition nosql --output dist/smartcity-nosql

# Générer les deux éditions étudiantes d'un coup
strip-all: strip-sql-nosql strip-nosql

# Alias rétrocompatible
strip: strip-sql-nosql

# ── Clean ──────────────────────────────────────────────────────
clean:
    find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
    find . -type d -name .pytest_cache -exec rm -rf {} + 2>/dev/null || true
    rm -rf dist/

# Vérifier que les nombres de tests notés (EXPECTED_TESTS dans strip_solutions.py) sont à jour
check-grading-counts:
    #!/usr/bin/env bash
    set -e
    for ed in nosql sql-nosql; do
        rm -rf /tmp/grading-$ed && python3 scripts/strip_solutions.py --edition $ed --output /tmp/grading-$ed > /dev/null
        cd /tmp/grading-$ed && uv sync --all-packages -q
        for m in sprint1 sprint2 sprint3 sprint4; do
            uv run pytest -m $m -q -p no:cacheprovider --continue-on-collection-errors --junitxml=/tmp/grading-$m.xml > /dev/null 2>&1 || true
            n=$(python3 -c "import xml.etree.ElementTree as E;print(sum(1 for c in E.parse('/tmp/grading-$m.xml').getroot().iter('testcase') if not any(x.tag=='skipped' for x in c)))")
            echo "$ed $m $n"
        done
        cd - > /dev/null
    done
