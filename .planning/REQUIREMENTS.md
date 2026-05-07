# Requirements

**Project:** JARVIS - Personal AI Assistant
**Version:** 1.0
**Last Updated:** 2026-05-07

## Functional Requirements

### FR-1: Web Search Integration

**Priority:** High (v1)
**Owner:** SearchManager

#### FR-1.1: Automatic Search Trigger
- **Description:** AI automatically searches web when it lacks knowledge to answer user question
- **Acceptance Criteria:**
  - [ ] AI detects knowledge gap (e.g., current events, technical details beyond training)
  - [ ] AI calls `web_search` tool with refined query
  - [ ] Search executes without explicit user command
- **Example:** User asks "какие новости в Крыму сегодня?" → AI searches automatically

#### FR-1.2: Explicit Search Command
- **Description:** User can explicitly request web search
- **Acceptance Criteria:**
  - [ ] User says "найди информацию о X" → AI searches
  - [ ] User says "поищи в интернете X" → AI searches
  - [ ] AI confirms search execution ("Ищу информацию о X...")
- **Example:** "найди туториал по Python asyncio"

#### FR-1.3: Search Result Synthesis
- **Description:** AI synthesizes answer from multiple search results
- **Acceptance Criteria:**
  - [ ] Fetches top 5-10 results
  - [ ] Extracts relevant information
  - [ ] Provides coherent answer in Russian
  - [ ] Cites sources with URLs
- **Example Output:**
  ```
  Asyncio — это библиотека для асинхронного программирования в Python...
  
  Источники:
  - [Real Python: Async IO in Python](https://realpython.com/async-io-python/)
  - [Python Docs: asyncio](https://docs.python.org/3/library/asyncio.html)
  ```

#### FR-1.4: Search Result Caching
- **Description:** Cache search results to reduce API calls
- **Acceptance Criteria:**
  - [ ] Same query within 15 minutes returns cached results
  - [ ] Cache stores up to 100 recent queries
  - [ ] Cache invalidates after 15-30 minutes
- **Rationale:** Avoid rate limiting, improve response time

### FR-2: PC Control - Program Launching

**Priority:** Critical (v1)
**Owner:** PCControlManager

#### FR-2.1: Launch Common Programs
- **Description:** Launch programs by name or description
- **Acceptance Criteria:**
  - [ ] Supports 10+ common programs (Chrome, Firefox, VS Code, Word, Excel, PowerPoint, Notepad, Calculator, File Explorer, Command Prompt)
  - [ ] Recognizes Russian names ("Хром", "Ворд", "Калькулятор")
  - [ ] Returns success/failure status
  - [ ] Confirms execution ("Сэр, Chrome запущен")
- **Example:** "открой Chrome" → launches Chrome

#### FR-2.2: Program Whitelist
- **Description:** Only allow launching whitelisted programs
- **Acceptance Criteria:**
  - [ ] Maintains whitelist of allowed programs
  - [ ] Rejects requests for non-whitelisted programs
  - [ ] Provides helpful error ("Программа X не в белом списке")
- **Rationale:** Security (prevent arbitrary code execution)

#### FR-2.3: Path Resolution
- **Description:** Find program executable across different systems
- **Acceptance Criteria:**
  - [ ] Checks multiple common installation paths
  - [ ] Falls back to PATH environment variable
  - [ ] Handles 32-bit vs 64-bit Program Files
- **Example:** Chrome at `C:\Program Files\Google\Chrome\...` or `C:\Program Files (x86)\...`

### FR-3: PC Control - File/Folder Operations

**Priority:** High (v1)
**Owner:** PCControlManager

#### FR-3.1: Open Files
- **Description:** Open files by path or description
- **Acceptance Criteria:**
  - [ ] Accepts absolute paths ("D:\documents\report.docx")
  - [ ] Accepts relative paths (".\report.docx")
  - [ ] Opens with default application
  - [ ] Confirms execution ("Сэр, файл открыт")
- **Example:** "открой документ D:\report.docx"

#### FR-3.2: Open Folders
- **Description:** Open folders in File Explorer
- **Acceptance Criteria:**
  - [ ] Accepts absolute paths ("D:\downloads")
  - [ ] Accepts special folders ("Downloads", "Documents", "Desktop")
  - [ ] Opens in File Explorer
  - [ ] Confirms execution ("Сэр, папка открыта")
- **Example:** "открой папку Downloads"

