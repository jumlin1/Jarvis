# Architecture Research: Integrating Search & PC Control

**Focus:** How new features fit into existing Jarvis architecture

**Last Updated:** 2026-05-07

## Current Architecture (Monolithic)

```
jarvis_assistant.py (929 lines)
├── JarvisAssistant (main orchestrator)
│   ├── conversation_history: List[Dict]
│   ├── office_manager: OfficeManager
│   ├── weather_manager: WeatherManager
│   └── calendar_manager: CalendarManager
├── OfficeManager (Word, Excel, PowerPoint generation)
├── WeatherManager (current, forecast, hourly)
├── CalendarManager (CRUD events via Google Calendar API)
└── REPL loop (user input → AI → tool execution → response)
```

**Data flow:**
1. User input → REPL
2. REPL → enrich context (weather, calendar)
3. REPL → send to AI (OmniRoute)
4. AI response → parse for tool calls
5. Tool calls → execute via managers
6. Results → append to conversation history
7. Loop

**Strengths:**
- Simple, single-file deployment
- Easy to understand
- Fast iteration

**Weaknesses:**
- God object (JarvisAssistant does everything)
- Hard to test (no mocks)
- Tight coupling (managers know about each other)
- No error recovery
- Unbounded memory growth

## Target Architecture (Modular)

```
jarvis/
├── core/
│   ├── __init__.py
│   ├── assistant.py          # JarvisAssistant (orchestrator)
│   ├── conversation.py       # ConversationManager (history, context)
│   └── config.py             # Config loading (.env, settings)
├── managers/
│   ├── __init__.py
│   ├── office.py             # OfficeManager (existing)
│   ├── weather.py            # WeatherManager (existing)
│   ├── calendar.py           # CalendarManager (existing)
│   ├── search.py             # SearchManager (NEW)
│   └── pc_control.py         # PCControlManager (NEW)
├── integrations/
│   ├── __init__.py
│   ├── omniroute.py          # OmniRoute API client
│   ├── weatherapi.py         # WeatherAPI client
│   ├── google_calendar.py    # Google Calendar API client
│   └── duckduckgo.py         # DuckDuckGo search client (NEW)
├── utils/
│   ├── __init__.py
│   ├── logger.py             # Logging setup
│   └── errors.py             # Custom exceptions
├── tests/
│   ├── __init__.py
│   ├── test_managers/
│   ├── test_integrations/
│   └── conftest.py           # pytest fixtures
├── .env                      # Secrets (API keys)
├── .env.example              # Template
├── requirements.txt
├── main.py                   # Entry point (REPL)
└── README.md
```

**Key changes:**
- Managers are independent modules (no cross-dependencies)
- Integrations handle external APIs (separation of concerns)
- Core handles orchestration and conversation state
- Utils provide shared functionality (logging, errors)
- Tests are first-class citizens

## Integration Patterns

### Pattern 1: Manager Registration (Recommended)

**Concept:** Managers register themselves with assistant, declare capabilities.

```python
# core/assistant.py
class JarvisAssistant:
    def __init__(self):
        self.managers = {}
        self.conversation = ConversationManager()
    
    def register_manager(self, name: str, manager):
        self.managers[name] = manager
    
    def execute_tool(self, tool_name: str, params: dict):
        for manager in self.managers.values():
            if manager.can_handle(tool_name):
                return manager.execute(tool_name, params)
        raise ToolNotFoundError(tool_name)

# managers/search.py
class SearchManager:
    def can_handle(self, tool_name: str) -> bool:
        return tool_name in ['web_search', 'search_web']
    
    def execute(self, tool_name: str, params: dict):
        if tool_name == 'web_search':
            return self.search(params['query'])

# main.py
assistant = JarvisAssistant()
assistant.register_manager('search', SearchManager())
assistant.register_manager('pc_control', PCControlManager())
# ... existing managers
```

