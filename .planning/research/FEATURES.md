# Feature Research: AI Assistants with PC Control

**Focus:** Table stakes vs differentiators for AI assistants

**Last Updated:** 2026-05-07

## Market Landscape

### Existing AI Assistants with PC Control

**Claude Computer Use (Anthropic, 2024):**
- Screen capture + coordinate-based control
- Runs in sandboxed Docker environment
- API-based, not end-user product
- Focus: automation, testing, research

**OpenClaw (hypothetical reference):**
- Mentioned by user as inspiration
- Likely: screen understanding + action execution

**Windows Copilot (Microsoft, 2023+):**
- Native Windows 11 integration
- Limited to specific apps and settings
- No arbitrary program control
- Focus: productivity, settings, search

**Siri/Google Assistant/Alexa:**
- Voice-first, limited PC control
- Predefined commands only
- No arbitrary program launching
- Focus: smart home, media, web queries

**AutoGPT/BabyAGI (2023):**
- Autonomous task execution
- File system access, web browsing
- No GUI control
- Focus: research, coding, automation

## Table Stakes (Must-Have for v1)

### 1. Conversational AI
- ✓ Natural language understanding
- ✓ Context retention across session
- ✓ Multi-turn dialogue
- **Jarvis status:** ✓ Already implemented (OmniRoute + Claude)

### 2. Information Retrieval
- Web search integration
- Knowledge synthesis from multiple sources
- Source attribution
- **Jarvis status:** ⚠ Missing (v1 priority)

### 3. Basic PC Control
- Launch common programs (browser, editor, Office)
- Open files/folders
- Media playback control (play/pause, volume)
- **Jarvis status:** ⚠ Missing (v1 priority)

### 4. Calendar/Scheduling
- ✓ Create, view, modify events
- ✓ Natural language date parsing
- **Jarvis status:** ✓ Already implemented (Google Calendar)

### 5. Weather Information
- ✓ Current conditions
- ✓ Forecasts
- ✓ Location-specific
- **Jarvis status:** ✓ Already implemented (WeatherAPI)

## Differentiators (Nice-to-Have, v2+)

### 1. Voice Interface
- Speech-to-text (STT)
- Text-to-speech (TTS)
- Wake word detection
- **Jarvis status:** Out of scope for v1

### 2. Multi-Platform Access
- Telegram bot
- Web UI
- Mobile app
- **Jarvis status:** Telegram in v2, web UI in v2+

### 3. Advanced PC Control
- Window arrangement (tiling, snapping)
- Multi-monitor management
- Application state inspection
- UI element interaction (click buttons, fill forms)
- **Jarvis status:** Basic control in v1, advanced in v2+

### 4. Proactive Assistance
- Scheduled reminders
- Context-aware suggestions
- Habit learning
- **Jarvis status:** Out of scope for v1

### 5. Privacy/Security
- Local-first processing
- Encrypted storage
- No cloud dependency
- **Jarvis status:** Partial (local execution, but cloud AI)

## Feature Prioritization for Jarvis v1

### Critical Path (Blocks Core Value)
1. **Program launching** — "открой Chrome", "запусти VS Code"
2. **File/folder opening** — "открой папку Downloads", "открой документ.docx"
3. **Window management** — "сверни окно", "переключись на Chrome"
4. **Media control** — "пауза", "громкость 50%", "следующий трек"

### High Value (Extends Usefulness)
5. **Web search** — "найди информацию о Python asyncio"
6. **System commands** — "выключи компьютер через 10 минут"

### Medium Value (Quality of Life)
7. **Search result analysis** — summarize top 3 results
8. **Command history** — "повтори последнюю команду"

### Low Value (Can Wait)
9. **Screenshot analysis** — understand what's on screen
10. **Clipboard management** — "скопируй это", "вставь"

## User Expectations (Based on User Input)

**Explicit requests:**
- "помогать в пользовании пк и выполнять мои команды"
- "он мог работать с мои компьютером как openclaw"
- "управление мультимедиа, включать - выключать компьютер"

**Implied needs:**
- Hands-free operation (voice in v2)
- Quick access to information (web search)
- Automation of repetitive tasks

**Anti-patterns to avoid:**
- Requiring exact command syntax (should understand natural language)
- Slow response times (user expects instant action)
- Breaking existing features (Office, Calendar, Weather must keep working)

## Competitive Positioning

**Jarvis unique strengths:**
- Fully local execution (no cloud lock-in for PC control)
- Windows-native (not sandboxed)
- Extensible architecture (easy to add new managers)
- Russian language support (primary user preference)

**Jarvis gaps vs competitors:**
- No voice interface (yet)
- No screen understanding (yet)
- Single-user only (vs multi-tenant)
- Console-only (vs GUI)

**Strategic focus for v1:**
Nail the basics (search + PC control) before adding advanced features. User wants reliability over novelty.

## Success Metrics for v1

**Functional:**
- [ ] Can launch 10+ common programs by name
- [ ] Can open files/folders by path or description
- [ ] Can control media playback in any player
- [ ] Can search web and synthesize results
- [ ] Can execute system commands safely

**Non-functional:**
- [ ] <2s response time for PC control commands
- [ ] <5s response time for web search queries
- [ ] Zero data loss (existing features keep working)
- [ ] No security regressions (secrets in .env)

**User satisfaction:**
- [ ] User uses Jarvis daily for PC control
- [ ] User prefers Jarvis over manual program launching
- [ ] User trusts Jarvis with system commands
