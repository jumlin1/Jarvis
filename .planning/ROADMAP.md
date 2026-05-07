# Roadmap

**Project:** JARVIS - Personal AI Assistant
**Version:** 1.0
**Last Updated:** 2026-05-07

## Overview

**Goal:** Add web search and PC control to Jarvis while maintaining existing features.

**Strategy:** Incremental delivery in 4 phases, security first, features second, refactoring last.

**Timeline:** 4-7 days for v1 completion

## Phase 0: Security Fixes (URGENT)

**Duration:** 1-2 hours
**Status:** Not started
**Blocking:** All other phases

### Objectives
- Eliminate exposed secrets from git history
- Prevent future secret leaks
- Establish secure configuration pattern

### Tasks
- [ ] Create .env file with all secrets
- [ ] Create .env.example template
- [ ] Update jarvis_assistant.py to load from .env
- [ ] Add .env to .gitignore
- [ ] Add credentials.json to .gitignore
- [ ] Commit .gitignore changes
- [ ] Rotate exposed API keys:
  - [ ] OmniRoute token (sk-9bbd05320a0d5052-89a981-a336bbbc)
  - [ ] WeatherAPI key (2cd10ba382484cd38a6165533260605)
- [ ] Verify no secrets in git log
- [ ] Test Jarvis still works with .env

### Deliverables
- `.env` file (not committed)
- `.env.example` file (committed)
- Updated `.gitignore`
- Updated `jarvis_assistant.py` (loads from .env)
- Rotated API keys

### Success Criteria
- [ ] No hardcoded secrets in source code
- [ ] Jarvis runs successfully with .env configuration
- [ ] All exposed keys rotated and working

### Dependencies
- None (blocks everything else)

---

## Phase 1: Web Search Integration

**Duration:** 1-2 days
**Status:** Not started
**Depends on:** Phase 0

### Objectives
- Add web search capability
- Enable AI to find information beyond training data
- Provide source attribution

### Tasks

#### 1.1: Setup Dependencies
- [ ] Add `duckduckgo-search>=4.0.0` to requirements.txt
- [ ] Add `beautifulsoup4>=4.12.0` to requirements.txt
- [ ] Install dependencies: `pip install -r requirements.txt`
- [ ] Test duckduckgo-search import

#### 1.2: Implement SearchManager
- [ ] Create SearchManager class in jarvis_assistant.py
- [ ] Implement `search(query: str, max_results: int = 5)` method
- [ ] Implement result parsing (title, snippet, URL)
- [ ] Implement caching (15-min TTL, 100 query limit)
- [ ] Add error handling (rate limits, network failures)
- [ ] Add logging (INFO for searches, ERROR for failures)

#### 1.3: Integrate with AI
- [ ] Update SYSTEM_PROMPT to include web_search tool
- [ ] Add tool call parsing for web_search
- [ ] Add SearchManager to JarvisAssistant
- [ ] Implement tool execution routing
- [ ] Format search results for AI consumption
- [ ] Test automatic search trigger
- [ ] Test explicit search command

#### 1.4: Testing
- [ ] Write unit tests for SearchManager
- [ ] Mock duckduckgo-search API
- [ ] Test caching behavior
- [ ] Test error handling (rate limits, network failures)
- [ ] Test integration with AI (end-to-end)

#### 1.5: Documentation
- [ ] Update README.md with search feature
- [ ] Add search examples to README
- [ ] Document search limitations (rate limits, result quality)

### Deliverables
- SearchManager class (100-150 LOC)
- Unit tests (50-80 LOC)
- Updated SYSTEM_PROMPT
- Updated README.md

### Success Criteria
- [ ] AI automatically searches when needed
- [ ] User can explicitly request search
- [ ] Search results include sources (URLs)
- [ ] Caching reduces API calls
- [ ] 80%+ test coverage for SearchManager
- [ ] No regressions in existing features

### Risks
- Rate limiting from DuckDuckGo (mitigation: caching, exponential backoff)
- Low-quality results (mitigation: fetch 10 results, let AI filter)
- Network failures (mitigation: retry logic, graceful error messages)

---

## Phase 2: PC Control - Basics

