# Speech-to-Text Transcriber with Node.js, Python, and Ollama

This application provides a simple web interface to transcribe audio files using a combination of Speech Recognition for initial transcription and a local Llama model (via Ollama) for text refinement, summarization, and action item extraction.

## Application Architecture:

*   **Frontend (HTML/JS/CSS):** A straightforward web page for uploading audio files and displaying structured transcription results.
*   **Backend (Node.js/Express/Multer):** Handles file uploads, executes the Python transcription script, and serves the frontend.
*   **Core Logic (Python/SpeechRecognition/pydub/ollama):** Performs audio-to-text conversion and then refines the raw text using a local Llama model.

## Features:

*   Upload various audio formats (converted to WAV internally).
*   Raw audio transcription.
*   Llama-powered text refinement:
    *   Correction of spelling and grammatical errors.
    *   Punctuation insertion.
    *   Speaker diarization (basic).
    *   Removal of filler words.
    *   3-5 bullet point summary.
    *   Extraction of action items.
*   Structured JSON output.

## Project Structure:

```
/transcriber-app
|-- /public
|   |-- index.html
|-- /uploads
|-- server.js
|-- transcriber.py
|-- package.json
|-- README.md
```

## Setup and Installation:

Follow these steps to get the application up and running on your local machine.

### 1. Navigate to the project folder:

```bash
cd transcriber-app
```

### 2. Node.js Dependencies:

Install the required Node.js packages (Express and Multer):

```bash
npm install
```

### 3. Python Environment:

It is highly recommended to use a virtual environment for Python dependencies.

```bash
# Create a virtual environment
python -m venv venv

# Activate the virtual environment
# On Windows:
vox.exe venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install Python libraries
pip install SpeechRecognition ollama pydub
```

### 4. System Dependency (FFmpeg):

The `pydub` library requires FFmpeg to handle various audio formats. Install it according to your operating system:

*   **On macOS (with Homebrew):**
    ```bash
    brew install ffmpeg
    ```

*   **On Ubuntu/Debian:**
    ```bash
    sudo apt update && sudo apt install ffmpeg
    ```

*   **On Windows:**
    Download FFmpeg from the official website (https://ffmpeg.org/download.html) and add the `bin` directory to your system's PATH environment variable. A common approach is to download a build (e.g., from gyan.dev/ffmpeg/builds/) and extract it, then update your PATH.

### 5. Ollama Setup:

Ensure your local Ollama server is running and you have a Llama model downloaded. The `transcriber.py` script is configured to use `llama3`.

```bash
ollama run llama3
```

### 6. Run the Application:

Once all dependencies are installed and Ollama is running, start the Node.js server:

```bash
node server.js
```

### 7. Access the Application:

Open your web browser and navigate to:

```
http://localhost:3000
```

You can now upload an audio file for transcription.
