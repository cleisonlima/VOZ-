# VOZ-

![Interface do assistente VOZ](img.png)

Assistente de voz para Windows em português. Reconhece fala com SpeechRecognition, interpreta comandos com Ollama (e regras locais como fallback), executa ações permitidas e responde por voz.

## Recursos
- Abrir aplicativos da lista branca
- Abrir sites conhecidos ou URLs completas
- Pesquisar na internet
- Ajustar o volume
- Interface gráfica em português
- Resposta falada

## Instalação
```powershell
cd .
C:/Users/josec.lima/AppData/Local/Programs/Python/Python312/python.exe -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
python run.py
```

## LLM opcional
Instale Ollama e execute:
```powershell
ollama pull llama3.2:3b
ollama serve
```
O app funciona sem Ollama usando regras locais. Configure `.env` para outro modelo.

## Comandos
- "Abrir bloco de notas"
- "Abrir YouTube"
- "Pesquisar receitas de bolo"
- "Aumentar o volume"
- "Diminuir o volume"
- "Mostrar aplicativos disponíveis"

## Segurança
Somente executa aplicativos definidos em `config/apps.json`. Adicione novos atalhos ou executáveis manualmente nessa lista.
