# Architecture

**Project:** JARVIS - Personal AI Assistant
**Last Updated:** 2026-05-07

## Architecture Pattern

**Monolithic single-file application** with class-based component separation.

- **Pattern:** Object-oriented with manager classes
- **Structure:** Single Python file (`jarvis_assistant.py` - 929 lines)
- **Entry point:** `main()` function at line 832
- **Execution model:** Synchronous REPL loop

## System Components

### 1. Main Controller
**Class:** `JarvisAssistant` (lines 472-827)
**Responsibility:** Orchestrate user interaction and delegate to managers

**Key methods:**
- `start()` - Main REPL loop
- `_send_to_claude()` - AI model communication
- `_process_tools()` - Parse and execute tool commands from AI responses
- `_execute_tool()` - Dispatch tool execution to appropriate manager

**State:**
- `conversation_history: list` - In-memory chat history
- `running: bool` - REPL control flag
- `office: OfficeManager` - Document generation
- `weather: WeatherManager` - Weather data
- `calendar: CalendarManager` - Calendar operations

### 2. Office Document Manager
**Class:** `OfficeManager` (lines 154-275)
**Responsibility:** Generate Microsoft Office documents

**Methods (all static):**
- `create_word(path, title, content)` - Word document generation
- `create_excel(path, data)` - Excel spreadsheet generation
- `create_powerpoint(path, title, slides)` - PowerPoint presentation generation
- `read_word(path)` - Extract text from Word documents
- `read_excel(path)` - Extract data from Excel spreadsheets

### 3. Weather Manager
**Class:** `WeatherManager` (lines 280-358)
**Responsibility:** Fetch weather data from WeatherAPI

**Methods (all static):**
- `get_weather()` - Current weather for Simferopol
- `get_forecast(days=3)` - Multi-day forecast summary
- `get_hourly_forecast(day_offset=0)` - Hourly breakdown for specific day

### 4. Calendar Manager
**Class:** `CalendarManager` (lines 310-467)
**Responsibility:** Manage Google Calendar events

**Methods:**
- `__init__()` - OAuth2 authentication
- `_authenticate()` - Handle OAuth2 flow and token refresh
- `get_upcoming_events(days=7)` - List future events
- `add_event(summary, start_time, duration_hours=1)` - Create event
- `delete_event(summary_query)` - Remove event by name search
- `update_event(summary_query, new_summary, new_start, new_duration)` - Modify event
- `_find_event(summary_query)` - Search events by substring match

## Data Flow

### User Input → AI Response
```
User types message
    ↓
JarvisAssistant.start() (REPL loop)
    ↓
Context enrichment (weather/calendar if keywords detected)
    ↓
JarvisAssistant._send_to_claude()
    ↓
HTTP POST to OmniRoute (streaming SSE)
    ↓
Parse SSE stream, extract text deltas
    ↓
Print to console (hide TOOL: blocks)
    ↓
Add to conversation_history
    ↓
JarvisAssistant._process_tools() (if TOOL: found)
    ↓
JarvisAssistant._execute_tool() → dispatch to manager
    ↓
Manager executes operation
    ↓
Print system confirmation
```

## Entry Points

### Main Entry
**File:** `jarvis_assistant.py`
**Function:** `main()` (line 832)
**Flow:**
1. Instantiate `JarvisAssistant()`
2. Call `assistant.start()`
3. Catch exceptions, exit with code 1 on error

### REPL Commands
**Location:** `JarvisAssistant.start()` (lines 486-556)

**Built-in commands:**
- `exit`, `quit`, `bye`, `выход` - Exit program
- `clear`, `очистить` - Clear conversation history
- `/model [number|name]` - Switch AI model

## Configuration

### Constants
**Location:** Lines 41-53

**Hardcoded values:**
- `VERSION = '2.0.0'`
- `OMNIROUTE_URL = 'http://localhost:20128/v1'`
- `AUTH_TOKEN = 'sk-9bbd05320a0d5052-89a981-a336bbbc'`
- `MODEL = 'kr/claude-haiku-4.5'`
- `WEATHER_API_KEY = '2cd10ba382484cd38a6165533260605'`
- `SIMFEROPOL_COORDS = '44.95,34.1'`

### System Prompt
**Location:** Lines 56-167
**Size:** ~3000 characters
**Content:**
- Jarvis personality definition
- CAVEMAN MODE communication style
- Tool usage instructions
- Office document creation format
- Calendar event management format
- Weather query handling instructions

## Error Handling

### Network Errors
- `requests.exceptions.ConnectionError` → User-friendly message
- `requests.exceptions.Timeout` → Timeout message
- `requests.exceptions.HTTPError` → Status code + response text

### API Errors
- Google Calendar `HttpError` → "Ошибка Calendar API: {error}"
- WeatherAPI timeout → "Ошибка: таймаут запроса к WeatherAPI"

## State Management

### Session State
- Conversation history (in-memory)
- Current AI model selection (global variable `MODEL`)
- REPL running flag

### Persistent State
- Google OAuth tokens (`token.json`)
- Google Calendar events (external service)
- Generated Office documents (filesystem)

### No State
- Weather data (fetched on demand)
- AI responses (not cached)
- User preferences (hardcoded)
