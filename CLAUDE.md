# CLAUDE.md

Guidance for Claude Code when working with JARVIS project.

## Project Overview

JARVIS — personal AI assistant with modern web UI (Tauri + Next.js). Integrates with Claude AI via OmniRoute proxy.

**User:** Russian-speaking, Windows 10/11
**Stack:** Next.js 16 + Tauri 2 + FastAPI + Python core
**Status:** Phase 01 (Web UI) complete, Phase 02 (PC Control) next

## Running the Application

**Prerequisites:**
- OmniRoute on `localhost:20128`
- Python 3.8+ (`.venv/Scripts/python.exe`)
- Node.js 18+

**Start:**
```bash
# Frontend (http://localhost:3000)
cd frontend && npm run dev

# Backend (http://localhost:8000)
.venv/Scripts/python.exe backend/main.py
```

## Architecture

### Frontend (Next.js + Tauri)

```
frontend/
├── app/
│   ├── page.tsx — Main UI (voice/text switching)
│   ├── layout.tsx — Dark theme root
│   └── globals.css — Tailwind + shadcn
├── components/ui/
│   ├── voice-powered-orb.tsx — 3D sphere (WebGL/OGL, 14KB)
│   ├── ai-prompt-box.tsx — Prompt + 9 AI models (23KB)
│   └── button.tsx — shadcn Button
├── src/
│   ├── components/ — SystemStatus, legacy components
│   └── hooks/
│       └── useJarvisSocket.ts — WebSocket to backend
└── lib/
    └── utils.ts — cn() helper
```

**Key Components:**

**VoicePoweredOrb** — WebGL shader sphere, real-time audio analysis
- Props: `hue`, `enableVoiceControl`, `voiceSensitivity`, `onVoiceDetected`
- Voice-reactive rotation/color
- Microphone via Web Audio API

**PromptInputBox** — Advanced input with model selector
- 9 AI models dropdown (Claude, Gemini, Haiku)
- Image upload (drag/drop, paste)
- Voice/text toggle
- Auto-resize textarea
- Framer Motion animations

**useJarvisSocket** — WebSocket hook
- Connects to `ws://localhost:8000/ws`
- Message queue + auto-reconnect
- Connection status tracking

**UI Modes:**
- **Text**: Chat history + PromptInputBox
- **Voice**: VoicePoweredOrb fullscreen + floating controls
  - "Текст" button → return to text
  - Mic toggle → mute/unmute (stays in voice mode)

### Backend (FastAPI)

```
backend/main.py — WebSocket endpoint
```

- `GET /` — Health check
- `WebSocket /ws` — Message streaming
- **Current:** Echo server (integration with `jarvis_assistant.py` pending)

### Python Core

`jarvis_assistant.py` — Legacy monolith (929 lines)
- OfficeManager, WeatherManager, CalendarManager
- OmniRoute integration
- Being migrated to FastAPI backend

## Development Commands

**Frontend:**
```bash
cd frontend
npm install              # Install deps
npm run dev              # Dev server
npm run build            # Production build
npx shadcn@latest add X  # Add component
```

**Backend:**
```bash
pip install -r requirements.txt
pip install -r backend/requirements.txt
.venv/Scripts/python.exe backend/main.py
```

**Tests (when implemented):**
```bash
pytest tests/
```

## AI Models (9 total)

Available via PromptInputBox dropdown:
- `antigravity/gemini-3-flash-preview`
- `antigravity/gemini-3.1-pro-low`
- `antigravity/claude-sonnet-4-6` ← default
- `antigravity/claude-opus-4-6-thinking`
- `gemini/gemini-2.5-flash`
- `kr/claude-sonnet-4.5`
- `kr/claude-haiku-4.5`
- `gemini/gemini-2.5-flash-lite`
- `gemini/gemini-3.1-flash-lite`

**OmniRoute:** `http://localhost:20128/v1/messages` (Anthropic API compatible, SSE streaming)

## UI/UX Patterns

**Design:** shadcn/ui (Nova preset) + Framer Motion

**Colors:**
- Background: `#0A0A0A`
- Cards: `#1F2023` (glassmorphism)
- Borders: `#444444`
- Text: `#FFFFFF` / `#9CA3AF`
- Accents: Blue `#1EAEDB`, Purple `#8B5CF6`, Orange `#F97316`

**Animations:**
- Transitions: 200-300ms
- Hover: scale 1.05-1.1
- Tap: scale 0.9-0.95
- Fade-in: opacity 0→1 + slide y:20→0
- Breathing: 2s loop for idle

**Voice Mode:**
- Sphere: 500x500px centered
- "Текст" button: Gradient bg, hover shadow, slide-in
- Mic toggle: White (active) / Red (muted), 64x64px, pulse effect

