# Test OpenAI Realtime API connection directly
# pip install websocket-client
import os
import json
import websocket
import threading
import time
from dotenv import load_dotenv
load_dotenv()

OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY")

if not OPENAI_API_KEY:
    print("❌ ERROR: OPENAI_API_KEY environment variable not set!")
    print("Please set it with: set OPENAI_API_KEY=your_key_here (Windows) or export OPENAI_API_KEY=your_key_here (Mac/Linux)")
    exit(1)

print(f"🔑 Using API Key: {OPENAI_API_KEY[:20]}...")

# Updated to latest model version
url = "wss://api.openai.com/v1/realtime?model=gpt-4o-realtime-preview-2024-12-17"

headers = [
    "Authorization: Bearer " + OPENAI_API_KEY,
    "OpenAI-Beta: realtime=v1"
]

def on_open(ws):
    print("✅ Connected to OpenAI Realtime API!")
    
    # Send session configuration
    session_config = {
        "type": "session.update",
        "session": {
            "modalities": ["text", "audio"],
            "instructions": "You are a helpful AI assistant. Respond concisely and clearly.",
            "voice": "alloy",
            "input_audio_format": "pcm16",
            "output_audio_format": "pcm16",
            "input_audio_transcription": {
                "model": "whisper-1"
            },
            "turn_detection": {
                "type": "server_vad",
                "threshold": 0.5,
                "prefix_padding_ms": 300,
                "silence_duration_ms": 500
            }
        }
    }
    
    print("📤 Sending session configuration...")
    ws.send(json.dumps(session_config))
    
    # Send a test text message after a short delay
    def send_test_message():
        time.sleep(2)
        test_message = {
            "type": "conversation.item.create",
            "item": {
                "type": "message",
                "role": "user",
                "content": [
                    {
                        "type": "input_text",
                        "text": "Hello! Can you hear me? Please respond with a short greeting."
                    }
                ]
            }
        }
        
        print("📤 Sending test message...")
        ws.send(json.dumps(test_message))
        
        # Request response
        response_request = {
            "type": "response.create",
            "response": {
                "modalities": ["text", "audio"]
            }
        }
        ws.send(json.dumps(response_request))
    
    # Run test message in separate thread
    threading.Thread(target=send_test_message, daemon=True).start()

def on_message(ws, message):
    try:
        data = json.loads(message)
        event_type = data.get("type", "unknown")
        
        print(f"📨 Received: {event_type}")
        
        # Handle different event types
        if event_type == "session.created":
            print("✅ Session created successfully")
            
        elif event_type == "session.updated":
            print("✅ Session configuration updated")
            
        elif event_type == "conversation.item.created":
            print("✅ Conversation item created")
            
        elif event_type == "response.created":
            print("✅ Response creation started")
            
        elif event_type == "response.output_item.added":
            print("✅ Response item added")
            
        elif event_type == "response.content_part.added":
            print("✅ Content part added")
            
        elif event_type == "response.text.delta":
            content = data.get("delta", "")
            print(f"📝 Text delta: {content}", end="")
            
        elif event_type == "response.text.done":
            content = data.get("text", "")
            print(f"\n✅ Complete text response: {content}")
            
        elif event_type == "response.audio_transcript.delta":
            content = data.get("delta", "")
            print(f"🎤 Audio transcript delta: {content}", end="")
            
        elif event_type == "response.audio_transcript.done":
            transcript = data.get("transcript", "")
            print(f"\n✅ Complete audio transcript: {transcript}")
            
        elif event_type == "response.audio.delta":
            print("🎵 Audio delta received (binary data)")
            
        elif event_type == "response.audio.done":
            print("✅ Audio response complete")
            
        elif event_type == "response.done":
            print("✅ Complete response finished")
            print("\n" + "="*50)
            print("🎉 TEST SUCCESSFUL! OpenAI Realtime API is working.")
            print("You can now use this connection in your web app.")
            print("="*50)
            
        elif event_type == "error":
            error_info = data.get("error", {})
            print(f"❌ ERROR: {json.dumps(error_info, indent=2)}")
            
        elif event_type == "rate_limits.updated":
            limits = data.get("rate_limits", [])
            print(f"📊 Rate limits updated: {len(limits)} limits")
            
        else:
            # For debugging, show full message for unknown types
            print(f"📋 Full message: {json.dumps(data, indent=2)}")
            
    except Exception as e:
        print(f"❌ Error parsing message: {e}")
        print(f"Raw message: {message}")

def on_error(ws, error):
    print(f"❌ WebSocket Error: {error}")

def on_close(ws, close_status_code, close_msg):
    print(f"🔌 Connection closed: {close_status_code} - {close_msg}")

def main():
    print("🚀 Testing OpenAI Realtime API connection...")
    print(f"🌐 Connecting to: {url}")
    
    ws = websocket.WebSocketApp(
        url,
        header=headers,
        on_open=on_open,
        on_message=on_message,
        on_error=on_error,
        on_close=on_close
    )
    
    try:
        ws.run_forever()
    except KeyboardInterrupt:
        print("\n👋 Disconnecting...")
        ws.close()

if __name__ == "__main__":
    main()