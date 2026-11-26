# ChatPDF – AI Document Assistant

A Flask-based PDF document assistant. Upload a text-based PDF, ask questions about its content, view relevant page references, and generate an extractive summary.

## Features

- Upload PDF files up to 15 MB
- Extract text and split it into overlapping chunks
- Retrieve relevant passages using TF-IDF and cosine similarity
- Ask questions about the uploaded document
- Display source page references
- Generate a lightweight extractive summary
- Responsive HTML, CSS, and JavaScript interface
- No paid AI API key required

## Technology

- Python and Flask
- PyMuPDF for PDF text extraction
- Scikit-learn and TF-IDF for document retrieval
- NumPy
- HTML, CSS, JavaScript
- Gunicorn for production serving

## Project structure

```text
ChatPDF-AI-Assistant/
├── app.py
├── requirements.txt
├── Procfile
├── README.md
├── .gitignore
├── templates/
│   └── index.html
└── static/
    ├── css/
    │   └── style.css
    └── js/
        └── script.js
```

## Run locally

1. Install Python 3.10 or newer.
2. Open this folder in VS Code.
3. Create and activate a virtual environment.

Windows:

```bash
py -m venv venv
venv\Scripts\activate
```

macOS/Linux:

```bash
python3 -m venv venv
source venv/bin/activate
```

4. Install dependencies:

```bash
pip install -r requirements.txt
```

5. Start the app:

```bash
python app.py
```

6. Open `http://127.0.0.1:5000` in your browser.

## How it works

1. PyMuPDF extracts selectable text from each PDF page.
2. The text is split into overlapping chunks while retaining page numbers.
3. Scikit-learn creates TF-IDF vectors for the chunks.
4. A user's question is vectorized and compared with the document chunks using cosine similarity.
5. The best matching passages are returned with their page references.
6. The summary feature selects representative sentences from the document.

This is a lightweight retrieval-based assistant, not a generative large language model. It returns relevant source passages so users can verify the information in the PDF. Scanned/image-only PDFs require OCR, which is not included in this version.

## GitHub upload

Create a new empty repository on GitHub, then run these commands in the project folder:

```bash
git init
git add .
git commit -m "Initial commit - ChatPDF AI Assistant"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/ChatPDF-AI-Assistant.git
git push -u origin main
```

Replace `YOUR-USERNAME` with your GitHub username.

## Deploy on Render

1. Push the project to GitHub.
2. Sign in to Render and create a new **Web Service**.
3. Connect the GitHub repository.
4. Choose the Python runtime.
5. Set the build command:

```bash
pip install -r requirements.txt
```

6. Set the start command:

```bash
gunicorn --workers 1 --threads 4 --timeout 120 app:app
```

7. Add an environment variable:

```text
SECRET_KEY = a-long-random-secret-value
```

8. Select an available free instance option if offered to your account and region.
9. Click **Deploy** and wait for the build to finish.
10. Open the generated `onrender.com` URL.

Render free services may sleep when idle and can take time to wake up. Free-instance availability and limits can change.

## Important deployment notes

- The app currently keeps parsed document data in process memory. Use one Gunicorn worker as configured in the Procfile.
- Uploaded document data is temporary and may disappear when the service restarts or redeploys.
- For production or multiple users, move document storage and processing state to persistent storage, add authentication, rate limiting, and stronger isolation between users.
- Do not upload confidential or sensitive documents to a public demo.

## Resume description

**ChatPDF – AI Document Assistant**
- Developed a PDF question-answering web application using Python, Flask, PyMuPDF, and Scikit-learn.
- Implemented PDF text extraction, overlapping text chunking, TF-IDF similarity retrieval, and page-level source references.
- Built a responsive interface with HTML, CSS, and JavaScript, including document upload, question answering, and extractive summaries.
- Deployed the application using Gunicorn and Render.

## Future improvements

- Add OCR for scanned PDFs.
- Add semantic embeddings and a vector database.
- Integrate a large language model for natural-language answer generation.
- Add user authentication and persistent document storage.
- Support multiple PDFs and conversation history.

## License

This project is provided for educational and portfolio use.
