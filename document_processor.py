"""
Multimodal Document Processor for RAG.

Supports:
- Text-based and Image-based PDFs (scanned PDFs, digital PDFs, mixed text+image)
- Presentations (PPTX) with slide notes, tables, and shapes
- Word documents (DOCX) including paragraphs and structured tables
- Plain text & Markdown (TXT, MD)
- Standalone images (PNG, JPG, JPEG, WEBP, BMP, TIFF) via OCR

Performs intelligent text cleaning, OCR on scanned content/diagrams, and
page-preserving chunking with rich metadata.
"""

import os
import re
import io
import base64
import hashlib
from typing import List, Dict, Any, Optional, Callable
from dotenv import load_dotenv

# Ensure .env is loaded
if not os.getenv("GROQ_API_KEY"):
    load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))

# Imaging & PDF
from PIL import Image, ImageOps

# Word
from docx import Document as DocxReader

# PowerPoint
try:
    import pptx
except ImportError:
    pptx = None

# PDFium (Fast C++ rendering & text extraction)
try:
    import pypdfium2 as pdfium
except ImportError:
    pdfium = None

# Fallback PDF reader
from pypdf import PdfReader

# OCR Engine
_ocr_engine = None


def get_ocr_engine():
    """Lazy-load the OCR engine once when needed."""
    global _ocr_engine
    if _ocr_engine is None:
        try:
            from rapidocr_onnxruntime import RapidOCR
            _ocr_engine = RapidOCR()
        except Exception as e:
            print("Notice: RapidOCR initialization error:", e)
            _ocr_engine = False
    return _ocr_engine if _ocr_engine is not False else None


# ----------------------------------------------------------------------
# File Support & Hashing
# ----------------------------------------------------------------------
ALLOWED_EXTENSIONS = {
    "pdf", "docx", "pptx", "txt", "md",
    "png", "jpg", "jpeg", "webp", "bmp", "tiff"
}


def is_allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def compute_file_hash(file_path: str) -> str:
    """Computes a SHA-256 hash of a file on disk."""
    hasher = hashlib.sha256()
    with open(file_path, "rb") as f:
        while chunk := f.read(65536):
            hasher.update(chunk)
    return hasher.hexdigest()


# ----------------------------------------------------------------------
# Text Cleaning & Normalization
# ----------------------------------------------------------------------
def clean_text(text: str) -> str:
    """Normalizes whitespace, fixes OCR token joins, and removes unprintable noise."""
    if not text:
        return ""
    # Strip null bytes and control chars (except newline and tab)
    text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", " ", text)
    # Replace middle dot or bullet characters used in banners with a space
    text = re.sub(r"[·•|]", " ", text)
    # Separate joined words like ESTABLISHED2017 or ESTABLISHED2O17
    text = re.sub(r"([A-Za-z]+)(\d{4})\b", r"\1 \2", text)
    # Fix OCR zero mistaken for capital O in years (e.g. 2O17 -> 2017, 2O24 -> 2024)
    text = re.sub(r"\b(19|20)[Oo](\d)\b", r"\g<1>0\2", text)
    text = re.sub(r"\b2[Oo](\d{2})\b", r"20\1", text)
    # Normalize multiple horizontal spaces
    text = re.sub(r"[ \t]+", " ", text)
    # Normalize multiple blank lines (keep at most two)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


# ----------------------------------------------------------------------
# OCR Helper for Images
# ----------------------------------------------------------------------
def ocr_image(image_input) -> str:
    """
    Runs RapidOCR on a PIL Image, file path, or numpy array.
    Returns cleaned text reconstructed in reading order.
    """
    engine = get_ocr_engine()
    if not engine:
        return ""

    try:
        results, _ = engine(image_input)
        if not results:
            return ""

        # results is a list of [box, text, score]
        lines = []
        for item in results:
            if len(item) >= 2 and item[1]:
                text = str(item[1]).strip()
                if text:
                    lines.append(text)
        return "\n".join(lines)
    except Exception as e:
        print("OCR processing error:", e)
        return ""


