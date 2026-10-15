"""
GroundEar :: src/core/interfaces.py
Soyut arayüzler (Abstract Base Classes).
Çekirdek bu protokolleri bilir; implementasyonları bilmez.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Optional


class BaseAudioDriver(ABC):
    """Ses yakalama sürücü sözleşmesi."""

    @abstractmethod
    def start(self) -> None:
        """Ses yakalamayı başlat."""

    @abstractmethod
    def stop(self) -> None:
        """Ses yakalamayı durdur ve kaynakları serbest bırak."""

    @property
    @abstractmethod
    def sample_rate(self) -> int:
        """Çıkış örnekleme hızı (Hz). STT motoru 16000 bekler."""


class BaseSTTEngine(ABC):
    """Konuşma Tanıma (STT) sürücü sözleşmesi."""

    @abstractmethod
    def transcribe(self, audio_bytes: bytes) -> str:
        """
        16kHz mono float32 PCM bayt dizisini metne dönüştür.
        Boş veya sessiz girişte boş string döndür.
        """

    def unload(self) -> None:
        """
        GPU/CPU belleğini serbest bırak.
        VRAM Hot-Swap Protokolü bu metodu çağırır.
        Alt sınıf override etmezse sessizce geçer.
        """


class BaseMTEngine(ABC):
    """Makine Çevirisi (MT) sürücü sözleşmesi."""

    @abstractmethod
    def translate(self, text: str) -> str:
        """
        Kaynak dil metnini hedef dile çevir.
        Boş giriş için boş string döndür.
        """

    def unload(self) -> None:
        """GPU/CPU belleğini serbest bırak."""


class BaseSegmenter(ABC):
    """
    Segmentasyon sürücü sözleşmesi — İki kademeli mimari:
      Kademe 1 (Akustik): VAD sessizlik toleransını bildirir (ms).
      Kademe 2 (Semantik): STT metni üzerinde cümle sınırı kararı verir.
    """

    @property
    @abstractmethod
    def vad_silence_ms(self) -> int:
        """Akustik faz: Bu profil için VAD sessizlik eşiği (ms)."""

    @property
    @abstractmethod
    def max_chars(self) -> int:
        """Semantik faz: Zorunlu kırma için karakter sınırı."""

    @abstractmethod
    def is_sentence_boundary(self, text: str) -> bool:
        """
        Semantik faz: Metin bir cümle sonu içeriyor mu?
        True döndüğünde MT kuyruğuna gönderilir.
        """


class BaseGlossaryEngine(ABC):
    """Terim sözlüğü motoru sözleşmesi."""

    @abstractmethod
    def apply(self, text: str) -> str:
        """Metindeki terimleri sözlük kurallarıyla değiştir."""