#### FR-3.3: Path Validation
- **Description:** Validate paths before opening
- **Acceptance Criteria:**
  - [ ] Checks if file/folder exists
  - [ ] Provides helpful error if not found
  - [ ] Suggests alternatives if similar paths exist
- **Example:** "report.docx не найден. Возможно, вы имели в виду report_final.docx?"

### FR-4: PC Control - Window Management

**Priority:** High (v1)
**Owner:** PCControlManager

#### FR-4.1: Minimize/Maximize Windows
- **Description:** Control window state
- **Acceptance Criteria:**
  - [ ] "сверни окно" → minimizes active window
  - [ ] "разверни окно" → maximizes active window
  - [ ] "восстанови окно" → restores window to normal size
  - [ ] Confirms execution ("Сэр, окно свёрнуто")
- **Example:** "сверни Chrome"

#### FR-4.2: Switch Between Windows
- **Description:** Switch focus to specific window
- **Acceptance Criteria:**
  - [ ] "переключись на Chrome" → brings Chrome to foreground
  - [ ] Handles multiple windows of same program
  - [ ] Confirms execution ("Сэр, переключился на Chrome")
- **Example:** "переключись на VS Code"

#### FR-4.3: Close Windows
- **Description:** Close specific window or program
- **Acceptance Criteria:**
  - [ ] "закрой Chrome" → closes Chrome window
  - [ ] Handles unsaved changes gracefully
  - [ ] Confirms execution ("Сэр, Chrome закрыт")
- **Example:** "закрой калькулятор"

### FR-5: PC Control - Media Control

**Priority:** High (v1)
**Owner:** PCControlManager

#### FR-5.1: Playback Control
- **Description:** Control media playback (play/pause/stop/next/previous)
- **Acceptance Criteria:**
  - [ ] "пауза" → pauses current media
  - [ ] "играй" / "продолжи" → resumes playback
  - [ ] "следующий трек" → skips to next
  - [ ] "предыдущий трек" → goes to previous
  - [ ] Works with any media player (Spotify, YouTube, VLC, etc.)
  - [ ] Confirms execution ("Сэр, пауза")
- **Example:** "пауза" while listening to music

#### FR-5.2: Volume Control
- **Description:** Adjust system volume
- **Acceptance Criteria:**
  - [ ] "громкость 50%" → sets volume to 50%
  - [ ] "громче" → increases volume by 10%
  - [ ] "тише" → decreases volume by 10%
  - [ ] "выключи звук" → mutes audio
  - [ ] "включи звук" → unmutes audio
  - [ ] Confirms execution ("Сэр, громкость 50%")
- **Example:** "громкость 30%"

### FR-6: PC Control - System Commands

**Priority:** Medium (v1)
**Owner:** PCControlManager

#### FR-6.1: Shutdown/Restart
- **Description:** Shutdown or restart computer
- **Acceptance Criteria:**
  - [ ] "выключи компьютер" → shuts down immediately (after confirmation)
  - [ ] "выключи компьютер через 10 минут" → schedules shutdown
  - [ ] "перезагрузи компьютер" → restarts (after confirmation)
  - [ ] **MUST** ask for confirmation before executing
  - [ ] Allows cancellation
  - [ ] Confirms execution ("Сэр, компьютер выключится через 10 минут")
- **Example:** "выключи компьютер через 5 минут"

#### FR-6.2: Lock Screen
- **Description:** Lock Windows session
- **Acceptance Criteria:**
  - [ ] "заблокируй экран" → locks screen
  - [ ] No confirmation needed (non-destructive)
  - [ ] Confirms execution ("Сэр, экран заблокирован")
- **Example:** "заблокируй компьютер"

### FR-7: Existing Features (Must Preserve)

**Priority:** Critical (v1)

#### FR-7.1: Office Document Generation
- **Description:** Create Word, Excel, PowerPoint documents
- **Acceptance Criteria:**
  - [ ] All existing Office features continue to work
  - [ ] No regressions in document generation
  - [ ] Same API for OfficeManager
- **Status:** ✓ Already implemented, must not break

#### FR-7.2: Google Calendar Integration
- **Description:** CRUD operations on Google Calendar
- **Acceptance Criteria:**
  - [ ] All existing Calendar features continue to work
  - [ ] Voice confirmations still work ("Сэр, событие создано")
  - [ ] Same API for CalendarManager
- **Status:** ✓ Already implemented, must not break

