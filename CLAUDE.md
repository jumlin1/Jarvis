# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

JARVIS is a personal AI assistant that integrates with Claude AI via OmniRoute (localhost proxy), manages Office documents, Google Calendar, and weather data. Single-file Python application (929 lines) with plans to add web search and PC control capabilities.

**Primary user:** Russian-speaking, Windows 10/11
**Interface:** Console REPL with "Jarvis" personality (technical, concise, slightly sarcastic)

## Running the Application

**Prerequisites:**
- OmniRoute must be running on `localhost:20128`
- Python 3.8+ with dependencies installed
- Google Calendar OAuth credentials configured (`credentials.json`, `token.json`)

**Start Jarvis:**
```bash
# Via batch file (recommended on Windows)
start_jarvis.bat

# Or directly
python jarvis_assistant.py
```

**REPL commands:**
- `clear` / `очистить` — clear conversation history
- `exit` / `quit` / `bye` / `выход` — exit
- `/model [name]` — switch AI model (lists available if no name given)

## Development Commands

**Install dependencies:**
```bash
pip install -r requirements.txt
```

**Run tests (when implemented):**
```bash
pytest tests/
pytest tests/test_managers/test_search.py  # Single test file
pytest -k test_search_caching  # Single test by name
```

**Check for exposed secrets (CRITICAL before commit):**
```bash
git diff HEAD  # Review changes
grep -r "sk-" jarvis_assistant.py  # Should find nothing after Phase 0
grep -r "WEATHER_API_KEY" jarvis_assistant.py  # Should find nothing after Phase 0
```

## Architecture

**Monolithic single-file structure** (`jarvis_assistant.py`):

```
Constants (lines 40-167)
├── OMNIROUTE_URL, AUTH_TOKEN, MODEL
├── WEATHER_API_KEY, SIMFEROPOL_COORDS
├── CALENDAR_SCOPES, credentials paths
└── SYSTEM_PROMPT (Jarvis personality + tool definitions)

OfficeManager (lines 173-294)
├── create_word(path, title, content)
├── create_excel(path, data)
├── create_powerpoint(path, title, slides)
├── read_word(path)
└── read_excel(path)

WeatherManager (lines 299-358)
├── get_weather() — current conditions
├── get_forecast(days) — multi-day summary
└── get_hourly_forecast(day_offset) — hourly breakdown

CalendarManager (lines 379-538)
├── _authenticate() — OAuth2 flow
├── get_upcoming_events(days)
├── add_event(summary, start_time, duration_hours)
├── delete_event(summary_query)
├── update_event(summary_query, new_summary, new_start, new_duration)
└── _find_event(summary_query) — substring search

JarvisAssistant (lines 541-916)
├── start() — main REPL loop
├── _send_to_claude() — streaming SSE to OmniRoute
├── _process_tools() — parse TOOL: blocks from AI response
├── _execute_tool() — dispatch to managers
└── _enrich_context() — inject weather/calendar data based on keywords

main() (lines 919-929)
└── Entry point
```

**Data flow:**
1. User input → keyword detection → context enrichment (weather/calendar)
2. Conversation history + enriched context → OmniRoute API (streaming)
3. AI response → parse for `TOOL:` blocks → execute via managers
4. Tool results → append to conversation → display to user

**Manager pattern:** Static methods (OfficeManager, WeatherManager) or instance methods (CalendarManager for OAuth state). All managers are instantiated in `JarvisAssistant.__init__()`.

## Key Patterns

### Tool Execution Format

AI responds with structured tool blocks parsed by `_process_tools()`:

```
TOOL: create_word
PATH: C:/Users/jumli/OneDrive/Документы/report.docx
TITLE: Report Title
CONTENT: Document content here
---
```

Supported tools: `create_word`, `create_excel`, `create_powerpoint`, `read_word`, `read_excel`, `add_calendar_event`, `delete_calendar_event`, `update_calendar_event`

### Context Enrichment

`_enrich_context()` pre-fetches data when keywords detected:
- "погод" → `WeatherManager.get_weather()` + forecast + hourly
- "календар" / "событи" → `CalendarManager.get_upcoming_events()`

**Note:** This pattern will be deprecated in favor of explicit tool calls (see ROADMAP.md Phase 2).

### OAuth2 Flow

`CalendarManager._authenticate()` handles Google Calendar OAuth:
1. Check `token.json` for cached credentials
2. Refresh if expired
3. Launch browser flow if missing (`credentials.json` required)
4. Save refreshed token to `token.json`

## Critical Constraints

### Security (URGENT - Phase 0)

**Current state:** API keys hardcoded in source (lines 43, 47). **MUST** be fixed before any new features.

**Required actions:**
1. Create `.env` file with secrets (not committed)
2. Load secrets via `python-dotenv` or `os.getenv()`
3. Add `.env` and `credentials.json` to `.gitignore`
4. Rotate exposed keys (OmniRoute token, WeatherAPI key)

