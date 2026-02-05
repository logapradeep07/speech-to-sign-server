from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException, Form
from speech_service import SpeechService
from auth import create_access_token, verify_token

import threading

# Engine (already inside backend folder)
from engine import start_engine, ws_clients


app = FastAPI()
speech_service = SpeechService()
engine_thread = None

# -------------------------------
# Dummy login (demo)
# -------------------------------
USER = {
    "username": "admin",
    "password": "1234"
}


@app.post("/login")
def login(
    username: str = Form(...),
    password: str = Form(...)
):
    if username != USER["username"] or password != USER["password"]:
        raise HTTPException(status_code=401, detail="Invalid credentials")

    token = create_access_token({"sub": username})
    return {"access_token": token}


# -------------------------------
# WebSocket: AUDIO → TEXT
# -------------------------------
@app.websocket("/ws")
async def websocket_endpoint(ws: WebSocket):
    token = ws.query_params.get("token")

    # 🔐 Token verification
    if not token or not verify_token(token):
        await ws.close(code=1008)
        return

    await ws.accept()
    print("🌐 Client connected")

    # Track client
    ws_clients.append(ws)

    # Start engine once
    global engine_thread
    if engine_thread is None or not engine_thread.is_alive():
        engine_thread = threading.Thread(
            target=start_engine,
            daemon=True
        )
        engine_thread.start()

    try:
        while True:
            # 🎙️ Receive raw PCM audio from Android
            audio_bytes = await ws.receive_bytes()

            # 🧠 Speech → Text (VOSK)
            text = speech_service.process_audio(audio_bytes)

            if text:
                print("🗣️ Recognized:", text)
                await ws.send_text(text)

    except WebSocketDisconnect:
        print("❌ Client disconnected")

    finally:
        if ws in ws_clients:
            ws_clients.remove(ws)
