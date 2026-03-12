import os
import json
import re
from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv
from openai import OpenAI
from model.predictor import CollegePredictor

# -----------------------------------
# INIT
# -----------------------------------
load_dotenv()

app = Flask(__name__, static_folder="static", template_folder="templates")

OPENAI_KEY = os.getenv("OPENAI_API_KEY")
client = OpenAI(api_key=OPENAI_KEY) if OPENAI_KEY else None

predictor = CollegePredictor()


# -----------------------------------
# GPT JSON Helper (Safe + Fast)
# -----------------------------------
def gpt_json(prompt, max_tokens=200):
    if not client:
        return None

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "Return ONLY valid JSON."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=max_tokens,
            temperature=0.4
        )

        raw = response.choices[0].message.content.strip()
        raw = re.sub(r"^```(?:json)?|```$", "", raw).strip()
        return json.loads(raw)

    except Exception as e:
        print("GPT Error:", e)
        return None


# -----------------------------------
# HOME
# -----------------------------------
@app.route("/")
def home():
    return render_template("index.html")


# -----------------------------------
# COLLEGE PREDICTION
# -----------------------------------
@app.route("/predict", methods=["POST"])
def predict():
    try:
        data = request.get_json(force=True)

        rank = int(data.get("rank", 5000))
        category = data.get("category", "GM")
        course = data.get("course", "Computer Science and Engineering")

    except Exception:
        return jsonify({"error": "Invalid input"}), 400

    base = predictor.predict(rank, category, course)

    if not base:
        return jsonify({
            "overview": {
                "rank": rank,
                "category": category,
                "course": course
            },
            "colleges": [],
            "suggestion": "No colleges found for this combination."
        })

    # ------------------------------
    # AI ENRICHMENT (QUALITATIVE)
    # ------------------------------
    if client and len(base) > 0:

        college_list = "\n".join(
            [f"{c['college']} in {c['location']}" for c in base[:5]]
        )

        prompt = f"""
You are an Indian engineering college analyst.

IMPORTANT:
- Do NOT invent salary numbers.
- Do NOT invent placement percentages.
- Only provide qualitative insights.
- If unsure, say "Varies by year".

Return JSON:
{{
  "colleges":[
    {{
      "college":"string",
      "summary":"short reputation summary",
      "placement_strength":"Strong / Moderate / Growing",
      "recruiter_type":"Product / Service / Core",
      "vibe":"short campus vibe",
      "best_for":"who should prefer it"
    }}
  ]
}}

Colleges:
{college_list}
"""

        enriched = gpt_json(prompt, max_tokens=400)

        if enriched and "colleges" in enriched:
            enrich_map = {e["college"]: e for e in enriched["colleges"]}

            for c in base:
                if c["college"] in enrich_map:
                    c.update(enrich_map[c["college"]])

    return jsonify({
        "overview": {
            "rank": rank,
            "category": category,
            "course": course
        },
        "colleges": base,
        "suggestion": "Apply to SAFE first, TARGET next, DREAM last."
    })


# -----------------------------------
# SKILLS ROADMAP
# -----------------------------------
@app.route("/skills", methods=["POST"])
def skills():
    try:
        data = request.get_json(force=True)

        interests = data.get("interests", "").lower()
        strengths = data.get("strengths", "").lower()
        goal = data.get("goal", "Product Job")
        hours = int(data.get("hours", 8))

    except Exception:
        return jsonify({"error": "Invalid input"}), 400

    # ------------------------------
    # STRUCTURED CAREER PATH LOGIC
    # ------------------------------
    if "ai" in interests or "machine" in interests:
        track = {
            "title": "AI / ML Engineer Path",
            "job_focus": "High",
            "skills": [
                {"name": "Python", "level": "Advanced"},
                {"name": "Machine Learning", "level": "Intermediate"},
                {"name": "Statistics", "level": "Intermediate"},
                {"name": "Data Structures", "level": "Intermediate"}
            ],
            "projects": [
                {
                    "title": "ML Prediction System",
                    "deliverable": "End-to-end trained ML model",
                    "tools": ["Python", "scikit-learn"]
                },
                {
                    "title": "AI API Deployment",
                    "deliverable": "Deploy ML via API",
                    "tools": ["FastAPI", "Docker"]
                }
            ],
            "certs": [
                "Andrew Ng Machine Learning (Coursera)",
                "Google Data Analytics",
                "AWS Cloud Practitioner"
            ],
            "plan": [
                {"week": 1, "focus": "Python + DSA"},
                {"week": 2, "focus": "Data processing"},
                {"week": 3, "focus": "Statistics"},
                {"week": 4, "focus": "ML models"},
                {"week": 5, "focus": "Project 1"},
                {"week": 6, "focus": "Model optimization"},
                {"week": 7, "focus": "Deployment"},
                {"week": 8, "focus": "Resume & GitHub polish"}
            ],
            "placement_roadmap": "Build 2 strong AI projects and apply weekly.",
            "advice": ""
        }

    else:
        track = {
            "title": "Software Developer Path",
            "job_focus": "High",
            "skills": [
                {"name": "Data Structures & Algorithms", "level": "Advanced"},
                {"name": "Backend Development", "level": "Intermediate"},
                {"name": "Databases", "level": "Intermediate"}
            ],
            "projects": [
                {
                    "title": "Full Stack Web App",
                    "deliverable": "Live deployed application",
                    "tools": ["React", "Flask"]
                },
                {
                    "title": "REST API System",
                    "deliverable": "Secure backend with database",
                    "tools": ["FastAPI", "PostgreSQL"]
                }
            ],
            "certs": [
                "Meta Backend Developer",
                "Google IT Automation",
                "AWS Cloud Practitioner"
            ],
            "plan": [
                {"week": 1, "focus": "DSA fundamentals"},
                {"week": 2, "focus": "Advanced DSA"},
                {"week": 3, "focus": "Backend concepts"},
                {"week": 4, "focus": "Database systems"},
                {"week": 5, "focus": "Project 1"},
                {"week": 6, "focus": "Project 2"},
                {"week": 7, "focus": "Deployment"},
                {"week": 8, "focus": "Interview preparation"}
            ],
            "placement_roadmap": "Solve 200+ DSA problems & deploy 2 apps.",
            "advice": ""
        }

    # ------------------------------
    # SMALL AI ADVICE (FAST)
    # ------------------------------
    if client:
        prompt = f"""
Give short (1-2 lines) professional advice.
Goal: {goal}
Hours/week: {hours}
Strengths: {strengths}

Return JSON:
{{"advice":"short advice"}}
"""
        enriched = gpt_json(prompt, max_tokens=120)

        if enriched:
            track["advice"] = enriched.get("advice", "")

    return jsonify({
        "tracks": [track],
        "next_30_days": [
            "Finish first certification module",
            "Start first portfolio project",
            "Update LinkedIn with progress"
        ]
    })


# -----------------------------------
# RUN
# -----------------------------------
if __name__ == "__main__":
    app.run(debug=True)
