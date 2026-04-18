from dotenv import load_dotenv
from datetime import datetime
import os

# Import namespaces
import azure.cognitiveservices.speech as speechsdk
from playsound import playsound

# Set to True to use microphone, False to use audio file
USE_MICROPHONE = True


def main():
    try:
        global speech_config

        # Get Configuration Settings
        load_dotenv()
        ai_key = os.getenv('SPEECH_KEY')
        ai_region = os.getenv('SPEECH_REGION')

        # Configure speech service
        speech_config = speechsdk.SpeechConfig(subscription=ai_key, region=ai_region)
        print('Ready to use speech service in:', speech_config.region)

        # Get spoken input
        command = TranscribeCommand()

        # Flexibly check if the command is about time
        if 'time' in command.lower():
            TellTime()

    except Exception as ex:
        print("Error:", ex)


def TranscribeCommand():
    command = ''

    # Play the audio file
    if not USE_MICROPHONE:
        current_dir = os.getcwd()
        audio_file = os.path.join(current_dir, 'time.wav')
        playsound(audio_file)

    # Configure speech recognition
    if USE_MICROPHONE:
        print("Listening from microphone... Please say something like: 'What time is it?'")
        audio_config = speechsdk.AudioConfig(use_default_microphone=True)
    else:
        audio_config = speechsdk.AudioConfig(filename='time.wav')

    speech_recognizer = speechsdk.SpeechRecognizer(speech_config=speech_config, audio_config=audio_config)

    # Process speech input
    result = speech_recognizer.recognize_once_async().get()

    # Return the command
    print('Recognizing command...')
    if result.reason == speechsdk.ResultReason.RecognizedSpeech:
        command = result.text
        print("Recognized command:", command)
    else:
        print("Recognition failed:", result.reason)
        if result.reason == speechsdk.ResultReason.Canceled:
            cancellation = result.cancellation_details
            print("Cancellation reason:", cancellation.reason)
            print("Error details:", cancellation.error_details)

    return command


def TellTime():
    now = datetime.now()
    response_text = 'The time is {}:{:02d}'.format(now.hour, now.minute)

    # Configure speech synthesis
    speech_config.speech_synthesis_voice_name = 'en-US-JennyNeural'

    # Synthesize spoken output
    synthesizer = speechsdk.SpeechSynthesizer(speech_config=speech_config)
    result = synthesizer.speak_text_async(response_text).get()  # Wait for it to finish

    # Check result status
    if result.reason == speechsdk.ResultReason.SynthesizingAudioCompleted:
        print("Speech synthesized for:", response_text)
    elif result.reason == speechsdk.ResultReason.Canceled:
        cancellation = result.cancellation_details
        print("Speech synthesis canceled:", cancellation.reason)
        if cancellation.reason == speechsdk.CancellationReason.Error:
            print("Error details:", cancellation.error_details)

    # Print the response
    print(response_text)


if __name__ == "__main__":
    main()
