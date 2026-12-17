import json
import logging
import os
from urllib.error import URLError
from urllib.request import Request, urlopen

logger = logging.getLogger(__name__)


class ResponseGenerator:
    def __init__(self, model=None):
        self.provider = os.getenv("LLM_PROVIDER", "openai" if os.getenv("OPENAI_API_KEY") else "ollama").lower()
        self.model = model or os.getenv(
            "OPENAI_CHAT_MODEL" if self.provider == "openai" else "OLLAMA_CHAT_MODEL",
            "gpt-5.1" if self.provider == "openai" else "qwen2.5:3b",
        )

    def generate(self, prompt, system_prompt=None):
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})

        if self.provider == "openai":
            api_key = os.getenv("OPENAI_API_KEY")
            if not api_key:
                return "No answer model is configured. Add an OpenAI API key or set up Ollama and select LLM_PROVIDER=ollama."
            try:
                from openai import OpenAI
                response = OpenAI(api_key=api_key).chat.completions.create(
                    model=self.model,
                    messages=messages,
                )
                return response.choices[0].message.content or "The model returned an empty response."
            except Exception:
                logger.exception("OpenAI answer generation failed")
                return "I couldn't generate an answer from the configured model. The retrieved evidence is still available below. Check the model connection and try again."

        if self.provider == "ollama":
            base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434").rstrip("/")
            api_key = os.getenv("OLLAMA_API_KEY", "").strip()
            payload = json.dumps({"model": self.model, "messages": messages, "stream": False}).encode("utf-8")
            headers = {"Content-Type": "application/json"}
            if api_key:
                headers["Authorization"] = f"Bearer {api_key}"
            request = Request(
                f"{base_url}/api/chat", data=payload,
                headers=headers, method="POST",
            )
            try:
                with urlopen(request, timeout=120) as response:
                    result = json.loads(response.read().decode("utf-8"))
                return result.get("message", {}).get("content") or "The local model returned an empty response."
            except (URLError, TimeoutError, OSError, ValueError) as exc:
                logger.warning("Ollama answer generation failed: %s", type(exc).__name__)
                return (
                    f"The local Ollama model '{self.model}' is unavailable. Start Ollama, pull the model, "
                    "or configure an OpenAI provider. Retrieved evidence is shown below."
                )

        return "No answer model is configured. Set LLM_PROVIDER to 'ollama' or 'openai'."
