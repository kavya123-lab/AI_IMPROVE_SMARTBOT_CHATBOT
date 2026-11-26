const chatWindow = document.getElementById("chat-window");
const emptyState = document.getElementById("empty-state");
const userInput = document.getElementById("user-input");
const sendBtn = document.getElementById("send-btn");
const themeToggle = document.getElementById("theme-toggle");
const iconSun = document.getElementById("icon-sun");
const iconMoon = document.getElementById("icon-moon");
const sidebar = document.getElementById("sidebar");
const sidebarToggle = document.getElementById("sidebar-toggle");
const newChatBtn = document.getElementById("new-chat-btn");
const conversationList = document.getElementById("conversation-list");
const documentList = document.getElementById("document-list");
const currentTitleEl = document.getElementById("current-title");

// RAG: attach button + file input + upload progress chips (in the input bar)
const attachBtn = document.getElementById("attach-btn");
const docUploadInput = document.getElementById("doc-upload-input");
const attachedFilesRow = document.getElementById("attached-files-row");
const imagePreviewRow = document.getElementById("image-preview-row");

// Image extension set for ChatGPT-style preview vs. document library
const IMAGE_EXTENSIONS = new Set(["jpg", "jpeg", "png", "webp", "bmp", "tiff"]);

// Pending images array for ChatGPT-style preview above chat input
let pendingImages = [];

function renderImagePreviews() {
  if (!imagePreviewRow) return;
  imagePreviewRow.innerHTML = "";

  if (pendingImages.length === 0) {
    imagePreviewRow.style.display = "none";
    return;
  }

  imagePreviewRow.style.display = "flex";

  pendingImages.forEach((item, index) => {
    const card = document.createElement("div");
    card.className = "image-preview-card";

    const img = document.createElement("img");
    img.className = "image-preview-thumb";
    img.src = item.url;
    img.alt = item.name || "Preview";

    const removeBtn = document.createElement("button");
    removeBtn.className = "image-preview-remove";
    removeBtn.type = "button";
    removeBtn.title = "Remove image";
    removeBtn.setAttribute("aria-label", "Remove image");
    removeBtn.innerHTML = "&times;";

    removeBtn.addEventListener("click", (e) => {
      e.stopPropagation();
      try {
        URL.revokeObjectURL(item.url);
      } catch (_) {}
      pendingImages.splice(index, 1);
      renderImagePreviews();
    });

    card.appendChild(img);
    card.appendChild(removeBtn);
    imagePreviewRow.appendChild(card);
  });
}

// currentConversationId is null until either:
//  - the user clicks an existing chat in the sidebar, or
//  - the user sends their first message (backend creates it then)
let currentConversationId = null;

// ---------------- Theme handling (unchanged from before) ----------------
function applyTheme(theme) {
  if (theme === "dark") {
    document.body.classList.add("dark-mode");
    iconSun.style.display = "none";
    iconMoon.style.display = "block";
  } else {
    document.body.classList.remove("dark-mode");
    iconSun.style.display = "block";
    iconMoon.style.display = "none";
  }
  localStorage.setItem("chatbot-theme", theme);
}

(function initTheme() {
  const saved = localStorage.getItem("chatbot-theme");
  if (saved) {
    applyTheme(saved);
  } else {
    const prefersDark = window.matchMedia("(prefers-color-scheme: dark)").matches;
    applyTheme(prefersDark ? "dark" : "light");
  }
})();

themeToggle.addEventListener("click", () => {
  const isDark = document.body.classList.contains("dark-mode");
  applyTheme(isDark ? "light" : "dark");
});

// ---------------- Sidebar toggle (collapsible) ----------------
sidebarToggle.addEventListener("click", () => {
  sidebar.classList.toggle("collapsed");
});

// ---------------- Marked.js & Markdown Preprocessing ----------------
if (typeof marked !== "undefined") {
  marked.setOptions({
    gfm: true,
    breaks: true,
    pedantic: false,
  });
}

function preprocessMarkdown(text) {
  if (!text) return "";

  // 1. Repair malformed table row starts like "\n|| " to "\n| | "
  let cleaned = text.replace(/\n\|\|\s*/g, "\n| | ");

  // 2. Ensure tables have blank line separation before header row so marked parses properly
  cleaned = cleaned.replace(/([^\n])\n(\|[\s\S]+?\|\n\|[\s\-:|]+?\|)/g, "$1\n\n$2");

  // 3. Ensure tables have blank line separation after them
  cleaned = cleaned.replace(/(\|\n)([^\n|])/g, "$1\n$2");

  return cleaned;
}