**Duration:** 2-3 days
**Status:** Not started
**Depends on:** Phase 1

### Objectives
- Enable program launching
- Enable file/folder opening
- Enable basic window management
- Establish security patterns (whitelist, validation)

### Tasks

#### 2.1: Setup Dependencies
- [ ] Add `pyautogui>=0.9.54` to requirements.txt
- [ ] Add `pywinauto>=0.6.8` to requirements.txt
- [ ] Add `pywin32>=306` to requirements.txt
- [ ] Install dependencies: `pip install -r requirements.txt`
- [ ] Test imports (pyautogui, pywinauto, win32api)

#### 2.2: Implement PCControlManager - Program Launching
- [ ] Create PCControlManager class in jarvis_assistant.py
- [ ] Define program whitelist (10-15 common programs)
- [ ] Implement `launch_program(name: str)` method
- [ ] Implement path resolution (multiple common paths + PATH)
- [ ] Add Russian name mapping ("Хром" → "chrome")
- [ ] Add error handling (program not found, not in whitelist)
- [ ] Add logging (INFO for launches, ERROR for failures)
- [ ] Add confirmation messages ("Сэр, Chrome запущен")

#### 2.3: Implement PCControlManager - File/Folder Operations
- [ ] Implement `open_file(path: str)` method
- [ ] Implement `open_folder(path: str)` method
- [ ] Add path validation (exists check, security check)
- [ ] Add special folder mapping ("Downloads" → actual path)
- [ ] Add error handling (file not found, access denied)
- [ ] Add confirmation messages ("Сэр, файл открыт")

#### 2.4: Implement PCControlManager - Window Management
- [ ] Implement `minimize_window(program: str)` method
- [ ] Implement `maximize_window(program: str)` method
- [ ] Implement `close_window(program: str)` method
- [ ] Implement `switch_to_window(program: str)` method
- [ ] Use pywinauto for window enumeration and control
- [ ] Add error handling (window not found, multiple windows)
- [ ] Add confirmation messages ("Сэр, окно свёрнуто")

#### 2.5: Integrate with AI
- [ ] Update SYSTEM_PROMPT to include PC control tools
- [ ] Add tool call parsing for PC control commands
- [ ] Add PCControlManager to JarvisAssistant
- [ ] Implement tool execution routing
- [ ] Test program launching via AI
- [ ] Test file/folder opening via AI
- [ ] Test window management via AI

#### 2.6: Testing
- [ ] Write unit tests for PCControlManager
- [ ] Mock subprocess calls
- [ ] Mock pywinauto window objects
- [ ] Test whitelist enforcement
- [ ] Test path validation
- [ ] Test error handling
- [ ] Test integration with AI (end-to-end)

#### 2.7: Documentation
- [ ] Update README.md with PC control features
- [ ] Add PC control examples to README
- [ ] Document security model (whitelist, validation)
- [ ] Document supported programs

### Deliverables
- PCControlManager class (150-200 LOC)
- Unit tests (80-120 LOC)
- Updated SYSTEM_PROMPT
- Updated README.md

### Success Criteria
- [ ] Can launch 10+ programs by name
- [ ] Can open files/folders by path
- [ ] Can manage windows (minimize, maximize, close, switch)
- [ ] Whitelist prevents unauthorized program execution
- [ ] 80%+ test coverage for PCControlManager
- [ ] <2s response time for program launches
- [ ] No regressions in existing features

### Risks
- Path resolution fails on different systems (mitigation: multiple fallback paths)
- pywinauto learning curve (mitigation: start simple, iterate)
- Security vulnerabilities (mitigation: strict whitelist, input validation)

---

## Phase 3: PC Control - Advanced

**Duration:** 1-2 days
**Status:** Not started
**Depends on:** Phase 2

### Objectives
- Add media control (play/pause, volume)
- Add system commands (shutdown, restart, lock)
- Implement confirmation for destructive actions

### Tasks

#### 3.1: Setup Dependencies
- [ ] Add `keyboard>=0.13.5` to requirements.txt
- [ ] Add `pycaw>=20240210` to requirements.txt
- [ ] Install dependencies: `pip install -r requirements.txt`
- [ ] Test imports (keyboard, pycaw)