#### FR-7.3: Weather Information
- **Description:** Current weather, forecasts, hourly data for Simferopol
- **Acceptance Criteria:**
  - [ ] All existing Weather features continue to work
  - [ ] Intelligent context enrichment still works
  - [ ] Same API for WeatherManager
- **Status:** ✓ Already implemented, must not break

#### FR-7.4: Conversational AI
- **Description:** Natural language dialogue with Claude via OmniRoute
- **Acceptance Criteria:**
  - [ ] Conversation history preserved
  - [ ] Context retention across session
  - [ ] Russian language support
- **Status:** ✓ Already implemented, must not break

## Non-Functional Requirements

### NFR-1: Security

**Priority:** Critical (v1)

#### NFR-1.1: Secret Management
- **Description:** No hardcoded secrets in source code
- **Acceptance Criteria:**
  - [ ] All API keys moved to .env file
  - [ ] .env added to .gitignore
  - [ ] .env.example provided as template
  - [ ] credentials.json added to .gitignore
  - [ ] Exposed keys rotated (OmniRoute, WeatherAPI)
- **Deadline:** Before any new commits

#### NFR-1.2: Command Injection Prevention
- **Description:** Prevent arbitrary code execution
- **Acceptance Criteria:**
  - [ ] Program whitelist enforced
  - [ ] No `shell=True` in subprocess calls
  - [ ] All user inputs validated
  - [ ] Path traversal attacks prevented
- **Test:** Try "открой chrome; rm -rf /" → should reject

#### NFR-1.3: Destructive Action Confirmation
- **Description:** Require confirmation for dangerous operations
- **Acceptance Criteria:**
  - [ ] Shutdown/restart require confirmation
  - [ ] File deletion requires confirmation (if added)
  - [ ] User can cancel before execution
- **Test:** "выключи компьютер" → asks "Вы уверены? (да/нет)"

### NFR-2: Performance

**Priority:** High (v1)

#### NFR-2.1: Response Time - PC Control
- **Description:** Fast execution of PC control commands
- **Acceptance Criteria:**
  - [ ] Program launch: <2s from command to execution
  - [ ] Window management: <1s
  - [ ] Media control: <500ms
  - [ ] Volume control: <500ms
- **Measurement:** Time from user input to confirmation message

#### NFR-2.2: Response Time - Web Search
- **Description:** Reasonable search response time
- **Acceptance Criteria:**
  - [ ] Search query: <5s from command to results
  - [ ] Cached results: <1s
- **Measurement:** Time from search trigger to synthesized answer

#### NFR-2.3: Memory Usage
- **Description:** Bounded memory consumption
- **Acceptance Criteria:**
  - [ ] Conversation history limited to 50 messages
  - [ ] Search cache limited to 100 queries
  - [ ] No memory leaks (stable over 1000+ interactions)
- **Test:** Run 1000 commands, check memory usage

### NFR-3: Reliability

**Priority:** High (v1)

#### NFR-3.1: Error Recovery
- **Description:** Graceful handling of API failures
- **Acceptance Criteria:**
  - [ ] OmniRoute failure: retry 3x with exponential backoff
  - [ ] Search API failure: fallback to cached results or error message
  - [ ] Calendar API failure: retry 3x, then error message
  - [ ] Weather API failure: use cached data if available
- **Test:** Disconnect network, verify graceful degradation

#### NFR-3.2: Logging
- **Description:** Structured logging for debugging
- **Acceptance Criteria:**
  - [ ] All tool executions logged (INFO level)
  - [ ] All errors logged with stack traces (ERROR level)
  - [ ] Logs written to file (jarvis.log)
  - [ ] Log rotation (max 10MB per file, keep 5 files)
- **Format:** `2026-05-07 21:24:00 INFO [PCControlManager] Launched program: chrome`

#### NFR-3.3: Uptime
- **Description:** Jarvis should not crash
- **Acceptance Criteria:**
  - [ ] Handles exceptions without crashing
  - [ ] Recovers from transient failures
  - [ ] Can run for hours without restart
- **Test:** Run for 24 hours, verify no crashes

### NFR-4: Testability

**Priority:** High (v1)

#### NFR-4.1: Unit Test Coverage
- **Description:** Automated tests for new code
- **Acceptance Criteria:**
  - [ ] SearchManager: 80%+ coverage
  - [ ] PCControlManager: 80%+ coverage
  - [ ] All managers have unit tests
  - [ ] Tests use mocks (no real API calls)
