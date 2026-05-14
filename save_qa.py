from pypdf import PdfReader
import requests
import pandas as pd
from datetime import datetime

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

chat = chat[:4000]

# AI PROMPT
prompt = f"""
You are a professional customer support QA analyst.

IMPORTANT:
Ignore chatbot/system messages.
Evaluate ONLY human agent responses.

Analyze this support conversation.

Provide:
1. Empathy Score (/10)
2. Professionalism Score (/10)
3. Clarity Score (/10)
4. Resolution Score (/10)
5. Overall QA Score (/100)
6. Coaching Feedback

Conversation:
{chat}
"""

# SEND TO AI
response = requests.post(
    "http://localhost:11434/api/generate",
    json={
        "model": "llama3",
        "prompt": prompt,
        "stream": False
    }
)

result = response.json()

qa_review = result["response"]

print("\nAI QA REVIEW:\n")
print(qa_review)

# SAVE RESULTS
data = {
    "Date": [datetime.now()],
    "Transcript File": ["60036419464_APR_150_200.pdf"],
    "QA Review": [qa_review]
}

df = pd.DataFrame(data)

df.to_csv("reports/qa_results.csv", index=False)

print("\nQA results saved successfully!")