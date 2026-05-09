---
wave: 3
depends_on: [01, 02]
files_modified:
  - .env
autonomous: false
requirements: [NFR-1.1]
---

# Plan 03: Key Rotation and Verification

## Goal
Rotate exposed API keys and verify all Jarvis features work with new configuration.

## Tasks

### Task 3.1: Document key rotation instructions
<read_first>
- D:\jarvis\.planning\phases\00-security-fixes-urgent\00-RESEARCH.md (lines 352-388 for key rotation process)
- D:\jarvis\.planning\phases\00-security-fixes-urgent\00-CONTEXT.md (lines 36-62 for rotation decisions)
</read_first>

<action>
Create D:\jarvis\KEY_ROTATION.md with step-by-step instructions:

```markdown
# API Key Rotation Instructions

## OmniRoute Token Rotation

1. Access OmniRoute web dashboard:
   - URL: http://localhost:20128/dashboard (or check OmniRoute documentation)
   
2. Generate new API token:
   - Navigate to API Keys or Settings section
   - Click "Generate New Token" or similar
   - Copy the new token (starts with `sk-`)

3. Update .env file:
   - Open D:\jarvis\.env
   - Replace OMNIROUTE_TOKEN value with new token
   - Save file

4. Test (see Testing section below)

5. Revoke old token:
   - In OmniRoute dashboard, find old token (exposed in git history before 2026-05-08)
   - Click "Revoke" or "Delete"

## WeatherAPI Key Rotation

1. Access WeatherAPI dashboard:
   - URL: https://www.weatherapi.com/my/
   - Login with your account

2. Generate new API key:
   - Navigate to "API Keys" section
   - Click "Generate" or "Create New Key"
   - Copy the new key

3. Update .env file:
   - Open D:\jarvis\.env
   - Replace WEATHER_API_KEY value with new key
   - Save file

4. Test (see Testing section below)

5. Delete old key:
   - In WeatherAPI dashboard, find old key (exposed in git history before 2026-05-08)
   - Click "Delete" or "Remove"

## Testing After Rotation

Run these commands to verify all features work:

```bash
cd D:\jarvis
python jarvis_assistant.py
```

In Jarvis REPL, test each feature:

1. **Test AI (OmniRoute)**:
   ```
   > привет
   ```
   Expected: AI responds with greeting

2. **Test Weather (WeatherAPI)**:
   ```
   > какая погода
   ```
   Expected: Current weather data for Simferopol

3. **Test Calendar (Google OAuth)**:
   ```
   > покажи календарь
   ```
   Expected: List of upcoming events

4. **Test Office Documents**:
   ```
   > создай документ test.docx с заголовком "Тест" и текстом "Проверка"
   ```
   Expected: Document created successfully

If all tests pass, rotation is complete. If any test fails, check:
- .env file has correct key format
- Keys are active in respective dashboards
- No typos in .env file

## Security Notes

- Old keys are exposed in git history (commits before 2026-05-08)
- This is acceptable for local development project
- New keys are protected by .gitignore
- Never commit .env file to git
```
</action>

<acceptance_criteria>
- KEY_ROTATION.md file exists at D:\jarvis\KEY_ROTATION.md
- File contains OmniRoute rotation steps with dashboard URL
- File contains WeatherAPI rotation steps with dashboard URL
- File contains testing instructions for all 4 features (AI, Weather, Calendar, Office)
- File references old keys from git history without listing actual values
</acceptance_criteria>

### Task 3.2: Manual key rotation (USER ACTION REQUIRED)
<read_first>
- D:\jarvis\KEY_ROTATION.md (created in Task 3.1)
- D:\jarvis\.env
</read_first>

<action>
**THIS TASK REQUIRES MANUAL USER ACTION - CANNOT BE AUTOMATED**

The user must:
1. Follow instructions in KEY_ROTATION.md to obtain new keys from web dashboards
2. Manually edit D:\jarvis\.env and replace PLACEHOLDER_ROTATE_THIS_KEY values with actual new keys
3. Ensure .env file has this format:
   ```
   OMNIROUTE_TOKEN=sk-<new-token-here>
   WEATHER_API_KEY=<new-key-here>
   ```

Agent will pause execution and prompt user to complete this step before proceeding to verification.
</action>

<acceptance_criteria>
- .env file contains OMNIROUTE_TOKEN with value starting with `sk-` (not PLACEHOLDER)
- .env file contains WEATHER_API_KEY with non-placeholder value (not PLACEHOLDER)
- .env file does NOT contain old exposed keys (sk-9bbd05320a0d5052 or 2cd10ba382484cd38a6165533260605)
- User confirms keys have been rotated via web dashboards
</acceptance_criteria>

### Task 3.3: Verify Jarvis starts with .env configuration
<read_first>
- D:\jarvis\jarvis_assistant.py (main function)
- D:\jarvis\.env
</read_first>

<action>
Test that Jarvis starts successfully and loads secrets from .env:

```bash
cd D:\jarvis

# Test 1: Verify .env is loaded (should NOT show error)
python jarvis_assistant.py <<EOF
exit
EOF

# Expected: Jarvis starts, shows welcome message, exits cleanly
# NOT expected: "[Ошибка конфигурации] Отсутствуют обязательные ключи"
```

