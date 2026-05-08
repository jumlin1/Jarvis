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
