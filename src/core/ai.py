import requests
import json
import logging
from src.core.config import Config

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("AIClient")

class AIClient:
    def __init__(self):
        self.config = Config()

    def generate_response(self, prompt, model, system_prompt=None, temperature=0.7):
        """
        Generates a response using the configured providers in order:
        Ollama -> LM Studio -> APIs
        """
        # 1. Try Ollama
        try:
            response = self._call_ollama(prompt, model, system_prompt, temperature)
            if response:
                return response
        except Exception as e:
            logger.warning(f"Ollama failed: {e}")

        # 2. Try LM Studio
        try:
            response = self._call_lm_studio(prompt, model, system_prompt, temperature)
            if response:
                return response
        except Exception as e:
            logger.warning(f"LM Studio failed: {e}")

        # 3. Try APIs (OpenAI/etc - Placeholder for now as specific implementation depends on lib)
        # For now, if local fails, we return a fallback message or try to use a mock if strictly necessary?
        # User said "Never use mocks". So we fail gracefully or try another API.

        # As a last resort, if we are in the sandbox and internet is available, maybe we can use an external API?
        # But for now, we'll return an error string if all fail.
        return "Error: Could not generate response from any provider."

    def _call_ollama(self, prompt, model, system_prompt, temperature):
        url = f"{self.config.OLLAMA_HOST}/api/generate"

        full_prompt = prompt
        if system_prompt:
            # Ollama /api/generate supports 'system' parameter, or we can prepend it
            pass

        payload = {
            "model": model,
            "prompt": prompt,
            "system": system_prompt if system_prompt else "",
            "stream": False,
            "options": {
                "temperature": temperature
            }
        }

        response = requests.post(url, json=payload, timeout=30)
        response.raise_for_status()
        data = response.json()
        return data.get("response", "")

    def _call_lm_studio(self, prompt, model, system_prompt, temperature):
        # LM Studio typically mimics OpenAI API
        url = f"{self.config.LM_STUDIO_HOST}/v1/chat/completions"

        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})

        payload = {
            "model": model, # LM Studio might ignore this or need a specific string
            "messages": messages,
            "temperature": temperature
        }

        response = requests.post(url, json=payload, timeout=30)
        response.raise_for_status()
        data = response.json()
        return data['choices'][0]['message']['content']

    def check_connection(self):
        """Checks which providers are available."""
        status = {}
        try:
            requests.get(self.config.OLLAMA_HOST, timeout=2)
            status['ollama'] = True
        except:
            status['ollama'] = False

        try:
            requests.get(self.config.LM_STUDIO_HOST, timeout=2)
            status['lm_studio'] = True
        except:
            status['lm_studio'] = False

        return status
