# Common Pitfalls: AI Assistants with PC Control & Search

**Focus:** Mistakes to avoid when adding these capabilities

**Last Updated:** 2026-05-07

## PC Control Pitfalls

### 1. Security: Unrestricted Command Execution
**Problem:** Allowing arbitrary shell commands opens command injection vulnerabilities.

**Example:**
```python
# DANGEROUS
user_input = "открой chrome; rm -rf /"
subprocess.run(user_input, shell=True)  # DISASTER
```

**Solution:**
- Whitelist allowed programs/commands
- Use subprocess with list args (not shell=True)
- Validate all inputs
- Require confirmation for destructive actions

```python
# SAFE
ALLOWED_PROGRAMS = {'chrome': r'C:\Program Files\Google\Chrome\Application\chrome.exe'}
if program in ALLOWED_PROGRAMS:
    subprocess.Popen([ALLOWED_PROGRAMS[program]])
```

### 2. Reliability: Coordinate-Based Automation
**Problem:** Using pixel coordinates breaks when resolution/layout changes.

**Example:**
```python
# FRAGILE
pyautogui.click(100, 200)  # Breaks if window moves
```

**Solution:**
- Use window/element APIs (pywinauto) instead of coordinates
- Use keyboard shortcuts when possible
- Image recognition as fallback only

```python
# ROBUST
app = Application().connect(title='Chrome')
app.window(title='Chrome').set_focus()
keyboard.send('ctrl+t')  # New tab
```

### 3. User Experience: No Feedback
**Problem:** User doesn't know if command executed successfully.

**Example:**
```python
subprocess.Popen(['chrome.exe'])
# Did it work? User has no idea
```

**Solution:**
- Always return success/failure status
- Provide confirmation messages
- Log all actions

```python
try:
    subprocess.Popen(['chrome.exe'])
    return {"success": True, "message": "Chrome запущен"}
except Exception as e:
    return {"success": False, "error": str(e)}
```

### 4. Performance: Blocking Operations
**Problem:** PC control blocks conversation while executing.

**Example:**
```python
# User says "открой chrome и найди Python tutorial"
launch_chrome()  # Blocks for 2-3 seconds
search("Python tutorial")  # User waits...
```

**Solution:**
- Use async/threading for long operations
- Provide immediate acknowledgment
- Queue commands if needed

```python
import threading

def launch_chrome_async():
    threading.Thread(target=subprocess.Popen, args=(['chrome.exe'],)).start()
    return {"success": True, "message": "Запускаю Chrome..."}
```

### 5. Compatibility: Hardcoded Paths
**Problem:** Program paths differ across systems.

**Example:**
```python
# BREAKS on other systems
CHROME = r'C:\Program Files\Google\Chrome\Application\chrome.exe'
```

**Solution:**
- Check multiple common paths
- Use registry/environment variables
- Fallback to PATH search

```python
import shutil

def find_chrome():
    paths = [
        r'C:\Program Files\Google\Chrome\Application\chrome.exe',
        r'C:\Program Files (x86)\Google\Chrome\Application\chrome.exe',
    ]
    for path in paths:
        if os.path.exists(path):
            return path
    return shutil.which('chrome')  # Check PATH
```

## Web Search Pitfalls

### 6. Cost: Expensive API Calls
**Problem:** Google Custom Search costs $5/1000 queries after free tier.

**Example:**
```python
# User asks 10 questions → 10 searches → $0.05
# 1000 questions/month → $50/month
```

**Solution:**
- Start with free APIs (DuckDuckGo)
- Cache search results (15-30 min TTL)
- Only search when AI explicitly needs it (not every query)

```python
from functools import lru_cache
import time

@lru_cache(maxsize=100)
def search_cached(query: str, timestamp: int):
    # timestamp rounds to 15-min intervals
    return actual_search(query)

def search(query: str):
    ts = int(time.time() / 900)  # 15-min buckets
    return search_cached(query, ts)
```

### 7. Quality: Irrelevant Results
**Problem:** Search returns low-quality or off-topic results.

**Example:**
```python
# User: "как работает asyncio в Python?"
# Search: "asyncio" → returns asyncio.sleep docs, not conceptual explanation
```

**Solution:**
- Let AI refine search query (not direct user input)
- Fetch more results (10-20), let AI pick best
- Add context to query ("Python asyncio tutorial beginner")

```python
def search(user_query: str, ai_refined_query: str):
    # AI can add context: "Python asyncio tutorial beginner"
    results = ddgs.text(ai_refined_query, max_results=10)
    return results  # AI filters in synthesis step
```

### 8. Legal: Scraping Violations
**Problem:** Scraping Google/Bing directly violates ToS.

**Example:**
```python
# ILLEGAL
response = requests.get('https://www.google.com/search?q=...')
soup = BeautifulSoup(response.text)
# Google will block your IP
```

**Solution:**
- Use official APIs (Google Custom Search, Bing Search API)
- Use API wrappers (SerpAPI, DuckDuckGo)
- Never scrape directly

### 9. Privacy: Leaking User Queries
**Problem:** Search queries reveal sensitive information.

**Example:**
```python
# User: "найди информацию о моей болезни X"
# Query sent to DuckDuckGo: "болезнь X симптомы лечение"
# DuckDuckGo logs query (even if "privacy-focused")
```

