# Phase 2: PC Control - Basics - Context

**Gathered:** 2026-05-09
**Status:** Ready for planning

<domain>
## Phase Boundary

Добавить управление компьютером через AI команды: запуск программ, файловые операции (создание/удаление/перемещение), выполнение shell команд (PowerShell/CMD), управление окнами, мультимедиа контроль (play/pause/volume), управление питанием (shutdown/restart/lock), открытие сайтов в браузере, выполнение сценариев (последовательность команд). Core value проекта — голосовое управление компьютером.

</domain>

<decisions>
## Implementation Decisions

### Security Model
- **D-01:** Whitelist для программ
  - Список разрешённых программ (Chrome, Firefox, VS Code, Word, Excel, PowerPoint, Notepad, Calculator, File Explorer, CMD, PowerShell, и т.д.)
  - Запрос на запуск программы вне whitelist блокируется с сообщением "Программа X не в белом списке"
  
- **D-02:** Blacklist для shell команд
  - Запрещённые команды: format, del /s /q, rm -rf, reg delete, и другие деструктивные
  - Попытка выполнить blacklist команду блокируется с сообщением "Команда X запрещена по соображениям безопасности"
  
- **D-03:** Подтверждение для деструктивных операций
  - Shutdown, restart, удаление файлов требуют подтверждения от пользователя
  - AI спрашивает: "Сэр, подтвердите [действие]?" перед выполнением
  - Пользователь отвечает "да"/"подтверждаю" или "нет"/"отмена"

### File Operations Safety
- **D-04:** Удаление через корзину по умолчанию
  - Использовать библиотеку `send2trash` для удаления файлов
  - Файлы попадают в корзину, можно восстановить
  - Прямое удаление (`os.remove()`) только с явным флагом `--permanent` (для будущего расширения)
  
- **D-05:** Ограничение на пути
  - Файловые операции разрешены только в user folders: Documents, Downloads, Desktop, Pictures, Music, Videos
  - Системные папки запрещены: C:\Windows, C:\Program Files, C:\Program Files (x86)
  - Попытка операции в системной папке блокируется с сообщением "Операция в системной папке запрещена"

### Shell Command Execution
- **D-06:** Whitelist безопасных команд
  - Разрешённые команды: dir, ls, cd, pwd, ipconfig, ping, tracert, tasklist, systeminfo, whoami, hostname, echo, type, cat
  - Команды вне whitelist блокируются с сообщением "Команда X не разрешена. Доступные команды: [список]"
  
- **D-07:** Timeout и захват output
  - Timeout 30 секунд для всех shell команд
  - Захват stdout и stderr для показа результата пользователю
  - При timeout: "Команда превысила лимит времени (30s)"

### Scenario Format
- **D-08:** JSON format для сценариев
  - Структура:
    ```json
    {
      "name": "Название сценария",
      "steps": [
        {"action": "launch_program", "program": "chrome"},
        {"action": "open_url", "url": "gmail.com"},
        {"action": "shell_command", "command": "ipconfig"}
      ]
    }
    ```
  - Поддерживаемые action types: launch_program, open_url, open_file, open_folder, shell_command, window_action (minimize/maximize/close), media_control (play/pause/volume), power_action (shutdown/restart/lock)
  - Сценарии хранятся в `scenarios/` папке (JSON файлы)
  - AI может создавать/редактировать сценарии по запросу пользователя

### Browser Control
- **D-09:** Smart detection для браузера
  - Если браузер уже открыт → открыть URL в новой вкладке существующего окна
  - Если браузер закрыт → открыть URL в новом окне default браузера
  - Использовать `webbrowser` модуль Python для определения default браузера
  
- **D-10:** Mapping русских названий сайтов
  - "гугл" → google.com
  - "ютуб" → youtube.com
  - "вк" → vk.com
  - "почта" → mail.ru
  - "яндекс" → yandex.ru
  - Расширяемый словарь в коде (можно добавлять новые маппинги)

### Program Launching
- **D-11:** Path resolution strategy
  - Проверять несколько стандартных путей:
    - C:\Program Files\{program}\
    - C:\Program Files (x86)\{program}\
    - C:\Users\{username}\AppData\Local\Programs\{program}\
  - Fallback на PATH environment variable
  - Кэшировать найденные пути для ускорения повторных запусков
  