#### 3.2: Implement Media Control
- [ ] Implement `play_pause()` method (keyboard media key)
- [ ] Implement `next_track()` method
- [ ] Implement `previous_track()` method
- [ ] Implement `stop()` method
- [ ] Add confirmation messages ("Сэр, пауза")

#### 3.3: Implement Volume Control
- [ ] Implement `set_volume(level: int)` method (pycaw)
- [ ] Implement `volume_up()` method (+10%)
- [ ] Implement `volume_down()` method (-10%)
- [ ] Implement `mute()` method
- [ ] Implement `unmute()` method
- [ ] Add confirmation messages ("Сэр, громкость 50%")

#### 3.4: Implement System Commands
- [ ] Implement `shutdown(delay_minutes: int = 0)` method
- [ ] Implement `restart(delay_minutes: int = 0)` method
- [ ] Implement `lock_screen()` method
- [ ] Add confirmation prompt for shutdown/restart
- [ ] Add cancellation support
- [ ] Add confirmation messages ("Сэр, компьютер выключится через 10 минут")

#### 3.5: Integrate with AI
- [ ] Update SYSTEM_PROMPT to include media/system tools
- [ ] Add tool call parsing for media/system commands
- [ ] Implement confirmation flow for destructive actions
- [ ] Test media control via AI
- [ ] Test volume control via AI
- [ ] Test system commands via AI

#### 3.6: Testing
- [ ] Write unit tests for media control
- [ ] Write unit tests for volume control
- [ ] Write unit tests for system commands
- [ ] Mock keyboard/pycaw/win32api calls
- [ ] Test confirmation flow
- [ ] Test cancellation
- [ ] Test integration with AI (end-to-end)

#### 3.7: Documentation
- [ ] Update README.md with media/system features
- [ ] Add media control examples
- [ ] Add system command examples
- [ ] Document confirmation requirements

### Deliverables
- Media control methods (50-80 LOC)
- Volume control methods (50-80 LOC)
- System command methods (40-60 LOC)
- Unit tests (60-100 LOC)
- Updated SYSTEM_PROMPT
- Updated README.md

### Success Criteria
- [ ] Can control media playback (play/pause/next/prev)
- [ ] Can control volume (set/up/down/mute)
- [ ] Can execute system commands (shutdown/restart/lock)
- [ ] Destructive actions require confirmation
- [ ] 80%+ test coverage for new methods
- [ ] <500ms response time for media/volume control
- [ ] No regressions in existing features

### Risks
- pycaw complexity (mitigation: start with simple volume control)
- Admin rights required for keyboard hooks (mitigation: use simulation, not hooks)
- Accidental shutdowns (mitigation: mandatory confirmation)

---

## Phase 4: Testing & Polish

**Duration:** 1 day
**Status:** Not started
**Depends on:** Phase 3

### Objectives
- Achieve 80%+ test coverage
- Fix bugs discovered during testing
- Improve error messages and UX
- Finalize documentation

### Tasks

#### 4.1: Test Coverage
- [ ] Run pytest with coverage report
- [ ] Identify untested code paths
- [ ] Write additional tests to reach 80%+
- [ ] Fix failing tests
- [ ] Verify all tests pass

#### 4.2: Integration Testing
- [ ] Test all features end-to-end
- [ ] Test error scenarios (network failures, missing programs, etc.)
- [ ] Test edge cases (empty queries, invalid paths, etc.)
- [ ] Test performance (response times, memory usage)
- [ ] Test existing features (Office, Calendar, Weather)

#### 4.3: Bug Fixes
- [ ] Fix bugs discovered during testing
- [ ] Improve error messages
- [ ] Improve confirmation messages
- [ ] Optimize slow operations

#### 4.4: Documentation
- [ ] Finalize README.md
- [ ] Add troubleshooting section
- [ ] Add FAQ section
- [ ] Update version to v1.0.0
- [ ] Write CHANGELOG.md

