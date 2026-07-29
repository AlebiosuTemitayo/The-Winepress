import json
import os

import requests
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.http import require_POST

from .context import SYSTEM_PROMPT_TEMPLATE, build_context

GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"
GROQ_MODEL = "llama-3.3-70b-versatile"


@login_required
def assistant_page_view(request):
    return render(request, 'assistant/assistant.html')


@login_required
@require_POST
def assistant_ask_view(request):
    api_key = os.environ.get('GROQ_API_KEY')
    if not api_key:
        return JsonResponse({
            'ok': False,
            'error': 'The AI assistant is not configured yet. GROQ_API_KEY is missing from the environment.',
        }, status=503)

    try:
        body = json.loads(request.body)
    except (json.JSONDecodeError, TypeError):
        return JsonResponse({'ok': False, 'error': 'Invalid request.'}, status=400)

    question = (body.get('question') or '').strip()
    if not question:
        return JsonResponse({'ok': False, 'error': 'Ask something first.'}, status=400)
    if len(question) > 1000:
        return JsonResponse({'ok': False, 'error': 'Question is too long.'}, status=400)

    # History is optional, client-side only — kept short to bound token usage.
    history = body.get('history') or []
    history = history[-6:]

    context_text = build_context(request.user)
    system_prompt = SYSTEM_PROMPT_TEMPLATE.format(context=context_text)

    messages = [{"role": "system", "content": system_prompt}]
    for turn in history:
        role = turn.get('role')
        content = turn.get('content')
        if role in ('user', 'assistant') and isinstance(content, str):
            messages.append({"role": role, "content": content[:2000]})
    messages.append({"role": "user", "content": question})

    try:
        response = requests.post(
            GROQ_API_URL,
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            json={
                "model": GROQ_MODEL,
                "messages": messages,
                "temperature": 0.3,
                "max_tokens": 600,
            },
            timeout=20,
        )
        response.raise_for_status()
        data = response.json()
        answer = data["choices"][0]["message"]["content"]
    except requests.exceptions.RequestException as e:
        return JsonResponse({'ok': False, 'error': f'Assistant request failed: {e}'}, status=502)
    except (KeyError, IndexError, ValueError):
        return JsonResponse({'ok': False, 'error': 'Assistant returned an unexpected response.'}, status=502)

    return JsonResponse({'ok': True, 'answer': answer})
