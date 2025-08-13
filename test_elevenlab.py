# test_elevenlab_download.py
import os
import json
import websocket
import threading
import time
from dotenv import load_dotenv
from elevenlabs.client import ElevenLabs

load_dotenv()

OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY")
ELEVENLABS_KEY = os.environ.get("ELEVENLABS_API_KEY")

if not OPENAI_API_KEY or not ELEVENLABS_KEY:
    print("❌ Please set OPENAI_API_KEY and ELEVENLABS_KEY in .env")
    exit(1)

print(f"🔑 Using OpenAI API Key: {OPENAI_API_KEY[:20]}...")
elevenlabs = ElevenLabs(api_key=ELEVENLABS_KEY)
print("🔑 ElevenLabs client initialized")

url = "wss://api.openai.com/v1/realtime?model=gpt-4o-realtime-preview-2024-12-17"
headers = [
    "Authorization: Bearer " + OPENAI_API_KEY,
    "OpenAI-Beta: realtime=v1"
]

# ---------------- WebSocket Handlers ----------------
def on_open(ws):
    print("✅ Connected to OpenAI Realtime API!")

    session_config = {
        "type": "session.update",
        "session": {"modalities": ["text"], "instructions": "You are a helpful AI assistant."}
    }

    ws.send(json.dumps(session_config))

    def send_test_message():
        time.sleep(2)
        test_message = {
            "type": "conversation.item.create",
            "item": {"type": "message", "role": "user",
                     "content": [{"type": "input_text", "text": "Hello! Can you hear me?"}]}
        }
        ws.send(json.dumps(test_message))
        ws.send(json.dumps({"type": "response.create", "response": {"modalities": ["text"]}}))

    threading.Thread(target=send_test_message, daemon=True).start()


def on_message(ws, message):
    try:
        data = json.loads(message)
        event_type = data.get("type", "unknown")

        if event_type == "response.text.done":
            content = data.get("text", "")
            print(f"\n✅ Complete text response: {content}")

            # Generate audio and save to file
            print("💾 Downloading audio from ElevenLabs...")
            audio_stream = elevenlabs.text_to_speech.stream(
                text=content,
                voice_id="JBFqnCBsd6RMkjVDRZzb",
                model_id="eleven_multilingual_v2"
            )

            # Save to file
            audio_bytes = b"".join(chunk for chunk in audio_stream if isinstance(chunk, bytes))
            filename = "ai_response.wav"
            with open(filename, "wb") as f:
                f.write(audio_bytes)

            print(f"✅ Audio saved as {filename}")

    except Exception as e:
        print(f"❌ Error: {e}")


def on_error(ws, error):
    print(f"❌ WebSocket Error: {error}")


def on_close(ws, close_status_code, close_msg):
    print(f"🔌 Connection closed: {close_status_code} - {close_msg}")


def main():
    ws = websocket.WebSocketApp(
        url,
        header=headers,
        on_open=on_open,
        on_message=on_message,
        on_error=on_error,
        on_close=on_close
    )
    ws.run_forever()


if __name__ == "__main__":
    main()