function renderBotMessageHtml(text) {
  if (typeof marked === "undefined") {
    const p = document.createElement("p");
    p.textContent = text;
    return p.outerHTML;
  }

  const clean = preprocessMarkdown(text);
  let rawHtml = marked.parse(clean, { breaks: true, gfm: true });

  if (typeof DOMPurify !== "undefined") {
    rawHtml = DOMPurify.sanitize(rawHtml);
  }

  // Parse into DOM to wrap tables and add code copy buttons
  const temp = document.createElement("div");
  temp.innerHTML = rawHtml;

  // Wrap all tables in .table-container for responsive horizontal scrolling
  temp.querySelectorAll("table").forEach((tbl) => {
    if (!tbl.parentElement.classList.contains("table-container")) {
      const container = document.createElement("div");
      container.className = "table-container";
      tbl.parentNode.insertBefore(container, tbl);
      container.appendChild(tbl);
    }
  });

  // Enhance code blocks with header and copy button
  temp.querySelectorAll("pre").forEach((pre) => {
    if (pre.querySelector(".code-header")) return;

    const code = pre.querySelector("code");
    const langMatch = code ? code.className.match(/language-(\w+)/) : null;
    const lang = langMatch ? langMatch[1].toUpperCase() : "CODE";

    const header = document.createElement("div");
    header.className = "code-header";

    const langSpan = document.createElement("span");
    langSpan.className = "code-lang";
    langSpan.textContent = lang;

    const copyBtn = document.createElement("button");
    copyBtn.className = "code-copy-btn";
    copyBtn.type = "button";
    copyBtn.title = "Copy code to clipboard";
    copyBtn.innerHTML =
      '<svg viewBox="0 0 24 24" width="13" height="13" fill="none" stroke="currentColor" stroke-width="2">' +
      '<rect x="9" y="9" width="13" height="13" rx="2" ry="2"/>' +
      '<path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/>' +
      '</svg><span>Copy</span>';

    header.appendChild(langSpan);
    header.appendChild(copyBtn);
    pre.insertBefore(header, pre.firstChild);
  });

  return temp.innerHTML;
}

// Delegated event listener for Code Copy buttons
chatWindow.addEventListener("click", (e) => {
  const copyBtn = e.target.closest(".code-copy-btn");
  if (!copyBtn) return;

  const pre = copyBtn.closest("pre");
  if (!pre) return;

  const codeEl = pre.querySelector("code");
  const codeText = codeEl ? codeEl.innerText : pre.innerText;

  navigator.clipboard.writeText(codeText).then(() => {
    const span = copyBtn.querySelector("span");
    if (span) span.textContent = "Copied!";
    copyBtn.classList.add("copied");
    setTimeout(() => {
      if (span) span.textContent = "Copy";
      copyBtn.classList.remove("copied");
    }, 2000);
  }).catch((err) => {
    console.warn("Failed to copy code:", err);
  });
});

// ---------------- Chat message rendering ----------------
function scrollToBottom() {
  chatWindow.scrollTop = chatWindow.scrollHeight;
}

function clearChatWindow() {
  chatWindow.innerHTML = "";
}

function showEmptyState() {
  clearChatWindow();
  const div = document.createElement("div");
  div.className = "empty-state";
  div.innerHTML = "<p>Start a new conversation whenever you're ready.</p>";
  chatWindow.appendChild(div);
}

function addMessage(text, sender, sources, attachments) {
  const wrapper = document.createElement("div");
  wrapper.className = `message ${sender}`;

  const avatar = document.createElement("div");
  avatar.className = "avatar";
  avatar.textContent = sender === "user" ? "You" : "AI";

  const bubble = document.createElement("div");
  bubble.className = "bubble";

  if (sender === "bot") {
    bubble.innerHTML = renderBotMessageHtml(text);
  } else {
    bubble.textContent = text;
  }

  // Bubble + message container
  const bubbleCol = document.createElement("div");
  bubbleCol.className = "bubble-col";

  // If attachments are present (e.g. uploaded images attached to this message)
  if (attachments && attachments.length > 0) {
    const attContainer = document.createElement("div");
    attContainer.className = "message-attachments";
    attachments.forEach((att) => {
      const img = document.createElement("img");
      img.className = "message-attachment-thumb";
      const src = att.url || (typeof att === "string" ? att : "");
      img.src = src;
      img.alt = att.filename || "Attached Image";
      img.title = att.filename || "Attached Image";
      img.addEventListener("click", () => {
        window.open(src, "_blank");
      });
      attContainer.appendChild(img);
    });
    bubbleCol.appendChild(attContainer);
  }

  bubbleCol.appendChild(bubble);

  // Preserve source metadata internally for traceability without displaying visible source chips in the chat UI
  if (sources && sources.length > 0) {
    bubbleCol.dataset.sources = JSON.stringify(sources);
  }

  wrapper.appendChild(avatar);
  wrapper.appendChild(bubbleCol);
  chatWindow.appendChild(wrapper);
  scrollToBottom();
  return bubble;
}

