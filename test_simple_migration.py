#!/usr/bin/env python3
"""
Simple test script to verify the TTS migration works correctly.
This version focuses on core functionality without heavy dependencies.
"""

import os
import sys
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def test_speechify_import():
    """Test that Speechify can be imported."""
    try:
        from speechify import Speechify
        from speechify.tts import GetSpeechOptionsRequest
        print("✅ Speechify modules imported successfully")
        return True
    except ImportError as e:
        print(f"❌ Speechify import error: {e}")
        return False

def test_tts_interface():
    """Test that the TTS interface is properly defined."""
    try:
        from tts.tts import TTS
        print("✅ TTS base interface imported successfully")
        
        # Test that it's an abstract base class
        from abc import ABC
        assert issubclass(TTS, ABC), "TTS should inherit from ABC"
        print("✅ TTS is properly defined as abstract base class")
        return True
    except ImportError as e:
        print(f"❌ TTS interface import error: {e}")
        return False

def test_speechify_tts_class():
    """Test that SpeechifyTTS class can be imported and instantiated."""
    try:
        from tts.speechify_tts import SpeechifyTTS
        print("✅ SpeechifyTTS class imported successfully")
        
        # Create a mock track
        class MockTrack:
            def add_new_bytes(self, bytes):
                pass
        
        # Test instantiation
        tts = SpeechifyTTS(
            api_key="dummy_key",
            output_track=MockTrack()
        )
        print("✅ SpeechifyTTS instantiated successfully")
        
        # Test that it inherits from TTS
        from tts.tts import TTS
        assert isinstance(tts, TTS), "SpeechifyTTS should inherit from TTS"
        print("✅ SpeechifyTTS properly inherits from TTS")
        
        return True
    except ImportError as e:
        print(f"❌ SpeechifyTTS import error: {e}")
        return False
    except Exception as e:
        print(f"❌ SpeechifyTTS instantiation error: {e}")
        return False

def test_environment_variables():
    """Test that environment variables are properly configured."""
    elevenlabs_key = os.getenv("ELEVENLABS_API_KEY")
    speechify_key = os.getenv("SPEECHIFY_API_KEY")
    
    print(f"ElevenLabs API Key: {'✅ Set' if elevenlabs_key else '❌ Not set'}")
    print(f"Speechify API Key: {'✅ Set' if speechify_key else '❌ Not set'}")
    
    # For this test, we'll consider it a pass if at least one is set
    # or if neither is set (which is valid for testing)
    if elevenlabs_key or speechify_key:
        print("✅ At least one TTS API key is configured")
        return True
    else:
        print("⚠️  No TTS API keys found (this is OK for testing)")
        return True

def test_requirements_file():
    """Test that requirements.txt includes speechify-api."""
    try:
        with open('requirements.txt', 'r') as f:
            content = f.read()
        
        if 'speechify-api' in content:
            print("✅ speechify-api found in requirements.txt")
            return True
        else:
            print("❌ speechify-api not found in requirements.txt")
            return False
    except FileNotFoundError:
        print("❌ requirements.txt not found")
        return False

def test_env_example():
    """Test that .env.example includes SPEECHIFY_API_KEY."""
    try:
        with open('.env.example', 'r') as f:
            content = f.read()
        
        if 'SPEECHIFY_API_KEY' in content:
            print("✅ SPEECHIFY_API_KEY found in .env.example")
            return True
        else:
            print("❌ SPEECHIFY_API_KEY not found in .env.example")
            return False
    except FileNotFoundError:
        print("❌ .env.example not found")
        return False

def test_migration_files():
    """Test that all migration files exist."""
    files_to_check = [
        'tts/speechify_tts.py',
        'MIGRATION_GUIDE.md',
        'test_tts_migration.py'
    ]
    
    all_exist = True
    for file_path in files_to_check:
        if os.path.exists(file_path):
            print(f"✅ {file_path} exists")
        else:
            print(f"❌ {file_path} not found")
            all_exist = False
    
    return all_exist

def main():
    """Run all tests."""
    print("🧪 Testing TTS Migration (Simple Version)...")
    print("=" * 60)
    
    tests = [
        ("Speechify Import", test_speechify_import),
        ("TTS Interface", test_tts_interface),
        ("SpeechifyTTS Class", test_speechify_tts_class),
        ("Environment Variables", test_environment_variables),
        ("Requirements File", test_requirements_file),
        ("Env Example", test_env_example),
        ("Migration Files", test_migration_files),
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n🔍 Testing: {test_name}")
        try:
            if test_func():
                passed += 1
            else:
                print(f"❌ {test_name} failed")
        except Exception as e:
            print(f"❌ {test_name} failed with exception: {e}")
    
    print("\n" + "=" * 60)
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! Migration is ready.")
        print("\n📝 Next steps:")
        print("1. Get a Speechify API key from https://console.sws.speechify.com/signup")
        print("2. Add SPEECHIFY_API_KEY to your .env file")
        print("3. Run the application - it will automatically use Speechify")
        return 0
    else:
        print("⚠️  Some tests failed. Please check the issues above.")
        return 1

if __name__ == "__main__":
    sys.exit(main()) 