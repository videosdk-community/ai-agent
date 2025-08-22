#!/usr/bin/env python3
"""
Integration test for Speechify TTS using a real API key.
This test verifies that the Speechify integration works correctly with actual API calls.
"""

import os
import sys
import tempfile
import wave
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def test_speechify_api_connection():
    """Test basic Speechify API connection."""
    try:
        from speechify import Speechify
        
        api_key = os.getenv("SPEECHIFY_API_KEY")
        if not api_key:
            print("❌ SPEECHIFY_API_KEY not found in environment variables")
            print("Please set your Speechify API key in the .env file")
            return False
        
        # Test API connection
        client = Speechify(token=api_key)
        print("✅ Speechify client created successfully")
        
        # Test getting available voices
        try:
            voices = client.tts.voices.list()
            print(f"✅ Successfully retrieved {len(voices)} available voices")
            return True
        except Exception as e:
            print(f"❌ Error getting voices: {e}")
            return False
            
    except Exception as e:
        print(f"❌ Error creating Speechify client: {e}")
        return False

def test_speechify_tts_generation():
    """Test actual TTS generation with Speechify."""
    try:
        from tts.speechify_tts import SpeechifyTTS
        
        api_key = os.getenv("SPEECHIFY_API_KEY")
        if not api_key:
            print("❌ SPEECHIFY_API_KEY not found in environment variables")
            return False
        
        # Create a mock track to capture audio
        class MockTrack:
            def __init__(self):
                self.audio_data = []
                self.interrupt_called = False
            
            def add_new_bytes(self, bytes):
                self.audio_data.append(bytes)
                print(f"✅ Received {len(bytes)} bytes of audio data")
            
            def interrupt(self):
                self.interrupt_called = True
        
        mock_track = MockTrack()
        
        # Create Speechify TTS instance
        tts = SpeechifyTTS(
            api_key=api_key,
            output_track=mock_track,
            language="en-US"
        )
        print("✅ SpeechifyTTS instance created successfully")
        
        # Test text generation
        test_text = "Hello, this is a test of the Speechify TTS integration."
        print(f"🔊 Generating speech for: '{test_text}'")
        
        tts.generate(test_text)
        
        # Check if audio data was received
        if mock_track.audio_data:
            total_bytes = sum(len(data) for data in mock_track.audio_data)
            print(f"✅ Successfully generated {total_bytes} bytes of audio data")
            return True
        else:
            print("❌ No audio data was generated")
            return False
            
    except Exception as e:
        print(f"❌ Error during TTS generation: {e}")
        return False

def test_speechify_voice_filtering():
    """Test voice filtering functionality."""
    try:
        from tts.speechify_tts import SpeechifyTTS
        
        api_key = os.getenv("SPEECHIFY_API_KEY")
        if not api_key:
            print("❌ SPEECHIFY_API_KEY not found in environment variables")
            return False
        
        # Create a mock track
        class MockTrack:
            def add_new_bytes(self, bytes):
                pass
        
        tts = SpeechifyTTS(
            api_key=api_key,
            output_track=MockTrack()
        )
        
        # Test getting available voices
        voices = tts.get_available_voices()
        print(f"✅ Found {len(voices)} total available voices")
        
        # Test filtering by gender
        male_voices = tts.get_available_voices(gender="male")
        print(f"✅ Found {len(male_voices)} male voices")
        
        # Test filtering by locale
        en_voices = tts.get_available_voices(locale="en-US")
        print(f"✅ Found {len(en_voices)} English (US) voices")
        
        return True
        
    except Exception as e:
        print(f"❌ Error during voice filtering: {e}")
        return False