// NEW (RAG): small "Sources: file1.pdf, file2.txt" row shown under an
// answer that was grounded in the user's uploaded documents.
function buildSourcesRow(sources) {
  const row = document.createElement("div");
  row.className = "message-sources";

  const label = document.createElement("span");
  label.className = "sources-label";
  label.innerHTML =
    '<svg viewBox="0 0 24 24" width="11" height="11" fill="none" stroke="currentColor" stroke-width="2">' +
    '<path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2Z"/>' +
    "</svg> Sources:";
  row.appendChild(label);

  sources.forEach((name) => {
    const chip = document.createElement("span");
    chip.className = "source-chip";
    chip.title = name;
    chip.textContent = name;
    row.appendChild(chip);
  });

  return row;
}

function addTypingIndicator() {
  const wrapper = document.createElement("div");
  wrapper.className = "message bot";
  wrapper.id = "typing-indicator";

  const avatar = document.createElement("div");
  avatar.className = "avatar";
  avatar.textContent = "AI";

  const bubble = document.createElement("div");
  bubble.className = "bubble typing";
  bubble.innerHTML = "<span></span><span></span><span></span>";

  wrapper.appendChild(avatar);
  wrapper.appendChild(bubble);
  chatWindow.appendChild(wrapper);
  scrollToBottom();
}

function removeTypingIndicator() {
  const el = document.getElementById("typing-indicator");
  if (el) el.remove();
}

// ---------------- Conversation list (sidebar) ----------------
async function loadConversationList() {
  try {
    const res = await fetch("/conversations");
    const conversations = await res.json();
    renderConversationList(conversations);
    return conversations;
  } catch (err) {
    console.error("Failed to load conversations:", err);
    return [];
  }
}

function renderConversationList(conversations) {
  conversationList.innerHTML = "";

  conversations.forEach((convo) => {
    const item = document.createElement("div");
    item.className = "conversation-item" + (convo.id === currentConversationId ? " active" : "");
    item.dataset.id = convo.id;

    const titleSpan = document.createElement("span");
    titleSpan.className = "convo-title";
    titleSpan.textContent = convo.title;

    const deleteBtn = document.createElement("button");
    deleteBtn.className = "delete-btn";
    deleteBtn.title = "Delete chat";
    deleteBtn.innerHTML =
      '<svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2"><path d="M3 6h18M8 6V4a1 1 0 0 1 1-1h6a1 1 0 0 1 1 1v2m2 0v14a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2V6h12Z"/></svg>';

    deleteBtn.addEventListener("click", async (e) => {
      e.stopPropagation(); // don't also trigger selecting the chat
      await deleteConversation(convo.id);
    });

    item.appendChild(titleSpan);
    item.appendChild(deleteBtn);

    item.addEventListener("click", () => selectConversation(convo.id));

    conversationList.appendChild(item);
  });
}

// ---------------- Document list (sidebar - My Documents) ----------------
async function loadDocumentList() {
  if (!documentList) return [];
  try {
    const res = await fetch("/documents");
    if (!res.ok) throw new Error("Failed to load documents");
    const docs = await res.json();
    renderDocumentList(docs);
    return docs;
  } catch (err) {
    console.error("Failed to load documents:", err);
    return [];
  }
}

