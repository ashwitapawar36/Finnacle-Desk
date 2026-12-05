"""The Gemini call (Module 1). The tracing and the error type are given; call_gemini() is yours to fill.

handler.py calls call_gemini(message_text, system_instruction) for every message, and shows the
reply and the token counts under the answer in the chat page.
"""

import logging
import os
import time

from dotenv import load_dotenv
from google import genai
from google.genai import types
from langsmith import traceable
from tenacity import retry, stop_after_attempt, wait_exponential

load_dotenv()  # the keys come from .env; never print them

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)
logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("httpcore").setLevel(logging.WARNING)

MODEL_NAME = "gemini-3.5-flash-lite"


class GeminiAPIError(Exception):
    """Raised when Gemini still fails after the retries. handler.py turns it into a friendly reply."""


# Given: LangSmith records each call as an AI step, with its model, tokens and cost.
# It reads the token counts from the "usage_metadata" in the dict you return.
@traceable(run_type="llm", name="gemini_call",
           metadata={"ls_provider": "google_genai", "ls_model_name": MODEL_NAME})
def call_gemini(message_text: str, system_instruction: str) -> dict:
    """Ask Gemini one question and return its answer with the real token counts.

    Use genai.Client(api_key=os.getenv("GEMINI_API_KEY")) and client.models.generate_content(), with
    model=MODEL_NAME, contents=message_text and
    config=types.GenerateContentConfig(system_instruction=system_instruction).

    If a call fails, try again: at most 3 attempts in all, waiting a little longer each time
    (for example with tenacity: stop_after_attempt(3), wait_exponential(multiplier=1, min=1, max=4)).
    If all 3 attempts fail, raise GeminiAPIError with a short message.

    Return a dict with:
    - reply: the answer's text ("" if there is none);
    - usage_metadata: {"input_tokens", "output_tokens", "total_tokens"}, read from the response's
      usage_metadata (prompt_token_count, candidates_token_count, total_token_count);
    - duration: the seconds the call took, including any retries.
    """
    # Step 1: Set up timing and retry mechanism
    start_time = time.time()
    
    # Create retry configuration: 3 attempts max, exponential backoff (1s, 2s, 4s)
    from tenacity import Retrying
    retryer = Retrying(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=1, max=4),
        reraise=True
    )
    
    try:
        # Step 2: Implement the API call inside retry loop
        for attempt in retryer:
            with attempt:
                # Create Gemini client with API key from environment
                client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
                
                # Build configuration with system instruction
                config = types.GenerateContentConfig(system_instruction=system_instruction)
                
                # Call Gemini API
                response = client.models.generate_content(
                    model=MODEL_NAME,
                    contents=message_text,
                    config=config
                )
        
        # Step 3: Extract reply text from response (empty string if no text)
        reply = response.text if hasattr(response, 'text') else ""
        
        # Step 4: Extract token counts from response
        usage = response.usage_metadata
        usage_metadata = {
            "input_tokens": usage.prompt_token_count,
            "output_tokens": usage.candidates_token_count,
            "total_tokens": usage.total_token_count
        }
        
        # Step 6: Calculate duration and return result
        duration = time.time() - start_time
        
        return {
            "reply": reply,
            "usage_metadata": usage_metadata,
            "duration": duration
        }
        
    except Exception as e:
        # Step 5: Handle retry failures
        # After 3 failed attempts, convert to GeminiAPIError
        duration = time.time() - start_time
        raise GeminiAPIError(f"Gemini API failed after 3 attempts: {str(e)}")
