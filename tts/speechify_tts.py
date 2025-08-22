from speechify import Speechify
from speechify.tts import GetSpeechOptionsRequest
import base64
from tts.tts import TTS
import io
import wave

# Optional import for MediaStreamTrack
try:
    from videosdk.stream import MediaStreamTrack
except ImportError:
    # Define a fallback for testing
    class MediaStreamTrack:
        pass


class SpeechifyTTS(TTS):
    def __init__(self, api_key: str, output_track: MediaStreamTrack, voice_id: str = "scott", language: str = "en-US"):
        """
        Initialize Speechify TTS client.
        
        Args:
            api_key: Speechify API key
            output_track: MediaStreamTrack for audio output
            voice_id: Voice ID to use (defaults to 'scott' for compatibility)
            language: Language code (defaults to 'en-US')
        """
        self.speechify_client = Speechify(token=api_key)
        self.output_track = output_track
        self.voice_id = voice_id
        self.language = language
        # Use simba-multilingual for better language support
        self.model = "simba-multilingual"

    def generate(self, text):
        """Generate speech from text and send to output track."""
        try:
            # Generate speech using Speechify API
            audio_response = self.speechify_client.tts.audio.speech(
                audio_format="wav",  # Use WAV for better compatibility with PCM conversion
                input=text,
                language=self.language,
                model=self.model,
                options=GetSpeechOptionsRequest(
                    loudness_normalization=True,
                    text_normalization=True
                ),
                voice_id=self.voice_id
            )
            
            # Decode the base64 audio data
            audio_bytes = base64.b64decode(audio_response.audio_data)
            
            # Convert WAV to PCM format for compatibility with existing audio track
            pcm_bytes = self._convert_wav_to_pcm(audio_bytes)
            
            # Send to output track
            self.output_track.add_new_bytes(bytes=pcm_bytes)
            
        except Exception as e:
            print(f"Error generating speech with Speechify: {e}")
            raise

    def _convert_wav_to_pcm(self, wav_bytes):
        """
        Convert WAV audio bytes to PCM format compatible with the audio track.
        The audio track expects 24kHz, mono, 16-bit PCM data.
        """
        try:
            # Read WAV file from bytes
            with io.BytesIO(wav_bytes) as wav_io:
                with wave.open(wav_io, 'rb') as wav_file:
                    # Get WAV parameters
                    channels = wav_file.getnchannels()
                    sample_width = wav_file.getsampwidth()
                    frame_rate = wav_file.getframerate()
                    frames = wav_file.readframes(wav_file.getnframes())
                    
                    # Convert to PCM format
                    # Note: This is a simplified conversion. In production, you might want
                    # to use a proper audio library like librosa or pydub for resampling
                    if frame_rate != 24000 or channels != 1 or sample_width != 2:
                        print(f"Warning: WAV format ({frame_rate}Hz, {channels}ch, {sample_width*8}bit) "
                              f"differs from expected (24000Hz, 1ch, 16bit)")
                    
                    return frames
                    
        except Exception as e:
            print(f"Error converting WAV to PCM: {e}")
            # Return empty bytes as fallback
            return b""

    def get_available_voices(self, gender=None, locale=None, tags=None):
        """
        Get available voices from Speechify API.
        
        Args:
            gender: Filter by gender ('male', 'female')
            locale: Filter by locale (e.g., 'en-US')
            tags: Filter by tags (e.g., ['timbre:deep'])
            
        Returns:
            List of voice IDs matching the criteria
        """
        try:
            voices = self.speechify_client.tts.voices.list()
            return self._filter_voice_models(voices, gender=gender, locale=locale, tags=tags)
        except Exception as e:
            print(f"Error getting available voices: {e}")
            return []

    def _filter_voice_models(self, voices, *, gender=None, locale=None, tags=None):
        """
        Filter Speechify voices by gender, locale, and/or tags,
        and return the list of model IDs for matching voices.

        Args:
            voices: List of GetVoice objects.
            gender: e.g. 'male', 'female'.
            locale: e.g. 'en-US'.
            tags: list of tags, e.g. ['timbre:deep'].

        Returns:
            list[str]: IDs of matching voice models.
        """
        results = []

        for voice in voices:
            # gender filter
            if gender and voice.gender.lower() != gender.lower():
                continue

            # locale filter (check across models and languages)
            if locale:
                if not any(
                    any(lang.locale == locale for lang in model.languages)
                    for model in voice.models
                ):
                    continue

            # tags filter
            if tags:
                if not all(tag in voice.tags for tag in tags):
                    continue

            # If we got here, the voice matches -> collect model ids
            for model in voice.models:
                results.append(model.name)

        return results 