function renderDocumentList(docs) {
  if (!documentList) return;
  documentList.innerHTML = "";

  if (!docs || docs.length === 0) {
    const empty = document.createElement("div");
    empty.className = "empty-docs-msg";
    empty.textContent = "No documents uploaded";
    documentList.appendChild(empty);
    return;
  }

  docs.forEach((doc) => {
    const item = document.createElement("div");
    item.className = "document-item";
    item.dataset.id = doc.id;

    // Small PDF / file icon
    const iconSpan = document.createElement("span");
    iconSpan.className = "doc-icon";
    iconSpan.innerHTML =
      '<svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2">' +
      '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8Z"/><path d="M14 2v6h6"/>' +
      '</svg>';

    // Filename label (truncated neatly if long, with tooltip)
    const titleSpan = document.createElement("span");
    titleSpan.className = "doc-title";
    titleSpan.textContent = doc.filename;
    titleSpan.title = doc.filename;

    // Delete trash icon
    const deleteBtn = document.createElement("button");
    deleteBtn.className = "delete-btn";
    deleteBtn.title = "Delete document";
    deleteBtn.innerHTML =
      '<svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2">' +
      '<path d="M3 6h18M8 6V4a1 1 0 0 1 1-1h6a1 1 0 0 1 1 1v2m2 0v14a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2V6h12Z"/>' +
      '</svg>';

    deleteBtn.addEventListener("click", async (e) => {
      e.stopPropagation();
      const confirmed = window.confirm(`Are you sure you want to delete "${doc.filename}" from your knowledge base?`);
      if (!confirmed) return;

      try {
        const res = await fetch(`/documents/${doc.id}`, { method: "DELETE" });
        if (!res.ok) throw new Error("Deletion failed");
        showToast(`"${doc.filename}" deleted.`, false);
        await loadDocumentList();
      } catch (err) {
        console.error("Delete document error:", err);
        showToast(`Could not delete "${doc.filename}".`, true);
      }
    });

    item.appendChild(iconSpan);
    item.appendChild(titleSpan);
    item.appendChild(deleteBtn);
    documentList.appendChild(item);
  });
}

async function selectConversation(id) {
  try {
    const res = await fetch(`/conversations/${id}`);
    if (!res.ok) throw new Error("Conversation not found");
    const data = await res.json();

    currentConversationId = data.id;
    if (currentTitleEl) currentTitleEl.textContent = data.title;

    clearChatWindow();
    if (data.messages.length === 0) {
      showEmptyState();
    } else {
      data.messages.forEach((m) => {
        addMessage(m.content, m.role === "user" ? "user" : "bot", null, m.attachments);
      });
    }

    // Re-render list so the "active" highlight moves to this chat
    const conversations = await loadConversationList();
    renderConversationList(conversations);
  } catch (err) {
    console.error(err);
  }
}

async function deleteConversation(id) {
  try {
    await fetch(`/conversations/${id}`, { method: "DELETE" });

    if (id === currentConversationId) {
      currentConversationId = null;
      if (currentTitleEl) currentTitleEl.textContent = "New chat";
      showEmptyState();
    }

    const conversations = await loadConversationList();
    renderConversationList(conversations);
  } catch (err) {
    console.error(err);
  }
}

newChatBtn.addEventListener("click", () => {
  currentConversationId = null;
  if (currentTitleEl) currentTitleEl.textContent = "New chat";
  showEmptyState();
  // Re-render so no sidebar item is left highlighted as "active"
  loadConversationList().then(renderConversationList);
});

// ---------------- Attach files (RAG documents) ----------------
function showToast(message, isError) {
  const toast = document.createElement("div");
  toast.className = "toast" + (isError ? " error" : "");
  toast.textContent = message;
  document.body.appendChild(toast);

  // Force layout so the transition actually animates in
  requestAnimationFrame(() => toast.classList.add("show"));

  setTimeout(() => {
    toast.classList.remove("show");
    setTimeout(() => toast.remove(), 250);
  }, 3200);
}

const fileIconSvg =
  '<svg viewBox="0 0 24 24" width="13" height="13" fill="none" stroke="currentColor" stroke-width="2">' +
  '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8Z"/><path d="M14 2v6h6"/>' +
  "</svg>";

const checkIconSvg =
  '<svg viewBox="0 0 24 24" width="13" height="13" fill="none" stroke="currentColor" stroke-width="2.5">' +
  '<path d="M20 6 9 17l-5-5"/></svg>';

const errorIconSvg =
  '<svg viewBox="0 0 24 24" width="13" height="13" fill="none" stroke="currentColor" stroke-width="2.5">' +
  '<path d="M18 6 6 18M6 6l12 12"/></svg>';

