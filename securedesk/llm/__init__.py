"""Model clients. Every client has the same method: chat(messages, tools) -> dict."""
from ..config import settings


def get_model():
    if settings.model == "ollama":
        from .ollama import OllamaModel
        return OllamaModel()
    from .simulated import SimulatedModel
    return SimulatedModel(settings.gullibility)
