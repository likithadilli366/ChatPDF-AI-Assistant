import os
import uuid
from collections import defaultdict

import fitz  # PyMuPDF
import numpy as np
from flask import Flask, jsonify, render_template, request, session
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-this-secret-before-production")
app.config["MAX_CONTENT_LENGTH"] = 15 * 1024 * 1024  # 15 MB
ALLOWED_EXTENSIONS = {"pdf"}

# Documents are kept in memory for this lightweight demo.
# Use persistent storage/database for a multi-worker or production-scale deployment.
DOCUMENTS = {}


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def split_into_chunks(text, page_number, chunk_words=180, overlap=35):
    words = text.split()
    if not words:
        return []
    chunks = []
    start = 0
    while start < len(words):
        part = words[start:start + chunk_words]
        if part:
            chunks.append({"text": " ".join(part), "page": page_number})
        if start + chunk_words >= len(words):
            break
        start += chunk_words - overlap
    return chunks


def extract_pdf(file_storage):
    pdf_bytes = file_storage.read()
    document = fitz.open(stream=pdf_bytes, filetype="pdf")
    page_texts = []
    chunks = []

    for page_index, page in enumerate(document):
        text = page.get_text("text").strip()
        if text:
            page_number = page_index + 1
            page_texts.append({"page": page_number, "text": text})
            chunks.extend(split_into_chunks(text, page_number))

    document.close()
    if not chunks:
        raise ValueError(
            "No selectable text was found. This PDF may contain scanned images. "
            "Please upload a text-based PDF."
        )

    vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
    matrix = vectorizer.fit_transform([item["text"] for item in chunks])

    return {
        "chunks": chunks,
        "vectorizer": vectorizer,
        "matrix": matrix,
        "pages": page_texts,
        "page_count": len(page_texts),
        "filename": secure_filename(file_storage.filename) or "document.pdf",
        "word_count": sum(len(item["text"].split()) for item in page_texts),
    }


def get_current_document():
    document_id = session.get("document_id")
    if not document_id:
        return None
    return DOCUMENTS.get(document_id)


def find_relevant_chunks(document, question, limit=4):
    query_vector = document["vectorizer"].transform([question])
    scores = cosine_similarity(query_vector, document["matrix"]).flatten()
    ranked_indices = np.argsort(scores)[::-1]

    results = []
    for index in ranked_indices[:limit]:
        score = float(scores[index])
        if score <= 0:
            continue
        chunk = document["chunks"][int(index)]
        results.append({
            "text": chunk["text"],
            "page": chunk["page"],
            "score": score,
        })
    return results


@app.route("/")
def home():
    document = get_current_document()
    info = None
    if document:
        info = {
            "filename": document["filename"],
            "page_count": document["page_count"],
            "word_count": document["word_count"],
        }
    return render_template("index.html", document=info)


@app.route("/api/upload", methods=["POST"])
def upload_pdf():
    if "file" not in request.files:
        return jsonify({"error": "Please choose a PDF file."}), 400

    file = request.files["file"]
    if not file.filename:
        return jsonify({"error": "No file was selected."}), 400
    if not allowed_file(file.filename):
        return jsonify({"error": "Only PDF files are supported."}), 400

    try:
        document = extract_pdf(file)
        document_id = str(uuid.uuid4())
        DOCUMENTS[document_id] = document
        old_id = session.get("document_id")
        if old_id:
            DOCUMENTS.pop(old_id, None)
        session["document_id"] = document_id

        return jsonify({
            "message": "Your PDF is ready. You can now ask questions.",
            "document": {
                "filename": document["filename"],
                "page_count": document["page_count"],
                "word_count": document["word_count"],
            },
        })
    except fitz.FileDataError:
        return jsonify({"error": "The PDF could not be read. Please try another file."}), 400
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400
    except Exception:
        app.logger.exception("PDF processing failed")
        return jsonify({"error": "Something went wrong while processing the PDF."}), 500


@app.route("/api/ask", methods=["POST"])
def ask_question():
    document = get_current_document()
    if not document:
        return jsonify({"error": "Upload a PDF before asking a question."}), 400

    data = request.get_json(silent=True) or {}
    question = (data.get("question") or "").strip()
    if not question:
        return jsonify({"error": "Please enter a question."}), 400
    if len(question) > 1000:
        return jsonify({"error": "Please keep your question under 1,000 characters."}), 400

    matches = find_relevant_chunks(document, question)
    if not matches:
        return jsonify({
            "answer": "I couldn't find relevant information for that question in this PDF. "
                      "Try using different keywords or asking about another section.",
            "sources": [],
        })

    answer_parts = []
    seen_pages = set()
    for match in matches[:3]:
        snippet = match["text"].strip()
        if len(snippet) > 650:
            snippet = snippet[:647].rsplit(" ", 1)[0] + "..."
        if snippet not in answer_parts:
            answer_parts.append(snippet)
        seen_pages.add(match["page"])

    answer = (
        "I found the following relevant information in your document:\n\n"
        + "\n\n".join(answer_parts)
        + "\n\nThis response is based on matching passages from your uploaded PDF. "
          "Review the cited pages for the full context."
    )

    return jsonify({
        "answer": answer,
        "sources": sorted(seen_pages),
    })


@app.route("/api/summary", methods=["GET"])
def summarize_document():
    document = get_current_document()
    if not document:
        return jsonify({"error": "Upload a PDF before generating a summary."}), 400

    # Lightweight extractive summary: select representative sentences from the PDF.
    sentences = []
    for page in document["pages"]:
        for sentence in page["text"].replace("\n", " ").split("."):
            cleaned = " ".join(sentence.split()).strip()
            if len(cleaned.split()) >= 8:
                sentences.append({"text": cleaned, "page": page["page"]})

    if not sentences:
        return jsonify({"error": "There is not enough readable text to summarize."}), 400

    sentence_vectorizer = TfidfVectorizer(stop_words="english")
    sentence_matrix = sentence_vectorizer.fit_transform([s["text"] for s in sentences])
    importance = np.asarray(sentence_matrix.sum(axis=1)).ravel()
    selected = np.argsort(importance)[::-1][:min(7, len(sentences))]
    selected = sorted(selected, key=lambda i: i)

    summary_items = []
    for index in selected:
        summary_items.append({
            "text": sentences[int(index)]["text"],
            "page": sentences[int(index)]["page"],
        })

    return jsonify({"summary": summary_items})


@app.route("/api/clear", methods=["POST"])
def clear_document():
    document_id = session.pop("document_id", None)
    if document_id:
        DOCUMENTS.pop(document_id, None)
    return jsonify({"message": "Document cleared."})


@app.errorhandler(413)
def too_large(_error):
    return jsonify({"error": "File is too large. Maximum upload size is 15 MB."}), 413


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)
