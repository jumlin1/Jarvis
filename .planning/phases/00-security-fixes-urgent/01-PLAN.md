---
wave: 1
depends_on: []
files_modified:
  - requirements.txt
  - jarvis_assistant.py
  - .env.example
autonomous: true
---

# Plan 01: Environment Variable Integration

## Goal
Integrate python-dotenv and migrate hardcoded secrets to environment variables with fail-fast validation.

## Tasks

### Task 1.1: Add python-dotenv dependency
<read_first>
- D:\jarvis\requirements.txt
</read_first>

<action>
Add `python-dotenv>=1.0.0` to requirements.txt as a new line at the end of the file.
</action>

<acceptance_criteria>
- requirements.txt contains the line `python-dotenv>=1.0.0`
- File ends with newline
</acceptance_criteria>

### Task 1.2: Add dotenv import and load call in main()
<read_first>
- D:\jarvis\jarvis_assistant.py (lines 1-36 for imports section, lines 919-929 for main function)
- D:\jarvis\jarvis_assistant.py (lines 40-53 for constants section)
</read_first>

<action>
1. Add import statement after line 16 (after datetime import):
   ```python
   from dotenv import load_dotenv
   ```

2. Replace the main() function (lines 919-929) with:
   ```python
   def main():
       """Главная функция"""
       # Загрузка переменных окружения из .env
       load_dotenv()
       
       # Валидация обязательных ключей
       required_keys = ['OMNIROUTE_TOKEN', 'WEATHER_API_KEY']
       missing_keys = [key for key in required_keys if not os.getenv(key)]
       
       if missing_keys:
           print(f"[Ошибка конфигурации] Отсутствуют обязательные ключи: {', '.join(missing_keys)}")
           print("Создайте файл .env на основе .env.example")
           sys.exit(1)
       
       # Загрузка секретов в глобальные константы
       global AUTH_TOKEN, WEATHER_API_KEY
       AUTH_TOKEN = os.getenv('OMNIROUTE_TOKEN')
       WEATHER_API_KEY = os.getenv('WEATHER_API_KEY')
       
       try:
           assistant = JarvisAssistant()
           assistant.start()
       except Exception as e:
           print(f"Критическая ошибка: {e}")
           sys.exit(1)
   ```
</action>

<acceptance_criteria>
- jarvis_assistant.py contains `from dotenv import load_dotenv` in imports section
- main() function starts with `load_dotenv()` call
- main() function validates required keys with list comprehension pattern
- main() function prints Russian error message if keys missing
- main() function loads `OMNIROUTE_TOKEN` into `AUTH_TOKEN` global
- main() function loads `WEATHER_API_KEY` into `WEATHER_API_KEY` global
- Error message matches pattern: `[Ошибка конфигурации] Отсутствуют обязательные ключи: KEY1, KEY2`
</acceptance_criteria>

### Task 1.3: Remove hardcoded secrets from constants section
<read_first>
- D:\jarvis\jarvis_assistant.py (lines 40-53 for constants section)
</read_first>

<action>
Replace lines 43-47 in jarvis_assistant.py:

FROM:
```python
AUTH_TOKEN = 'sk-9bbd05320a0d5052-89a981-a336bbbc'
MODEL = 'kr/claude-haiku-4.5'

# WeatherAPI
WEATHER_API_KEY = '2cd10ba382484cd38a6165533260605'
```

TO:
```python
AUTH_TOKEN = ''  # Loaded from .env via global statement in main()
MODEL = 'kr/claude-haiku-4.5'

# WeatherAPI
WEATHER_API_KEY = ''  # Loaded from .env via global statement in main()
```
</action>

<acceptance_criteria>
- Line 43 contains `AUTH_TOKEN = ''  # Loaded from .env via global statement in main()`
- Line 47 contains `WEATHER_API_KEY = ''  # Loaded from .env via global statement in main()`
- No hardcoded secret strings (sk-9bbd05320a0d5052-89a981-a336bbbc or 2cd10ba382484cd38a6165533260605) remain in jarvis_assistant.py
- grep -F "sk-9bbd05320a0d5052" jarvis_assistant.py returns no matches
- grep -F "2cd10ba382484cd38a6165533260605" jarvis_assistant.py returns no matches
</acceptance_criteria>

### Task 1.4: Create .env.example template
<read_first>
- D:\jarvis\.planning\phases\00-security-fixes-urgent\00-RESEARCH.md (lines 176-204 for .env.example structure)
</read_first>

<action>
Create D:\jarvis\.env.example with the following content:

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
</action>

<acceptance_criteria>
- .env.example file exists at D:\jarvis\.env.example
- File contains OMNIROUTE_TOKEN with placeholder value
- File contains WEATHER_API_KEY with placeholder value
- File contains comments explaining where to get keys
- File contains Google Calendar comment section
- File does NOT contain real secret values (sk-9bbd05320a0d5052 or 2cd10ba382484cd38a6165533260605)
</acceptance_criteria>

## Verification

### Build/Compile
```bash
cd D:\jarvis
python -m py_compile jarvis_assistant.py
```

### Tests
```bash
# Test 1: Verify import works
python -c "from dotenv import load_dotenv; print('OK')"

# Test 2: Verify syntax is valid
python -m py_compile jarvis_assistant.py

# Test 3: Verify no hardcoded secrets remain
grep -F "sk-9bbd05320a0d5052" jarvis_assistant.py || echo "PASS: No OmniRoute token found"
grep -F "2cd10ba382484cd38a6165533260605" jarvis_assistant.py || echo "PASS: No Weather API key found"
```

## Must-Haves
- python-dotenv added to requirements.txt
- load_dotenv() called before accessing environment variables
- Fail-fast validation with clear Russian error message
- Hardcoded secrets removed from source code
- .env.example template created with placeholder values