// Renders one "attaching..." chip above the input bar and returns handles
// to update it as the upload progresses.
function createAttachChip(filename) {
  const chip = document.createElement("div");
  chip.className = "attach-chip";

  const icon = document.createElement("span");
  icon.className = "chip-icon";
  icon.innerHTML = fileIconSvg;

  const name = document.createElement("span");
  name.className = "chip-name";
  name.textContent = filename;
  name.title = filename;

  const status = document.createElement("span");
  status.className = "chip-status";
  status.innerHTML = '<span class="chip-spinner"></span>';

  chip.appendChild(icon);
  chip.appendChild(name);
  chip.appendChild(status);
  attachedFilesRow.appendChild(chip);

  return {
    updateStatus(text) {
      status.innerHTML = `<span class="chip-spinner"></span> <span class="chip-status-text">${text}</span>`;
    },
    markSuccess(msg) {
      chip.classList.add("success");
      status.innerHTML = checkIconSvg + (msg ? ` <span class="chip-status-text">${msg}</span>` : "");
      setTimeout(() => chip.remove(), 3500);
    },
    markError(err) {
      chip.classList.add("error");
      status.innerHTML = errorIconSvg + (err ? ` <span class="chip-status-text">${err}</span>` : "");
      setTimeout(() => chip.remove(), 5000);
    },
  };
}

function pollDocumentStatus(docId, filename, chip) {
  const pollInterval = setInterval(async () => {
    try {
      const res = await fetch(`/documents/${docId}/status`);
      if (!res.ok) {
        clearInterval(pollInterval);
        chip.markError("Status error");
        return;
      }
      const doc = await res.json();

      if (doc.status === "completed") {
        clearInterval(pollInterval);
        chip.markSuccess("Ready");
        showToast(`"${filename}" completed: ${doc.chunk_count || 0} chunks indexed across ${doc.page_count || 1} pages.`, false);
        await loadDocumentList();
      } else if (doc.status === "failed") {
        clearInterval(pollInterval);
        chip.markError("Failed");
        showToast(`Error processing "${filename}": ${doc.error_message || "Processing failed"}`, true);
      } else {
        const stageLabel = doc.status === "vision" ? "Vision AI" :
                           doc.status === "ocr" ? "OCR scan" :
                           doc.status === "extracting" ? "Extracting" :
                           doc.status === "embedding" ? "Indexing" : "Processing";
        chip.updateStatus(stageLabel);
      }
    } catch (e) {
      console.warn("Polling error:", e);
    }
  }, 1500);
}

async function uploadDocument(file) {
  const chip = createAttachChip(file.name);
  chip.updateStatus("Uploading...");

  const formData = new FormData();
  formData.append("file", file);

  try {
    const res = await fetch("/documents/upload", {
      method: "POST",
      body: formData,
    });
    const data = await res.json();

    if (!res.ok || data.error) {
      chip.markError("Failed");
      showToast(data.error || `Couldn't upload "${file.name}".`, true);
      return;
    }

    if (data.duplicate) {
      chip.markSuccess("Indexed");
      showToast(data.message || `"${data.filename}" is already indexed.`, false);
      await loadDocumentList();
      return;
    }

    if (data.status === "completed") {
      chip.markSuccess("Ready");
      showToast(`"${data.filename}" processed and indexed successfully.`, false);
      await loadDocumentList();
      return;
    }

    // Background processing: poll status until completion or failure
    pollDocumentStatus(data.id, data.filename, chip);
  } catch (err) {
    console.error(err);
    chip.markError("Error");
    showToast(`Something went wrong uploading "${file.name}".`, true);
  }
}

attachBtn.addEventListener("click", () => docUploadInput.click());

docUploadInput.addEventListener("change", async () => {
  const files = Array.from(docUploadInput.files || []);
  docUploadInput.value = ""; // allow re-selecting the same file(s) later
  if (files.length === 0) return;

  const docFiles = [];
  let newImagesCount = 0;

  for (const file of files) {
    const ext = (file.name.split(".").pop() || "").toLowerCase();
    if (IMAGE_EXTENSIONS.has(ext)) {
      // Create local object URL for preview above input bar
      const blobUrl = URL.createObjectURL(file);
      pendingImages.push({
        file: file,
        url: blobUrl,
        name: file.name,
      });
      newImagesCount++;
    } else {
      docFiles.push(file);
    }
  }

  if (newImagesCount > 0) {
    renderImagePreviews();
  }

  // Document uploads (PDF, DOCX, PPTX, TXT, MD) go to background indexing and "My Documents"
  if (docFiles.length > 0) {
    await Promise.all(docFiles.map((file) => uploadDocument(file)));
  }
});

