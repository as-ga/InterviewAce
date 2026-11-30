import json
import time

from flask import current_app
from google import genai
from google.genai.errors import ServerError

client = None


def get_client():
    global client

    if client is None:
        client = genai.Client(api_key=current_app.config["GEMINI_API_KEY"])

    return client


def generate_first_question(role, experience, difficulty, skills):
    prompt = f"""
        You are a senior software engineer conducting a technical interview.

        Candidate Role: {role}
        Experience: {experience}
        Difficulty: {difficulty}
        Skills: {skills}

        Rules:

        1. Ask ONLY ONE interview question.
        2. Do NOT greet.
        3. Do NOT explain.
        4. Do NOT answer your own question.
        5. Return JSON only.

        JSON Format:

        {{
            "question": "...",
            "topic": "...",
            "difficulty": "{difficulty}"
        }}
    """

    response = get_client().models.generate_content(
        model=current_app.config["GEMINI_MODEL"], contents=prompt)

    text = response.text.strip() or "{}"

    if text.startswith("```"):
        lines = text.splitlines()

        # Remove first line (```json)
        lines = lines[1:]

        # Remove last line (```)
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]

        text = "\n".join(lines).strip()

    return json.loads(text)


def generate_next_question(interview, messages):
    conversation = ""

    for msg in messages:
        conversation += f"{msg.sender}: {msg.message}\n\n"

    prompt = f"""
        You are an experienced technical interviewer.

        Candidate Details:

        Role: {interview.role}
        Experience: {interview.experience}
        Difficulty: {interview.difficulty}

        Previous Conversation: {conversation}

        Instructions:

        - Ask ONLY ONE question.
        - Maximum 2-3 sentences.
        - Keep the question realistic.
        - Match the candidate's experience level.
        - If experience is "Fresher", ask beginner to intermediate questions.
        - If experience is "2-5 Years", ask practical scenario-based questions.
        - Avoid extremely long system design questions unless experience is 5+ years.
        - Never repeat a previous question.
        - Do not explain the answer.
        - Return only the next interview question.
    """

    response = get_client().models.generate_content(
        model=current_app.config["GEMINI_MODEL"], contents=prompt)

    return response.text.strip()


def evaluate_interview(interview, messages):
    conversation = ""

    for msg in messages:
        conversation += f"{msg.sender}: {msg.message}\n\n"

    prompt = f"""
        You are an expert technical interviewer.

        Candidate Details:
        Role: {interview.role}
        Experience: {interview.experience}
        Difficulty: {interview.difficulty}
        Interview Transcript: {conversation}

        Evaluate the candidate objectively.

        Return ONLY valid JSON.

        {{
          "technical": 0,
          "communication": 0,
          "problem_solving": 0,
          "confidence": 0,
          "overall": 0,
          "strengths": [
            "..."
          ],
          "weaknesses": [
            "..."
          ],
          "recommendations": [
            "..."
          ]
        }}
    """

    response = get_client().models.generate_content(
        model=current_app.config["GEMINI_MODEL"],
        contents=prompt,
        config={"response_mime_type": "application/json"}
    )

    return json.loads(response.text)


def evaluate_interview(interview, messages):

    conversation = ""

    for msg in messages:
        conversation += f"{msg.sender}: {msg.message}\n\n"

    prompt = f"""
        You are an experienced technical interviewer.

        Evaluate the following interview objectively.

        Role: {interview.role}
        Experience: {interview.experience}
        Difficulty: {interview.difficulty}

        Interview Transcript:

        {conversation}

        Return ONLY valid JSON.

        {{
          "technical": 85,
          "communication": 80,
          "problem_solving": 88,
          "confidence": 82,
          "overall": 84,
          "strengths": [
            "Strong understanding of core concepts",
            "Explains ideas clearly"
          ],
          "weaknesses": [
            "Needs better optimization knowledge",
            "Should improve edge case handling"
          ],
          "recommendations": [
            "Practice more coding interviews",
            "Study system design fundamentals"
          ]
        }}
    """

    for attempt in range(3):
        try:
            response = get_client().models.generate_content(
                model=current_app.config["GEMINI_MODEL"],
                contents=prompt,
                config={"response_mime_type": "application/json"}
            )

            return json.loads(response.text)

        except ServerError:
            if attempt == 2:
                raise
            time.sleep(2)
