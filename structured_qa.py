from pypdf import PdfReader
import requests

# READ PDF
reader = PdfReader(
    "extracted/60036419464_APR_150_200.pdf"
)

text = ""

for page in reader.pages:
    extracted = page.extract_text()

    if extracted:
        text += extracted

# REMOVE BOT LINES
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

chat = "\n".join(cleaned_lines)

# LIMIT SIZE
chat = chat[:4000]

# STRUCTURED PROMPT
prompt = f"""
You are a professional customer support QA analyst.

IMPORTANT:
- Return ONLY valid JSON
- Analyze ONLY human agent responses
- Ignore chatbot/system messages

Scoring Rules:
- Empathy: score out of 10
- Professionalism: score out of 10
- Clarity: score out of 10
- Resolution: score out of 10
- Overall: score out of 100

Return in this exact JSON format:

{{
    "Empathy": 0,
    "Professionalism": 0,
    "Clarity": 0,
    "Resolution": 0,
    "Overall": 0,
    "Feedback": ""
}}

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

import re
import json

# CLEAN RESPONSE

qa_output = qa_output.strip()

# REMOVE MARKDOWN
qa_output = qa_output.replace("```json", "")
qa_output = qa_output.replace("```", "")

# EXTRACT JSON ONLY
match = re.search(r'\{.*\}', qa_output, re.DOTALL)

if match:

    json_text = match.group(0)

    qa_json = json.loads(json_text)

    print("\n========== CLEAN QA JSON ==========\n")
    print(qa_json)

else:

    print("NO JSON FOUND")

    qa_json = {
        "Empathy": 0,
        "Professionalism": 0,
        "Clarity": 0,
        "Resolution": 0,
        "Overall": 0,
        "Feedback": "Invalid AI response"
    }   