import openai
import pandas as pd
import time
import os
import json
import re
from dotenv import load_dotenv

# Load environment variables (for your API key)
load_dotenv()
client = openai.OpenAI(api_key=os.getenv("api_key"))

def load_prompt(path):
    with open(path, "r", encoding="utf-8") as f:
        return f.read()

def call_ai_model(prompt, model="gpt-4o", max_retries=2):
    for i in range(max_retries):
        try:
            response = client.chat.completions.create(
                model=model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.1
            )
            return response.choices[0].message.content
        except Exception as e:
            print(f"API error: {e} (attempt {i+1})")
            time.sleep(3)
    return '{"score": null, "reason": "API error"}'

def run_ai_batch(input_path, prompt_path, output_path, model="gpt-4o", n_limit=None ):
    df = pd.read_excel(input_path)
    prompt_template = load_prompt(prompt_path)
    results = []

    if n_limit:
        df = df.head(n_limit)

    for idx, row in df.iterrows():
        title = str(row.get("Title", "")).strip()
        abstract = str(row.get("Abstract", "")).strip()
        journal = str(row.get("Journal", "")).strip()
        type_of_work = str(row.get("Type of work", "")).strip()

        # Skip rows missing Title or Abstract
        if not title or not abstract:
            results.append("SKIPPED: missing Title or Abstract")
            continue

        prompt = prompt_template.format(
            Title=title,
            Abstract=abstract,
            Journal=journal,
            Type_of_work=type_of_work
        )
        ai_response = call_ai_model(prompt, model=model)
        results.append(ai_response)
        if (idx+1) % 10 == 0:
            print(f"Processed {idx+1} / {len(df)}")
        time.sleep(1.2)  # Avoid rate limits

    df = df.head(len(results))  # Ensure DataFrame and results match in length

    # Parse outputs: extract clean JSON and split score/reason
    scores = []
    reasons = []
    for output in results:
        try:
            # Remove any markdown code block formatting
            clean_output = re.sub(r"^```json|^```|```$", "", output.strip()).strip()
            d = json.loads(clean_output)
            scores.append(d.get("score", None))
            reasons.append(d.get("reason", ""))
        except Exception:
            scores.append(None)
            reasons.append(output if isinstance(output, str) else "")

    df["score"] = scores
    df["reason"] = reasons

    df.to_excel(output_path, index=False)
    print(f"Saved AI scoring results to {output_path}")

# USAGE EXAMPLE:
if __name__ == "__main__":
    run_ai_batch(
        input_path="data/output/CKD_Patient_AI.xlsx",      # Or your chosen Excel file
        prompt_path="config/schema_patient.txt",           # Or caregiver prompt
        output_path="data/output/CKD_Patient_AI_Scored.xlsx",
        model="gpt-4o",
        n_limit=5000   # Change as needed
    )
