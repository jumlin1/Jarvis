# Project Structure

**Project:** JARVIS - Personal AI Assistant
**Last Updated:** 2026-05-07
**Root:** `D:\jarvis\`

## Directory Layout

```
D:\jarvis\
├── .venv/                      # Python virtual environment
├── __pycache__/                # Python bytecode cache
├── documents/                  # Generated Office documents
│   └── why_jarvis_is_best.docx
├── .gitignore                  # Git exclusions
├── README.md                   # Project documentation
├── config.json                 # Application config (unused)
├── config_template.json        # Config template
├── credentials.json            # Google OAuth2 client secrets
├── jarvis_assistant.py         # Main application (929 lines)
├── requirements.txt            # Python dependencies
├── start_jarvis.bat            # Windows launcher script
└── token.json                  # Google OAuth2 tokens
```

## Key Locations

### Application Code
**File:** `jarvis_assistant.py`
**Lines:** 929
**Size:** 42,235 bytes

**Structure:**
- Lines 1-36: Imports and platform setup
- Lines 37-53: Constants and configuration
- Lines 56-167: System prompt
- Lines 154-275: `OfficeManager` class
- Lines 280-358: `WeatherManager` class
- Lines 310-467: `CalendarManager` class
- Lines 472-827: `JarvisAssistant` class
- Lines 832-842: `main()` entry point

### Dependencies
**File:** `requirements.txt`
**Packages:**
- `requests==2.31.0`
- `python-docx==1.1.0`
- `openpyxl==3.1.2`
- `python-pptx==0.6.23`
- `google-auth==2.28.0`
- `google-auth-oauthlib==1.2.0`
- `google-auth-httplib2==0.2.0`
- `google-api-python-client==2.116.0`

### Configuration
**Files:**
- `config.json` - Unused in code
- `credentials.json` - Google OAuth2 credentials
- `token.json` - OAuth2 tokens (auto-generated)

### Output Directory
**Directory:** `documents/`
**Target path:** `C:/Users/jumli/OneDrive/Документы/` (hardcoded)

## Naming Conventions

### Files
- Python: `snake_case.py`
- Config: `lowercase.json`
- Docs: `UPPERCASE.md`

### Classes
- PascalCase: `JarvisAssistant`, `OfficeManager`

### Methods
- snake_case: `get_weather()`, `add_event()`
- Private: `_send_to_claude()`, `_authenticate()`

### Constants
- UPPER_SNAKE_CASE: `OMNIROUTE_URL`, `AUTH_TOKEN`

## File Organization

### Single-File Architecture
**Trade-offs:**
- ✓ Easy to understand
- ✓ No import path issues
- ✗ Hard to test
- ✗ No code reuse
- ✗ Large file (929 lines)

### No Subdirectories
**Missing:**
- `src/` for source code
- `tests/` for unit tests
- `docs/` for documentation

## Path Handling

### Hardcoded Paths
- Office documents: `C:/Users/jumli/OneDrive/Документы/`
- Credentials: `credentials.json` (relative)
- Tokens: `token.json` (relative)

### Path Style
- Windows-compatible forward slashes
- Relative paths for credentials
- Absolute paths for user documents
