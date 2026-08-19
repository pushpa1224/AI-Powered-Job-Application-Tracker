import json

from django.conf import settings
from groq import Groq


def _chat_json(system_prompt, user_prompt):
    if not settings.GROQ_API_KEY:
        return {'error': 'No GROQ_API_KEY is configured. Add one to your .env file.'}

    try:
        client = Groq(api_key=settings.GROQ_API_KEY)
        response = client.chat.completions.create(
            model=settings.GROQ_MODEL,
            messages=[
                {'role': 'system', 'content': system_prompt},
                {'role': 'user', 'content': user_prompt},
            ],
            response_format={'type': 'json_object'},
            temperature=0.2,
        )
        content = response.choices[0].message.content
        return json.loads(content)
    except json.JSONDecodeError:
        return {'error': 'The AI response could not be parsed. Please try again.'}
    except Exception as exc:
        return {'error': f'AI request failed: {exc}'}


def analyze_job_description(description):
    system_prompt = (
        "You are a career advisor. Analyze the given job description and respond "
        "with ONLY a JSON object with these exact keys: "
        '"summary" (a 2-3 sentence summary of the role), '
        '"required_skills" (a list of key skills required), '
        '"required_experience" (a short string describing the experience level/years expected), '
        '"important_technologies" (a list of specific tools/technologies/frameworks mentioned or implied), '
        '"interview_prep" (a list of 3-5 concrete interview preparation suggestions).'
    )
    return _chat_json(system_prompt, description)
