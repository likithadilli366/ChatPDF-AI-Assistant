# ChatPDF – AI Document Assistant

**Live application:** https://chatpdf-ai-assistant.onrender.com  
**GitHub repository:** https://github.com/likithadilli366/ChatPDF-AI-Assistant

ChatPDF is a Flask web application for exploring text-based PDF documents. Upload a PDF, ask questions about its contents, view relevant source page references, and generate an extractive summary.

## Live demo

👉 https://chatpdf-ai-assistant.onrender.com

> The live URL is supplied by the project owner. A Render free web service may take a little time to wake up after inactivity.

## Features

- Upload PDF files up to 15 MB
- Extract selectable text from PDF pages
- Split text into overlapping chunks while retaining page numbers
- Retrieve relevant passages using TF-IDF and cosine similarity
- Ask questions about the uploaded document
- Display source page references
- Generate an extractive summary
- Responsive HTML, CSS, and JavaScript interface
- No paid AI API key required

## Technology stack

| Technology | Purpose |
|---|---|
| Python 3.12 | Backend language |
| Flask | Web framework |
| PyMuPDF | PDF text extraction |
| Scikit-learn | TF-IDF and similarity search |
| NumPy | Numerical operations |
| HTML5, CSS3, JavaScript | Frontend |
| Gunicorn | Production WSGI server |
| Render | Cloud hosting |

## Project structure

```text
ChatPDF-AI-Assistant/
├── app.py
├── requirements.txt
├── Procfile
├── .python-version
├── .gitignore
├── README.md
├── templates/
│   └── index.html
└── static/
    ├── css/
    │   └── style.css
    └── js/
        └── script.js
```

## Run locally

### 1. Clone the repository

```bash
git clone https://github.com/likithadilli366/ChatPDF-AI-Assistant.git
cd ChatPDF-AI-Assistant
```

### 2. Create and activate a virtual environment

Windows PowerShell:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

macOS/Linux:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 4. Run the application

```bash
python app.py
```

Open http://127.0.0.1:5000 in your browser.

## How to use

1. Open the application and upload a text-based PDF.
2. Wait for the document to be processed.
3. Type a question or choose a suggested question.
4. Review the matching passages and their page references.
5. Select **Summarize PDF** to generate an extractive summary.
6. Remove the current document before uploading another one.

## How it works

1. PyMuPDF extracts selectable text from each PDF page.
2. Text is divided into overlapping chunks, with each chunk retaining its page number.
3. Scikit-learn creates TF-IDF vectors for the chunks.
4. The user's question is converted into a TF-IDF vector.
5. Cosine similarity ranks document chunks by relevance.
6. The application returns matching passages and their source page numbers.

The summary feature selects representative sentences from the extracted text.

**Technical note:** This version uses retrieval-based document search; it does not use a generative large language model (LLM). It returns relevant passages from the PDF rather than generating free-form answers. Scanned/image-only PDFs are not supported because OCR is not included.

## Render deployment

This project is configured for a Render Python Web Service.

| Setting | Value |
|---|---|
| Repository | `https://github.com/likithadilli366/ChatPDF-AI-Assistant` |
| Branch | `main` |
| Runtime | Python 3 |
| Build command | `pip install -r requirements.txt` |
| Start command | `gunicorn --workers 1 --threads 4 --timeout 120 app:app` |

Set this environment variable in Render:

- `SECRET_KEY`: a long, randomly generated secret. Keep it private and do not commit it to GitHub.

The `.python-version` file requests Python 3.12.10. See the [official Render Flask deployment guide](https://render.com/docs/deploy-flask).

## Resume description

**ChatPDF – AI Document Assistant | Python, Flask, Scikit-learn, PyMuPDF, HTML, CSS, JavaScript**

- Developed a web-based PDF document assistant using Python and Flask.
- Implemented PDF text extraction, overlapping text chunking, and TF-IDF-based retrieval using cosine similarity.
- Added document question search, source page references, and extractive summaries.
- Built a responsive frontend using HTML, CSS, and JavaScript and deployed the application on Render.

**Live demo:** https://chatpdf-ai-assistant.onrender.com  
**Source code:** https://github.com/likithadilli366/ChatPDF-AI-Assistant

## Limitations and future improvements

- Supports PDFs with selectable text; OCR can be added for scanned PDFs.
- Document data is held in process memory and may be lost when the service restarts or redeploys.
- This is an educational and portfolio project. Production use should add authentication, per-user document isolation, persistent storage, rate limiting, and stronger file validation.
- Future enhancements could include semantic embeddings, a vector database, optional LLM-generated answers, multiple-document search, and conversation history.

## License

For educational and portfolio use.
