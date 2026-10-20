import abc
from typing import Dict, Any
from groundear.core.interfaces import BaseMTEngine

class BaseTranslator(BaseMTEngine):
    """Abstract Base Class for Machine Translation (MT) Engines."""

    def __init__(self, source_lang: str = "zh", target_lang: str = "tr", config: Dict[str, Any] = None):
        self.source_lang = source_lang
        self.target_lang = target_lang
        self.config = config or {}

    @abc.abstractmethod
    def translate(self, text: str) -> str:
        """
        Translate source text into target language text.
        Returns translated string.
        """
        pass

    def unload(self) -> None:
        """GPU/CPU belleğini serbest bırak."""
        pass

