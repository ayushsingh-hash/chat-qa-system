import os
import glob
import json
import pandas as pd
import datetime
import requests
from pypdf import PdfReader

# =====================================
# LOAD EXISTING CSV
# =====================================

csv_file = "reports/structured_qa_results.csv"

if os.path.exists(csv_file):
    existing_df = pd.read_csv(csv_file)
    processed_files = set(existing_df["Transcript"].astype(str))
else:
    existing_df = pd.DataFrame()
    processed_files = set()

# =====================================
# FIND ALL PDF FILES
# =====================================

pdf_files = glob.glob(
    "uploads/**/*.pdf",
    recursive=True
)

print(f"\nFound {len(pdf_files)} PDF files\n")

# =====================================
# PROCESS PDFS
# =====================================

all_results = []

for pdf_file in pdf_files:

    # Skip already processed files
    if pdf_file in processed_files:
        print(f"Skipping already processed: {pdf_file}")
        continue

    print(f"\nProcessing: {pdf_file}")

    try:

        # =====================================
        # READ PDF
        # =====================================

        reader = PdfReader(pdf_file)

        text = ""

        for page in reader.pages:

            extracted = page.extract_text()

            if extracted:
                text += extracted

        # =====================================
        # LIMIT TEXT SIZE
        # =====================================

        chat = text[:4000]

        # =====================================
        # PROMPT
        # =====================================

        prompt = f"""
You are a QA evaluator.

Analyze this customer support chat transcript and return ONLY valid JSON.

JSON format:

{{
    "Empathy": 0,
    "Professionalism": 0,
    "Clarity": 0,
    "Resolution": 0,
    "Overall": 0,
    "Feedback": ""
}}

Rules:
- Empathy, Professionalism, Clarity, Resolution are scores out of 10
- Overall is score out of 100
- Feedback should be 1 short sentence
- Return ONLY JSON

Transcript:
{chat}
"""

        # =====================================
        # CALL OLLAMA
        # =====================================

        response = requests.post(
            "http://localhost:11434/api/generate",
            json={
                "model": "llama3",
                "prompt": prompt,
                "stream": False
            }
        )

        result = response.json()["response"]

        # =====================================
        # CLEAN RESPONSE
        # =====================================

        start = result.find("{")
        end = result.rfind("}") + 1

        clean_json = result[start:end]

        qa = json.loads(clean_json)

        # =====================================
        # SAVE RESULT
        # =====================================

        import re

        # =====================================
        # EXTRACT CHAT ID
        # =====================================

        chat_id_match = re.search(
            r"(600\d+)",
            pdf_file
        )

        chat_id = (
            chat_id_match.group(1)
            if chat_id_match
            else "Unknown"
        )

        # =====================================
        # EXTRACT AGENT NAME
        # =====================================

        agent_match = re.search(
            r"(Daksh Arora|Harshal Pandey|Abhishek Kaushik|Dakshna Bhatnagar|Jyotika Rawat|Kshitij Chawla|Amrita Kaur)",
            text,
            re.IGNORECASE
        )

        agent_name = (
            agent_match.group(1)
            if agent_match
            else "Unknown"
        )

        # =====================================
        # EXTRACT DATE
        # =====================================

        date_match = re.search(
            r"([A-Z][a-z]{2} \d{1,2}, \d{4})",
            text
        )

        chat_date = (
            date_match.group(1)
            if date_match
            else "Unknown"
        )

        # =====================================
        # EXTRACT TIME
        # =====================================

        time_match = re.search(
            r"(\d{1,2}:\d{2}\s?(AM|PM))",
            text,
            re.IGNORECASE
        )

        chat_time = (
            time_match.group(1)
            if time_match
            else "Unknown"
        )

        # =====================================
        # SAVE RESULT
        # =====================================

        qa["Chat_ID"] = chat_id
        qa["Agent"] = agent_name
        qa["Chat_Date"] = chat_date
        qa["Chat_Time"] = chat_time
        qa["Transcript"] = pdf_file
        qa["Processed_At"] = datetime.datetime.now()

        all_results.append(qa)

        print("Processed successfully")

    except Exception as e:

        print(f"Error processing {pdf_file}")
        print(e)

# =====================================
# SAVE CSV
# =====================================

if len(all_results) > 0:

    new_df = pd.DataFrame(all_results)

    final_df = pd.concat(
        [existing_df, new_df],
        ignore_index=True
    )

    final_df.to_csv(
        csv_file,
        index=False
    )

    print("\n====================================")
    print("ALL PDF FILES PROCESSED")
    print("====================================\n")

else:

    print("\nNo new PDF files found.\n")