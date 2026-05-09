# Phase 0: Security Fixes - Research

**Researched:** 2026-05-08

## Stack

### python-dotenv

**Installation:**
```bash
pip install python-dotenv
```

**Core API:**
```python
from dotenv import load_dotenv
import os

# Load .env file from current directory or parent directories
load_dotenv()

# Load from specific path
load_dotenv(dotenv_path='/path/to/.env')

# Access variables
token = os.getenv('OMNIROUTE_TOKEN')
api_key = os.getenv('WEATHER_API_KEY')
```

**Key behaviors:**
- `load_dotenv()` searches for `.env` in current directory, then parent directories
- Does NOT override existing environment variables by default (use `override=True` to change)
- Returns `True` if `.env` found, `False` otherwise
- Silent failure if `.env` missing (no exception raised)
- Loads variables into `os.environ` dictionary

**When to call:**
- Call once at application startup, before accessing any environment variables
- Best practice: call in `main()` before instantiating classes that need secrets
- Alternative: call at module level (top of file), but less testable

**Error handling:**
- `load_dotenv()` never raises exceptions
- Missing `.env` file returns `False` but continues execution
- Must validate required keys separately after loading

## Architecture

### Loading Pattern

**Recommended location in jarvis_assistant.py:**

```python
def main():
    """Точка входа"""
    # Load environment variables FIRST
    load_dotenv()
    
    # Validate required secrets SECOND
    required_keys = ['OMNIROUTE_TOKEN', 'WEATHER_API_KEY']
    missing_keys = [key for key in required_keys if not os.getenv(key)]
    
    if missing_keys:
        print(f"[Ошибка конфигурации] Отсутствуют обязательные ключи: {', '.join(missing_keys)}")
        print("Создайте файл .env на основе .env.example")
        sys.exit(1)
    
    # Load secrets into constants THIRD
    global AUTH_TOKEN, WEATHER_API_KEY
    AUTH_TOKEN = os.getenv('OMNIROUTE_TOKEN')
    WEATHER_API_KEY = os.getenv('WEATHER_API_KEY')
    
    # Start application FOURTH
    jarvis = JarvisAssistant()
    jarvis.start()
```

**Why this order:**
1. Load `.env` before anything else (populates `os.environ`)
2. Validate immediately (fail fast with clear error)
3. Assign to module-level constants (preserves existing code structure)
4. Start application (all secrets available)

**Alternative: Load at module level**
```python
# Top of jarvis_assistant.py, after imports
from dotenv import load_dotenv
load_dotenv()

# Constants section
AUTH_TOKEN = os.getenv('OMNIROUTE_TOKEN', '')
WEATHER_API_KEY = os.getenv('WEATHER_API_KEY', '')

# Validation in main()
def main():
    if not AUTH_TOKEN or not WEATHER_API_KEY:
        print("[Ошибка конфигурации] Отсутствуют обязательные ключи")
        sys.exit(1)
```

**Recommendation:** Load in `main()` for better testability and explicit control flow.

### Fail-Fast Validation Pattern

**Pattern 1: List comprehension (concise)**
```python
required_keys = ['OMNIROUTE_TOKEN', 'WEATHER_API_KEY']
missing_keys = [key for key in required_keys if not os.getenv(key)]

if missing_keys:
    print(f"[Ошибка конфигурации] Отсутствуют: {', '.join(missing_keys)}")
    sys.exit(1)
```

**Pattern 2: Dictionary with descriptions (verbose)**
```python
required_keys = {
    'OMNIROUTE_TOKEN': 'OmniRoute API токен',
    'WEATHER_API_KEY': 'WeatherAPI ключ'
}

missing = {k: v for k, v in required_keys.items() if not os.getenv(k)}

if missing:
    print("[Ошибка конфигурации] Отсутствуют обязательные ключи:")
    for key, desc in missing.items():
        print(f"  - {key} ({desc})")
    sys.exit(1)
```

**Recommendation:** Use Pattern 1 for simplicity. Matches existing error message style.

### Error Message Style

**Existing pattern from jarvis_assistant.py:**
```python
print(f"[Категория] описание: {exception}")
```

