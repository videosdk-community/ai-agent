import json
import base64
import uuid
import traceback
from typing import Iterator

from websocket import create_connection

from tts.tts import TTS
from videosdk.stream import MediaStreamTrack


# Match CustomAudioStreamTrack: 24 kHz, mono, 16-bit signed little-endian PCM.
# Requesting LINEAR16 @ 24000 from 60db yields the exact raw byte format the
# audio track consumes, so chunks drop straight into add_new_bytes with no
# decoding or resampling -- identical handling to ElevenLabs' pcm_24000.
SIXTYDB_WS_URL = "wss://api.60db.ai/ws/tts"
SAMPLE_RATE = 24000
RECV_TIMEOUT_SECONDS = 30


class SixtyDBTTS(TTS):
    def __init__(
        self,
        api_key: str,
        output_track: MediaStreamTrack,
        voice_id: str,
        sample_rate: int = SAMPLE_RATE,
        speed: float = 1,
        stability: int = 50,
        similarity: int = 75,
        base_url: str = SIXTYDB_WS_URL,
    ):
        self.api_key = api_key
        self.output_track = output_track
        self.voice_id = voice_id
        self.sample_rate = sample_rate
        self.speed = speed
        self.stability = stability
        self.similarity = similarity
        self.base_url = base_url

    def generate(self, text):
        """Synthesize `text` via the 60db TTS WebSocket and stream PCM bytes
        into the output track (same contract as ElevenLabsTTS.generate)."""
        self.output_track.add_new_bytes(bytes=self._synthesize(text))

    def _synthesize(self, text: str) -> Iterator[bytes]:
        """Lazy generator yielding raw LINEAR16 PCM chunks as they arrive.

        Iterated by CustomAudioStreamTrack's processing thread, mirroring how
        ElevenLabs' streaming iterator is consumed. The WebSocket is always
        closed via the finally block, including when the generator is abandoned
        on an interruption (barge-in)."""
        ws = None
        context_id = uuid.uuid4().hex
        try:
            ws = create_connection(
                f"{self.base_url}?apiKey={self.api_key}",
                timeout=RECV_TIMEOUT_SECONDS,
            )

            ws.send(
                json.dumps(
                    {
                        "create_context": {
                            "context_id": context_id,
                            "voice_id": self.voice_id,
                            "audio_config": {
                                "audio_encoding": "LINEAR16",
                                "sample_rate_hertz": self.sample_rate,
                            },
                            "speed": self.speed,
                            "stability": self.stability,
                            "similarity": self.similarity,
                        }
                    }
                )
            )

            # Wait for the context to be confirmed before sending text.
            if not self._wait_for_context(ws):
                return

            ws.send(
                json.dumps(
                    {"send_text": {"context_id": context_id, "text": text}}
                )
            )
            ws.send(json.dumps({"flush_context": {"context_id": context_id}}))

            # Drain audio chunks until the flush completes.
            while True:
                message = json.loads(ws.recv())
                if "audio_chunk" in message:
                    audio_content = message["audio_chunk"].get("audioContent")
                    if audio_content:
                        yield base64.b64decode(audio_content)
                elif "flush_completed" in message:
                    break
                elif "error" in message:
                    print("60db TTS error:", message["error"].get("message"))
                    break

            try:
                ws.send(
                    json.dumps({"close_context": {"context_id": context_id}})
                )
            except Exception:
                pass
        except Exception as e:
            traceback.print_exc()
            print("Error while synthesizing speech with 60db", e)
        finally:
            if ws is not None:
                try:
                    ws.close()
                except Exception:
                    pass

    def _wait_for_context(self, ws) -> bool:
        """Block until context_created (True) or error/timeout (False)."""
        while True:
            message = json.loads(ws.recv())
            if "context_created" in message:
                return True
            if "error" in message:
                print("60db TTS error:", message["error"].get("message"))
                return False
