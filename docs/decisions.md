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

## Phase 1: Load and validate

### D006: Read the log one case at a time
The raw file is a single 729 MB line of text. Reading it one case at a time
with `lxml` keeps memory use low.

### D007: Two tables, cases and events
The log stores details such as vendor and company once per case. Keeping cases
and events separate avoids repeating those details on every event.

### D008: Keep the original event order
Several events in a case can have exactly the same time. `event_number` keeps
their position in the raw file. This is file order, not proof of true order.

### D009: NONE is not a user
The log uses the word NONE when no user was recorded. We do not count it as a
user. This gives 627 users, the same as the published total.

### D010: Times stay in UTC
The raw file stores times in UTC. We have not converted them to local time.

### D011: Nothing is removed in Phase 1
Strange dates and missing users are kept. Phase 2 will investigate them.
