import asyncio
import random
from google.genai import errors


def should_retry_server_error(exc):
    status_code = getattr(exc, 'code', None)
    status_text = getattr(exc, 'status', None)
    return status_code == 503 or (isinstance(status_text, str) and status_text.upper() == 'UNAVAILABLE')


async def call_gemini_with_retry(client, prompt, model_id, max_retries=3, **kwargs):
    """Appelle Gemini de manière asynchrone avec retry sur 503/UNAVAILABLE."""
    for i in range(max_retries):
        try:
            return await client.aio.models.generate_content(
                model=model_id,
                contents=prompt,
                **kwargs
            )
        except errors.ServerError as e:
            if should_retry_server_error(e):
                wait_time = (2 ** i) + (random.randint(0, 1000) / 1000)
                print(f"Serveur surchargé (503). Tentative {i+1}/{max_retries}. Attente de {wait_time:.2f}s...")
                await asyncio.sleep(wait_time)
            else:
                raise
    raise Exception("Échec après plusieurs tentatives suite à une surcharge serveur.")