If error occurs, check:
- .env file exists in D:\jarvis\
- .env contains OMNIROUTE_TOKEN and WEATHER_API_KEY
- Keys are not empty or placeholder values
</action>

<acceptance_criteria>
- `python jarvis_assistant.py` starts without "[Ошибка конфигурации]" error
- No Python import errors or exceptions during startup
- Process exits cleanly when "exit" command is sent
</acceptance_criteria>

### Task 3.4: Verify AI functionality (OmniRoute)
<read_first>
- D:\jarvis\jarvis_assistant.py (_send_to_claude method)
- D:\jarvis\.env
</read_first>

<action>
Test that AI responds correctly with new OmniRoute token:

```bash
cd D:\jarvis

# Manual test required - run Jarvis and send message
python jarvis_assistant.py
# In REPL: type "привет" and press Enter
# Expected: AI responds with greeting in Jarvis style
# Then type "exit"
```

Success criteria:
- AI responds to "привет" message
- Response is in Russian
- Response follows Jarvis personality (starts with "Сэр" or similar)
- No authentication errors or 401/403 HTTP errors
</action>

<acceptance_criteria>
- Jarvis responds to "привет" message without errors
- Response is in Russian language
- No HTTP 401 (Unauthorized) or 403 (Forbidden) errors in output
- No "[Ошибка]" messages related to OmniRoute API
</acceptance_criteria>

### Task 3.5: Verify Weather functionality (WeatherAPI)
<read_first>
- D:\jarvis\jarvis_assistant.py (WeatherManager class)
- D:\jarvis\.env
</read_first>

<action>
Test that weather data is retrieved with new WeatherAPI key:

```bash
cd D:\jarvis

# Manual test required - run Jarvis and ask for weather
python jarvis_assistant.py
# In REPL: type "какая погода" and press Enter
# Expected: Current weather data for Simferopol (temperature, conditions)
# Then type "exit"
```

Success criteria:
- Weather data is displayed (temperature, conditions)
- Data is for Simferopol (coordinates 44.95, 34.1)
- No API errors or authentication failures
</action>

<acceptance_criteria>
- Jarvis responds to "какая погода" with weather data
- Response includes weather condition (e.g., "ясно", "облачно", "дождь")
- No "[Ошибка погоды]" messages
- No HTTP 401 or 403 errors related to WeatherAPI
</acceptance_criteria>

### Task 3.6: Verify Calendar and Office features (unchanged)
<read_first>
- D:\jarvis\jarvis_assistant.py (CalendarManager and OfficeManager classes)
</read_first>

<action>
Test that existing features still work (no regressions):

```bash
cd D:\jarvis

# Test Calendar
python jarvis_assistant.py
# In REPL: type "покажи календарь"
# Expected: List of upcoming events (or "нет событий")

# Test Office (in same session)
# In REPL: type "создай документ test_security.docx с заголовком Тест и текстом Проверка"
# Expected: Document created successfully

# Then type "exit"
```

Success criteria:
- Calendar shows events or "нет событий" message
- Office document is created at C:/Users/jumli/OneDrive/Документы/test_security.docx
- No errors or exceptions
</action>

<acceptance_criteria>
- "покажи календарь" command executes without errors
- Calendar response shows events list or "нет событий" message
- Document creation command executes without errors
- File test_security.docx exists at C:/Users/jumli/OneDrive/Документы/test_security.docx
- No "[Ошибка]" messages for Calendar or Office operations
</acceptance_criteria>

## Verification

### Build/Compile
```bash
cd D:\jarvis
python -m py_compile jarvis_assistant.py
```

### Tests
```bash
cd D:\jarvis

# Test 1: Verify .env has rotated keys (not placeholders)
grep -q "OMNIROUTE_TOKEN=sk-" .env && echo "PASS: OmniRoute token present"
grep -q "WEATHER_API_KEY=" .env && ! grep -q "PLACEHOLDER" .env && echo "PASS: Weather key present"

# Test 2: Verify old keys are not in .env
! grep -F "sk-9bbd05320a0d5052" .env && echo "PASS: Old OmniRoute token removed"
! grep -F "2cd10ba382484cd38a6165533260605" .env && echo "PASS: Old Weather key removed"

# Test 3: Verify Jarvis starts without config errors
timeout 5 python jarvis_assistant.py <<EOF || echo "PASS: Jarvis started"
exit
EOF

# Test 4: Verify KEY_ROTATION.md exists
test -f KEY_ROTATION.md && echo "PASS: Rotation instructions documented"
```

### Manual Testing Checklist
- [ ] OmniRoute token rotated via web dashboard
- [ ] WeatherAPI key rotated via web dashboard
- [ ] .env file updated with new keys
- [ ] Jarvis starts without "[Ошибка конфигурации]" error
- [ ] AI responds to "привет" message
- [ ] Weather data displayed for "какая погода" query
- [ ] Calendar shows events for "покажи календарь" query
- [ ] Office document created successfully
- [ ] Old keys revoked in respective dashboards

## Must-Haves
- KEY_ROTATION.md documentation created
- User completes manual key rotation via web dashboards
- .env file contains new rotated keys (not placeholders or old keys)
- Jarvis starts successfully with .env configuration
- All 4 feature categories tested and working (AI, Weather, Calendar, Office)
- Old keys revoked in OmniRoute and WeatherAPI dashboards
