from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import json
import asyncio
from typing import Dict, List
from jarvis_bridge import JarvisBridge

app = FastAPI(title="Jarvis Backend")

# CORS for Next.js frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:1420"],  # Next.js + Tauri
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Active WebSocket connections with their bridges
active_connections: Dict[WebSocket, JarvisBridge] = {}

@app.get("/")
async def root():
    return {"status": "ok", "service": "Jarvis Backend"}

@app.get("/health")
async def health():
    return {"status": "healthy", "connections": len(active_connections)}

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()

    # Create bridge instance for this connection
    bridge = JarvisBridge()
    active_connections[websocket] = bridge

    print(f"[Backend] Client connected. Active connections: {len(active_connections)}", flush=True)

    try:
        while True:
            # Receive message from client
            data = await websocket.receive_text()
            message = json.loads(data)

            msg_type = message.get('type')
            content = message.get('content', '')
            model = message.get('model')

            print(f"[Backend] Received {msg_type}: {content[:50]}...", flush=True)

            if msg_type == 'command':
                # Update model if provided
                if model:
                    bridge.set_model(model)
                    print(f"[Backend] Using model: {model}", flush=True)

                # Process through Jarvis bridge
                await bridge.process_message(content, websocket)

            elif msg_type == 'clear':
                # Clear conversation history
                bridge.clear_history()
                await websocket.send_json({
                    "type": "status",
                    "content": "История очищена",
                    "timestamp": message.get("timestamp")
                })

            elif msg_type == 'set_model':
                # Change AI model
                model = message.get('model', 'antigravity/claude-sonnet-4-6')
                bridge.set_model(model)
                await websocket.send_json({
                    "type": "status",
                    "content": f"Модель изменена на {model}",
                    "timestamp": message.get("timestamp")
                })

    except WebSocketDisconnect:
        if websocket in active_connections:
            del active_connections[websocket]
        print(f"[Backend] Client disconnected. Active connections: {len(active_connections)}")

    except Exception as e:
        print(f"[Backend] WebSocket error: {e}")
        if websocket in active_connections:
            del active_connections[websocket]

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
