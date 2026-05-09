# Phase 0: Security Fixes - Plans Summary

**Phase:** 00-security-fixes-urgent
**Created:** 2026-05-08
**Total Plans:** 3

## Overview

This phase eliminates hardcoded secrets from source code and establishes secure configuration pattern using environment variables.

## Execution Order

### Wave 1: Environment Variable Integration
- **Plan 01** - Environment Variable Integration
  - Add python-dotenv dependency
  - Integrate load_dotenv() in main()
  - Remove hardcoded secrets from constants
  - Create .env.example template
  - **Files Modified:** requirements.txt, jarvis_assistant.py, .env.example
  - **Autonomous:** Yes

### Wave 2: Git Security Configuration
- **Plan 02** - Git Security Configuration
  - Create .gitignore with secret file patterns
  - Create .env file structure
  - Verify git ignore rules work
  - **Files Modified:** .gitignore, .env
  - **Depends On:** Plan 01
  - **Autonomous:** Yes

### Wave 3: Key Rotation and Verification
- **Plan 03** - Key Rotation and Verification
  - Document key rotation process
  - Manual key rotation (USER ACTION REQUIRED)
  - Verify Jarvis starts with .env
  - Test all features (AI, Weather, Calendar, Office)
  - **Files Modified:** .env, KEY_ROTATION.md
  - **Depends On:** Plan 01, Plan 02
  - **Autonomous:** No (requires manual key rotation via web dashboards)

## Key Decisions Implemented

- **D-01:** Use python-dotenv for loading secrets
- **D-02:** Fail fast with clear Russian error message if keys missing
- **D-03:** Create .env.example with placeholder values (not working keys)
- **D-04:** Structure .env with service prefixes (OMNIROUTE_TOKEN, WEATHER_API_KEY)
- **D-05-D-09:** Manual key rotation via web dashboards, test all features
- **D-10:** Leave git history as-is (keys will be rotated and inactive)

## Success Criteria

Phase complete when:
- [ ] No hardcoded secrets in jarvis_assistant.py
- [ ] python-dotenv integrated and loading from .env
- [ ] .gitignore prevents tracking of .env and credentials files
- [ ] .env.example template committed to git
- [ ] API keys rotated via web dashboards
- [ ] .env contains new rotated keys
- [ ] Jarvis starts without configuration errors
- [ ] All features tested and working (AI, Weather, Calendar, Office)

## Requirements Addressed

- **NFR-1.1:** Secret Management
  - All API keys moved to .env file
  - .env added to .gitignore
  - .env.example provided as template
  - credentials.json added to .gitignore
  - Exposed keys rotated

## Manual Steps Required

**Plan 03, Task 3.2** requires user to:
1. Access OmniRoute dashboard (http://localhost:20128/dashboard)
2. Generate new API token
3. Access WeatherAPI dashboard (https://www.weatherapi.com/my/)
4. Generate new API key
5. Update .env file with new keys
6. Revoke old keys in both dashboards

Follow instructions in KEY_ROTATION.md (created by Plan 03).

## Verification Strategy

### Automated Checks
- Python syntax validation (py_compile)
- Grep for old secrets (should find none)
- Git ignore verification (git check-ignore)
- Jarvis startup test (should not show config error)

### Manual Testing
- AI response test: "привет" → AI responds
- Weather test: "какая погода" → weather data displayed
- Calendar test: "покажи календарь" → events listed
- Office test: create document → file created

## Timeline

- **Wave 1:** 15-20 minutes (automated)
- **Wave 2:** 5-10 minutes (automated)
- **Wave 3:** 30-45 minutes (includes manual key rotation)
- **Total:** 50-75 minutes

## Risks and Mitigations

| Risk | Mitigation |
|------|------------|
| User cannot access OmniRoute dashboard | Document alternative: check OmniRoute docs for token generation |
| WeatherAPI key rotation fails | Keep old key temporarily, test with new key first |
| .env file not loaded | Fail-fast validation shows clear error message |
| Git still tracks .env | Verify with git check-ignore before committing |

## Next Phase

After Phase 0 completion:
- **Phase 1:** Web Search Integration (SearchManager)
- Blocked until security fixes complete
