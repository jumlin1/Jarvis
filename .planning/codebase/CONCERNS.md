# Technical Concerns

**Project:** JARVIS - Personal AI Assistant
**Last Updated:** 2026-05-07

## Security Issues

### 🔴 Critical: Hardcoded Secrets in Source Code
**Location:** `jarvis_assistant.py` lines 42-47

**Issue:**
```python
AUTH_TOKEN = 'sk-9bbd05320a0d5052-89a981-a336bbbc'
WEATHER_API_KEY = '2cd10ba382484cd38a6165533260605'
```

**Impact:**
- API keys exposed in version control
- Anyone with repo access can abuse APIs
- Keys visible in git history

**Recommendation:**
- Move to environment variables: `os.getenv('OMNIROUTE_TOKEN')`
- Use `.env` file with `python-dotenv`
- Rotate exposed keys immediately

### 🔴 Critical: OAuth Credentials Not Gitignored
**Location:** `.gitignore` excludes `token.json` but NOT `credentials.json`

**Issue:**
- `credentials.json` contains OAuth2 client secrets
- Currently tracked in git
- Exposes Google Calendar API credentials

**Recommendation:**
- Add `credentials.json` to `.gitignore`
- Remove from git history
- Regenerate OAuth2 credentials

### 🟡 Medium: No Input Validation
**Location:** Tool parameter parsing (lines 678-761)

**Issue:**
- No validation of extracted paths, dates
- Potential path traversal: `PATH: ../../../../etc/passwd`
- No sanitization of file names

**Recommendation:**
- Validate file paths (check for `..`)
- Validate date formats
- Sanitize file names

### 🟡 Medium: No Rate Limiting
**Location:** API calls

**Issue:**
- No throttling on external APIs
- Could exhaust API quotas

**Recommendation:**
- Implement request caching
- Add rate limiting per session
- Handle 429 responses

## Technical Debt

### 🔴 Critical: No Error Recovery
**Location:** Throughout application

**Issue:**
- OmniRoute failure → program unusable
- No graceful degradation
- No retry logic

**Recommendation:**
- Add retry with exponential backoff
- Graceful degradation
- User-friendly error messages

### 🟡 Medium: Unbounded Memory Growth
**Location:** `conversation_history` (line 477)

**Issue:**
- History grows indefinitely
- Memory leak in long sessions
- Slower API calls

**Recommendation:**
- Limit to last N messages (e.g., 50)
- Implement sliding window

### 🟡 Medium: Single-File Monolith
**Location:** `jarvis_assistant.py` (929 lines)

**Issue:**
- Hard to test
- No code reuse
- Difficult to maintain

**Recommendation:**
- Split into modules
- Create package structure

### 🟡 Medium: No Logging
**Location:** Entire application

**Issue:**
- Errors printed to console only
- No persistent logs
- Hard to debug

**Recommendation:**
- Add `logging` module
- Log to file
- Structured logging

## Performance Issues

### 🟡 Medium: Blocking API Calls
**Location:** All API calls

**Issue:**
- Synchronous requests block REPL
- Poor user experience

**Recommendation:**
- Use `asyncio`
- Show loading indicator

### 🟡 Medium: Redundant API Calls
**Location:** Context enrichment (lines 593-599)

**Issue:**
- Weather fetched on every message
- No caching

**Recommendation:**
- Cache weather for 10-15 minutes
- Cache calendar for 5 minutes

## Reliability Issues

### 🔴 Critical: No Health Checks
**Location:** Application startup

**Issue:**
- No verification OmniRoute is running
- No check for valid API keys

**Recommendation:**
- Startup health checks
- Ping OmniRoute endpoint
- Validate API keys

### 🟡 Medium: Fragile Tool Parsing
**Location:** `_process_tools()` (lines 686-755)

**Issue:**
- Regex-based parsing brittle
- AI format changes break parsing

**Recommendation:**
- Use structured format (JSON)
- Validate extracted parameters

### 🟡 Medium: No Timeout Handling
**Location:** Google Calendar API calls

**Issue:**
- No explicit timeout
- Can hang indefinitely

**Recommendation:**
- Add timeout parameter
- Show progress indicator

## Maintainability Issues

### 🟡 Medium: No Configuration Management
**Location:** Hardcoded constants (lines 41-53)

**Issue:**
- `config.json` exists but unused
- All settings hardcoded

**Recommendation:**
- Load from `config.json`
- Support environment overrides

### 🟡 Medium: No Version Management
**Location:** `VERSION = '2.0.0'` (line 41)

**Issue:**
- Version hardcoded
- No changelog

**Recommendation:**
- Use `__version__`
- Maintain `CHANGELOG.md`

## Scalability Concerns

### 🟡 Medium: Single-User Design
**Location:** Entire architecture

**Issue:**
- No user authentication
- No multi-user support
- Shared calendar

**Limitation:**
- Cannot scale to multiple users

## Data Integrity Issues

### 🟡 Medium: No Backup/Recovery
**Location:** `token.json`, documents

**Issue:**
- OAuth tokens lost if file deleted
- No disaster recovery

**Recommendation:**
- Backup `token.json`
- Document backup strategy

## Deployment Issues

### 🟡 Medium: No Dependency Pinning
**Location:** `requirements.txt`

**Issue:**
- Dependencies pinned (good)
- But no lock file
- Transitive dependencies not pinned

**Recommendation:**
- Use `pip freeze > requirements.lock`
- Or use `poetry` / `pipenv`

## Priority Summary

### 🔴 Critical (Fix Immediately)
1. Remove hardcoded API keys
2. Add `credentials.json` to `.gitignore`
3. Implement error recovery
4. Add startup health checks

### 🟡 Medium (Fix Soon)
1. Add input validation
2. Implement caching
3. Add logging
4. Fix memory growth
5. Improve tool parsing

### 🟢 Low (Nice to Have)
1. Refactor to multi-file
2. Add dependency injection
3. Add configuration loading
