"""
Lynvervr çekirdek modülü
"""

import os
import json
import time
import random
import string
import urllib.request
from datetime import datetime

VIP = "Lynvervr"


# ============ TEMEL ============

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


# ============ DOSYA İŞLEMLERİ ============

def dosya_oku(yol: str) -> str:
    """Dosyayı metin olarak okur."""
    with open(yol, "r", encoding="utf-8") as f:
        return f.read()


def dosya_yaz(yol: str, icerik: str) -> bool:
    """Dosyaya metin yazar."""
    with open(yol, "w", encoding="utf-8") as f:
        f.write(icerik)
    return True


def json_oku(yol: str) -> dict:
    """JSON dosyasını okur."""
    with open(yol, "r", encoding="utf-8") as f:
        return json.load(f)


def json_yaz(yol: str, veri: dict) -> bool:
    """JSON dosyasına yazar."""
    with open(yol, "w", encoding="utf-8") as f:
        json.dump(veri, f, ensure_ascii=False, indent=2)
    return True


def dosya_var_mi(yol: str) -> bool:
    """Dosya var mı kontrol eder."""
    return os.path.exists(yol)


# ============ AĞ / URL ============

def url_kontrol(url: str, deneme: int = 3) -> dict:
    """URL erişilebilir mi kontrol eder."""
    sonuclar = []
    for i in range(deneme):
        baslangic = time.time()
        try:
            with urllib.request.urlopen(url, timeout=10) as r:
                sure = round(time.time() - baslangic, 3)
                sonuclar.append({"deneme": i + 1, "durum": r.status, "sure_sn": sure})
        except Exception as e:
            sonuclar.append({"deneme": i + 1, "hata": str(e)})
        time.sleep(1)
    return {"url": url, "sonuclar": sonuclar}


def ip_bilgi(ip: str = "") -> dict:
    """IP adresi hakkında bilgi döndürür."""
    url = f"https://ipapi.co/{ip}/json/" if ip else "https://ipapi.co/json/"
    try:
        with urllib.request.urlopen(url, timeout=10) as r:
            return json.loads(r.read().decode())
    except Exception as e:
        return {"hata": str(e)}


# ============ MATEMATİK ============

def rastgele_sifre(uzunluk: int = 16, ozel: bool = True) -> str:
    """Rastgele güçlü şifre üretir."""
    karakterler = string.ascii_letters + string.digits
    if ozel:
        karakterler += "!@#$%^&*()-_=+"
    return "".join(random.choice(karakterler) for _ in range(uzunluk))


def faktoriyel(n: int) -> int:
    """Faktöriyel hesaplar."""
    if n < 0:
        raise ValueError("Negatif olamaz")
    sonuc = 1
    for i in range(2, n + 1):
        sonuc *= i
    return sonuc


def asal_mi(n: int) -> bool:
    """Sayı asal mı kontrol eder."""
    if n < 2:
        return False
    for i in range(2, int(n ** 0.5) + 1):
        if n % i == 0:
            return False
    return True


# ============ TARİH / ZAMAN ============

def simdi() -> str:
    """Şu anki tarih-saati döndürür."""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def tarih_farki(tarih1: str, tarih2: str) -> dict:
    """İki tarih arasındaki farkı hesaplar (YYYY-MM-DD)."""
    d1 = datetime.strptime(tarih1, "%Y-%m-%d")
    d2 = datetime.strptime(tarih2, "%Y-%m-%d")
    fark = abs((d2 - d1).days)
    return {"gun": fark, "hafta": fark // 7, "ay": fark // 30, "yil": fark // 365}


# ============ TERMINAL / RENK ============

try:
    from colorama import Fore, Style, init
    init()
    _RENK_VAR = True
except ImportError:
    _RENK_VAR = False


def renkli_yaz(metin: str, renk: str = "cyan") -> None:
    """Renkli terminal çıktısı."""
    if not _RENK_VAR:
        print(metin)
        return
    renkler = {
        "kirmizi": Fore.RED, "yesil": Fore.GREEN,
        "sari": Fore.YELLOW, "mavi": Fore.BLUE,
        "cyan": Fore.CYAN, "mor": Fore.MAGENTA,
    }
    print(renkler.get(renk, Fore.CYAN) + metin + Style.RESET_ALL)