**Text Mode:**
- Messages: glassmorphism cards, max-w-[80%]
- User: right-aligned
- Jarvis: left-aligned
- Prompt: rounded-3xl, border-[#444444]

**Component Rules:**
- Use `cn()` for className merging
- Wrap interactive in `motion.div`
- Add tooltips via `PromptInputAction`
- Loading: disabled + opacity-50

## Key Dependencies

**Frontend:**
- `next@16.2.6`, `react@19.2.4`
- `ogl@1.0.11` — WebGL
- `framer-motion@12.38.0`
- `@radix-ui/*` — Headless UI
- `lucide-react@1.14.0` — Icons
- `tailwindcss@4`
- `@tauri-apps/api@2.11.0`

**Backend:**
- `fastapi`, `uvicorn`, `websockets`

**Python:**
- `requests`, `python-dotenv`
- `python-docx`, `openpyxl`, `python-pptx`
- `google-auth`, `google-api-python-client`

## Critical Constraints

**Security:**
- ✅ Secrets in `.env` (Phase 0 complete)
- Never commit: `.env`, `credentials.json`, `token.json`

**Paths:**
- Use forward slashes: `C:/Users/jumli/...`
- Default save: `C:/Users/jumli/OneDrive/Документы/`

**Windows:**
- UTF-8 encoding for Russian text (lines 33-35 in `jarvis_assistant.py`)

**Frontend:**
- Component imports: `@/components/ui/` (shadcn), `@/src/components/` (custom)
- WebGL cleanup in useEffect return
- Microphone permissions prompt on first use

## Common Pitfalls

1. ✅ Hardcoded secrets — fixed, use `.env`
2. Backslashes in paths — use forward slashes
3. Command injection — whitelist programs, no `shell=True`
4. Unbounded memory — limit conversation to 50 messages
5. WebGL context loss — handle cleanup
6. Breaking changes — test before commit

## GSD Workflow

**Structure:**
- `.planning/PROJECT.md` — requirements
- `.planning/ROADMAP.md` — phases
- `.planning/STATE.md` — progress
- `.planning/phases/01-web-ui-interface/` — Phase 01 (complete)
- `.planning/phases/02-pc-control-basics/` — Phase 02 (8 plans)

**Status (2026-05-13):**
- Phase 00 (Security): ✅ Complete
- Phase 01 (Web UI): ✅ Complete + UAT verified
- Phase 02 (PC Control): 🔄 Planning

**Next:** `/gsd-discuss-phase 02` or `/gsd-plan-phase 02`

## Roadmap

- **Phase 0:** ✅ Secrets to `.env`
- **Phase 1:** ✅ Web UI (Tauri + Next.js + voice sphere)
- **Phase 2:** 🔄 PC Control (program launch, files, windows)
- **Phase 3:** Media control, system commands
- **Phase 4:** Testing (pytest, 80%+ coverage)
- **Post-v1:** Refactor monolith to modular

## Language & Style

**Code:** Python 3.8+, TypeScript, React functional components
**Commits:** English, imperative ("Add X", not "Added X")
**UI text:** Russian
**AI personality:** "Jarvis" — technical, concise, sarcastic, "Сэр"/"Мэм"

**CAVEMAN MODE:** Terse responses (drop articles/filler/pleasantries)

## Recent Changes (2026-05-13)

**Session: UI Component Restoration**
- ✅ Restored VoicePoweredOrb (14KB, WebGL)
- ✅ Restored PromptInputBox (23KB, 9 models)
- ✅ Restored Button (shadcn)
- ✅ Updated page.tsx with new components
- ✅ Restored .env.example
- ✅ Enhanced Voice button: white bg, gradient, breathing
- ✅ Enhanced "Текст" button: gradient, hover, slide-in
- ✅ Removed emoji from "Текст"

**Modified:**
- `frontend/components/ui/voice-powered-orb.tsx` (created)
- `frontend/components/ui/ai-prompt-box.tsx` (created)
- `frontend/components/ui/button.tsx` (created)
- `frontend/app/page.tsx` (updated)
- `.env.example` (restored)
- `CLAUDE.md` (this file)

## Obsidian Knowledge Vault

**Location:** `D:\Obsidian_Memory\Jarvis`

**On session start:**
- Read `00-home/index.md` + `текущие приоритеты.md`
- If module task → read from `knowledge/`

**On "сохрани сессию":**
1. Create note in `sessions/` with date
2. Update `текущие приоритеты.md`
3. If decision → create in `knowledge/decisions/`
4. If bug → create in `knowledge/debugging/`
5. Update `index.md` if new notes
