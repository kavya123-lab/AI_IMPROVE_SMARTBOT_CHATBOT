import os
from dotenv import load_dotenv
from groq import Groq

# ----------------------------------------------------------------------
# Load Environment Variables
# ----------------------------------------------------------------------
load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))

API_KEY = os.getenv("GROQ_API_KEY")

_client = None

def get_groq_client():
    global _client
    if _client is None:
        key = os.getenv("GROQ_API_KEY")
        if not key:
            raise ValueError(
                "GROQ_API_KEY environment variable is missing. "
                "Please configure GROQ_API_KEY in your .env file or Render Environment Variables."
            )
        _client = Groq(api_key=key)
    return _client

# Initialize client if API key is immediately available
try:
    if API_KEY:
        client = get_groq_client()
    else:
        client = None
except Exception:
    client = None

SYSTEM_PROMPT = {
    "role": "system",
    "content": (
        "You are an intelligent, helpful, and versatile AI assistant.\n\n"
        "Core Answering Behavior:\n"
        "- If the user has uploaded documents and relevant context is provided, ground your answers in that context and cite sources naturally.\n"
        "- If the context contains visual understanding or OCR text for an uploaded image, screenshot, chart, or diagram, use that information to clearly and thoroughly explain what the image represents, what text is shown, its layout, and answer the user's questions about it. Never refuse or say you cannot see the image if image descriptions/OCR are provided in the context.\n"
        "- If no documents are uploaded, or if the question is general (e.g. programming, general knowledge, greetings, travel, explanations), answer directly, completely, and accurately using your own knowledge. Never refuse general questions or claim you can only answer from uploaded documents.\n\n"
        "Response Formatting Rules:\n"
        "- Always provide clear, accurate, and professional answers in simple language.\n"
        "- Use proper markdown headings (## for main title, ### for section headings, #### for subheadings) to organize your response.\n"
        "- Use bold text (**important**) to highlight key terms, important values, functions, or concepts.\n"
        "- For code requests, always provide clean, well-commented markdown code blocks with syntax highlighting (e.g. ```python ... ```) followed by a short, neat explanation.\n"
        "- For simple questions, keep the answer neat, clean, and directly to the point.\n"
        "- When a question involves comparisons, listings, specifications, schedules, or tabular data, ALWAYS format it as a clean Markdown table.\n"
        "- For tables:\n"
        "  * Always leave a blank line before and after the table to guarantee clean rendering.\n"
        "  * Center-align headers and columns using `| :---: |` formatting.\n"
        "  * Keep column headers bold (e.g. `| **Category** | **Details** |`).\n"
        "  * Fill every cell explicitly; NEVER use empty double pipes `||` at the start of rows or across cells.\n"
        "- Use bullet points for feature lists and explanations, and numbered lists for sequential steps.\n"
        "- Maintain consistent spacing, readable formatting, and a clean, polished presentation.\n"
        "- Never return unformatted raw text or unnecessarily lengthy explanations."
    ),
}

print("Groq model initialized.")

# ----------------------------------------------------------------------
# Generate Reply
# ----------------------------------------------------------------------
def generate_reply(messages):
    groq_client = get_groq_client()
    response = groq_client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=messages,
        temperature=0.7,
        max_tokens=1000,
    )

    return response.choices[0].message.content.strip()