**Proposed error message:**
```python
print(f"[Ошибка конфигурации] Отсутствуют обязательные ключи: {', '.join(missing_keys)}")
print("Создайте файл .env на основе .env.example")
```

**Matches conventions:**
- Russian language
- `[Категория]` prefix
- Actionable guidance (how to fix)
- No emojis

## Features

### .env File Structure

**Recommended structure with service prefixes:**

```bash
# OmniRoute API Configuration
OMNIROUTE_TOKEN=your-omniroute-token-here

# WeatherAPI Configuration
WEATHER_API_KEY=your-weatherapi-key-here

# Google Calendar (optional - credentials.json used instead)
# GOOGLE_CLIENT_ID=
# GOOGLE_CLIENT_SECRET=
```

**Key naming:**
- Use existing constant names from jarvis_assistant.py (lines 42-47)
- `AUTH_TOKEN` → `OMNIROUTE_TOKEN` (more descriptive)
- `WEATHER_API_KEY` → keep as-is (already clear)
- Comments group related secrets
- Placeholder values show format

### .env.example File Structure

**Purpose:** Template for developers, committed to git

**Decision D-03:** Include working dev keys for quick start

```bash
# OmniRoute API Configuration
# Get your token from: http://localhost:20128/dashboard
OMNIROUTE_TOKEN=sk-example-token-replace-with-yours

# WeatherAPI Configuration  
# Get your key from: https://www.weatherapi.com/signup.aspx
WEATHER_API_KEY=example-key-replace-with-yours

# Google Calendar
# OAuth credentials stored in credentials.json (not in .env)
# See README.md for setup instructions
```

**Alternative (no working keys):**
```bash
OMNIROUTE_TOKEN=
WEATHER_API_KEY=
```

**Recommendation:** Use placeholder values (not empty, not working). Shows format without exposing real keys.

### .gitignore Additions

**Required entries:**
```gitignore
# Environment variables (secrets)
.env
.env.local

# Google OAuth credentials
credentials.json
token.json

# Python cache
__pycache__/
*.pyc
*.pyo
```

**Current .gitignore status:**
- Does NOT exist in repo (per git status)
- Must create new file

**Note:** `token.json` already excluded somewhere (not in git status), but add explicitly for clarity.

## Pitfalls

### Common Mistakes

**1. Loading .env too late**
```python
# WRONG: Load after using secrets
AUTH_TOKEN = os.getenv('OMNIROUTE_TOKEN')  # Returns None
load_dotenv()  # Too late!

# RIGHT: Load before accessing
load_dotenv()
AUTH_TOKEN = os.getenv('OMNIROUTE_TOKEN')  # Returns value
```

**2. Not validating required keys**
```python
# WRONG: Silent failure
AUTH_TOKEN = os.getenv('OMNIROUTE_TOKEN')  # Returns None if missing
# Later: requests fail with cryptic errors

# RIGHT: Fail fast
if not os.getenv('OMNIROUTE_TOKEN'):
    print("[Ошибка] OMNIROUTE_TOKEN отсутствует")
    sys.exit(1)
```

**3. Committing .env to git**
```bash
# WRONG: .env tracked in git
git add .env
git commit -m "Add config"  # Exposes secrets!

# RIGHT: .env in .gitignore
echo ".env" >> .gitignore
git add .gitignore
git commit -m "Add .gitignore"
```

**4. Using empty string as default**
```python
# WRONG: Empty string passes validation
AUTH_TOKEN = os.getenv('OMNIROUTE_TOKEN', '')
if AUTH_TOKEN:  # Empty string is falsy, but...
    # Later: API calls fail with "invalid token"

# RIGHT: No default, explicit validation
AUTH_TOKEN = os.getenv('OMNIROUTE_TOKEN')
if not AUTH_TOKEN:
    print("[Ошибка] OMNIROUTE_TOKEN отсутствует")
    sys.exit(1)
```

**5. Overriding existing environment variables**
```python
# WRONG: Overrides system env vars
load_dotenv(override=True)

# RIGHT: Respect existing env vars (default behavior)
load_dotenv()  # override=False by default
```

