from dotenv import load_dotenv
from datetime import datetime
import os
import pygame
import azure.cognitiveservices.speech as speech_sdk

# Set to True to use microphone, False to use audio file ('station.wav')
USE_MICROPHONE = False

def play_audio(audioFile):
    # Play audio file using pygame
    pygame.mixer.init()
    pygame.mixer.music.load(audioFile)
    pygame.mixer.music.play()
    while pygame.mixer.music.get_busy():  # Wait for the audio to finish playing
        pygame.time.Clock().tick(10)  # Check every 100ms

def main():
    try:
        global speech_config
        global translation_config

        # Get Configuration Settings
        load_dotenv()
        ai_key = os.getenv('SPEECH_KEY')
        ai_region = os.getenv('SPEECH_REGION')

        # Configure translation
        translation_config = speech_sdk.translation.SpeechTranslationConfig(ai_key, ai_region)
        translation_config.speech_recognition_language = 'en-US'
        translation_config.add_target_language('fr')
        translation_config.add_target_language('es')
        translation_config.add_target_language('hi')
        print('Ready to translate from', translation_config.speech_recognition_language)

        # Configure speech synthesis
        speech_config = speech_sdk.SpeechConfig(ai_key, ai_region)

        # User input loop
        targetLanguage = ''
        while targetLanguage != 'quit':
            targetLanguage = input('\nEnter a target language\n fr = French\n es = Spanish\n hi = Hindi\n Enter anything else to stop\n').lower()
            if targetLanguage in translation_config.target_languages:
                Translate(targetLanguage)
            else:
                targetLanguage = 'quit'
                
    except Exception as ex:
        print("Error:", ex)

def Translate(targetLanguage):
    translation = ''

    # --- Play audio file if not using microphone ---
    if not USE_MICROPHONE:
        current_dir = os.getcwd()
        audio_path = os.path.join(current_dir, 'station.wav')
        play_audio(audio_path)
        audio_config = speech_sdk.AudioConfig(filename=audio_path)
    else:
        print("Listening from microphone... Speak now.")
        audio_config = speech_sdk.AudioConfig(use_default_microphone=True)

    # --- Configure translation recognizer ---
    translator = speech_sdk.translation.TranslationRecognizer(translation_config, audio_config=audio_config)

    # --- Process speech input ---
    result = translator.recognize_once_async().get()

    if result.reason == speech_sdk.ResultReason.TranslatedSpeech:
        print('Original:', result.text)
        translation = result.translations[targetLanguage]
        print('Translated:', translation)
    else:
        print("Translation failed:", result.reason)
        if result.reason == speech_sdk.ResultReason.Canceled:
            cancellation = result.cancellation_details
            print("Cancellation reason:", cancellation.reason)
            print("Error details:", cancellation.error_details)
        return

    # --- Synthesize translation ---
    voices = {
        "fr": "fr-FR-HenriNeural",
        "es": "es-ES-ElviraNeural",
        "hi": "hi-IN-MadhurNeural"
    }
    voice = voices.get(targetLanguage)
    if voice:
        speech_config.speech_synthesis_voice_name = voice
    else:
        print("No voice configured for", targetLanguage)
        return

    # --- Speak the translated text ---
    speech_synthesizer = speech_sdk.SpeechSynthesizer(speech_config)
    speak = speech_synthesizer.speak_text_async(translation).get()

    if speak.reason == speech_sdk.ResultReason.SynthesizingAudioCompleted:
        print("Translation spoken successfully.")
    else:
        print("Synthesis error:", speak.reason)

if __name__ == "__main__":
    main()
