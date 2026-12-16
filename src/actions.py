import json
import os
import subprocess
import webbrowser
from pathlib import Path
from urllib.parse import quote


ROOT = Path(__file__).resolve().parents[1]


class ActionExecutor:
    def __init__(self, confirm_callback=None):
        self.confirm_callback = confirm_callback
        with open(ROOT / "config" / "apps.json", "r", encoding="utf-8") as file:
            self.apps = json.load(file)

    def open_app(self, name: str) -> str:
        name = name.lower().strip()
        executable = self.apps.get(name)
        if not executable:
            matches = [target for target in self.apps if target in name or name in target]
            executable = self.apps.get(matches[0]) if matches else None
        if not executable:
            return f"Aplicativo '{name}' não está na lista autorizada."

        try:
            if os.sep == "\\":
                os.startfile(executable)
            else:
                subprocess.Popen([executable])
            return f"Abrindo {name}."
        except Exception as exc:
            return f"Não consegui abrir {name}: {exc}"

    def open_url(self, target: str) -> str:
        known = {
            "youtube": "https://www.youtube.com",
            "google": "https://www.google.com",
            "gmail": "https://mail.google.com",
            "facebook": "https://www.facebook.com",
            "instagram": "https://www.instagram.com",
            "github": "https://github.com",
        }
        url = known.get(target.lower(), target)
        if not url.startswith(("http://", "https://")):
            url = "https://" + url
        webbrowser.open(url)
        return f"Abrindo {url}."

    def search(self, query: str) -> str:
        webbrowser.open("https://www.google.com/search?q=" + quote(query))
        return f"Pesquisando por {query}."

    def set_volume(self, action: str) -> str:
        import ctypes
        if action == "volume_mute":
            ctypes.windll.user32.keybd_event(0xAD, 0, 0, 0)
            ctypes.windll.user32.keybd_event(0xAD, 0, 2, 0)
            return "Volume alternado."

        vk = 0xAF if action == "volume_up" else 0xAE
        for _ in range(5):
            ctypes.windll.user32.keybd_event(vk, 0, 0, 0)
            ctypes.windll.user32.keybd_event(vk, 0, 2, 0)
        return "Volume ajustado."

    def list_apps(self) -> str:
        return "Aplicativos disponíveis: " + ", ".join(self.apps)

    def execute(self, intent) -> str:
        if intent.action == "open_app":
            return self.open_app(intent.target)
        if intent.action == "open_url":
            return self.open_url(intent.target)
        if intent.action == "search":
            return self.search(intent.query)
        if intent.action in {"volume_up", "volume_down", "volume_mute"}:
            return self.set_volume(intent.action)
        if intent.action == "list_apps":
            return self.list_apps()
        return "Posso ajudar com isso. Experimente dizer: abrir bloco de notas, pesquisar Python ou aumentar o volume."
