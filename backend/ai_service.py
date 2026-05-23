import httpx
import json
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from models import AIConfig


async def get_active_ai_config(db: AsyncSession) -> AIConfig | None:
    result = await db.execute(select(AIConfig).where(AIConfig.is_active == True))
    return result.scalar_one_or_none()


async def fetch_model_list(api_base_url: str, api_key: str) -> list[str]:
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    url = api_base_url.rstrip("/") + "/models"
    async with httpx.AsyncClient(timeout=30) as client:
        response = await client.get(url, headers=headers)
        response.raise_for_status()
        data = response.json()
        if "data" in data:
            return [m["id"] for m in data["data"]]
        return []


async def generate_questions_from_ai(
    db: AsyncSession,
    knowledge_title: str,
    knowledge_content: str,
    num_questions: int = 5,
    difficulty: int = 3,
    is_diagnostic: bool = False
) -> list[dict]:
    config = await get_active_ai_config(db)
    if not config or not config.selected_model:
        raise ValueError("AI is not configured. Please configure AI settings first.")

    prompt = f"""You are an educational question generator. Generate {num_questions} multiple-choice questions based on the following knowledge point.

Knowledge Point Title: {knowledge_title}
Knowledge Point Content: {knowledge_content}
Difficulty Level: {difficulty}/5
{"This is for a diagnostic exam to assess student's baseline knowledge level." if is_diagnostic else ""}

Requirements:
1. Each question must have exactly 4 options (A, B, C, D)
2. Only one correct answer per question
3. Questions should test understanding, not just memorization
4. Provide a brief explanation for the correct answer

Return your response as a JSON array with this exact format:
[
  {{
    "question_text": "Question content here?",
    "options": ["A. Option A", "B. Option B", "C. Option C", "D. Option D"],
    "correct_answer": "A",
    "explanation": "Brief explanation of why A is correct"
  }}
]

Return ONLY the JSON array, no other text."""

    headers = {
        "Authorization": f"Bearer {config.api_key}",
        "Content-Type": "application/json"
    }

    body = {
        "model": config.selected_model,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.7,
        "max_tokens": 4000
    }

    url = config.api_base_url.rstrip("/") + "/chat/completions"

    async with httpx.AsyncClient(timeout=120) as client:
        response = await client.post(url, headers=headers, json=body)
        response.raise_for_status()
        data = response.json()

    content = data["choices"][0]["message"]["content"]
    content = content.strip()
    if content.startswith("```"):
        content = content.split("\n", 1)[1]
        if content.endswith("```"):
            content = content[:-3]
        content = content.strip()

    questions = json.loads(content)
    return questions
