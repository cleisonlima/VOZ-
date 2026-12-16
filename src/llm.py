import json
import os
import re
from dataclasses import dataclass

import requests


@dataclass
class Intent:
    action: str
    target: str = ""
    query: str = ""


SYSTEM_PROMPT = """Você é um parser de comandos para um assistente de voz do Windows.
Retorne somente JSON válido com as chaves: action, target, query.
Ações permitidas: open_app, open_url, search, volume_up, volume_down, volume_mute, list_apps, chat.
target é nome do app ou URL; query é texto da pesquisa ou resposta não necessária.
Exemplo: {\"action\":\"open_app\",\"target\":\"bloco de notas\",\"query\":\"\"}
"""


def fallback_intent(text: str) -> Intent:
    text = text.lower().strip()

    if re.search(r"(volume.*(abaixa|reduz)|abaixa.*volume|diminui.*volume)", text):
        return Intent("volume_down")
    if re.search(r"(volume.*(sobe|aumenta)|aumenta.*volume|sobe.*volume)", text):
        return Intent("volume_up")
    if re.search(r"(mutar|silenciar|mudo)", text):
        return Intent("volume_mute")

    match = re.search(r"(?:abrir|iniciar|executar)\s+(?:o\s+)?(.+)", text)
    if match:
        target = match.group(1).strip()
        if target.startswith(("http", "www.")) or ".com" in target:
            return Intent("open_url", target)
        if target in {"youtube", "google", "gmail", "facebook", "instagram", "github"}:
            return Intent("open_url", target)
        return Intent("open_app", target)

    match = re.search(r"(?:pesquis(?:e|ar)|procure|buscar)\s+(?:por\s+)?(.+)", text)
    if match:
        return Intent("search", query=match.group(1).strip())

    if re.search(r"(quais|liste|mostrar).*(aplicativos|programas)", text):
        return Intent("list_apps")

    return Intent("chat", query=text)


class LLMParser:
    def __init__(self):
        self.provider = os.getenv("LLM_PROVIDER", "ollama").lower()
        self.ollama_url = os.getenv("OLLAMA_URL", "http://localhost:11434")
        self.model = os.getenv("LLM_MODEL", "llama3.2:3b")

    def parse(self, text: str) -> Intent:
        if self.provider == "ollama":
            try:
                response = requests.post(
                    f"{self.ollama_url}/api/chat",
                    json={"model": self.model, "stream": False, "messages": [
                        {"role": "system", "content": SYSTEM_PROMPT},
                        {"role": "user", "content": text},
                    ]},
                    timeout=12,
                )
                response.raise_for_status()
                content = response.json()["message"]["content"]
                data = json.loads(content.strip().strip("`").removeprefix("json").strip())
                return Intent(str(data.get("action", "chat")), str(data.get("target", "")), str(data.get("query", "")))
            except Exception:
                pass
        return fallback_intent(text)
