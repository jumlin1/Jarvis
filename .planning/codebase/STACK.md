# Technology Stack

**Project:** JARVIS - Personal AI Assistant
**Last Updated:** 2026-05-07

## Languages

### Python 3.8+
- **Primary language** for entire application
- Single-file monolithic architecture (`jarvis_assistant.py` - 929 lines)
- Windows console encoding fixes for UTF-8 support

## Runtime & Environment

### Python Virtual Environment
- Located at `/d/jarvis/.venv/`
- Isolated dependency management
- Windows-compatible setup

### Execution
- Direct Python execution: `python jarvis_assistant.py`
- Batch file launcher: `start_jarvis.bat`
- Console-based interactive REPL

## Core Dependencies

### HTTP & API Communication
- **requests 2.31.0** - HTTP client for OmniRoute API calls
  - Streaming SSE (Server-Sent Events) support
  - JSON payload handling
  - Bearer token authentication

### Office Document Generation
- **python-docx 1.1.0** - Microsoft Word document creation
  - Heading and paragraph formatting
  - Document structure management
- **openpyxl 3.1.2** - Excel spreadsheet generation
  - Cell manipulation
  - Column auto-sizing
- **python-pptx 0.6.23** - PowerPoint presentation creation
  - Slide layouts
  - Title and content placeholders

### Google Calendar Integration
- **google-auth 2.28.0** - OAuth2 authentication
- **google-auth-oauthlib 1.2.0** - OAuth flow handling
- **google-auth-httplib2 0.2.0** - HTTP transport
- **google-api-python-client 2.116.0** - Calendar API client
  - Event CRUD operations
  - Time zone handling (Europe/Moscow)

## External Services

### OmniRoute API
- **Endpoint:** `http://localhost:20128/v1/messages`
- **Purpose:** Claude AI model proxy/router
- **Authentication:** Bearer token (`sk-9bbd05320a0d5052-89a981-a336bbbc`)
- **Models supported:**
  - `kr/claude-haiku-4.5` (default)
  - `kr/claude-sonnet-4.5`
  - `antigravity/gemini-3-flash-preview`
  - `antigravity/gemini-3.1-pro-low`
  - `antigravity/claude-sonnet-4-6`
  - `antigravity/claude-opus-4-6-thinking`
  - `gemini/gemini-2.5-flash`
- **Features:** Streaming responses, conversation history

### WeatherAPI
- **Endpoint:** `http://api.weatherapi.com/v1/`
- **API Key:** `2cd10ba382484cd38a6165533260605`
- **Location:** Simferopol (44.95, 34.1)
- **Endpoints used:**
  - `/current.json` - Current weather
  - `/forecast.json` - 3-day forecast with hourly data
- **Language:** Russian (`lang=ru`)

### Google Calendar API
- **Scopes:** `https://www.googleapis.com/auth/calendar`
- **Credentials:** `credentials.json` (OAuth2 client secrets)
- **Token storage:** `token.json` (refresh token persistence)
- **Calendar:** Primary calendar
- **Time zone:** Europe/Moscow

## Configuration Files

### Application Config
- `config.json` / `config_template.json` - Application settings (286 bytes)
- Hardcoded constants in `jarvis_assistant.py`:
  - `OMNIROUTE_URL`
  - `AUTH_TOKEN`
  - `MODEL`
  - `WEATHER_API_KEY`
  - `SIMFEROPOL_COORDS`

### Google OAuth
- `credentials.json` - OAuth2 client credentials (412 bytes)
- `token.json` - Cached access/refresh tokens (737 bytes)

### Git
- `.gitignore` - Excludes `.venv/`, `__pycache__/`, `*.pyc`, tokens

## Build & Deployment

### Installation
```bash
pip install -r requirements.txt
```

### Execution
```bash
# Direct
python jarvis_assistant.py

# Via batch file
start_jarvis.bat
```

### Dependencies
- OmniRoute must be running on `localhost:20128`
- Google Calendar credentials must be configured
- WeatherAPI key must be valid

## Platform Support

### Primary: Windows 10/11
- UTF-8 console reconfiguration (`sys.stdout.reconfigure(encoding='utf-8')`)
- Batch file launcher
- Path handling with forward slashes for Office documents

### Secondary: Linux/macOS
- Compatible but not primary target
- Console encoding fixes are Windows-specific

## Version

**Current:** v2.0.0 - OmniRoute integration
