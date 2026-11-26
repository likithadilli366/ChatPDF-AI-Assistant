const fileInput = document.getElementById("fileInput");
const uploadZone = document.getElementById("uploadZone");
const browseBtn = document.getElementById("browseBtn");
const documentCard = document.getElementById("documentCard");
const documentName = document.getElementById("documentName");
const documentMeta = document.getElementById("documentMeta");
const questionInput = document.getElementById("questionInput");
const sendBtn = document.getElementById("sendBtn");
const summaryBtn = document.getElementById("summaryBtn");
const messages = document.getElementById("messages");
const welcomeState = document.getElementById("welcomeState");
const toast = document.getElementById("toast");
let hasDocument = Boolean(documentCard && !documentCard.classList.contains("hidden"));
let toastTimer;

function notify(message) {
  toast.textContent = message;
  toast.classList.add("show");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => toast.classList.remove("show"), 3200);
}
function setReady(ready) {
  hasDocument = ready;
  questionInput.disabled = !ready;
  sendBtn.disabled = !ready;
  summaryBtn.disabled = !ready;
  questionInput.placeholder = ready ? "Ask anything about your PDF..." : "Upload a PDF to start asking questions...";
}
function showWelcome(show) {
  welcomeState.classList.toggle("hidden", !show);
}
function addMessage(type, content, sources = []) {
  const wrapper = document.createElement("div");
  wrapper.className = `message ${type}`;
  const avatar = document.createElement("div");
  avatar.className = "message-avatar";
  avatar.textContent = type === "user" ? "YOU" : "AI";
  const body = document.createElement("div");
  body.className = "message-body";
  const name = document.createElement("div");
  name.className = "message-name";
  name.textContent = type === "user" ? "You" : "ChatPDF Assistant";
  const bubble = document.createElement("div");
  bubble.className = "bubble";
  bubble.textContent = content;
  body.append(name, bubble);
  if (sources.length) {
    const sourceBox = document.createElement("div");
    sourceBox.className = "sources";
    sourceBox.textContent = "Sources";
    sources.forEach(page => {
      const chip = document.createElement("span");
      chip.className = "source-chip";
      chip.textContent = `Page ${page}`;
      sourceBox.appendChild(chip);
    });
    body.appendChild(sourceBox);
  }
  wrapper.append(avatar, body);
  messages.appendChild(wrapper);
  document.getElementById("chatContent").scrollTop = document.getElementById("chatContent").scrollHeight;
}
function setLoading(loading) {
  sendBtn.disabled = loading || !hasDocument;
  questionInput.disabled = loading || !hasDocument;
  if (loading) {
    const item = document.createElement("div");
    item.className = "typing";
    item.id = "typingIndicator";
    item.textContent = "✦ Searching your document...";
    messages.appendChild(item);
  } else {
    document.getElementById("typingIndicator")?.remove();
  }
}
async function uploadFile(file) {
  if (!file) return;
  if (file.type !== "application/pdf" && !file.name.toLowerCase().endsWith(".pdf")) {
    notify("Please select a PDF file.");
    return;
  }
  const formData = new FormData();
  formData.append("file", file);
  uploadZone.classList.add("dragover");
  notify("Uploading and reading your PDF...");
  try {
    const response = await fetch("/api/upload", { method: "POST", body: formData });
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || "Upload failed.");
    documentName.textContent = data.document.filename;
    documentMeta.textContent = `${data.document.page_count} pages · ${data.document.word_count} words`;
    documentCard.classList.remove("hidden");
    messages.innerHTML = "";
    showWelcome(false);
    setReady(true);
    addMessage("assistant", `Your document "${data.document.filename}" is ready! It contains ${data.document.page_count} pages. Ask me a question or generate a summary.`);
    notify("PDF uploaded successfully.");
  } catch (error) {
    notify(error.message);
  } finally {
    uploadZone.classList.remove("dragover");
    fileInput.value = "";
  }
}
async function askQuestion(question) {
  const value = (question || questionInput.value).trim();
  if (!value || !hasDocument) return;
  addMessage("user", value);
  questionInput.value = "";
  questionInput.style.height = "auto";
  setLoading(true);
  try {
    const response = await fetch("/api/ask", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question: value })
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || "Could not get an answer.");
    addMessage("assistant", data.answer, data.sources || []);
  } catch (error) {
    addMessage("assistant", error.message);
  } finally {
    setLoading(false);
    questionInput.focus();
  }
}
async function summarize() {
  if (!hasDocument) return;
  summaryBtn.disabled = true;
  summaryBtn.textContent = "Creating summary...";
  try {
    const response = await fetch("/api/summary");
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || "Could not summarize this PDF.");
    const summaryText = data.summary.map(item => `• ${item.text} (Page ${item.page})`).join("\n\n");
    addMessage("assistant", `Here is an extractive summary of your document:\n\n${summaryText}\n\nThese are selected key sentences from the PDF, not a generated interpretation.`);
  } catch (error) {
    notify(error.message);
  } finally {
    summaryBtn.innerHTML = "<span>✧</span> Summarize PDF";
    summaryBtn.disabled = !hasDocument;
  }
}
async function clearDocument() {
  try {
    await fetch("/api/clear", { method: "POST" });
    documentCard.classList.add("hidden");
    documentName.textContent = "Document.pdf";
    documentMeta.textContent = "Waiting for upload";
    messages.innerHTML = "";
    showWelcome(true);
    setReady(false);
    notify("Document removed.");
  } catch {
    notify("Could not clear the document. Please refresh the page.");
  }
}

browseBtn.addEventListener("click", () => fileInput.click());
uploadZone.addEventListener("click", event => {
  if (event.target.closest("button")) return;
  fileInput.click();
});
fileInput.addEventListener("change", event => uploadFile(event.target.files[0]));
uploadZone.addEventListener("dragover", event => {
  event.preventDefault();
  uploadZone.classList.add("dragover");
});
uploadZone.addEventListener("dragleave", () => uploadZone.classList.remove("dragover"));
uploadZone.addEventListener("drop", event => {
  event.preventDefault();
  uploadZone.classList.remove("dragover");
  uploadFile(event.dataTransfer.files[0]);
});
sendBtn.addEventListener("click", () => askQuestion());
questionInput.addEventListener("keydown", event => {
  if (event.key === "Enter" && !event.shiftKey) {
    event.preventDefault();
    askQuestion();
  }
});
questionInput.addEventListener("input", () => {
  questionInput.style.height = "auto";
  questionInput.style.height = `${Math.min(questionInput.scrollHeight, 110)}px`;
});
summaryBtn.addEventListener("click", summarize);
document.getElementById("removeDocumentBtn").addEventListener("click", clearDocument);
document.getElementById("newDocumentBtn").addEventListener("click", clearDocument);
document.querySelectorAll(".suggestion").forEach(button => {
  button.addEventListener("click", () => {
    if (!hasDocument) {
      notify("Upload a PDF first to use suggested questions.");
      return;
    }
    askQuestion(button.dataset.question);
  });
});
setReady(hasDocument);
