---
phase: 01
slug: web-ui-interface
domain: Web UI Interface
requirements_addressed: [FR-1.1, FR-1.2, FR-1.3]
---

# Phase 01: Web UI Interface - Implementation Plan

## Wave 1: Project Foundation (Setup)
### Task 1.1: Initialize Next.js + Tauri Project
- **read_first**: [`package.json`](file:///d:/jarvis/package.json) (if exists)
- **action**: Run `npx create-next-app@latest ./` with Tailwind and App Router. Then run `npm install @tauri-apps/cli @tauri-apps/api`. Initialize Tauri with `npx tauri init`.
- **acceptance_criteria**: `src-tauri/tauri.conf.json` exists. `package.json` contains `@tauri-apps/api`.

### Task 1.2: Implement Design System (Spatial UI)
- **read_first**: [`design-system/jarvis/MASTER.md`](file:///d:/jarvis/design-system/jarvis/MASTER.md)
- **action**: Configure `tailwind.config.ts` with the color palette and spacing from the design system. Update `globals.css` with glassmorphism utility classes and typography rules.
- **acceptance_criteria**: `tailwind.config.ts` contains primary color `#0891B2`. `globals.css` contains `@import url('https://fonts.googleapis.com/css2?family=Inter...`.

### Task 1.3: Configure Python FastAPI Sidecar Infrastructure
- **read_first**: [`src-tauri/tauri.conf.json`](file:///d:/jarvis/src-tauri/tauri.conf.json)
- **action**: Create `backend/main.py` with a basic FastAPI app. Configure `src-tauri/tauri.conf.json` to include the Python sidecar in the `bundle > externalBin` section.
- **acceptance_criteria**: `grep -q "externalBin" src-tauri/tauri.conf.json`.

## Wave 2: Real-time Communication (FR-1.3)
### Task 2.1: FastAPI WebSocket Server
- **read_first**: [`backend/main.py`](file:///d:/jarvis/backend/main.py)
- **action**: Implement a WebSocket endpoint `@app.websocket("/ws")` in `backend/main.py` that handles JSON messages (command/response/status).
- **acceptance_criteria**: `grep -q "app.websocket" backend/main.py`.

### Task 2.2: Next.js WebSocket Client Hook
- **read_first**: [`src/hooks/useJarvis.ts`](file:///d:/jarvis/src/hooks/useJarvis.ts) (if exists)
- **action**: Create `src/hooks/useJarvisSocket.ts` using the native `WebSocket` API to connect to `ws://localhost:8000/ws`. Implement state for `messages` and `connectionStatus`.
- **acceptance_criteria**: `src/hooks/useJarvisSocket.ts` exports `useJarvisSocket`.

## Wave 3: Visual Core (FR-1.1)
### Task 3.1: 3D Animated Sphere Component
- **read_first**: [`sphere.txt`](file:///d:/jarvis/sphere.txt)
- **action**: Create `src/components/JarvisSphere.tsx`. Port the OGL logic from `sphere.txt` to `react-three-fiber`. Use `Canvas` and `useFrame` for animation.
- **acceptance_criteria**: `grep -q "Canvas" src/components/JarvisSphere.tsx`.

### Task 3.2: Immersive Prompt Box Component
- **read_first**: [`ai prompt bot.txt`](file:///d:/jarvis/ai prompt bot.txt)
- **action**: Create `src/components/PromptBox.tsx`. Use the Tailwind styles and layout from `ai prompt bot.txt`. Integrate with `useJarvisSocket` to send messages.
- **acceptance_criteria**: `src/components/PromptBox.tsx` handles `onSubmit`.

## Wave 4: Integration & System State (FR-1.2)
### Task 4.1: Main App Layout & Chat View
- **read_first**: [`src/app/page.tsx`](file:///d:/jarvis/src/app/page.tsx)
- **action**: Assemble the `JarvisSphere`, `PromptBox`, and a scrollable `MessageList` in `src/app/page.tsx`. Apply Glassmorphism styles from `image.png` reference.
- **acceptance_criteria**: `page.tsx` imports `JarvisSphere` and `PromptBox`.

### Task 4.2: Real-time System Status Display
- **read_first**: [`src/components/SystemStatus.tsx`](file:///d:/jarvis/src/components/SystemStatus.tsx)
- **action**: Create `SystemStatus.tsx` widget. Update Python backend to stream CPU/RAM usage via WebSockets every 2 seconds. Display these metrics in the UI.
- **acceptance_criteria**: `grep -q "cpu" src/components/SystemStatus.tsx`.

## Verification Loop
- [ ] Run `npm run tauri dev`
- [ ] Verify sphere is animated
- [ ] Verify messages are sent/received via WebSocket
- [ ] Verify system metrics are updating in real-time