**Solution:**
- Warn user that searches are not private
- Consider local search (Elasticsearch on user's data)
- Anonymize queries where possible

### 10. Reliability: Rate Limiting
**Problem:** Free APIs have rate limits, can fail unexpectedly.

**Example:**
```python
# DuckDuckGo: ~100 requests/hour (unofficial)
# User asks 10 questions in 5 minutes → rate limited
```

**Solution:**
- Implement exponential backoff
- Fallback to alternative search engines
- Cache aggressively

```python
def search_with_retry(query: str, max_retries=3):
    for i in range(max_retries):
        try:
            return ddgs.text(query)
        except RateLimitError:
            time.sleep(2 ** i)  # 1s, 2s, 4s
    raise SearchFailedError("Rate limited")
```

## Architecture Pitfalls

### 11. Maintainability: God Object
**Problem:** JarvisAssistant class does everything (current state).

**Impact:**
- Hard to test (need to mock everything)
- Hard to extend (every feature touches main class)
- Hard to debug (1000+ line file)

**Solution:**
- Extract managers to separate modules
- Use dependency injection
- Single Responsibility Principle

### 12. Testability: No Mocks
**Problem:** Can't test without real APIs (current state).

**Example:**
```python
# Can't test without real WeatherAPI key
def test_weather():
    manager = WeatherManager()
    result = manager.get_current()  # Real API call
    assert result['temp'] > -50  # Flaky test
```

**Solution:**
- Use pytest with mocks
- Separate API clients from business logic
- Test with fixtures

```python
@pytest.fixture
def mock_weather_api(mocker):
    return mocker.patch('integrations.weatherapi.fetch', return_value={'temp': 20})

def test_weather(mock_weather_api):
    manager = WeatherManager()
    result = manager.get_current()
    assert result['temp'] == 20  # Deterministic
```

### 13. Observability: No Logging
**Problem:** Can't debug issues without logs (current state).

**Example:**
```python
# User: "Jarvis не открыл Chrome"
# Developer: "Что пошло не так?" → No logs, can't tell
```

**Solution:**
- Add structured logging (Python logging module)
- Log all tool executions
- Log errors with stack traces

```python
import logging

logger = logging.getLogger(__name__)

def launch_program(name: str):
    logger.info(f"Launching program: {name}")
    try:
        subprocess.Popen([name])
        logger.info(f"Successfully launched: {name}")
    except Exception as e:
        logger.error(f"Failed to launch {name}", exc_info=True)
        raise
```

### 14. Memory: Unbounded History Growth
**Problem:** Conversation history grows forever (current state).

**Example:**
```python
# After 100 messages:
conversation_history = [...]  # 50KB+ in memory
# After 1000 messages: 500KB+
# Eventually: OOM or slow API calls
```

**Solution:**
- Limit history to last N messages (e.g., 50)
- Summarize old messages
- Persist to disk, load on demand

```python
MAX_HISTORY = 50

def add_message(self, message: dict):
    self.conversation_history.append(message)
    if len(self.conversation_history) > MAX_HISTORY:
        self.conversation_history = self.conversation_history[-MAX_HISTORY:]
```

### 15. Error Recovery: No Retry Logic
**Problem:** Transient API failures kill the session (current state).

**Example:**
```python
# OmniRoute temporarily down → Jarvis crashes
response = requests.post(OMNIROUTE_URL, json=payload)
response.raise_for_status()  # Raises exception, no retry
```

**Solution:**
- Retry with exponential backoff
- Fallback to cached responses
- Graceful degradation

```python
from tenacity import retry, stop_after_attempt, wait_exponential

@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=10))
def call_omniroute(payload: dict):
    response = requests.post(OMNIROUTE_URL, json=payload, timeout=30)
    response.raise_for_status()
    return response.json()
```

## User Experience Pitfalls

### 16. Latency: Slow Responses
**Problem:** User waits 5-10 seconds for simple commands.

**Causes:**
- Unnecessary context enrichment (fetching weather for every query)
- Synchronous API calls
- Large conversation history sent to AI

**Solution:**
- Only enrich context when needed (keyword detection)
- Use streaming responses (show partial results)
- Trim conversation history

### 17. Ambiguity: Unclear Commands
**Problem:** AI misinterprets vague commands.

**Example:**
```
User: "открой это"
AI: "Что именно открыть?"
User: (frustrated)
```

**Solution:**
- Ask clarifying questions
- Suggest alternatives
- Learn from history (if user said "открой Chrome" before, "открой это" likely means Chrome)

### 18. Trust: No Confirmation for Dangerous Actions
**Problem:** AI executes destructive commands without asking.

**Example:**
```
User: "выключи компьютер"
AI: (immediately shuts down)
User: "WAIT I DIDN'T SAVE MY WORK"
```

**Solution:**
- Always confirm destructive actions
- Provide undo where possible
- Show what will happen before doing it

## Jarvis-Specific Risks

### 19. Security: Exposed API Keys (CRITICAL)
**Current state:** API keys hardcoded in jarvis_assistant.py, committed to git.

**Impact:**
- OmniRoute key exposed → unauthorized API usage
- WeatherAPI key exposed → quota theft
- Google Calendar credentials exposed → calendar access

**Solution (URGENT):**
1. Move keys to .env file
2. Add .env to .gitignore
3. Rotate all exposed keys
4. Add credentials.json to .gitignore

### 20. Compatibility: Windows-Only
**Current state:** UTF-8 encoding fixes, batch launcher, Windows paths.

**Impact:**
- Can't run on Linux/macOS without modifications
- Limits user base

**Solution:**
- Use os.path for cross-platform paths
- Detect platform (sys.platform) and adapt
- Test on multiple OSes

**Priority:** Low (user is on Windows, but good practice)

## Summary: Top 5 Risks for Jarvis v1

1. **Security: Command injection** → Whitelist programs, validate inputs
2. **Cost: Search API limits** → Use free DuckDuckGo, cache results
3. **Reliability: No error recovery** → Add retry logic, graceful degradation
4. **Maintainability: Monolithic code** → Refactor to modules, add tests
5. **Security: Exposed secrets** → Move to .env, rotate keys (URGENT)
