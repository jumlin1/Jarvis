# Research Summary: Web Search & PC Control for Jarvis

**Date:** 2026-05-07
**Focus:** Synthesized findings for requirements definition

## Key Findings

### 1. Technology Stack Recommendations

**Web Search:**
- **Primary:** `duckduckgo-search` (free, no API key, privacy-focused)
- **Fallback:** Google Custom Search API (100 free queries/day, then paid)
- **Avoid:** Direct scraping (legal issues, fragile)

**PC Control:**
- **Program launching:** `subprocess` (built-in, simple)
- **Window management:** `pywinauto` (robust, Windows-native)
- **Media control:** `keyboard` (simulate media keys)
- **Volume control:** `pycaw` (Windows Core Audio API)
- **System operations:** `pywin32` (shutdown, restart)

**Total new dependencies:** 7 packages
**Estimated LOC for v1:** 270-480 lines

### 2. Architecture Strategy

**Migration path:**
1. **Phase 1 (v1):** Add features to monolith (quick win, 1-2 days)
2. **Phase 2 (post-v1):** Refactor to modules (2-3 days)
3. **Phase 3 (polish):** Improve architecture (1-2 days)

**Rationale:** Don't block features on perfect architecture. Get it working first, refactor later.

**Target structure:**
```
jarvis/
├── core/ (assistant, conversation, config)
├── managers/ (office, weather, calendar, search, pc_control)
├── integrations/ (omniroute, weatherapi, google_calendar, duckduckgo)
├── utils/ (logger, errors)
└── tests/
```

### 3. Feature Prioritization

**Critical path (blocks core value):**
1. Program launching ("открой Chrome")
2. File/folder opening ("открой папку Downloads")
3. Window management ("сверни окно")
4. Media control ("пауза", "громкость 50%")

**High value (extends usefulness):**
5. Web search ("найди информацию о Python asyncio")
6. System commands ("выключи компьютер через 10 минут")

**Medium value (quality of life):**
7. Search result analysis (summarize top 3 results)
8. Command history ("повтори последнюю команду")

### 4. Critical Risks

**Security (URGENT):**
- Hardcoded API keys in source → Move to .env, rotate keys
- credentials.json not in .gitignore → Add immediately
- Command injection risk → Whitelist programs, validate inputs

**Reliability:**
- No error recovery → Add retry logic with exponential backoff
- No logging → Add structured logging for debugging
- Unbounded memory growth → Limit conversation history to 50 messages

**Maintainability:**
- Monolithic code → Refactor to modules (post-v1)
- No tests → Add pytest with mocks (v1)
- Tight coupling → Use manager registration pattern (post-v1)

### 5. User Experience Requirements

**Feedback:**
- Always confirm tool execution ("Сэр, Chrome запущен")
- Show errors in Russian ("Не удалось открыть программу")
- Provide alternatives on failure ("Chrome не найден. Попробовать Firefox?")

**Safety:**
- Confirm destructive actions (shutdown, delete)
- Whitelist allowed programs
- Log all PC control actions

**Performance:**
- <2s response time for PC control
- <5s response time for web search
- Async operations for long tasks

## Requirements Implications

### Must-Have for v1

**Functional:**
- [ ] Web search with DuckDuckGo (automatic + on-command)
- [ ] Launch 10+ common programs (Chrome, VS Code, Word, etc.)
- [ ] Open files/folders by path
- [ ] Window management (minimize, maximize, switch)
- [ ] Media control (play/pause, next/prev, volume)
- [ ] System commands (shutdown, restart) with confirmation

**Non-functional:**
- [ ] Move API keys to .env file
- [ ] Add credentials.json to .gitignore
- [ ] Rotate exposed API keys
- [ ] Add pytest testing framework
- [ ] Unit tests for SearchManager and PCControlManager
- [ ] Structured logging (Python logging module)
- [ ] Error recovery with retry logic

**Out of Scope for v1:**
- Modular refactoring (post-v1)
- Voice interface (v2)
- Telegram bot (v2)
- Web UI (v2+)
- Advanced PC control (UI element interaction, screen understanding)

### Success Metrics

**Functional:**
- Can launch 10+ programs by name
- Can search web and cite sources
- Can control media playback
- Can execute system commands safely

**Non-functional:**
- Zero exposed secrets in git
- 80%+ test coverage for new code
- <2s response time for PC control
- <5s response time for web search

**User satisfaction:**
- User uses Jarvis daily for PC control
- User prefers Jarvis over manual program launching
- User trusts Jarvis with system commands

## Next Steps

1. **Define detailed requirements** (REQUIREMENTS.md)
   - Functional requirements per feature
   - Non-functional requirements (security, performance, testing)
   - Acceptance criteria

2. **Create roadmap** (ROADMAP.md)
   - Phase 1: Security fixes + web search
   - Phase 2: PC control basics
   - Phase 3: Advanced PC control + polish
   - Phase 4: Testing + documentation

3. **Begin implementation**
   - Start with security fixes (move keys to .env)
   - Add SearchManager to monolith
   - Add PCControlManager to monolith
   - Write tests as you go

## Open Questions

1. **Search caching:** How long to cache results? (Recommendation: 15-30 min)
2. **Program whitelist:** Which programs to allow? (Recommendation: start with 10-15 common ones, expand based on usage)
3. **Confirmation UX:** How to confirm destructive actions? (Recommendation: "Вы уверены? (да/нет)")
4. **Logging level:** How verbose? (Recommendation: INFO for tool executions, ERROR for failures)
5. **Test coverage target:** What percentage? (Recommendation: 80%+ for new code)

## References

- FEATURES.md: Feature analysis and prioritization
- STACK.md: Technology stack research
- ARCHITECTURE.md: Integration patterns and migration strategy
- PITFALLS.md: Common mistakes and how to avoid them