def test_different_languages():
    """Test TTS generation with different languages."""
    try:
        from tts.speechify_tts import SpeechifyTTS
        
        api_key = os.getenv("SPEECHIFY_API_KEY")
        if not api_key:
            print("❌ SPEECHIFY_API_KEY not found in environment variables")
            return False
        
        # Create a mock track
        class MockTrack:
            def __init__(self):
                self.audio_data = []
            
            def add_new_bytes(self, bytes):
                self.audio_data.append(bytes)
        
        # Test different languages
        test_cases = [
            ("en", "Hello, this is English"),
            ("es-ES", "Hola, esto es español"),
            ("fr-FR", "Bonjour, ceci est français"),
            ("de-DE", "Hallo, das ist Deutsch"),
        ]
        
        for language, text in test_cases:
            print(f"🔊 Testing {language}: '{text}'")
            
            mock_track = MockTrack()
            tts = SpeechifyTTS(
                api_key=api_key,
                output_track=mock_track,
                language=language
            )
            
            tts.generate(text)
            
            if mock_track.audio_data:
                total_bytes = sum(len(data) for data in mock_track.audio_data)
                print(f"✅ {language}: Generated {total_bytes} bytes")
            else:
                print(f"❌ {language}: No audio generated")
                return False
        
        return True
        
    except Exception as e:
        print(f"❌ Error during language testing: {e}")
        return False

def test_audio_format_conversion():
    """Test WAV to PCM conversion functionality."""
    try:
        from tts.speechify_tts import SpeechifyTTS
        import io
        import wave
        import numpy as np
        
        # Create a simple test WAV file
        with io.BytesIO() as wav_io:
            with wave.open(wav_io, 'wb') as wav_file:
                wav_file.setnchannels(1)  # Mono
                wav_file.setsampwidth(2)  # 16-bit
                wav_file.setframerate(24000)  # 24kHz
                
                # Create test audio data (0.1 seconds of silence)
                audio_data = np.zeros(2400, dtype=np.int16)
                wav_file.writeframes(audio_data.tobytes())
            
            wav_data = wav_io.getvalue()
        
        # Create Speechify TTS instance
        class MockTrack:
            def add_new_bytes(self, bytes):
                pass
        
        tts = SpeechifyTTS(
            api_key="dummy_key",
            output_track=MockTrack()
        )
        
        # Test conversion
        pcm_data = tts._convert_wav_to_pcm(wav_data)
        
        if pcm_data and len(pcm_data) > 0:
            print(f"✅ WAV to PCM conversion successful: {len(pcm_data)} bytes")
            return True
        else:
            print("❌ WAV to PCM conversion failed")
            return False
            
    except Exception as e:
        print(f"❌ Error during audio conversion test: {e}")
        return False

def main():
    """Run all integration tests."""
    print("🧪 Speechify Integration Testing...")
    print("=" * 60)
    
    # Check if API key is available
    api_key = os.getenv("SPEECHIFY_API_KEY")
    if not api_key:
        print("❌ SPEECHIFY_API_KEY not found in environment variables")
        print("\n📝 To run these tests:")
        print("1. Get a Speechify API key from https://console.sws.speechify.com/signup")
        print("2. Add SPEECHIFY_API_KEY=your_key_here to your .env file")
        print("3. Run this test again")
        return 1
    
    tests = [
        ("API Connection", test_speechify_api_connection),
        ("TTS Generation", test_speechify_tts_generation),
        ("Voice Filtering", test_speechify_voice_filtering),
        ("Language Support", test_different_languages),
        ("Audio Conversion", test_audio_format_conversion),
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n🔍 Testing: {test_name}")
        try:
            if test_func():
                passed += 1
                print(f"✅ {test_name} passed")
            else:
                print(f"❌ {test_name} failed")
        except Exception as e:
            print(f"❌ {test_name} failed with exception: {e}")
    
    print("\n" + "=" * 60)
    print(f"📊 Integration Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All integration tests passed! Speechify is working correctly.")
        return 0
    else:
        print("⚠️  Some integration tests failed. Please check the issues above.")
        return 1

if __name__ == "__main__":
    sys.exit(main()) 