- **D-12:** Russian name mapping для программ
  - "хром" / "chrome" → Google Chrome
  - "файрфокс" / "firefox" → Firefox
  - "ворд" / "word" → Microsoft Word
  - "эксель" / "excel" → Microsoft Excel
  - "повершелл" / "powershell" → PowerShell
  - "блокнот" / "notepad" → Notepad
  - "калькулятор" / "calculator" → Calculator
  - "проводник" / "explorer" → File Explorer
  - Расширяемый словарь в коде

### Window Management
- **D-13:** Операции с окнами
  - Minimize (свернуть), Maximize (развернуть), Restore (восстановить), Close (закрыть)
  - Switch to window (переключиться на окно программы)
  - Использовать `pywinauto` для управления окнами
  - Если несколько окон одной программы → выбрать первое найденное (или спросить пользователя в будущем)

### Multimedia Control
- **D-14:** Media playback control
  - Play/Pause (воспроизведение/пауза) — через keyboard media keys
  - Next/Previous track (следующий/предыдущий трек)
  - Stop (остановить)
  - Использовать библиотеку `keyboard` для эмуляции media keys
  
- **D-15:** Volume control
  - Set volume (установить громкость) — 0-100%
  - Volume up/down (увеличить/уменьшить) — шаг 10%
  - Mute/Unmute (выключить/включить звук)
  - Использовать библиотеку `pycaw` для управления громкостью Windows

### Power Management
- **D-16:** System power actions
  - Shutdown (выключение) — требует подтверждения
  - Restart (перезагрузка) — требует подтверждения
  - Lock (блокировка экрана) — без подтверждения
  - Sleep (режим сна) — требует подтверждения
  - Использовать `os.system()` с Windows командами (shutdown /s, shutdown /r, rundll32 user32.dll,LockWorkStation)

### Agent's Discretion
- Точный формат сообщений об ошибках (стиль, детали)
- Порядок проверки путей при path resolution
- Детали кэширования найденных программ
- Формат логирования операций
- Точные тексты подтверждений для деструктивных операций

</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### PC Control requirements
- `.planning/ROADMAP.md` Phase 2 — Tasks, deliverables, success criteria
- `.planning/REQUIREMENTS.md` FR-2 through FR-6 — Functional requirements для PC control

### Code conventions
- `.planning/codebase/CONVENTIONS.md` — Python style, error handling patterns, Russian error messages
- `.planning/phases/00-security-fixes-urgent/00-CONTEXT.md` — Security patterns, error message style

No external specs — requirements fully captured in decisions above.

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- Manager pattern: `OfficeManager`, `WeatherManager`, `CalendarManager` (lines 173-538)
- Error handling pattern: try-except with Russian messages (lines 306-329)
- SYSTEM_PROMPT tool definitions (lines 91-100) — add PC control tools here
- Tool execution routing in `_execute_tool()` (lines 823-916)

### Established Patterns
- Russian error messages: `"[Категория] описание: {exception}"`
- Type hints on all public methods
- Static methods for stateless managers (OfficeManager, WeatherManager)
- Instance methods for stateful managers (CalendarManager with OAuth)
- Confirmation messages: `"Сэр, [действие выполнено]"`

### Integration Points
- Add PCControlManager to JarvisAssistant.__init__ (line 477)
- Update SYSTEM_PROMPT with PC control tools (lines 91-100)
- Add tool parsing in _process_tools() (lines 783-822)
- Add tool execution in _execute_tool() (lines 823-916)

</code_context>

<specifics>
## Specific Ideas

- PCControlManager должен быть stateless (static methods) как OfficeManager и WeatherManager
- Whitelist программ и команд должен быть легко расширяемым (константы в начале класса)
- Сообщения об ошибках в стиле Jarvis: лаконичные, на русском, с конкретными деталями
- Подтверждения для деструктивных операций должны быть явными: "Сэр, подтвердите выключение компьютера?"
- Сценарии должны храниться в `scenarios/` папке рядом с `jarvis_assistant.py`

</specifics>

<deferred>
## Deferred Ideas

- Голосовое управление (speech-to-text) — v2
- Telegram интеграция — v2
- Расширенное управление окнами (resize, move, tile) — Phase 3 или backlog
- Scheduled scenarios (запуск сценариев по расписанию) — backlog
- Macro recording (запись действий пользователя в сценарий) — backlog

</deferred>

---

*Phase: 02-pc-control-basics*
*Context gathered: 2026-05-09*
