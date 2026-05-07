# Code Conventions

**Project:** JARVIS - Personal AI Assistant
**Last Updated:** 2026-05-07

## Code Style

### Language
**Python 3.8+** with type hints on function signatures

### Formatting
- **Indentation:** 4 spaces
- **Line length:** No strict limit
- **Quotes:** Double quotes (`"text"`)
- **Encoding:** `# -*- coding: utf-8 -*-`

### Docstrings
**Format:** Triple-quoted strings, Russian language

**Example:**
```python
def get_weather() -> str:
    """Получить текущую погоду в Симферополе"""
```

**Coverage:**
- ✓ All public methods
- ✗ No parameter/return documentation

## Naming Conventions

### Classes
**PascalCase** - `OfficeManager`, `WeatherManager`, `CalendarManager`

### Functions/Methods
**snake_case** - `get_weather()`, `add_event()`

**Private methods:** Underscore prefix
- `_authenticate()`
- `_send_to_claude()`
- `_process_tools()`

### Variables
**snake_case** - `conversation_history`, `user_input`

### Constants
**UPPER_SNAKE_CASE** - `OMNIROUTE_URL`, `AUTH_TOKEN`, `MODEL`

## Type Hints

### Function Signatures
**Consistent usage** on all public methods

```python
def get_weather() -> str:
def create_excel(file_path: str, data: list) -> bool:
def add_event(self, summary: str, start_time: str, duration_hours: int = 1) -> str:
```

**Patterns:**
- Return types always specified
- Parameter types always specified
- Generic types (`list`, `dict`) without element types
- Optional parameters use defaults, not `Optional[T]`

## Error Handling

### Exception Catching

**Pattern 1: Try-except with user message**
```python
try:
    # operation
    return success_value
except SpecificException as e:
    print(f"[Ошибка описание]: {e}")
    return failure_value
```

**Pattern 2: Specific exception types**
```python
except requests.exceptions.Timeout:
    return "Ошибка: таймаут запроса к WeatherAPI"
except requests.exceptions.ConnectionError:
    return "Ошибка: не удалось подключиться к WeatherAPI"
```

### Error Messages
**Language:** Russian
**Format:** `[Категория] описание: {exception}`

### Return Values on Error
- Boolean methods: Return `False`
- String methods: Return error message
- No exceptions raised

### No Logging
- Errors printed to console
- No structured logging
- No log files

## Comments

### Inline Comments
**Minimal usage** - Code mostly self-documenting

```python
# Фикс кодировки для Windows консоли
if platform.system() == 'Windows':
    sys.stdout.reconfigure(encoding='utf-8')
```

### Section Comments
```python
# ============================================================================
# КОНСТАНТЫ
# ============================================================================
```

### TODO/FIXME
**Not present**

## Code Organization

### Class Structure
**Order:**
1. `__init__()` method
2. Public methods
3. Private methods (prefixed with `_`)

### Method Length
**Varies widely:**
- Short: 10 lines
- Medium: 20 lines
- Long: 70+ lines

**No strict limit**

## Imports

### Order
1. Standard library
2. Third-party
3. No local imports (single-file)

### Style
```python
import os
import sys
from pathlib import Path
from datetime import datetime, timedelta

from docx import Document
from openpyxl import Workbook
```

## String Formatting

### f-strings (Preferred)
```python
print(f"[Ошибка создания Word]: {e}")
url = f"http://api.weatherapi.com/v1/current.json?key={WEATHER_API_KEY}"
```

**Used:** 90%+ of formatting

## Control Flow

### Conditionals
**Explicit comparisons**

```python
if not user_input:
    continue

if "Ошибка" in result:
    print(f"\n[Система] {result}")
```

### Early Returns
**Common pattern**
```python
if not self.service:
    return "Календарь не подключён"
```

## Constants vs Configuration

### Hardcoded Constants
**Location:** Module-level (lines 41-53)
```python
OMNIROUTE_URL = 'http://localhost:20128/v1'
AUTH_TOKEN = 'sk-9bbd05320a0d5052-89a981-a336bbbc'
```

**No environment variables**

### Config Files
**Present but unused:**
- `config.json` exists but not loaded

## Platform-Specific Code

### Windows Encoding Fix
```python
if platform.system() == 'Windows':
    sys.stdout.reconfigure(encoding='utf-8')
```

## Anti-Patterns Present

### God Object
`JarvisAssistant` handles too many responsibilities

### Magic Strings
Tool names as strings

### Hardcoded Secrets
API keys in source code

### No Dependency Injection
Managers instantiated directly

### Long Methods
Some methods exceed 50 lines

### Broad Exception Catching
`except Exception as e:` used frequently
