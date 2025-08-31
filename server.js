const express = require('express');
const multer = require('multer');
const { exec } = require('child_process');
const path = require('path');
const fs = require('fs');

const app = express();
const port = 3000;

// Ensure uploads directory exists
const uploadDir = path.join(__dirname, 'uploads');
if (!fs.existsSync(uploadDir)) {
    fs.mkdirSync(uploadDir);
}

// Set up Multer for file uploads
const storage = multer.diskStorage({
    destination: function (req, file, cb) {
        cb(null, uploadDir);
    },
    filename: function (req, file, cb) {
        cb(null, Date.now() + '-' + file.originalname);
    }
});
const upload = multer({ storage: storage });

// Serve static files from the public directory
app.use(express.static(path.join(__dirname, 'public')));

// Transcribe endpoint
app.post('/transcribe', upload.single('audio'), (req, res) => {
    if (!req.file) {
        return res.status(400).send('No audio file uploaded.');
    }

    const audioFilePath = req.file.path;
    console.log(`Received audio file: ${audioFilePath}`);

    // Execute Python script
    const pythonScriptPath = path.join(__dirname, 'transcriber.py');
    const command = `python "${pythonScriptPath}" "${audioFilePath}"`;

    exec(command, (error, stdout, stderr) => {
        if (error) {
            console.error(`exec error: ${error}`);
            // Attempt to read stderr for a more informative error message
            if (stderr) {
                console.error(`Python stderr: ${stderr}`);
                return res.status(500).send(`Transcription failed: ${stderr}`);
            } else {
                return res.status(500).send(`Transcription failed: ${error.message}`);
            }
        }
        if (stderr) {
            console.warn(`Python stderr (warning): ${stderr}`);
        }

        try {
            const result = JSON.parse(stdout);
            // Delete the uploaded audio file after successful processing
            fs.unlink(audioFilePath, (err) => {
                if (err) {
                    console.error(`Error deleting file ${audioFilePath}:`, err);
                }
            });
            res.json(result);
        } catch (parseError) {
            console.error(`JSON parse error: ${parseError}`);
            console.error(`Python stdout: ${stdout}`);
            // Delete the uploaded audio file even if JSON parsing fails
            fs.unlink(audioFilePath, (err) => {
                if (err) {
                    console.error(`Error deleting file ${audioFilePath}:`, err);
                }
            });
            res.status(500).send('Failed to parse transcription result.');
        }
    });
});

app.listen(port, () => {
    console.log(`Server listening at http://localhost:${port}`);
});
