import pandas as pd
import re
from pypdf import PdfReader

# =====================================
# LOAD CSV
# =====================================

csv_path = "reports/structured_qa_results.csv"

df = pd.read_csv(csv_path)

# =====================================
# CREATE NEW COLUMNS
# =====================================

df["Chat_ID"] = ""
df["Agent"] = ""
df["Chat_Date"] = ""
df["Chat_Time"] = ""

# =====================================
# PROCESS EACH TRANSCRIPT
# =====================================

for index, row in df.iterrows():

    pdf_file = row["Transcript"]

    print(f"\nProcessing: {pdf_file}")

    try:

        # READ PDF
        reader = PdfReader(pdf_file)

        text = ""

        for page in reader.pages:

            extracted = page.extract_text()

            if extracted:
                text += extracted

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
        # UPDATE DATAFRAME
        # =====================================

        df.at[index, "Chat_ID"] = chat_id
        df.at[index, "Agent"] = agent_name
        df.at[index, "Chat_Date"] = chat_date
        df.at[index, "Chat_Time"] = chat_time

        print("Metadata extracted")

    except Exception as e:

        print(f"Error: {e}")

# =====================================
# SAVE UPDATED CSV
# =====================================

df.to_csv(csv_path, index=False)

print("\n====================================")
print("METADATA ENRICHMENT COMPLETE")
print("====================================\n")