# ----------------------------------------------------------------------
# Format Extractors
# ----------------------------------------------------------------------
def _extract_pdf(file_path: str, progress_callback: Optional[Callable] = None) -> List[Dict[str, Any]]:
    """
    Extracts text and runs OCR on scanned/image pages of a PDF.
    Preserves page numbers (1-indexed).
    """
    pages_output = []

    # Prefer pypdfium2 for robust rendering & text extraction
    if pdfium is not None:
        try:
            pdf = pdfium.PdfDocument(file_path)
            total_pages = len(pdf)

            for idx in range(total_pages):
                page_num = idx + 1
                if progress_callback:
                    progress_callback("extracting", page_num, total_pages)

                page = pdf[idx]
                text_page = page.get_textpage()
                raw_text = clean_text(text_page.get_text_range() or "")
                words = raw_text.split()

                has_ocr = False
                # If page has very little or no selectable digital text,
                # it is an image, scanned document, slide, or diagram page.
                if len(words) < 35:
                    if progress_callback:
                        progress_callback("ocr", page_num, total_pages)
                    try:
                        # Render page at 2.0x scale (144 DPI) for accurate OCR
                        pil_img = page.render(scale=2.0).to_pil()
                        ocr_result = clean_text(ocr_image(pil_img))
                        if ocr_result:
                            has_ocr = True
                            if raw_text:
                                raw_text = f"{raw_text}\n\n[Visual/OCR Extracted]:\n{ocr_result}"
                            else:
                                raw_text = ocr_result
                    except Exception as ocr_err:
                        print(f"Error rendering page {page_num} for OCR: {ocr_err}")

                if raw_text:
                    pages_output.append({
                        "page_number": page_num,
                        "text": raw_text,
                        "has_ocr": has_ocr,
                        "source_type": "pdf",
                    })

            pdf.close()
            return pages_output
        except Exception as e:
            print("pdfium extraction failed, falling back to pypdf:", e)

    # Fallback to pypdf if pdfium fails or is unavailable
    reader = PdfReader(file_path)
    total_pages = len(reader.pages)
    for idx, page in enumerate(reader.pages):
        page_num = idx + 1
        if progress_callback:
            progress_callback("extracting", page_num, total_pages)

        raw_text = clean_text(page.extract_text() or "")
        has_ocr = False

        # Attempt OCR on embedded page images if digital text is scarce
        if len(raw_text.split()) < 35 and hasattr(page, "images") and len(page.images) > 0:
            if progress_callback:
                progress_callback("ocr", page_num, total_pages)
            image_texts = []
            for img in page.images:
                try:
                    pil_img = Image.open(io.BytesIO(img.data))
                    txt = clean_text(ocr_image(pil_img))
                    if txt:
                        image_texts.append(txt)
                except Exception:
                    pass
            if image_texts:
                has_ocr = True
                combined_ocr = "\n".join(image_texts)
                raw_text = f"{raw_text}\n\n[Visual/OCR Extracted]:\n{combined_ocr}".strip()

        if raw_text:
            pages_output.append({
                "page_number": page_num,
                "text": raw_text,
                "has_ocr": has_ocr,
                "source_type": "pdf",
            })

    return pages_output


def _extract_pptx(file_path: str, progress_callback: Optional[Callable] = None) -> List[Dict[str, Any]]:
    """Extracts text, slide titles, shapes, tables, and notes from PPTX."""
    if pptx is None:
        return []

    prs = pptx.Presentation(file_path)
    total_slides = len(prs.slides)
    slides_output = []

    for idx, slide in enumerate(prs.slides):
        slide_num = idx + 1
        if progress_callback:
            progress_callback("extracting", slide_num, total_slides)

        slide_lines = []

        # Iterate shapes in slide
        for shape in slide.shapes:
            if shape.has_text_frame:
                for paragraph in shape.text_frame.paragraphs:
                    line = clean_text(paragraph.text)
                    if line:
                        slide_lines.append(line)

            elif shape.has_table:
                # Format tables nicely into markdown
                table_lines = []
                for row in shape.table.rows:
                    row_cells = [clean_text(cell.text) for cell in row.cells]
                    table_lines.append("| " + " | ".join(row_cells) + " |")
                if table_lines:
                    slide_lines.append("\n".join(table_lines))

        # Check speaker notes
        if slide.has_notes_slide and slide.notes_slide.notes_text_frame:
            notes_text = clean_text(slide.notes_slide.notes_text_frame.text)
            if notes_text:
                slide_lines.append(f"[Presenter Notes]: {notes_text}")

        slide_content = "\n\n".join(slide_lines).strip()
        if slide_content:
            slides_output.append({
                "page_number": slide_num,
                "text": slide_content,
                "has_ocr": False,
                "source_type": "pptx",
            })

    return slides_output


