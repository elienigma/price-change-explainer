
import os
from dotenv import load_dotenv

from runtime_paths import ENV_FILE

load_dotenv(ENV_FILE)


class AIResponseError(RuntimeError):
    """Safe, user-facing provider failure."""


def get_provider():

    return os.getenv(
        "LLM_PROVIDER", "fake"
    ).strip().lower()

def generate_response(prompt, provider=None):

    provider = (
        provider or get_provider()
    ).strip().lower()

    if provider == "fake":

        return (
            "Practice mode is operational. "
            "No external AI request was made."
        )

    if provider == "openai":

        from openai import OpenAI

        api_key = os.getenv("OPENAI_API_KEY")

        model = os.getenv(
            "OPENAI_MODEL", "gpt-6-luna"
        )

        if not api_key or not api_key.strip():
            raise AIResponseError(
                "OPENAI_API_KEY is missing."
            )

        try:
            client = OpenAI(api_key=api_key, timeout=180.0, max_retries=2)
            response = client.responses.create(
                model=model, input=prompt, store=False, max_output_tokens=12000
            )
        except Exception as error:
            messages = {
                "APITimeoutError": "AI request timed out. Try again later.",
                "AuthenticationError": "AI authentication failed. Check API credentials.",
                "RateLimitError": "AI rate limit or quota reached. Check usage and billing.",
                "APIConnectionError": "Cannot connect to AI provider. Check internet access.",
                "PermissionDeniedError": "AI access denied. Check model permissions.",
            }
            raise AIResponseError(messages.get(type(error).__name__,
                "AI provider request failed. Check configuration and availability.")) from None

        if getattr(response, "status", None) != "completed":
            raise AIResponseError("Incomplete response. No report was saved.")
        text = getattr(response, "output_text", None)
        if not isinstance(text, str) or not text.strip():
            raise AIResponseError("Empty AI response. No report was saved.")
        return text.strip()

    raise RuntimeError(
        f"Unsupported AI provider: {provider}"
    )


if __name__ == "__main__":

    print("=" * 65)
    print("RANDICOR EPIC - AI PROVIDER TEST")
    print("=" * 65)

    print(f"Provider: {get_provider()}")

    response = generate_response(
        "Reply with: AI connection successful."
    )

    print(f"\nResponse: {response}")

    print("\n[OK] Provider test completed.")
    print("=" * 65)
