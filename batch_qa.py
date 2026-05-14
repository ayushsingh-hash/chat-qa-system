from pypdf import PdfReader
import requests
import pandas as pd
from datetime import datetime
import os

# FOLDER WITH PDFs
PDF_FOLDER = "extracted"

results = []

# BOT LINES TO REMOVE
skip_words = [
    "Hudle Assistant",
    "Select an option to proceed",
    "Are we still connected?",
    "Seems like you are away from the chat.",
    "Thank you for contacting us."
]

# LOOP THROUGH ALL PDFs
for file in os.listdir(PDF_FOLDER):

    if file.endswith(".pdf"):

        print(f"\nProcessing: {file}")

        try:
            # LOAD PDF
            reader = PdfReader(f"{PDF_FOLDER}/{file}")

            text = ""

            # EXTRACT TEXT
            for page in reader.pages:
                extracted = page.extract_text()

                if extracted:
                    text += extracted

            # REMOVE BOT LINES
            cleaned_lines = []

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

            qa_review = result["response"]

            # SAVE RESULT
            results.append({
                "Date": datetime.now(),
                "Transcript File": file,
                "QA Review": qa_review
            })

            print(f"Completed: {file}")

        except Exception as e:
            print(f"Error processing {file}: {e}")

# SAVE FINAL CSV
df = pd.DataFrame(results)

df.to_csv("reports/all_qa_results.csv", index=False)

print("\nALL QA REVIEWS SAVED SUCCESSFULLY!")