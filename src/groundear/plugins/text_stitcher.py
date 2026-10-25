"""
GroundEar :: Akıllı Metin Dikişi (Text-Level Fuzzy Stitching).
Örtüşmeli (rolling overlap) ses bloklarından gelen ardışık metinleri
akıllıca analiz ederek kesişen kelimeleri tespit eder ve tekrarsız, eksiksiz cümleler oluşturur.
"""
import re
import time
from typing import Optional, List


def _normalize_word(w: str) -> str:
    """Karşılaştırma için noktalama ve büyük/küçük harf duyarsız kelime kökü."""
    return re.sub(r"[^\w]", "", w).lower()


class TextStitcher:
    """
    Ardışık STT çıktıları arasındaki örtüşen (overlapping) kelimeleri tespit edip birleştiren dikiş motoru.
    """

    def __init__(self, pause_timeout_sec: float = 2.5, min_overlap: int = 1, max_overlap: int = 5):
        self.pause_timeout_sec = float(pause_timeout_sec)
        self.min_overlap = int(min_overlap)
        self.max_overlap = int(max_overlap)

        self.last_text: str = ""
        self.last_time: float = 0.0

    def reset(self):
        """Dikiş hafızasını sıfırlar."""
        self.last_text = ""
        self.last_time = 0.0

    def feed(self, current_text: str) -> str:
        """
        Yeni gelen STT metnini işler.
        Eğer önceki metinle örtüşme varsa birleştirilmiş tam cümleyi döndürür.
        Örtüşme yoksa veya süre aşımı (sessizlik) olduysa yeni cümleyi doğrudan döndürür.
        """
        if not current_text or not current_text.strip():
            return ""

        cur = current_text.strip()
        now = time.time()

        # 1. Uzun sessizlik / nefes arası kontrolü (>2.5s geçmişse hafızayı sıfırla)
        if self.last_time > 0 and (now - self.last_time) > self.pause_timeout_sec:
            self.last_text = cur
            self.last_time = now
            return cur

        self.last_time = now

        if not self.last_text:
            self.last_text = cur
            return cur

        # 2. Örtüşme (Overlap) Analizi
        prev_words = self.last_text.strip().split()
        cur_words = cur.split()

        norm_prev = [_normalize_word(w) for w in prev_words]
        norm_cur = [_normalize_word(w) for w in cur_words]

        # a) Yeni gelen metin eskisinin doğrudan bir uzantısı ise (Örn: 'I get the message' -> 'I get the message, I learned my lesson')
        p_full = " ".join(norm_prev)
        c_full = " ".join(norm_cur)
        if c_full.startswith(p_full):
            self.last_text = cur
            return cur

        # b) Yeni gelen metin zaten eskisinin tamamen içindeyse (altküme tekrarı)
        if c_full in p_full:
            return self.last_text

        # b) En uzun örtüşmeyi ara (Örn: 'I lost' ile 'I lost composure')
        best_k = 0
        limit = min(len(norm_prev), len(norm_cur), self.max_overlap)
        for k in range(limit, self.min_overlap - 1, -1):
            if norm_prev[-k:] == norm_cur[:k]:
                best_k = k
                break

        if best_k > 0:
            # Örtüşen kısmı at, yeni eklenen kelimeleri ekle
            remainder = cur_words[best_k:]
            if remainder:
                clean_prev = self.last_text.rstrip(".!? ")
                merged = clean_prev + " " + " ".join(remainder)
                self.last_text = merged
                return merged
            return self.last_text

        # c) Örtüşme yoksa yeni bir cümle olarak kabul et
        self.last_text = cur
        return cur
