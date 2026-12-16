import os
import threading

import customtkinter as ctk
from dotenv import load_dotenv

from src.actions import ActionExecutor
from src.llm import LLMParser
from src.voice import VoiceService

load_dotenv()


class VoiceApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self.title("VOZ — Assistente por Comando de Voz")
        self.geometry("760x560")
        self.minsize(680, 500)

        self.voice = VoiceService()
        self.parser = LLMParser()
        self.actions = ActionExecutor()
        self.listening = False

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, padx=24, pady=(20, 8), sticky="ew")
        ctk.CTkLabel(header, text="VOZ", font=ctk.CTkFont(size=28, weight="bold")).pack(side="left")
        self.status = ctk.CTkLabel(header, text="● Pronto", text_color="#63d69a")
        self.status.pack(side="right")

        input_frame = ctk.CTkFrame(self)
        input_frame.grid(row=1, column=0, padx=24, pady=12, sticky="ew")
        input_frame.grid_columnconfigure(0, weight=1)
        self.command_entry = ctk.CTkEntry(input_frame, placeholder_text="Digite um comando ou use o microfone...")
        self.command_entry.grid(row=0, column=0, padx=12, pady=12, sticky="ew")
        self.command_entry.bind("<Return>", lambda _event: self.process_text())
        ctk.CTkButton(input_frame, text="Executar", width=110, command=self.process_text).grid(row=0, column=1, padx=(0, 12), pady=12)

        self.log = ctk.CTkTextbox(self, font=ctk.CTkFont(size=15), wrap="word")
        self.log.grid(row=2, column=0, padx=24, pady=12, sticky="nsew")
        self.log.insert("1.0", "Diga ou digite:\n• abrir bloco de notas\n• abrir youtube\n• pesquisar notícias de tecnologia\n• aumentar o volume\n• mostrar aplicativos disponíveis\n")

        controls = ctk.CTkFrame(self, fg_color="transparent")
        controls.grid(row=3, column=0, padx=24, pady=(8, 20), sticky="ew")
        controls.grid_columnconfigure((0, 1), weight=1)
        self.listen_button = ctk.CTkButton(controls, text="🎙  Ouvir comando", height=48, command=self.listen_async)
        self.listen_button.grid(row=0, column=0, padx=(0, 8), sticky="ew")
        ctk.CTkButton(controls, text="Parar", height=48, fg_color="#c64d4d", hover_color="#9e3c3c", command=self.stop_listening).grid(row=0, column=1, padx=(8, 0), sticky="ew")

    def append_log(self, text: str) -> None:
        def update():
            self.log.insert("end", text + "\n")
            self.log.see("end")
        self.after(0, update)

    def set_status(self, text: str, color: str = "#63d69a") -> None:
        self.after(0, lambda: self.status.configure(text=text, text_color=color))

    def stop_listening(self) -> None:
        self.listening = False
        self.after(0, lambda: self.listen_button.configure(text="🎙  Ouvir comando"))
        self.set_status("● Pronto")

    def process_text(self) -> None:
        text = self.command_entry.get().strip()
        if not text:
            return
        self.command_entry.delete(0, "end")
        threading.Thread(target=self._process, args=(text,), daemon=True).start()

    def listen_async(self) -> None:
        if self.listening:
            return
        threading.Thread(target=self._listen_once, daemon=True).start()

    def _listen_once(self) -> None:
        self.listening = True
        self.after(0, lambda: self.listen_button.configure(text="Escutando..."))
        self.set_status("● Escutando", "#7fb8ff")
        try:
            text = self.voice.listen()
            self.append_log("Você: " + text)
            self._process(text)
        except Exception as exc:
            message = "Não consegui entender o áudio."
            if "WaitTimeout" in type(exc).__name__:
                message = "Nenhum comando foi detectado."
            self.append_log("Sistema: " + message)
        finally:
            self.stop_listening()

    def _process(self, text: str) -> None:
        self.set_status("● Processando", "#ffd166")
        intent = self.parser.parse(text)
        result = self.actions.execute(intent)
        self.append_log("Sistema: " + result)
        self.set_status("● Pronto")
        threading.Thread(target=self.voice.speak, args=(result,), daemon=True).start()