// Support pasting images directly from clipboard (Ctrl+V) into the chat input
userInput.addEventListener("paste", (e) => {
  const clipboardData = e.clipboardData || window.clipboardData;
  if (!clipboardData || !clipboardData.items) return;

  const items = clipboardData.items;
  let pastedImageFound = false;

  for (let i = 0; i < items.length; i++) {
    if (items[i].type && items[i].type.startsWith("image/")) {
      const file = items[i].getAsFile();
      if (file) {
        pastedImageFound = true;
        const ext = file.name ? (file.name.split(".").pop() || "png") : "png";
        const filename = file.name || `Pasted_Image_${Date.now()}.${ext}`;
        const namedFile = file.name ? file : new File([file], filename, { type: file.type });
        const blobUrl = URL.createObjectURL(namedFile);
        pendingImages.push({
          file: namedFile,
          url: blobUrl,
          name: filename,
        });
      }
    }
  }

  if (pastedImageFound) {
    renderImagePreviews();
  }
});

// ---------------- Sending messages ----------------
async function sendMessage() {
  const text = userInput.value.trim();
  const hasImages = pendingImages.length > 0;

  // Can send if user typed text OR uploaded at least one image
  if (!text && !hasImages) return;

  const imagesToSend = [...pendingImages];

  // Clear pending images from input area immediately
  pendingImages = [];
  renderImagePreviews();

  // If this is the very first message of a brand new chat, the empty
  // state placeholder needs to be cleared before adding real bubbles.
  if (chatWindow.querySelector(".empty-state")) {
    clearChatWindow();
  }

  // Display user message with attached thumbnail previews
  const userAttachments = imagesToSend.map((item) => ({
    filename: item.name,
    url: item.url,
  }));

  const messageLabel = text || "Analyze this image";
  addMessage(messageLabel, "user", null, userAttachments);
  userInput.value = "";
  userInput.style.height = "auto";
  sendBtn.disabled = true;

  addTypingIndicator();

  try {
    let res;
    if (imagesToSend.length > 0) {
      // Send multipart/form-data with attached images
      const formData = new FormData();
      formData.append("message", text);
      if (currentConversationId) {
        formData.append("conversation_id", currentConversationId);
      }
      imagesToSend.forEach((item) => {
        formData.append("images", item.file);
      });

      res = await fetch("/chat", {
        method: "POST",
        body: formData,
      });
    } else {
      // Send standard JSON for text-only messages
      res = await fetch("/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          message: text,
          conversation_id: currentConversationId,
        }),
      });
    }

    let data = null;
    try {
      data = await res.json();
    } catch (parseErr) {
      removeTypingIndicator();
      console.error("Non-JSON server response:", parseErr);
      addMessage(`Server error (HTTP ${res.status}). Please check your Render service logs or ensure GROQ_API_KEY is configured in the Render Dashboard under Environment tab.`, "bot");
      return;
    }

    removeTypingIndicator();

    if (!res.ok || (data && data.error)) {
      const errText = (data && data.error) ? data.error : `Request failed with status ${res.status}`;
      addMessage(errText, "bot");
      return;
    }

    addMessage(data.response, "bot", data.sources);

    const isNewConversation = currentConversationId === null;
    currentConversationId = data.conversation_id;
    if (currentTitleEl) currentTitleEl.textContent = data.title;

    // Refresh the sidebar so a new/renamed chat shows up immediately
    if (isNewConversation) {
      const conversations = await loadConversationList();
      renderConversationList(conversations);
    }
  } catch (err) {
    removeTypingIndicator();
    addMessage("Connection error: " + (err.message || "Something went wrong reaching the server."), "bot");
    console.error(err);
  } finally {
    sendBtn.disabled = false;
    userInput.focus();
  }
}

sendBtn.addEventListener("click", sendMessage);

userInput.addEventListener("keydown", (e) => {
  if (e.key === "Enter" && !e.shiftKey) {
    e.preventDefault();
    sendMessage();
  }
});

userInput.addEventListener("input", () => {
  userInput.style.height = "auto";
  userInput.style.height = Math.min(userInput.scrollHeight, 120) + "px";
});

// ---------------- Initial load ----------------
(async function init() {
  const [conversations] = await Promise.all([
    loadConversationList(),
    loadDocumentList(),
  ]);

  if (conversations && conversations.length > 0) {
    // Open the most recent conversation automatically, like ChatGPT does
    await selectConversation(conversations[0].id);
  } else {
    showEmptyState();
  }
})();
