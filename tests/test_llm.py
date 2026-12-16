from src.llm import fallback_intent


def test_open_app():
    intent = fallback_intent("abrir bloco de notas")
    assert intent.action == "open_app"
    assert intent.target == "bloco de notas"


def test_search():
    intent = fallback_intent("pesquisar Python")
    assert intent.action == "search"
    assert intent.query == "python"


def test_volume():
    assert fallback_intent("aumentar o volume").action == "volume_up"
    assert fallback_intent("diminuir o volume").action == "volume_down"
