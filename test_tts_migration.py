#!/usr/bin/env python3
"""
Test suite for TTS migration from ElevenLabs to Speechify.
This ensures backward compatibility and proper functionality.
"""

import unittest
import os
import sys
import tempfile
import wave
import io
from unittest.mock import Mock, patch, MagicMock
from dotenv import load_dotenv

# Add the project root to the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from tts.tts import TTS
from tts.elevenlabs_tts import ElevenLabsTTS
from tts.speechify_tts import SpeechifyTTS

# Load environment variables
load_dotenv()


class MockMediaStreamTrack:
    """Mock MediaStreamTrack for testing."""
    
    def __init__(self):
        self.audio_data = []
        self.interrupt_called = False
    
    def add_new_bytes(self, bytes):
        self.audio_data.append(bytes)
    
    def interrupt(self):
        self.interrupt_called = True


class TestTTSSMigration(unittest.TestCase):
    """Test cases for TTS migration."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.mock_track = MockMediaStreamTrack()
        self.test_text = "Hello, this is a test message."
        
        # Get API keys from environment
        self.elevenlabs_api_key = os.getenv("ELEVENLABS_API_KEY")
        self.speechify_api_key = os.getenv("SPEECHIFY_API_KEY")
    
    def test_tts_interface_compatibility(self):
        """Test that both TTS implementations follow the same interface."""
        # Both should inherit from the base TTS class
        self.assertTrue(issubclass(ElevenLabsTTS, TTS))
        self.assertTrue(issubclass(SpeechifyTTS, TTS))
        
        # Both should have the required methods
        self.assertTrue(hasattr(ElevenLabsTTS, 'generate'))
        self.assertTrue(hasattr(SpeechifyTTS, 'generate'))
    
    @patch('elevenlabs.ElevenLabs')
    def test_elevenlabs_tts_functionality(self, mock_elevenlabs):
        """Test ElevenLabs TTS functionality."""
        if not self.elevenlabs_api_key:
            self.skipTest("ElevenLabs API key not provided")
        
        # Mock the ElevenLabs client
        mock_client = Mock()
        mock_elevenlabs.return_value = mock_client
        mock_client.generate.return_value = b"mock_audio_data"
        
        # Create ElevenLabs TTS instance
        tts = ElevenLabsTTS(
            api_key=self.elevenlabs_api_key,
            output_track=self.mock_track
        )
        
        # Test generate method
        tts.generate(self.test_text)
        
        # Verify ElevenLabs was called correctly
        mock_client.generate.assert_called_once()
        call_args = mock_client.generate.call_args
        self.assertEqual(call_args[1]['text'], self.test_text)
        self.assertEqual(call_args[1]['stream'], True)
        self.assertEqual(call_args[1]['output_format'], "pcm_24000")
        self.assertEqual(call_args[1]['model'], "eleven_multilingual_v2")
        
        # Verify output track received data
        self.assertEqual(len(self.mock_track.audio_data), 1)
    
    @patch('speechify.Speechify')
    def test_speechify_tts_functionality(self, mock_speechify):
        """Test Speechify TTS functionality."""
        if not self.speechify_api_key:
            self.skipTest("Speechify API key not provided")
        
        # Mock the Speechify client
        mock_client = Mock()
        mock_speechify.return_value = mock_client
        
        # Mock the TTS response
        mock_response = Mock()
        mock_response.audio_data = "bW9ja19hdWRpb19kYXRh"  # base64 encoded "mock_audio_data"
        mock_client.tts.audio.speech.return_value = mock_response
        
        # Create Speechify TTS instance
        tts = SpeechifyTTS(
            api_key=self.speechify_api_key,
            output_track=self.mock_track
        )
        
        # Test generate method
        tts.generate(self.test_text)
        
        # Verify Speechify was called correctly
        mock_client.tts.audio.speech.assert_called_once()
        call_args = mock_client.tts.audio.speech.call_args
        self.assertEqual(call_args[1]['input'], self.test_text)
        self.assertEqual(call_args[1]['audio_format'], "wav")
        self.assertEqual(call_args[1]['language'], "en-US")
        self.assertEqual(call_args[1]['model'], "simba-multilingual")
        self.assertEqual(call_args[1]['voice_id'], "scott")
        
        # Verify output track received data
        self.assertEqual(len(self.mock_track.audio_data), 1)
    
    def test_speechify_wav_to_pcm_conversion(self):
        """Test WAV to PCM conversion functionality."""
        # Create a simple WAV file in memory
        wav_data = self._create_test_wav()
        
        # Create Speechify TTS instance (without API key for this test)
        tts = SpeechifyTTS(
            api_key="dummy_key",
            output_track=self.mock_track
        )
        
        # Test conversion
        pcm_data = tts._convert_wav_to_pcm(wav_data)
        
        # Verify conversion produced data
        self.assertIsInstance(pcm_data, bytes)
        self.assertGreater(len(pcm_data), 0)
    
    def _create_test_wav(self):
        """Create a simple test WAV file in memory."""
        with io.BytesIO() as wav_io:
            with wave.open(wav_io, 'wb') as wav_file:
                wav_file.setnchannels(1)  # Mono
                wav_file.setsampwidth(2)  # 16-bit
                wav_file.setframerate(24000)  # 24kHz
                
                # Create some test audio data (silence)
                import numpy as np
                audio_data = np.zeros(2400, dtype=np.int16)  # 0.1 seconds of silence
                wav_file.writeframes(audio_data.tobytes())
            
            return wav_io.getvalue()
    
    def test_speechify_voice_filtering(self):
        """Test voice filtering functionality."""
        # Create Speechify TTS instance
        tts = SpeechifyTTS(
            api_key="dummy_key",
            output_track=self.mock_track
        )
        
        # Test voice filtering with mock voices
        mock_voices = self._create_mock_voices()
        filtered_voices = tts._filter_voice_models(mock_voices, gender="male", locale="en-US")
        
        # Should return voice IDs for male English voices
        self.assertIsInstance(filtered_voices, list)
    
    def _create_mock_voices(self):
        """Create mock voice objects for testing."""
        class MockVoice:
            def __init__(self, gender, locale, tags=None):
                self.gender = gender
                self.tags = tags or []
                
                class MockModel:
                    def __init__(self, name, languages):
                        self.name = name
                        self.languages = languages
                
                class MockLanguage:
                    def __init__(self, locale):
                        self.locale = locale
                
                self.models = [MockModel("voice1", [MockLanguage(locale)])]
        
        return [
            MockVoice("male", "en-US", ["timbre:deep"]),
            MockVoice("female", "en-US", ["timbre:bright"]),
            MockVoice("male", "fr-FR", ["timbre:deep"])
        ]
    
    def test_backward_compatibility(self):
        """Test that the new implementation maintains backward compatibility."""
        # Both implementations should have the same basic interface
        elevenlabs_tts = ElevenLabsTTS(
            api_key="dummy_key",
            output_track=self.mock_track
        )
        
        speechify_tts = SpeechifyTTS(
            api_key="dummy_key",
            output_track=self.mock_track
        )
        
        # Both should have the same attributes
        self.assertTrue(hasattr(elevenlabs_tts, 'output_track'))
        self.assertTrue(hasattr(speechify_tts, 'output_track'))
        
        # Both should have the generate method
        self.assertTrue(callable(getattr(elevenlabs_tts, 'generate')))
        self.assertTrue(callable(getattr(speechify_tts, 'generate')))
    
    def test_environment_variables(self):
        """Test that environment variables are properly configured."""
        # Check that at least one TTS API key is available
        has_elevenlabs = bool(self.elevenlabs_api_key)
        has_speechify = bool(self.speechify_api_key)
        
        self.assertTrue(
            has_elevenlabs or has_speechify,
            "At least one TTS API key (ELEVENLABS_API_KEY or SPEECHIFY_API_KEY) should be provided"
        )
    
    def test_speechify_language_support(self):
        """Test Speechify language support."""
        supported_languages = [
            "en", "fr-FR", "de-DE", "es-ES", "pt-BR", "pt-PT"
        ]
        
        beta_languages = [
            "ar-AE", "da-DK", "nl-NL", "et-EE", "fi-FI", "el-GR", 
            "he-IL", "hi-IN", "it-IT", "ja-JP", "nb-NO", "pl-PL", 
            "ru-RU", "sv-SE", "tr-TR", "uk-UA", "vi-VN"
        ]
        
        # Test with a supported language
        tts = SpeechifyTTS(
            api_key="dummy_key",
            output_track=self.mock_track,
            language="en"
        )
        self.assertEqual(tts.language, "en")
        
        # Test with a beta language
        tts = SpeechifyTTS(
            api_key="dummy_key",
            output_track=self.mock_track,
            language="ja-JP"
        )
        self.assertEqual(tts.language, "ja-JP")


class TestIntegration(unittest.TestCase):
    """Integration tests for the complete system."""
    
    def setUp(self):
        """Set up integration test fixtures."""
        self.mock_track = MockMediaStreamTrack()
    
    @patch('speechify.Speechify')
    def test_speechify_integration(self, mock_speechify):
        """Test Speechify integration with the complete system."""
        # Mock the Speechify client
        mock_client = Mock()
        mock_speechify.return_value = mock_client
        
        # Mock the TTS response
        mock_response = Mock()
        mock_response.audio_data = "bW9ja19hdWRpb19kYXRh"
        mock_client.tts.audio.speech.return_value = mock_response
        
        # Test the complete flow
        tts = SpeechifyTTS(
            api_key="test_key",
            output_track=self.mock_track,
            language="en-US"
        )
        
        # Generate speech
        tts.generate("Hello, world!")
        
        # Verify the complete flow worked
        self.assertEqual(len(self.mock_track.audio_data), 1)
        self.assertIsInstance(self.mock_track.audio_data[0], bytes)


if __name__ == '__main__':
    # Run the tests
    unittest.main(verbosity=2) 