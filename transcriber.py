import speech_recognition as sr
from pydub import AudioSegment
import ollama
import sys
import os
import json

def convert_audio_to_wav(audio_path):
    try:
        # Determine the file format from the extension
        file_extension = os.path.splitext(audio_path)[1].lower()
        if file_extension not in ['.wav', '.mp3', '.mp4', '.m4a', '.flac']:
            raise ValueError(f"Unsupported audio format: {file_extension}. Supported formats are .wav, .mp3, .mp4, .m4a, .flac.")

        # Load the audio file
        audio = AudioSegment.from_file(audio_path, format=file_extension[1:]) # [1:] to remove the dot
        
        # Create a temporary WAV file path
        wav_path = audio_path + ".wav"
        audio.export(wav_path, format="wav")
        return wav_path
    except Exception as e:
        print(f"Error converting audio to WAV: {e}", file=sys.stderr)
        sys.exit(1)

def transcribe_audio(audio_path):
    r = sr.Recognizer()
    with sr.AudioFile(audio_path) as source:
        audio = r.record(source)
    try:
        return r.recognize_google(audio)
    except sr.UnknownValueError:
        print("Speech Recognition could not understand audio", file=sys.stderr)
        sys.exit(1)
    except sr.RequestError as e:
        print(f"Could not request results from Google Speech Recognition service; {e}", file=sys.stderr)
        sys.exit(1)

def refine_text_with_llama(raw_text):
    prompt = f"""You are an expert transcription-enhancement AI. Your only job is to take a raw, messy speech-to-text transcript and transform it into a clean, readable, and structured JSON document.

Follow these instructions exactly:

Correct Mistakes: Fix obvious spelling and grammatical errors from the raw text.

Add Punctuation: Insert all necessary punctuation (periods, commas, question marks) to create fluent sentences and paragraphs.

Speaker Diarization: Analyze the text for changes in speaker. If you detect a change, start a new paragraph with a label like "Speaker 1:", "Speaker 2:", etc. If you can't be sure, label the whole text as "Speaker 1:".

Remove Filler Words: Delete filler words like "um", "uh", "ah", and "you know" unless they are critical for the meaning.

Generate a Summary: Provide a concise, 3-5 bullet point summary of the key topics discussed in the transcript.

Extract Action Items: Identify any tasks, commitments, or clear action items mentioned. List them in a dedicated array. If there are no action items, return an empty array.

Your final output must be ONLY a single, valid JSON object. Do not include any introductory text, backticks, or explanations.

The required JSON structure is:
{{
"formatted_transcript": "The full, cleaned, and paragraph-formatted text with speaker labels...",
"summary": [
"A bullet point summary of the first key topic.",
"Another bullet point for the second topic."
],
"action_items": [
"An identified action item from the text.",
"Another identified action item."
]
}}

Now, process the following raw transcript:

---RAW TRANSCRIPT---
{raw_text}
---END RAW TRANSCRIPT---"""
    try:
        response = ollama.chat(model='codegemma', messages=[{'role': 'user', 'content': prompt}])
        return response['message']['content']
    except Exception as e:
        print(f"Error communicating with Ollama: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python transcriber.py <audio_file_path>", file=sys.stderr)
        sys.exit(1)

    audio_file_path = sys.argv[1].strip('\"\'') # Strip quotes
    temp_wav_file = None

    try:
        # Step 1: Convert to WAV if necessary and transcribe
        # SpeechRecognition library generally works best with WAV. pydub handles conversion.
        # Check if the file is already WAV, if not, convert it.
        if not audio_file_path.lower().endswith('.wav'):
            temp_wav_file = convert_audio_to_wav(audio_file_path)
            raw_text = transcribe_audio(temp_wav_file)
        else:
            raw_text = transcribe_audio(audio_file_path)
        
        # Step 2: Refine text with Llama
        refined_json_string = refine_text_with_llama(raw_text)
        # Remove markdown wrappers if Ollama returns them
        if refined_json_string.startswith('```json') and refined_json_string.endswith('```'):
            refined_json_string = refined_json_string[len('```json'):-len('```')].strip()
        elif refined_json_string.startswith('```') and refined_json_string.endswith('```'):
            refined_json_string = refined_json_string[len('```'):-len('```')].strip()
        print(refined_json_string)

    finally:
        # Clean up temporary WAV file if it was created
        if temp_wav_file and os.path.exists(temp_wav_file):
            os.remove(temp_wav_file)
