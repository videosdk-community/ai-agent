#!/usr/bin/env python3
"""
Simple test script to verify the TTS migration works correctly.
"""

import os
import sys
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def test_imports():
    """Test that all required modules can be imported."""
    try:
        from tts.tts import TTS
        from tts.elevenlabs_tts import ElevenLabsTTS
        from tts.speechify_tts import SpeechifyTTS
        print("✅ All TTS modules imported successfully")
        return True
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False

def test_environment_variables():
    """Test that environment variables are properly configured."""
    elevenlabs_key = os.getenv("ELEVENLABS_API_KEY")
    speechify_key = os.getenv("SPEECHIFY_API_KEY")
    
    print(f"ElevenLabs API Key: {'✅ Set' if elevenlabs_key else '❌ Not set'}")
    print(f"Speechify API Key: {'✅ Set' if speechify_key else '❌ Not set'}")
    
    if not elevenlabs_key and not speechify_key:
        print("❌ No TTS API keys found. Please set either ELEVENLABS_API_KEY or SPEECHIFY_API_KEY")
        return False
    
    return True

def test_tts_instantiation():
    """Test that TTS classes can be instantiated."""
    try:
        # Test ElevenLabs TTS
        if os.getenv("ELEVENLABS_API_KEY"):
            from tts.elevenlabs_tts import ElevenLabsTTS
            from videosdk.stream import MediaStreamTrack
            
            # Create a mock track
            class MockTrack:
                def add_new_bytes(self, bytes):
                    pass
            
            tts = ElevenLabsTTS(
                api_key=os.getenv("ELEVENLABS_API_KEY"),
                output_track=MockTrack()
            )
            print("✅ ElevenLabs TTS instantiated successfully")
        
        # Test Speechify TTS
        if os.getenv("SPEECHIFY_API_KEY"):
            from tts.speechify_tts import SpeechifyTTS
            
            tts = SpeechifyTTS(
                api_key=os.getenv("SPEECHIFY_API_KEY"),
                output_track=MockTrack()
            )
            print("✅ Speechify TTS instantiated successfully")
        
        return True
    except Exception as e:
        print(f"❌ TTS instantiation error: {e}")
        return False

def test_main_import():
    """Test that main.py can be imported without errors."""
    try:
        # This will test the imports in main.py
        from main import run, destroy
        print("✅ Main module imports successfully")
        return True
    except Exception as e:
        print(f"❌ Main module import error: {e}")
        return False

def main():
    """Run all tests."""
    print("🧪 Testing TTS Migration...")
    print("=" * 50)
    
    tests = [
        ("Module Imports", test_imports),
        ("Environment Variables", test_environment_variables),
        ("TTS Instantiation", test_tts_instantiation),
        ("Main Module Import", test_main_import),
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
    
    print("\n" + "=" * 50)
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! Migration is ready.")
        return 0
    else:
        print("⚠️  Some tests failed. Please check the issues above.")
        return 1

if __name__ == "__main__":
    sys.exit(main()) 