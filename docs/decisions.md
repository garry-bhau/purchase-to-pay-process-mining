# Decisions and assumptions

Each entry says what was decided, why, and what it affects.

## Phase 0: Setup

### D001: Python 3.14
All required libraries have ready-made builds for Python 3.14, so no second
Python version is needed.

### D002: Pinned library versions
`requirements.txt` fixes the exact version of each library used directly, so
the same code gives the same numbers later.

### D003: Data stays out of git
The raw log is about 729 MB and is publicly available. Files in `data/raw/` and
`data/processed/` are ignored by git and can be recreated by running the code.

### D004: No JupyterLab
VS Code opens notebooks directly and needs only `ipykernel`.

### D005: DuckDB 2.0 syntax
DuckDB 2.0 removed `fetchone()` on query results made with `duckdb.sql()`.
We use `fetchall()` instead. Older tutorials may show the previous syntax.
