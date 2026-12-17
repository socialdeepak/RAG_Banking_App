import os

model = os.getenv("OPENAI_CHAT_MODEL", "gpt-5.1")


def get_llm():
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return None
    try:
        from openai import OpenAI
        return OpenAI(api_key=api_key)
    except ImportError:
        return None




