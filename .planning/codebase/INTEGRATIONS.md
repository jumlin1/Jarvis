# External Integrations

**Project:** JARVIS - Personal AI Assistant
**Last Updated:** 2026-05-07

## AI Model Provider

### OmniRoute API
**Type:** AI Model Router/Proxy
**Base URL:** `http://localhost:20128/v1`
**Authentication:** Bearer token

**Integration points:**
- `jarvis_assistant.py:605-676` - `_send_to_claude()` method

**Request format:**
```python
POST /v1/messages
Headers:
  Content-Type: application/json
  Authorization: Bearer {AUTH_TOKEN}
  anthropic-version: 2023-06-01

Body:
{
  "model": "kr/claude-haiku-4.5",
  "system": "{SYSTEM_PROMPT}",
  "messages": [{conversation_history}],
  "max_tokens": 4096,
  "temperature": 0.7,
  "stream": true
}
```

**Response format:** Server-Sent Events (SSE)
- Event type: `content_block_delta`
- Delta type: `text_delta`
- Streaming text chunks

**Error handling:**
- Connection errors → "Не удалось подключиться к OmniRoute"
- Timeout (60s) → "Превышено время ожидания"
- HTTP errors → Status code + response text

**Models available:**
- `kr/claude-haiku-4.5` (default)
- `kr/claude-sonnet-4.5`
- `antigravity/gemini-3-flash-preview`
- `antigravity/gemini-3.1-pro-low`
- `antigravity/claude-sonnet-4-6`
- `antigravity/claude-opus-4-6-thinking`
- `gemini/gemini-2.5-flash`

**Switchable via:** `/model` command in REPL

## Weather Service

### WeatherAPI
**Type:** Weather data provider
**Base URL:** `http://api.weatherapi.com/v1`
**Authentication:** API key in query string

**Integration points:**
- `jarvis_assistant.py:280-305` - `WeatherManager.get_weather()`
- `jarvis_assistant.py:307-332` - `WeatherManager.get_forecast()`
- `jarvis_assistant.py:334-358` - `WeatherManager.get_hourly_forecast()`

**Endpoints used:**

1. **Current weather**
   ```
   GET /current.json?key={API_KEY}&q={COORDS}&lang=ru
   ```
   - Location: Simferopol (44.95, 34.1)
   - Returns: `temp_c`, `condition.text`

2. **Forecast**
   ```
   GET /forecast.json?key={API_KEY}&q={COORDS}&days={N}&lang=ru
   ```
   - Days: 1-3
   - Returns: Daily min/max temps, conditions, hourly breakdown

**Response handling:**
- Timeout: 15 seconds
- User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64)
- Language: Russian (`lang=ru`)

**Error handling:**
- Timeout → "Ошибка: таймаут запроса к WeatherAPI"
- Connection error → "Ошибка: не удалось подключиться к WeatherAPI"
- Other exceptions → Generic error message

## Calendar Service

### Google Calendar API
**Type:** Calendar management
**API Version:** v3
**Authentication:** OAuth2

**Integration points:**
- `jarvis_assistant.py:310-467` - `CalendarManager` class

**OAuth2 Flow:**
1. Client credentials: `credentials.json`
2. Authorization flow: `InstalledAppFlow.from_client_secrets_file()`
3. Token storage: `token.json`
4. Token refresh: Automatic via `creds.refresh(Request())`
5. Scopes: `https://www.googleapis.com/auth/calendar`

**API Operations:**

1. **List events**
   - Default range: 7 days
   - Returns: Event list with start times, summaries

2. **Create event**
   - Time zone: Europe/Moscow
   - Duration: Configurable (default 1 hour)

3. **Update event**
   - Finds event by summary substring match
   - Updates summary, start time, duration

4. **Delete event**
   - Finds event by summary substring match

**Error handling:**
- `HttpError` → "Ошибка Calendar API: {error}"
- Missing credentials → "Календарь не подключён"
- Invalid date format → "Неверный формат даты. Используй: YYYY-MM-DD HH:MM"

## Office Document Generation

### Microsoft Office Formats
**Type:** Local file generation (no external API)
**Libraries:** python-docx, openpyxl, python-pptx

**Integration points:**
- `jarvis_assistant.py:154-275` - `OfficeManager` class

**Supported formats:**

1. **Word (.docx)**
   - Heading level 1
   - Paragraph text (split by `\n\n`)
   - Save path: `C:/Users/jumli/OneDrive/Документы/`

2. **Excel (.xlsx)**
   - Single sheet ("Лист1")
   - Auto-sized columns (max 50 chars)
   - 2D array data input

3. **PowerPoint (.pptx)**
   - Title slide (layout 0)
   - Content slides (layout 1)
   - Title + text placeholders

## Network Configuration

### Localhost Services
- OmniRoute: `localhost:20128` (required)

### External APIs
- WeatherAPI: `api.weatherapi.com` (HTTPS)
- Google Calendar: `www.googleapis.com` (HTTPS)

### Timeouts
- OmniRoute: 60 seconds
- WeatherAPI: 15 seconds
- Google Calendar: Default (no explicit timeout)

## Authentication Credentials

### Stored in Code
- OmniRoute token: `sk-9bbd05320a0d5052-89a981-a336bbbc`
- WeatherAPI key: `2cd10ba382484cd38a6165533260605`

### Stored in Files
- Google OAuth2: `credentials.json`, `token.json`

### Security Notes
- API keys hardcoded (not environment variables)
- `.gitignore` excludes `token.json` but not `credentials.json`
- No encryption for stored credentials
