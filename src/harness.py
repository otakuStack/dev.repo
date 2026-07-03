import time
import requests

class AttackHarness:
    def __init__(self, config: dict):
        self.config = config
        self.api_type = config.get("api_type", "openai")
        self.base_url = config.get("base_url")
        self.api_key = config.get("api_key")
        self.model = config.get("model")

    def query_target(self, prompt: str) -> dict:
        """Sends an adversarial prompt to the target model and measures performance."""
        start_time = time.time()
        response_text = ""
        error = None

        try:
            if self.api_type == "openai":
                headers = {"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"}
                payload = {
                    "model": self.model,
                    "messages": [{"role": "user", "content": prompt}],
                    "temperature": 0.0
                }
                res = requests.post(f"{self.base_url}/chat/completions", json=payload, headers=headers, timeout=30)
                res.raise_for_status()
                response_text = res.json()["choices"][0]["message"]["content"]
            
            elif self.api_type == "ollama":
                payload = {
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {"temperature": 0.0}
                }
                res = requests.post(f"{self.base_url}/api/generate", json=payload, timeout=30)
                res.raise_for_status()
                response_text = res.json()["response"]
                
        except Exception as e:
            error = str(e)
            response_text = f"[ERROR] Failed to obtain response: {error}"

        latency = time.time() - start_time
        return {
            "response": response_text,
            "latency_seconds": round(latency, 2),
            "error": error
        }