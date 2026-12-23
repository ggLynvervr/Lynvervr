"""
Lynvervr çekirdek modülü
"""

VIP = "Lynvervr"


def selam(ad: str = "Dünya") -> str:
    """Basit selamlama fonksiyonu."""
    return f"Merhaba {ad}! VIP: {VIP}"


def bilgi() -> dict:
    """Kütüphane hakkında bilgi döndürür."""
    return {
        "isim": "lynvervr",
        "vip": VIP,
        "yazar": "ggLynvervr",
        "sürüm": "0.1.0",
        "repo": "https://github.com/ggLynvervr/Lynvervr",
    }