### Security Issues

**1. .env file permissions (Windows)**
- Windows does not have Unix-style file permissions
- .env readable by any process running as same user
- Mitigation: Keep .env in user directory, not shared location
- Not a critical issue for single-user local development

**2. Exposed secrets in git history**
- Current state: `AUTH_TOKEN` and `WEATHER_API_KEY` in commits
- Adding .gitignore does NOT remove from history
- Decision D-10: Leave history as-is (local project, keys will be rotated)
- Alternative (not recommended): `git filter-branch` or BFG Repo-Cleaner

**3. .env.example with real keys**
- Decision D-03: Include working dev keys
- Risk: If dev keys are production keys, still exposed
- Mitigation: Use placeholder values, not real keys
- Recommendation: Use format examples, not working keys

**4. Secrets in error messages**
```python
# WRONG: Leaks secret in error
print(f"[Ошибка] Invalid token: {AUTH_TOKEN}")

# RIGHT: No secret in output
print(f"[Ошибка] Invalid OMNIROUTE_TOKEN")
```

### Testing Gotchas

**1. Tests must set environment variables**
```python
# In tests/conftest.py
@pytest.fixture
def mock_env(monkeypatch):
    monkeypatch.setenv('OMNIROUTE_TOKEN', 'test-token')
    monkeypatch.setenv('WEATHER_API_KEY', 'test-key')
```

**2. load_dotenv() in tests**
```python
# Tests should NOT load .env (use fixtures instead)
# WRONG:
def test_jarvis():
    load_dotenv()  # Loads developer's real secrets!
    
# RIGHT:
def test_jarvis(mock_env):
    # Environment already set by fixture
```

**3. Module-level load_dotenv() breaks tests**
```python
# If load_dotenv() at module level:
from dotenv import load_dotenv
load_dotenv()  # Runs on import, before test fixtures

# Solution: Load in main(), not at module level
```

### Key Rotation Process

**OmniRoute token rotation:**
1. Access OmniRoute web panel (http://localhost:20128/dashboard or similar)
2. Generate new token
3. Update `.env` with new token
4. Test Jarvis (send message to AI)
5. Revoke old token in web panel

**WeatherAPI key rotation:**
1. Access WeatherAPI dashboard (https://www.weatherapi.com/my/)
2. Generate new API key
3. Update `.env` with new key
4. Test Jarvis (ask for weather)
5. Delete old key in dashboard

**Testing after rotation:**
```bash
# Start Jarvis
python jarvis_assistant.py

# Test OmniRoute
> привет
# Should get AI response

# Test WeatherAPI  
> какая погода
# Should get weather data

# Test Calendar
> покажи календарь
# Should get events

# Test Office
> создай документ test.docx с текстом "тест"
# Should create document
```

## Summary

**Key takeaways for planning:**

1. **Load pattern:** Call `load_dotenv()` in `main()` before accessing secrets, then validate required keys with fail-fast pattern

2. **File structure:** Create `.env` (not committed) with real secrets, `.env.example` (committed) with placeholder values, add both to `.gitignore` along with `credentials.json`

3. **Validation:** Use list comprehension to check required keys, print Russian error message with missing key names, exit with `sys.exit(1)` if any missing

4. **Key rotation:** Manually rotate OmniRoute and WeatherAPI keys through web dashboards, test all features (AI, weather, calendar, Office) after rotation

5. **Testing:** Validate that Jarvis starts successfully, shows clear error if `.env` missing, and all features work with new keys from `.env` file

**Implementation complexity:** Low (1-2 hours)
- Add `python-dotenv` to requirements.txt (1 line)
- Create `.env` file (4 lines)
- Create `.env.example` file (10 lines with comments)
- Create `.gitignore` file (8 lines)
- Modify `main()` function (15 lines for load + validation)
- Update constants section (2 lines: `AUTH_TOKEN = os.getenv(...)`)
- Rotate keys via web dashboards (10 minutes)
- Test all features (10 minutes)

**No architectural changes required:** Existing code structure preserved, only secret loading mechanism changes.

---

## RESEARCH COMPLETE