#### 4.5: Code Review
- [ ] Review all new code for security issues
- [ ] Review all new code for performance issues
- [ ] Review all new code for maintainability
- [ ] Refactor if needed (but don't over-engineer)

### Deliverables
- 80%+ test coverage
- All tests passing
- Finalized README.md
- CHANGELOG.md
- Bug-free v1.0.0

### Success Criteria
- [ ] 80%+ test coverage for all new code
- [ ] All tests pass
- [ ] No known bugs
- [ ] Documentation complete
- [ ] User can use all v1 features successfully

---

## Post-v1: Refactoring (Optional)

**Duration:** 2-3 days
**Status:** Not planned for v1
**Depends on:** Phase 4

### Objectives
- Refactor monolithic jarvis_assistant.py into modular structure
- Improve maintainability and testability
- Prepare for v2 features (Telegram, voice, web UI)

### Tasks
- [ ] Create directory structure (core/, managers/, integrations/, utils/, tests/)
- [ ] Extract managers to separate modules
- [ ] Extract integrations to separate modules
- [ ] Implement manager registration pattern
- [ ] Remove context enrichment (rely on tool calls)
- [ ] Add dependency injection
- [ ] Update tests for new structure
- [ ] Verify all features still work

### Deliverables
- Modular codebase structure
- Improved architecture
- Same functionality, better code

### Success Criteria
- [ ] All features work identically
- [ ] Code is more maintainable
- [ ] Tests are easier to write
- [ ] Ready for v2 development

---

## Timeline Summary

| Phase | Duration | Start | End | Status |
|-------|----------|-------|-----|--------|
| Phase 0: Security | 1-2 hours | Day 1 | Day 1 | Not started |
| Phase 1: Search | 1-2 days | Day 1 | Day 2-3 | Not started |
| Phase 2: PC Control Basics | 2-3 days | Day 3 | Day 5-6 | Not started |
| Phase 3: PC Control Advanced | 1-2 days | Day 6 | Day 7-8 | Not started |
| Phase 4: Testing & Polish | 1 day | Day 8 | Day 8 | Not started |
| **Total v1** | **5-8 days** | **Day 1** | **Day 8** | **Not started** |
| Post-v1: Refactoring | 2-3 days | TBD | TBD | Optional |

**Estimated completion:** 2026-05-15 (assuming 1 week of work)

---

## Risk Management

### High-Risk Items
1. **Security vulnerabilities** (Phase 0, 2, 3)
   - Mitigation: Strict whitelist, input validation, confirmation for destructive actions
   - Contingency: Security review before each phase completion

2. **API rate limiting** (Phase 1)
   - Mitigation: Caching, exponential backoff, fallback to alternative APIs
   - Contingency: Reduce search frequency, increase cache TTL

3. **Breaking existing features** (All phases)
   - Mitigation: Comprehensive testing, no changes to existing manager APIs
   - Contingency: Git revert, fix bugs before proceeding

### Medium-Risk Items
1. **pywinauto learning curve** (Phase 2)
   - Mitigation: Start simple, iterate, use examples from docs
   - Contingency: Fallback to simpler pyautogui for basic operations

2. **Performance issues** (Phase 2, 3)
   - Mitigation: Async operations, profiling, optimization
   - Contingency: Accept slower response times, optimize in post-v1

3. **Test coverage gaps** (Phase 4)
   - Mitigation: Write tests alongside implementation, not after
   - Contingency: Accept <80% coverage for v1, improve in post-v1

---

## Success Metrics

### Functional Metrics
- [ ] All FR-1 through FR-7 implemented
- [ ] All NFR-1 (Security) requirements met
- [ ] 80%+ test coverage for new code
- [ ] Zero regressions in existing features

### Performance Metrics
- [ ] <2s response time for PC control
- [ ] <5s response time for web search
- [ ] <500ms response time for media control
- [ ] Stable memory usage over 1000+ interactions

### User Satisfaction Metrics
- [ ] User uses Jarvis 10+ times per day
- [ ] User prefers Jarvis over manual program launching
- [ ] User trusts Jarvis with system commands
- [ ] Zero security incidents

---

## Next Steps

1. **Review roadmap with user** (get approval)
2. **Start Phase 0** (security fixes - URGENT)
3. **Proceed through phases sequentially**
4. **Test thoroughly after each phase**
5. **Celebrate v1 completion!**

---

*Last updated: 2026-05-07 21:25*
