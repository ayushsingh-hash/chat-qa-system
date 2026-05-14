from pypdf import PdfReader
import requests

# LOAD PDF
reader = PdfReader(
    "extracted/60036419464_APR_150_200.pdf"
)

text = ""

# EXTRACT TEXT
for page in reader.pages:
    extracted = page.extract_text()

    if extracted:
        text += extracted

# REMOVE HUDLE ASSISTANT LINES
cleaned_lines = []

skip_words = [
    "Hudle Assistant",
    "Select an option to proceed",
    "Are we still connected?",
    "Seems like you are away from the chat.",
    "Thank you for contacting us."
]

for line in text.split("\n"):

    skip = False

    for word in skip_words:
        if word.lower() in line.lower():
            skip = True
            break

    if not skip:
        cleaned_lines.append(line)

# FINAL CLEAN CHAT
chat = "\n".join(cleaned_lines)

# LIMIT SIZE
chat = chat[:4000]

# AI PROMPT
prompt = f"""
You are a professional customer support QA analyst.

IMPORTANT:
Ignore chatbot/system messages.
Evaluate ONLY human agent responses.

Analyze this support conversation.

Evaluate:
1. Empathy
2. Professionalism
3. Clarity
4. Resolution Quality

Give:
- Scores out of 10
- Overall Score
- Coaching Feedback
- Major Issues Found

Conversation:
{chat}
"""

# SEND TO OLLAMA
response = requests.post(
    "http://localhost:11434/api/generate",
    json={
        "model": "llama3",
        "prompt": prompt,
        "stream": False
    }
)

result = response.json()

print("\n============================")
print("CLEANED CHAT")
print("============================\n")

print(chat[:1500])

print("\n============================")
print("AI QA REVIEW")
print("============================\n")

print(result["response"])