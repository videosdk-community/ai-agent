
# Voice AI for Interviews 🗣️

Build a realtime AI interviewer voice agent that joins meetings to assess, engage, and evaluate candidates with precision. This project demonstrates the integration of Deepgram (STT), OpenAI (LLM), and a pluggable TTS layer — **Eleven Labs** or **60db** — via WebRTC for natural, conversational interactions.

## Overview

Watch a demo of the AI agent in action:

[![AI Agent Demo](https://img.youtube.com/vi/HQZu7Krx0HE/maxresdefault.jpg)](https://www.youtube.com/watch?v=HQZu7Krx0HE)


## Prerequisites 📋

Before you begin, ensure you have the following:

*   **Python:** Version 3.11.2 or higher.
*   **API Keys & Tokens:**
    *   Deepgram API Key
    *   A TTS API Key — **Eleven Labs** *or* **60db** (pick one via `TTS_PROVIDER`)
    *   LLM API Key (for OpenAI or your custom LLM)
    *   Video SDK Room ID
    *   Video SDK Auth Token (valid for joining a meeting)


## Setup and Running 🚀

Follow these steps to get the project running:

**1. Clone the repository and set up environment variables:**

Open your terminal and run the following commands:

- Clone
```bash
git clone https://github.com/videosdk-community/ai-agent.git
```
- Navigative to *Project Dir*
```bash
cd ai-agent
```
- Copy Template Configration file
```bash
cp .env.example .env
```
- Env requirments 
```bash
# .env file example
ROOM_ID="YOUR_MEETING_ROOM_ID"
AUTH_TOKEN="YOUR_VIDEO_SDK_AUTH_TOKEN" # https://app.videosdk.live/
DEEPGRAM_API_KEY="YOUR_DEEPGRAM_API_KEY" # https://console.deepgram.com/
LLM_API_KEY="YOUR_OPENAI_OR_CUSTOM_LLM_API_KEY" # https://platform.openai.com/api-keys
LANGUAGE="en" # Or the language code supported by Deepgram (e.g., "es", "fr")

# --- TTS provider selection ---
TTS_PROVIDER="elevenlabs" # "elevenlabs" (default) or "60db"

# Used when TTS_PROVIDER="elevenlabs"
ELEVENLABS_API_KEY="YOUR_ELEVENLABS_API_KEY" # https://elevenlabs.io/app/settings/api-keys

# Used when TTS_PROVIDER="60db"
SIXTYDB_API_KEY="YOUR_60DB_API_KEY" # https://60db.ai
SIXTYDB_VOICE_ID="YOUR_60DB_VOICE_ID" # from GET https://api.60db.ai/myvoices
```


## Choosing a TTS Provider 🔊

This project ships with a pluggable TTS layer. Both providers implement the same
`TTS` interface (`tts/tts.py`) and stream **24 kHz, mono, 16-bit PCM** audio into the
WebRTC track, so behaviour (pacing, interruption/barge-in) is identical regardless of
which one you pick.

Switch providers with a single env var — no code changes needed:

| `TTS_PROVIDER` | Implementation | Transport | Model / Format |
| -------------- | -------------- | --------- | -------------- |
| `elevenlabs` (default) | `tts/elevenlabs_tts.py` | HTTPS streaming | `eleven_multilingual_v2`, `pcm_24000` |
| `60db` | `tts/sixtydb_tts.py` | WebSocket (`wss://api.60db.ai/ws/tts`) | `LINEAR16` @ 24000 Hz |

**To use 60db:**

```bash
# in your .env
TTS_PROVIDER="60db"
SIXTYDB_API_KEY="sk_live_..."
SIXTYDB_VOICE_ID="<voice_id from https://api.60db.ai/myvoices>"
```

The 60db client opens a TTS WebSocket per response and follows the documented
context flow (`create_context` → `send_text` → `flush_context` → stream `audio_chunk`s
→ `close_context`), requesting `LINEAR16` @ 24 kHz so the bytes drop straight into the
audio track with no decoding or resampling.

> **Note:** Speech-to-Text stays on **Deepgram**. 60db STT is batch/file-upload only and
> isn't suited to the realtime streaming pipeline this agent uses.


## Features ✨

*   **Realtime Interaction:** Joins a live meeting and interacts conversationally.
*   **Speech-to-Text (STT):** Transcribes participant speech using Deepgram (Nova 2 model).
*   **Large Language Model (LLM):** Generates responses using OpenAI (GPT-4 model), maintaining conversation context.
*   **Text-to-Speech (TTS):** Converts the AI's responses into natural-sounding speech using a pluggable provider — Eleven Labs (multilingual V2 model) or 60db (WebSocket, LINEAR16 @ 24 kHz) — selectable via `TTS_PROVIDER`.
*   **WebRTC Integration:** Uses Video SDK to handle audio streaming in and out of the meeting.
*   **Customizable:** Easily modify the AI's system prompt and audio processing parameters.

## Architecture 🏗️

The core pipeline works as follows:

![voice ai agent architecture](https://strapi.videosdk.live/uploads/Screenshot_2025_05_19_at_4_37_45_PM_39c9d21bf9.png)

1.  The AI agent connects to a meeting using **Video SDK** (built on WebRTC).
2.  Participant audio streams are consumed by the agent.
3.  Audio is sent to **Deepgram STT** for real-time transcription.
4.  The transcribed text (potentially with context) is sent to **OpenAI LLM** to generate a conversational response.
5.  The LLM's text response is sent to **Eleven Labs TTS** to synthesize audio.
6.  The synthesized audio is streamed back into the meeting using Video SDK's **Custom Audio Track** feature.


*(Mentioned in the video but not strictly required by the base code: This architecture also supports integration with Vector Databases (Pinecone, Qdrant, Chroma DB) for Retrieval Augmented Generation (RAG) between the STT and LLM steps if you want the agent to reference specific documents or knowledge bases.)*
