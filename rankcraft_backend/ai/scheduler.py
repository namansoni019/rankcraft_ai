import os
import requests
from dotenv import load_dotenv

load_dotenv()
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

def generate_schedule_with_llama(data: dict) -> str:
    prompt = f"""
You are an expert study planner AI.

The student is preparing for **{data['exam_name']}** scheduled on **{data['exam_date']}**.
They can study **{data['daily_study_hours']} hours per day**.

Completed Topics: {', '.join(data['completed_topics']) or "None"}
{"Backlog Topics: " + ', '.join(data['backlog_topics']) if data.get('backlog_topics') else ""}

📅 Generate a **30-day personalized day-wise study schedule** starting from **{data['start_date']}**.

🧠 Scheduling Rules:
- Divide the 30 days into **2 chunks** (15 days each).
- Each chunk includes 14 days of study/revision, and the 15th day is an **assessment** (test + light review).
- Use realistic combinations of subjects and topics per day.
- Focus more on incomplete/backlog topics if available.
- Use actual **calendar dates** starting from {data['start_date']}.
- Ensure each day utilizes approximately {data['daily_study_hours']} hours.

📦 Respond only in strict JSON format like this:

\\n
{{
  "schedule": {{
    "chunks": [
      {{
        "chunk_number": 1,
        "days": [
          {{
            "day": "2025-07-30",
            "tasks": [
              {{
                "subject": "Physics",
                "topic": "Kinematics",
                "type": "study",
                "duration": 2
              }},
              {{
                "subject": "Chemistry",
                "topic": "Mole Concept",
                "type": "revision",
                "duration": 2
              }}
            ]
          }},
          ...
          {{
            "day": "2025-08-13",
            "tasks": [
              {{
                "subject": "All",
                "topic": "Assessment Test + Light Review",
                "type": "assessment",
                "duration": 3
              }}
            ]
          }}
        ]
      }},
      {{
        "chunk_number": 2,
        "days": [
          {{
            "day": "2025-08-14",
            "tasks": [
              {{
                "subject": "Biology",
                "topic": "Cell Cycle",
                "type": "study",
                "duration": 2
              }}
            ]
          }},
          ...
          {{
            "day": "2025-08-28",
            "tasks": [
              {{
                "subject": "All",
                "topic": "Assessment Test + Light Review",
                "type": "assessment",
                "duration": 3
              }}
            ]
          }}
        ]
      }}
    ]
  }}
}}
\\n

Only return this JSON. Do not include any explanation.
"""
    response = requests.post(
        "https://api.groq.com/openai/v1/chat/completions",
        headers={
            "Authorization": f"Bearer {GROQ_API_KEY}",
            "Content-Type": "application/json"
        },
        json={
            "model": "llama3-70b-8192",
            "messages": [
                {"role": "system", "content": "You are an expert AI mentor and study planner."},
                {"role": "user", "content": prompt}
            ],
            "temperature": 0.3
        }
    )

    response.raise_for_status()
    return response.json()["choices"][0]["message"]["content"]