- **Framework:** pytest

#### NFR-4.2: Test Fixtures
- **Description:** Reusable test data and mocks
- **Acceptance Criteria:**
  - [ ] Mock OmniRoute API responses
  - [ ] Mock search API responses
  - [ ] Mock subprocess calls
  - [ ] Mock pywinauto window objects
- **Location:** tests/conftest.py

#### NFR-4.3: CI/CD (Future)
- **Description:** Automated test execution
- **Acceptance Criteria:**
  - [ ] Tests run on every commit (GitHub Actions)
  - [ ] Failing tests block merge
- **Status:** Out of scope for v1, plan for v2

### NFR-5: Maintainability

**Priority:** Medium (v1, High for v2)

#### NFR-5.1: Code Structure
- **Description:** Modular, maintainable codebase
- **Acceptance Criteria (v1):**
  - [ ] SearchManager and PCControlManager as separate classes
  - [ ] Clear separation of concerns
  - [ ] Type hints for all public methods
- **Acceptance Criteria (v2):**
  - [ ] Modular directory structure (core/, managers/, integrations/)
  - [ ] Dependency injection
  - [ ] Manager registration pattern
- **Status:** v1 = add to monolith, v2 = refactor to modules

#### NFR-5.2: Documentation
- **Description:** Code is documented and understandable
- **Acceptance Criteria:**
  - [ ] README.md updated with new features
  - [ ] Docstrings for all public methods
  - [ ] Comments for non-obvious logic only
- **Example:** "# Whitelist prevents command injection (see PITFALLS.md)"

#### NFR-5.3: Configuration
- **Description:** Easy to configure without code changes
- **Acceptance Criteria:**
  - [ ] .env for secrets
  - [ ] config.json for settings (optional)
  - [ ] Program whitelist in config (not hardcoded)
- **Example:** `ALLOWED_PROGRAMS=chrome,firefox,vscode` in .env

### NFR-6: Usability

**Priority:** High (v1)

#### NFR-6.1: Feedback
- **Description:** User always knows what happened
- **Acceptance Criteria:**
  - [ ] Success: "Сэр, [action] выполнено"
  - [ ] Failure: "Не удалось [action]: [reason]"
  - [ ] In-progress: "Выполняю [action]..." (for slow operations)
- **Example:** "Сэр, Chrome запущен" or "Не удалось открыть Chrome: программа не найдена"

#### NFR-6.2: Error Messages
- **Description:** Helpful, actionable error messages in Russian
- **Acceptance Criteria:**
  - [ ] Explain what went wrong
  - [ ] Suggest how to fix (if possible)
  - [ ] No technical jargon
- **Example:** "Программа 'chrome' не найдена. Проверьте, что Chrome установлен."

#### NFR-6.3: Natural Language Understanding
- **Description:** Flexible command syntax
- **Acceptance Criteria:**
  - [ ] "открой Chrome" = "запусти Chrome" = "включи Chrome"
  - [ ] "громкость 50" = "громкость 50%" = "установи громкость 50"
  - [ ] Handles typos and variations
- **Test:** Try 5 different phrasings for same command, all should work

## Out of Scope (v1)

### Deferred to v2+
- Voice interface (speech-to-text, text-to-speech)
- Telegram bot integration
- Web UI interface
- Advanced PC control (UI element interaction, screen understanding)
- Multi-user support
- Mobile app
- Proactive assistance (scheduled reminders, habit learning)

### Explicitly Not Planned
- Modifying system settings (registry, firewall, etc.)
- Network operations (port scanning, packet sniffing)
- Cryptocurrency mining
- Malware/exploit development

## Acceptance Criteria Summary

**v1 is complete when:**
- [ ] All FR-1 through FR-7 implemented and tested
- [ ] All NFR-1 (Security) requirements met
- [ ] NFR-2 (Performance) targets achieved
- [ ] NFR-3 (Reliability) logging and error recovery working
- [ ] NFR-4 (Testability) 80%+ coverage for new code
- [ ] No regressions in existing features
- [ ] User can use Jarvis daily for PC control and search
- [ ] All exposed secrets rotated and moved to .env

**Success metrics:**
- User uses Jarvis 10+ times per day
- User prefers Jarvis over manual program launching
- Zero security incidents
- <5% error rate on PC control commands
- <10% error rate on search queries
