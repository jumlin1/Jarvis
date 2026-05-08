# Phase 0: Security Fixes (URGENT) - Context

**Gathered:** 2026-05-08
**Status:** Ready for planning

<domain>
## Phase Boundary

Eliminate hardcoded secrets from source code, prevent future secret leaks, establish secure configuration pattern. Move API keys to `.env`, update `.gitignore`, rotate exposed keys. This is infrastructure work — no new features.

</domain>

<decisions>
## Implementation Decisions

### Загрузка секретов из .env

- **D-01:** Использовать `python-dotenv` для загрузки секретов
  - Добавить `python-dotenv` в `requirements.txt`
  - Вызывать `load_dotenv()` в начале `main()` перед всем остальным кодом
  
- **D-02:** Fail fast при отсутствии обязательных ключей
  - Проверять наличие всех обязательных ключей при старте
  - Падать с понятной ошибкой если ключи отсутствуют
  - Показывать список отсутствующих ключей: "Отсутствуют: OMNIROUTE_TOKEN, WEATHER_API_KEY"
  
- **D-03:** Создать `.env.example` с dev-значениями
  - Включить рабочие dev-ключи для быстрого старта разработки
  - Закоммитить `.env.example` в репозиторий
  
- **D-04:** Структурировать .env с префиксами по сервисам
  - `OMNIROUTE_TOKEN` — OmniRoute API ключ
  - `WEATHER_API_KEY` — WeatherAPI ключ
  - `GOOGLE_*` — Google Calendar credentials (если нужны в будущем)

### Ротация exposed ключей

- **D-05:** Ротировать ключи вручную через веб-интерфейсы
  - OmniRoute: получить новый токен через веб-панель
  - WeatherAPI: получить новый ключ через weatherapi.com
  
- **D-06:** Порядок ротации: сначала новые, потом старые
  1. Получить новые ключи
  2. Обновить `.env` с новыми ключами
  3. Протестировать Jarvis с новыми ключами
  4. Удалить старые ключи из сервисов
  
- **D-07:** Полное тестирование после ротации
  - Запустить Jarvis
  - Проверить погоду (WeatherManager)
  - Проверить календарь (CalendarManager)
  - Проверить Office документы (OfficeManager)
  - Проверить AI диалог (OmniRoute)
  
- **D-08:** Документировать процесс ротации в README.md
  - Где получить ключи (ссылки на веб-интерфейсы)
  - Как их ротировать (пошаговая инструкция)
  
- **D-09:** credentials.json (Google OAuth)
  - Только добавить в `.gitignore`
  - Не регенерировать (exposed в истории, но не критично для локального проекта)

### Очистка git истории

- **D-10:** Оставить exposed секреты в git истории как есть
  - Ключи уже ротированы и неактивны
  - История не критична для локального проекта
  - Избегаем сложности с force push и переписыванием истории

### Agent's Discretion

- Точный формат сообщений об ошибках (стиль, emoji)
- Порядок проверки ключей в валидации
- Комментарии в `.env.example`

</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### Security requirements
- `.planning/codebase/CONCERNS.md` §Security Issues — Hardcoded secrets issue, recommendations
- `.planning/ROADMAP.md` Phase 0 — Tasks, deliverables, success criteria

### Code conventions
- `.planning/codebase/CONVENTIONS.md` — Python style, error handling patterns, Russian error messages

No external specs — requirements fully captured in decisions above.

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- Error handling pattern: try-except with Russian user messages (lines 306-329 WeatherManager)
- Constants section: lines 40-53 (where secrets currently hardcoded)
- Platform detection: `platform.system() == 'Windows'` pattern (line 33)

### Established Patterns
- Russian error messages: `"[Категория] описание: {exception}"`
- Type hints on all public methods
- No logging — errors printed to console
- Constants in UPPER_SNAKE_CASE

### Integration Points
- Secrets loaded before manager instantiation (JarvisAssistant.__init__ line 477)
- AUTH_TOKEN used in _send_to_claude() line 675
- WEATHER_API_KEY used in WeatherManager methods lines 306, 329, 354

</code_context>

<specifics>
## Specific Ideas

- `.env.example` должен содержать рабочие dev-ключи для удобства разработки
- Сообщение об ошибке должно быть на русском языке в стиле Jarvis
- Валидация ключей должна происходить до создания JarvisAssistant instance

</specifics>

<deferred>
## Deferred Ideas

None — discussion stayed within phase scope.

</deferred>

---

*Phase: 00-security-fixes-urgent*
*Context gathered: 2026-05-08*