**Pros:**
- Loose coupling (managers don't know about each other)
- Easy to add new managers (just register)
- Testable (mock managers)

**Cons:**
- More boilerplate
- Indirection (harder to trace execution)

### Pattern 2: Direct Manager Attributes (Current)

**Concept:** Assistant has direct attributes for each manager.

```python
class JarvisAssistant:
    def __init__(self):
        self.office_manager = OfficeManager()
        self.weather_manager = WeatherManager()
        self.calendar_manager = CalendarManager()
        self.search_manager = SearchManager()  # NEW
        self.pc_control_manager = PCControlManager()  # NEW
```

**Pros:**
- Simple, explicit
- Easy to understand
- Direct access (no lookup)

**Cons:**
- Tight coupling
- Hard to test (can't mock easily)
- Grows with each new manager

**Recommendation:** Migrate to Pattern 1 during refactoring.

## Context Enrichment Strategy

**Current approach:**
```python
def enrich_context(self, user_input: str) -> str:
    context = []
    if "погод" in user_input.lower():
        context.append(self.weather_manager.get_current())
    if "календар" in user_input.lower() or "событи" in user_input.lower():
        context.append(self.calendar_manager.get_upcoming_events())
    return "\n".join(context)
```

**Problem:** Keyword-based, fragile, doesn't scale.

**Proposed approach:**
```python
def enrich_context(self, user_input: str) -> str:
    # Let AI decide what context it needs
    # Managers provide context on-demand via tool calls
    # No pre-fetching
    return ""
```

**Rationale:**
- AI can call tools when it needs data (weather, calendar, search)
- No wasted API calls
- Scales to many managers
- Simpler code

**Migration path:**
1. Keep existing enrichment for weather/calendar (backward compat)
2. Add search/PC control as tool-only (no enrichment)
3. Later: remove enrichment entirely, rely on tool calls

## Tool Execution Flow

**Current (implicit):**
```
AI response → parse for keywords → execute hardcoded logic
```

**Proposed (explicit tool calls):**
```
AI response → parse for tool calls → route to manager → execute → return result
```

**Tool call format (OmniRoute/Claude):**
```json
{
  "type": "tool_use",
  "name": "web_search",
  "input": {
    "query": "Python asyncio tutorial"
  }
}
```

**Manager interface:**
```python
class SearchManager:
    def execute(self, tool_name: str, params: dict) -> dict:
        if tool_name == 'web_search':
            results = self.search(params['query'])
            return {
                "success": True,
                "results": results,
                "sources": [r['url'] for r in results]
            }
```

**Error handling:**
```python
try:
    result = manager.execute(tool_name, params)
except Exception as e:
    logger.error(f"Tool execution failed: {tool_name}", exc_info=True)
    return {
        "success": False,
        "error": str(e),
        "fallback": "Извините, не удалось выполнить команду."
    }
```

## PC Control Architecture

**Challenge:** PC control is synchronous, blocking, and potentially dangerous.

**Safety layers:**
1. **Whitelist:** Only allow specific programs/commands
2. **Confirmation:** Ask user before destructive actions (shutdown, delete)
3. **Sandboxing:** Run commands with limited privileges
4. **Logging:** Record all PC control actions
5. **Undo:** Where possible, provide rollback (e.g., restore window state)

**Example:**
```python
class PCControlManager:
    ALLOWED_PROGRAMS = {
        'chrome': r'C:\Program Files\Google\Chrome\Application\chrome.exe',
        'vscode': r'C:\Users\{user}\AppData\Local\Programs\Microsoft VS Code\Code.exe',
        'word': r'C:\Program Files\Microsoft Office\root\Office16\WINWORD.EXE',
    }
    
    DESTRUCTIVE_COMMANDS = ['shutdown', 'restart', 'delete', 'format']
    
    def launch_program(self, program_name: str) -> dict:
        if program_name.lower() not in self.ALLOWED_PROGRAMS:
            return {"success": False, "error": f"Программа '{program_name}' не в белом списке"}
        
        path = self.ALLOWED_PROGRAMS[program_name.lower()]
        subprocess.Popen(path)
        logger.info(f"Launched program: {program_name}")
        return {"success": True, "message": f"Запущена программа: {program_name}"}
    
    def shutdown(self, delay_minutes: int = 0) -> dict:
        # Require confirmation for destructive action
        if not self.user_confirmed("shutdown"):
            return {"success": False, "error": "Требуется подтверждение"}
        
        subprocess.run(['shutdown', '/s', '/t', str(delay_minutes * 60)])
        return {"success": True, "message": f"Компьютер выключится через {delay_minutes} минут"}
```

## Search Integration Architecture

**Challenge:** Search results are large, need summarization.

**Flow:**
1. User asks question → AI determines if search needed
2. AI calls `web_search` tool with query
3. SearchManager fetches results (top 5-10)
4. SearchManager returns structured data (title, snippet, URL)
5. AI synthesizes answer from results
6. AI cites sources in response

**Example:**
```python
class SearchManager:
    def search(self, query: str, max_results: int = 5) -> List[dict]:
        from duckduckgo_search import DDGS
        
        results = []
        with DDGS() as ddgs:
            for r in ddgs.text(query, max_results=max_results):
                results.append({
                    'title': r['title'],
                    'snippet': r['body'],
                    'url': r['href']
                })
        
        return results
```

**AI system prompt addition:**
```
Если пользователь задаёт вопрос, на который ты не знаешь ответа, используй инструмент web_search.
После получения результатов поиска, синтезируй ответ и ОБЯЗАТЕЛЬНО укажи источники в формате:

Источники:
- [Название](URL)
- [Название](URL)
```

## Migration Strategy

**Phase 1: Add new features to monolith (quick win)**
- Add SearchManager and PCControlManager classes to jarvis_assistant.py
- Keep existing structure
- Get features working
- **Estimated time:** 1-2 days

**Phase 2: Extract to modules (refactoring)**
- Create directory structure
- Move managers to separate files
- Move integrations to separate files
- Add tests
- **Estimated time:** 2-3 days

**Phase 3: Improve architecture (polish)**
- Implement manager registration pattern
- Remove context enrichment
- Add logging, error recovery
- **Estimated time:** 1-2 days

**Total migration time:** 4-7 days

**Recommendation:** Do Phase 1 first (get features working), then Phase 2 (refactor), then Phase 3 (polish). Don't block features on perfect architecture.