def _extract_docx(file_path: str, progress_callback: Optional[Callable] = None) -> List[Dict[str, Any]]:
    """Extracts text from DOCX, including paragraphs and structured tables."""
    doc = DocxReader(file_path)
    content_parts = []

    # Paragraphs
    for p in doc.paragraphs:
        t = clean_text(p.text)
        if t:
            content_parts.append(t)

    # Tables
    for table in doc.tables:
        table_lines = []
        for row in table.rows:
            row_cells = [clean_text(cell.text) for cell in row.cells]
            table_lines.append("| " + " | ".join(row_cells) + " |")
        if table_lines:
            content_parts.append("\n" + "\n".join(table_lines) + "\n")

    full_text = "\n\n".join(content_parts).strip()
    if not full_text:
        return []

    return [{
        "page_number": 1,
        "text": full_text,
        "has_ocr": False,
        "source_type": "docx",
    }]


def analyze_image_with_vision(pil_image: Image.Image, filename: str = "image") -> str:
    """
    Uses the multimodal vision model (qwen/qwen3.8-27b on Groq) to analyze
    an image and extract detailed descriptions of visual scenes, charts,
    diagrams, tables, infographics, UI elements, and layout relationships.
    """
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        return ""

    try:
        from groq import Groq
        client = Groq(api_key=api_key)

        # Preprocess and resize image if larger than 1600px to optimize latency
        img = pil_image.copy()
        if img.mode not in ("RGB", "RGBA"):
            img = img.convert("RGB")
        elif img.mode == "RGBA":
            img = img.convert("RGB")

        max_dim = 1600
        if max(img.size) > max_dim:
            img.thumbnail((max_dim, max_dim), Image.Resampling.LANCZOS)

        buf = io.BytesIO()
        img.save(buf, format="JPEG", quality=88)
        b64_data = base64.b64encode(buf.getvalue()).decode("utf-8")

        prompt = (
            f"You are an expert document and visual understanding AI analyzing an uploaded image named '{filename}'.\n"
            "Provide a comprehensive, highly accurate, and structured analysis covering:\n"
            "1. Image Category & Format: (e.g., Chart/Graph, Architecture Diagram, Flowchart, Structured Table, UI Screenshot, Infographic, Photograph, Scanned Form/Receipt)\n"
            "2. Title & Headings: (the exact title, main header, caption, or prominent label if visible)\n"
            "3. Visual Scene & Elements: (detailed description of all visible objects, components, panels, layout, arrows, colors, and spatial relationships)\n"
            "4. Data Points, Metrics & Values: (extract all visible metrics, numbers, percentages, axis labels, legends, table headers, and cell values)\n"
            "5. Detailed Meaning & Context: (explain what the chart, diagram, or graphic communicates, represents, or describes in detail)\n"
            "Do not invent or assume information not shown in the image."
        )

        response = client.chat.completions.create(
            model="qwen/qwen3.8-27b",
            messages=[{
                "role": "user",
                "content": [
                    {"type": "text", "text": prompt},
                    {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{b64_data}"}}
                ]
            }],
            max_tokens=800,
            temperature=0.2,
        )

        content = response.choices[0].message.content or ""
        return clean_text(content)
    except Exception as e:
        print(f"Notice: Vision model analysis skipped for {filename}: {e}")
        return ""


def _extract_image(
    file_path: str,
    filename: str,
    progress_callback: Optional[Callable] = None
) -> List[Dict[str, Any]]:
    """
    Extracts text, data, captions, and visual scene understanding from standalone images.
    Combines:
    1. EXIF orientation correction and preprocessing.
    2. RapidOCR for verbatim text, numbers, labels, and table extraction.
    3. Multimodal Vision AI for diagrams, charts, UI screenshots, infographics, and scene descriptions.
    """
    try:
        raw_img = Image.open(file_path)
        img = ImageOps.exif_transpose(raw_img) or raw_img
        width, height = img.size
    except Exception as img_err:
        raise ValueError(f"Could not open and decode image file: {img_err}")

    # 1. OCR visible text extraction
    if progress_callback:
        progress_callback("ocr", 1, 1)

    ocr_text = ""
    try:
        ocr_text = clean_text(ocr_image(img))
    except Exception as e:
        print(f"OCR warning on image {filename}: {e}")

    # 2. Vision AI scene & diagram analysis
    if progress_callback:
        progress_callback("vision", 1, 1)

    vision_description = ""
    try:
        vision_description = analyze_image_with_vision(img, filename)
    except Exception as e:
        print(f"Vision AI warning on image {filename}: {e}")

    # 3. Combine OCR text, Vision description, and image metadata
    sections = [f"[Image Document: {filename} | Resolution: {width}x{height}]"]

    if vision_description:
        sections.append(f"### Visual Understanding & Description:\n{vision_description}")

    if ocr_text:
        sections.append(f"### Extracted Visible Text (OCR):\n{ocr_text}")

    if not vision_description and not ocr_text:
        # Fallback if both OCR and Vision return empty (e.g. solid color or blank canvas)
        sections.append(
            f"An image file named '{filename}' ({width}x{height} pixels). "
            "No prominent text or recognizable visual patterns were detected."
        )

    full_content = "\n\n".join(sections).strip()

    return [{
        "page_number": 1,
        "text": full_content,
        "has_ocr": bool(ocr_text),
        "has_vision": bool(vision_description),
        "source_type": "image",
    }]


def _extract_plain_text(file_path: str, ext: str) -> List[Dict[str, Any]]:
    """Extracts plain text and markdown documents."""
    with open(file_path, "rb") as f:
        raw = f.read()

    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        text = raw.decode("latin-1", errors="ignore")

    text = clean_text(text)
    if not text:
        return []

    return [{
        "page_number": 1,
        "text": text,
        "has_ocr": False,
        "source_type": ext,
    }]


# ----------------------------------------------------------------------
# Primary Extraction Router
# ----------------------------------------------------------------------
def extract_document(
    file_path: str,
    filename: str,
    progress_callback: Optional[Callable] = None
) -> List[Dict[str, Any]]:
    """
    Extracts structured content from any supported file type.
    Returns list of page/slide records:
    [{"page_number": int, "text": str, "has_ocr": bool, "source_type": str}]
    """
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""

    if ext == "pdf":
        return _extract_pdf(file_path, progress_callback)
    elif ext == "pptx":
        return _extract_pptx(file_path, progress_callback)
    elif ext == "docx":
        return _extract_docx(file_path, progress_callback)
    elif ext in {"png", "jpg", "jpeg", "webp", "bmp", "tiff"}:
        return _extract_image(file_path, filename, progress_callback)
    elif ext in {"txt", "md"}:
        return _extract_plain_text(file_path, ext)
    else:
        raise ValueError(f"Unsupported file format: .{ext}")


# ----------------------------------------------------------------------
# Intelligent Chunking with Page & Structural Preservation
# ----------------------------------------------------------------------
CHUNK_SIZE_WORDS = 250
CHUNK_OVERLAP_WORDS = 50


def chunk_document_pages(
    pages: List[Dict[str, Any]],
    filename: str = "document",
    chunk_size: int = CHUNK_SIZE_WORDS,
    overlap: int = CHUNK_OVERLAP_WORDS
) -> List[Dict[str, Any]]:
    """
    Chunks extracted pages into searchable units.
    Preserves page boundaries, slide numbers, and paragraph structure.
    Adds a contextual document and page header to each chunk.
    Returns:
    [{"text": str, "page_number": int, "has_ocr": bool, "chunk_index": int}]
    """
    chunks = []
    chunk_index = 0

    for page in pages:
        page_num = page.get("page_number", 1)
        page_text = page.get("text", "").strip()
        has_ocr = page.get("has_ocr", False)

        if not page_text:
            continue

        is_img_doc = (
            page.get("source_type") == "image"
            or any(filename.lower().endswith(f".{x}") for x in ("png", "jpg", "jpeg", "webp", "bmp", "tiff"))
        )
        if is_img_doc:
            page_tag = f"[Image Document: {filename} | Uploaded Image / Screenshot / Graphic]\n"
        elif page_num == 1:
            page_tag = f"[Document: {filename} | Page 1 (First Page / Cover Page)]\n"
        else:
            page_tag = f"[Document: {filename} | Page {page_num}]\n"

        words = page_text.split()

        # For images, keep visual understanding and OCR together in a unified chunk
        effective_chunk_size = 500 if is_img_doc else chunk_size

        # If page fits within chunk size, keep it as a clean single chunk
        if len(words) <= effective_chunk_size + 20:
            chunks.append({
                "text": page_tag + page_text,
                "page_number": page_num,
                "has_ocr": has_ocr,
                "chunk_index": chunk_index,
            })
            chunk_index += 1
            continue

        # For larger pages, divide with word-overlap
        start = 0
        while start < len(words):
            end = start + chunk_size
            chunk_words = words[start:end]
            chunk_content = " ".join(chunk_words).strip()

            if chunk_content:
                chunks.append({
                    "text": page_tag + chunk_content,
                    "page_number": page_num,
                    "has_ocr": has_ocr,
                    "chunk_index": chunk_index,
                })
                chunk_index += 1

            if end >= len(words):
                break
            start = end - overlap

    return chunks
