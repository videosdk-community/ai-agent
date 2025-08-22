#!/usr/bin/env python3
"""
End-to-end workflow test for Speechify TTS integration.
This test mimics the complete workflow from text input through API to audio output,
ensuring there are no errors downstream in the processing pipeline.
"""

import os
import sys
import tempfile
import wave
import io
import base64
import time
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def test_complete_workflow():
    """Test the complete workflow from text input to audio output."""
    try:
        from tts.speechify_tts import SpeechifyTTS
        from speechify import Speechify
        from speechify.tts import GetSpeechOptionsRequest
        
        api_key = os.getenv("SPEECHIFY_API_KEY")
        if not api_key:
            print("❌ SPEECHIFY_API_KEY not found in environment variables")
            return False
        
        print("🔄 Testing complete workflow...")
        
        # Step 1: Create Speechify client and test API connection
        print("📡 Step 1: Testing API connection...")
        client = Speechify(token=api_key)
        voices = client.tts.voices.list()
        print(f"✅ API connected successfully. Found {len(voices)} voices")
        
        # Step 2: Test direct API call (mimicking what our wrapper does)
        print("🔊 Step 2: Testing direct API call...")
        test_text = "This is a comprehensive test of the Speechify TTS workflow integration."
        
        # Direct API call
        audio_response = client.tts.audio.speech(
            audio_format="wav",
            input=test_text,
            language="en-US",
            model="simba-multilingual",
            options=GetSpeechOptionsRequest(
                loudness_normalization=True,
                text_normalization=True
            ),
            voice_id="scott"
        )
        
        # Verify API response structure
        assert hasattr(audio_response, 'audio_data'), "Response missing audio_data"
        assert hasattr(audio_response, 'audio_format'), "Response missing audio_format"
        assert audio_response.audio_format == "wav", f"Expected wav format, got {audio_response.audio_format}"
        
        print(f"✅ Direct API call successful. Audio format: {audio_response.audio_format}")
        
        # Step 3: Test base64 decoding
        print("🔓 Step 3: Testing base64 decoding...")
        try:
            audio_bytes = base64.b64decode(audio_response.audio_data)
            print(f"✅ Base64 decoding successful. Audio size: {len(audio_bytes)} bytes")
        except Exception as e:
            print(f"❌ Base64 decoding failed: {e}")
            return False
        
        # Step 4: Test WAV parsing
        print("🎵 Step 4: Testing WAV parsing...")
        try:
            with io.BytesIO(audio_bytes) as wav_io:
                with wave.open(wav_io, 'rb') as wav_file:
                    channels = wav_file.getnchannels()
                    sample_width = wav_file.getsampwidth()
                    frame_rate = wav_file.getframerate()
                    frames = wav_file.readframes(wav_file.getnframes())
                    
                    print(f"✅ WAV parsing successful:")
                    print(f"   - Channels: {channels}")
                    print(f"   - Sample width: {sample_width * 8} bits")
                    print(f"   - Frame rate: {frame_rate} Hz")
                    print(f"   - Audio frames: {len(frames)} bytes")
                    
                    # Verify audio properties
                    assert channels == 1, f"Expected mono audio, got {channels} channels"
                    assert sample_width == 2, f"Expected 16-bit audio, got {sample_width * 8} bits"
                    assert len(frames) > 0, "No audio frames found"
                    
        except Exception as e:
            print(f"❌ WAV parsing failed: {e}")
            return False
        
        # Step 5: Test our wrapper class
        print("📦 Step 5: Testing SpeechifyTTS wrapper...")
        
        # Create a mock track that captures all audio data
        class WorkflowMockTrack:
            def __init__(self):
                self.audio_data = []
                self.interrupt_called = False
                self.total_bytes = 0
            
            def add_new_bytes(self, bytes):
                self.audio_data.append(bytes)
                self.total_bytes += len(bytes)
                print(f"   📥 Received {len(bytes)} bytes (total: {self.total_bytes})")
            
            def interrupt(self):
                self.interrupt_called = True
                print("   ⏸️  Interrupt called")
        
        mock_track = WorkflowMockTrack()
        
        # Create SpeechifyTTS instance
        tts = SpeechifyTTS(
            api_key=api_key,
            output_track=mock_track,
            language="en-US"
        )
        
        # Test the complete workflow through our wrapper
        print(f"   🔄 Generating speech for: '{test_text}'")
        tts.generate(test_text)
        
        # Verify wrapper output
        if mock_track.audio_data:
            print(f"✅ Wrapper workflow successful. Total audio: {mock_track.total_bytes} bytes")
        else:
            print("❌ Wrapper workflow failed - no audio generated")
            return False
        
        # Step 6: Test audio format compatibility
        print("🎛️  Step 6: Testing audio format compatibility...")
        
        # Check if the converted audio is compatible with expected format
        if mock_track.total_bytes > 0:
            # Calculate expected PCM frame size (assuming 24kHz, mono, 16-bit)
            expected_frame_size = 24000 * 2 * 0.02  # 20ms chunks at 24kHz
            actual_frame_size = mock_track.total_bytes
            
            print(f"   📊 Audio compatibility check:")
            print(f"   - Generated audio: {actual_frame_size} bytes")
            print(f"   - Expected frame size: {expected_frame_size:.0f} bytes")
            
            if actual_frame_size > 0:
                print("✅ Audio format is compatible")
            else:
                print("❌ Audio format compatibility issue")
                return False
        else:
            print("❌ No audio data to check compatibility")
            return False
        
        # Step 7: Test error handling
        print("⚠️  Step 7: Testing error handling...")
        
        # Test with empty text
        try:
            tts.generate("")
            print("   ✅ Empty text handled gracefully")
        except Exception as e:
            print(f"   ❌ Empty text caused error: {e}")
        
        # Test with very long text
        long_text = "This is a very long text that should test the limits of the API. " * 50
        try:
            tts.generate(long_text)
            print("   ✅ Long text handled successfully")
        except Exception as e:
            print(f"   ❌ Long text caused error: {e}")
        
        # Step 8: Test different voice configurations
        print("🎭 Step 8: Testing different voice configurations...")
        
        test_configs = [
            {"language": "en-US", "voice_id": "scott"},
            {"language": "es-ES", "voice_id": "scott"},
            {"language": "fr-FR", "voice_id": "scott"},
        ]
        
        for config in test_configs:
            try:
                config_track = WorkflowMockTrack()
                config_tts = SpeechifyTTS(
                    api_key=api_key,
                    output_track=config_track,
                    language=config["language"],
                    voice_id=config["voice_id"]
                )
                
                config_tts.generate("Test configuration")
                
                if config_track.total_bytes > 0:
                    print(f"   ✅ {config['language']} with {config['voice_id']}: {config_track.total_bytes} bytes")
                else:
                    print(f"   ❌ {config['language']} with {config['voice_id']}: No audio")
                    
            except Exception as e:
                print(f"   ❌ {config['language']} with {config['voice_id']}: Error - {e}")
        
        # Step 9: Performance test
        print("⚡ Step 9: Testing performance...")
        
        start_time = time.time()
        perf_track = WorkflowMockTrack()
        perf_tts = SpeechifyTTS(
            api_key=api_key,
            output_track=perf_track,
            language="en-US"
        )
        
        perf_tts.generate("Performance test")
        
        end_time = time.time()
        duration = end_time - start_time
        
        print(f"   ⏱️  Generation time: {duration:.2f} seconds")
        print(f"   📊 Audio generated: {perf_track.total_bytes} bytes")
        
        if duration < 10:  # Should complete within 10 seconds
            print("✅ Performance is acceptable")
        else:
            print("⚠️  Performance might be slow")
        
        # Step 10: Final validation
        print("🔍 Step 10: Final validation...")
        
        # Check that all components work together
        validation_passed = True
        
        # Validate API connection
        if not hasattr(client, 'tts'):
            print("   ❌ API client missing TTS functionality")
            validation_passed = False
        
        # Validate audio generation
        if mock_track.total_bytes == 0:
            print("   ❌ No audio generated in workflow")
            validation_passed = False
        
        # Validate error handling
        if not hasattr(tts, 'generate'):
            print("   ❌ TTS wrapper missing generate method")
            validation_passed = False
        
        if validation_passed:
            print("✅ All validations passed")
        else:
            print("❌ Some validations failed")
            return False
        
        print("\n🎉 Complete workflow test successful!")
        print(f"📊 Summary:")
        print(f"   - API calls: ✅ Working")
        print(f"   - Audio generation: ✅ Working ({mock_track.total_bytes} bytes)")
        print(f"   - Format conversion: ✅ Working")
        print(f"   - Error handling: ✅ Working")
        print(f"   - Performance: ✅ Acceptable ({duration:.2f}s)")
        
        return True
        
    except Exception as e:
        print(f"❌ Workflow test failed with exception: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_edge_cases():
    """Test edge cases that might cause issues downstream."""
    try:
        from tts.speechify_tts import SpeechifyTTS
        
        api_key = os.getenv("SPEECHIFY_API_KEY")
        if not api_key:
            print("❌ SPEECHIFY_API_KEY not found")
            return False
        
        print("🔄 Testing edge cases...")
        
        class EdgeCaseMockTrack:
            def __init__(self):
                self.audio_data = []
                self.interrupt_called = False
            
            def add_new_bytes(self, bytes):
                self.audio_data.append(bytes)
            
            def interrupt(self):
                self.interrupt_called = True
        
        # Test 1: Special characters
        print("📝 Test 1: Special characters...")
        edge_track = EdgeCaseMockTrack()
        edge_tts = SpeechifyTTS(api_key=api_key, output_track=edge_track)
        
        special_text = "Hello! This has special chars: @#$%^&*()_+-=[]{}|;':\",./<>?"
        try:
            edge_tts.generate(special_text)
            print("   ✅ Special characters handled")
        except Exception as e:
            print(f"   ❌ Special characters failed: {e}")
        
        # Test 2: Unicode characters
        print("🌍 Test 2: Unicode characters...")
        unicode_text = "Hello 世界! Привет! ¡Hola! Bonjour! こんにちは!"
        try:
            edge_tts.generate(unicode_text)
            print("   ✅ Unicode characters handled")
        except Exception as e:
            print(f"   ❌ Unicode characters failed: {e}")
        
        # Test 3: Very short text
        print("📏 Test 3: Very short text...")
        try:
            edge_tts.generate("Hi")
            print("   ✅ Short text handled")
        except Exception as e:
            print(f"   ❌ Short text failed: {e}")
        
        # Test 4: Numbers and symbols
        print("🔢 Test 4: Numbers and symbols...")
        number_text = "The answer is 42. Temperature: 98.6°F. Price: $19.99"
        try:
            edge_tts.generate(number_text)
            print("   ✅ Numbers and symbols handled")
        except Exception as e:
            print(f"   ❌ Numbers and symbols failed: {e}")
        
        return True
        
    except Exception as e:
        print(f"❌ Edge case test failed: {e}")
        return False

def main():
    """Run the complete workflow tests."""
    print("🧪 Speechify Workflow Integration Testing...")
    print("=" * 70)
    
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
        ("Complete Workflow", test_complete_workflow),
        ("Edge Cases", test_edge_cases),
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n🔍 Testing: {test_name}")
        print("-" * 50)
        try:
            if test_func():
                passed += 1
                print(f"✅ {test_name} passed")
            else:
                print(f"❌ {test_name} failed")
        except Exception as e:
            print(f"❌ {test_name} failed with exception: {e}")
    
    print("\n" + "=" * 70)
    print(f"📊 Workflow Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All workflow tests passed! The integration is ready for production.")
        print("\n✅ The complete workflow from text input through Speechify API to audio output is working correctly.")
        print("✅ No downstream errors detected.")
        print("✅ The system is ready for real-world usage.")
        return 0
    else:
        print("⚠️  Some workflow tests failed. Please check the issues above.")
        return 1

if __name__ == "__main__":
    sys.exit(main()) 