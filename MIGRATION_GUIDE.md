# TTS Migration Guide: ElevenLabs to Speechify

This guide explains how to migrate from ElevenLabs TTS to Speechify TTS in the AI Agent project.

## Overview

The migration maintains full backward compatibility while adding support for Speechify's API. The system will automatically use Speechify if a `SPEECHIFY_API_KEY` is provided, otherwise it will fall back to ElevenLabs.

## Prerequisites

1. **Speechify API Key**: Sign up at https://console.sws.speechify.com/signup
2. **Python Environment**: Ensure you have Python 3.7+ installed

## Installation

### 1. Install Speechify API

```bash
pip install speechify-api
```

Or add to your `requirements.txt`:
```txt
speechify-api
```

### 2. Update Environment Variables

Add your Speechify API key to your `.env` file:

```env
# Existing variables
ROOM_ID=""
AUTH_TOKEN=""
LANGUAGE="en-US"
DEEPGRAM_API_KEY=""
ELEVENLABS_API_KEY=""
LLM_API_KEY=""

# New Speechify variable
SPEECHIFY_API_KEY="your_speechify_api_key_here"
```

## Migration Steps

### Automatic Migration

The system automatically detects which TTS provider to use based on available API keys:

1. **Speechify Priority**: If `SPEECHIFY_API_KEY` is provided, Speechify will be used
2. **ElevenLabs Fallback**: If only `ELEVENLABS_API_KEY` is provided, ElevenLabs will be used
3. **Error**: If neither key is provided, an error will be raised

### Manual Configuration

You can also manually specify which TTS provider to use by modifying `main.py`:

```python
# Force Speechify usage
tts_client = SpeechifyTTS(
    api_key=speechify_api_key,
    output_track=audio_track,
    language=language
)

# Force ElevenLabs usage
tts_client = ElevenLabsTTS(
    api_key=elevenlabs_api_key,
    output_track=audio_track,
)
```

## Key Differences

### API Parameters

| Feature | ElevenLabs | Speechify |
|---------|------------|-----------|
| Model | `eleven_multilingual_v2` | `simba-multilingual` |
| Audio Format | `pcm_24000` | `wav` (converted to PCM) |
| Voice Settings | `stability`, `similarity_boost`, `style`, `use_speaker_boost` | `loudness_normalization`, `text_normalization` |
| Voice Selection | Voice ID | Voice ID (defaults to "scott") |

### Language Support

**Speechify Supported Languages:**
- **Fully Supported**: English (en), French (fr-FR), German (de-DE), Spanish (es-ES), Portuguese (pt-BR, pt-PT)
- **Beta Support**: Arabic, Danish, Dutch, Estonian, Finnish, Greek, Hebrew, Hindi, Italian, Japanese, Norwegian, Polish, Russian, Swedish, Turkish, Ukrainian, Vietnamese

### Voice Configuration

Speechify uses a different voice system. The migration defaults to the "scott" voice for compatibility. You can change this by modifying the `voice_id` parameter:

```python
tts_client = SpeechifyTTS(
    api_key=speechify_api_key,
    output_track=audio_track,
    voice_id="your_preferred_voice_id",
    language=language
)
```

To get available voices:

```python
voices = tts_client.get_available_voices(gender="male", locale="en-US")
print(voices)
```

## Testing

Run the comprehensive test suite to verify the migration:

```bash
python test_tts_migration.py
```

The test suite covers:
- Interface compatibility
- Functionality verification
- Audio format conversion
- Voice filtering
- Backward compatibility
- Integration testing

## Troubleshooting

### Common Issues

1. **Audio Quality Issues**
   - Ensure the language parameter matches your input text
   - Try different voice IDs for better quality
   - Check that the audio format conversion is working correctly

2. **API Key Issues**
   - Verify your Speechify API key is valid
   - Check that the key has sufficient credits
   - Ensure the key is properly set in your `.env` file

3. **Language Support**
   - Use `simba-multilingual` model for multi-language support
   - Specify the language parameter for better quality
   - Check Speechify's language support documentation

### Debug Mode

Enable debug logging by modifying the logging level in `main.py`:

```python
logging.basicConfig(filename='logfile.log',
                    filemode='w', level=logging.DEBUG)
```

## Performance Considerations

### Audio Processing

- Speechify returns WAV format which is converted to PCM for compatibility
- The conversion process adds minimal overhead
- Audio quality is maintained during conversion

### API Latency

- Speechify may have different latency characteristics than ElevenLabs
- Consider implementing caching for frequently used phrases
- Monitor API response times in production

## Rollback Plan

If you need to rollback to ElevenLabs:

1. Remove or comment out the `SPEECHIFY_API_KEY` from your `.env` file
2. Ensure `ELEVENLABS_API_KEY` is set
3. Restart the application

The system will automatically fall back to ElevenLabs.

## Support

For issues with the migration:

1. Check the test suite output for specific errors
2. Review the log files for detailed error messages
3. Verify your API keys and configuration
4. Consult Speechify's API documentation for specific issues

## Future Enhancements

Potential improvements for future versions:

1. **Voice Caching**: Cache frequently used voices for faster response
2. **Audio Optimization**: Implement better audio format conversion
3. **Multi-Voice Support**: Add support for multiple voices in a single session
4. **Streaming Support**: Implement real-time streaming for better performance 