**Never commit:**
- `.env` file
- `credentials.json` (Google OAuth client secrets)
- `token.json` (OAuth access/refresh tokens)

### File Paths

**Always use forward slashes** for Office document paths (Windows compatibility):
```python
# Correct
path = "C:/Users/jumli/OneDrive/Документы/report.docx"

# Wrong (breaks on some Windows configs)
path = "C:\\Users\\jumli\\OneDrive\\Документы\\report.docx"
```

**Default save location:** `C:/Users/jumli/OneDrive/Документы/`

### Windows Console Encoding

Lines 33-35 fix UTF-8 encoding for Russian text:
```python
if platform.system() == 'Windows':
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')
```

**Do not remove** — breaks Cyrillic output on Windows.

### OmniRoute API

**Endpoint:** `http://localhost:20128/v1/messages`
**Auth:** Bearer token in `Authorization` header
**Format:** Anthropic Messages API compatible (streaming SSE)

**Available models:**
- `kr/claude-haiku-4.5` (default, fast)
- `kr/claude-sonnet-4.5` (balanced)
- `antigravity/claude-sonnet-4-6` (latest)
- `antigravity/claude-opus-4-6-thinking` (extended thinking)
- `gemini/gemini-2.5-flash` (Google alternative)

**Streaming:** `_send_to_claude()` uses SSE (`text/event-stream`), accumulates `content_block_delta` events.

## Planned Changes (v1 Roadmap)

See `.planning/ROADMAP.md` for full details. Key phases:

**Phase 0 (URGENT, 1-2h):** Move secrets to `.env`, rotate exposed keys
**Phase 1 (1-2 days):** Add `SearchManager` (DuckDuckGo web search)
**Phase 2 (2-3 days):** Add `PCControlManager` (program launching, file/folder opening, window management)
**Phase 3 (1-2 days):** Media control (play/pause, volume), system commands (shutdown, lock)
**Phase 4 (1 day):** Testing (pytest, 80%+ coverage), polish

**Post-v1:** Refactor monolith into modular structure (`core/`, `managers/`, `integrations/`, `tests/`)

## Testing Strategy

**Current state:** No automated tests.

**v1 target:** 80%+ coverage for new code (SearchManager, PCControlManager).

**Framework:** pytest with mocks for external APIs.

**Test structure (planned):**
```
tests/
├── conftest.py — fixtures (mock OmniRoute, WeatherAPI, subprocess, pywinauto)
├── test_managers/
│   ├── test_search.py
│   ├── test_pc_control.py
│   ├── test_office.py
│   ├── test_weather.py
│   └── test_calendar.py
└── test_integration.py — end-to-end REPL tests
```

**Mock external dependencies:**
- `requests.post` (OmniRoute, WeatherAPI)
- `subprocess.Popen` (program launching)
- `pywinauto.Application` (window management)
- `google.auth`, `googleapiclient` (Calendar API)

## Common Pitfalls

1. **Hardcoded secrets** — Use `.env` after Phase 0
2. **Backslashes in paths** — Always use forward slashes for Office docs
3. **Breaking existing features** — Run full integration test after changes
4. **Command injection** — Whitelist programs, never use `shell=True` in subprocess
5. **Unbounded memory** — Conversation history grows forever (limit to 50 messages in v1)
6. **No error recovery** — Add retry logic for API failures (Phase 1+)

## GSD Workflow Integration

This project uses Get Shit Done (GSD) workflow for structured development:

- `.planning/PROJECT.md` — core value, requirements, constraints
- `.planning/ROADMAP.md` — phase breakdown, timeline
- `.planning/REQUIREMENTS.md` — detailed functional/non-functional requirements
- `.planning/codebase/` — architecture, stack, conventions, concerns
- `.planning/research/` — domain research (web search, PC control)

**Next command:** `/gsd-plan-phase 1` to start Phase 0 (security fixes)

## Language and Style

**Code:** Python 3.8+, type hints preferred, Russian comments/strings OK
**Commit messages:** English, imperative mood ("Add SearchManager", not "Added SearchManager")
**User-facing text:** Russian (error messages, confirmations, REPL output)
**AI personality:** "Jarvis" — technical, concise, slightly sarcastic, addresses user as "Сэр" or "Мэм"

**CAVEMAN MODE:** AI responses follow terse style (drop articles, filler, pleasantries). See SYSTEM_PROMPT lines 66-79 for details.

## Obsidian Knowledge Vault
Хранилище знаний: D:\Obsidian_Memory\Jarvis
### При старте сессии
Прочитай 00-home/index.md и текущие приоритеты.md.
Если задача касается модуля — прочитай заметку из knowledge/.
### При завершении (пользователь: "сохрани сессию")
1. Создай заметку в sessions/ с датой
2. Обнови текущие приоритеты.md
3. Если решение — создай в knowledge/decisions/
4. Если баг — создай в knowledge/debugging/
5. Обнови index.md если новые заметки
