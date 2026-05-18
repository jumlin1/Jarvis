# Phase 01: Web UI Interface - Research

## Objective
Research the technical architecture for a Windows desktop application for Jarvis using a Next.js frontend and Python backend, integrated via WebSockets.

## Findings

### 1. Desktop Wrapper: Tauri vs. Electron
- **Tauri (Recommended):** Uses the system's native webview (WebView2 on Windows). This results in significantly smaller binary sizes (~10MB vs 100MB+) and much lower memory usage. It supports "Sidecars" for bundling external binaries like the Python backend.
- **Electron:** Bundles Chromium, which is heavier and consumes more resources. Given the "Jarvis" context of being a lightweight assistant, Tauri is the superior choice.

### 2. Backend Integration (Python Sidecar)
- **FastAPI:** Ideal for the Python backend. It is asynchronous, high-performance, and has first-class support for WebSockets.
- **Sidecar Pattern:** The Python code will be compiled into an executable (using PyInstaller) and managed by Tauri as a sidecar process. Communication will happen over a local WebSocket connection.

### 3. Frontend & Visuals
- **Next.js/React:** Best for building the modern, interactive UI.
- **React Three Fiber (R3F):** Essential for implementing the animated sphere from `sphere.txt`. R3F provides a declarative way to manage Three.js scenes, making it easy to link AI state (e.g., "thinking" pulses) to the 3D visuals.
- **Tailwind CSS:** For implementing the Glassmorphism design and responsive layout inspired by `image.png`.

### 4. Communication Layer
- **WebSockets:** Bidirectional communication is necessary for real-time AI response streaming and telemetry. FastAPI provides a robust WebSocket implementation, and Next.js can connect using the native browser API.

## Recommended Approach
1. **Architecture:** Tauri (Main Wrapper) + Next.js (Frontend) + FastAPI (Python Sidecar).
2. **Messaging:** Localhost WebSocket server for communication.
3. **Components:** Refactor `sphere.txt` into a React Three Fiber component and `ai prompt bot.txt` into a Tailwind-styled React component.

## Technical Constraints
- Requires WebView2 runtime (pre-installed on Windows 10/11).
- Python backend must be compiled for Windows.
- Development requires Node.js, Rust (for Tauri), and Python.

## Verification Strategy (Nyquist Dimension 8)
- **Unit Tests:** Backend (FastAPI endpoints), Frontend (React components).
- **Integration Tests:** WebSocket message passing accuracy.
- **End-to-End:** UI interaction triggers correct Python backend actions.
- **Performance:** App startup < 3s, WebSocket latency < 50ms.
