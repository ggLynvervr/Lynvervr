"""
Lynvervr yardımcı modülü
SQLite, metin, URL, şifre gücü, çeviri, web başlık, QR, resim
"""

import os
import re
import json
import sqlite3
import urllib.request
import urllib.parse

VIP = "Lynvervr"


def db_olustur(yol: str, tablo: str, kolonlar: str) -> bool:
    conn = sqlite3.connect(yol)
    conn.execute(f"CREATE TABLE IF NOT EXISTS {tablo} ({kolonlar})")
    conn.commit()
    conn.close()
    return True


def db_sorgu(yol: str, sorgu: str, parametreler: tuple = ()) -> list:
    conn = sqlite3.connect(yol)
    cursor = conn.execute(sorgu, parametreler)
    sonuc = cursor.fetchall()
    conn.close()
    return sonuc


def db_calistir(yol: str, sorgu: str, parametreler: tuple = ()) -> bool:
    conn = sqlite3.connect(yol)
    conn.execute(sorgu, parametreler)
    conn.commit()
    conn.close()
    return True


def kelime_say(metin: str) -> dict:
    kelimeler = metin.split()
    return {
        "karakter": len(metin),
        "kelime": len(kelimeler),
        "satir": len(metin.splitlines()),
        "benzersiz_kelime": len(set(kelimeler)),
    }


def buyuk_harf(metin: str) -> str:
    return metin.upper()


def kucuk_harf(metin: str) -> str:
    return metin.lower()


def baslik_yap(metin: str) -> str:
    return metin.title()


def temizle(metin: str) -> str:
    return " ".join(metin.split())


def url_parcala(url: str) -> dict:
    p = urllib.parse.urlparse(url)
    return {
        "sema": p.scheme,
        "alan": p.netloc,
        "yol": p.path,
        "sorgu": p.query,
        "parca": p.fragment,
    }


def url_birlestir(taban: str, yol: str) -> str:
    return urllib.parse.urljoin(taban, yol)


def sifre_gucu(sifre: str) -> dict:
    puan = 0
    if len(sifre) >= 8: puan += 1
    if len(sifre) >= 12: puan += 1
    if any(c.islower() for c in sifre): puan += 1
    if any(c.isupper() for c in sifre): puan += 1
    if any(c.isdigit() for c in sifre): puan += 1
    if any(c in "!@#$%^&*()-_=+" for c in sifre): puan += 1
    seviyeler = ["Çok zayıf", "Zayıf", "Orta", "İyi", "Güçlü", "Çok güçlü"]
    return {"puan": puan, "seviye": seviyeler[min(puan, 5)]}


def cevir(metin: str, hedef: str = "en", kaynak: str = "tr") -> str:
    try:
        url = (
            "https://api.mymemory.translated.net/get?"
            f"q={urllib.parse.quote(metin)}&langpair={kaynak}|{hedef}"
        )
        with urllib.request.urlopen(url, timeout=10) as r:
            veri = json.loads(r.read().decode())
        return veri.get("responseData", {}).get("translatedText", "")
    except Exception as e:
        return f"Hata: {e}"


def sayfa_baslik(url: str) -> str:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": f"{VIP}/0.1"})
        with urllib.request.urlopen(req, timeout=10) as r:
            html = r.read().decode("utf-8", errors="ignore")
        m = re.search(r"<title[^>]*>(.*?)</title>", html, re.IGNORECASE | re.DOTALL)
        return m.group(1).strip() if m else "Başlık bulunamadı"
    except Exception as e:
        return f"Hata: {e}"


def qr_olustur(veri: str, dosya: str = "qr.png") -> str:
    try:
        import qrcode
        img = qrcode.make(veri)
        img.save(dosya)
        return dosya
    except ImportError:
        return "Hata: pip install qrcode[pil]"


def resim_boyut(yol: str) -> tuple:
    try:
        from PIL import Image
        with Image.open(yol) as img:
            return img.size
    except ImportError:
        return "Hata: pip install pillow"
    except Exception as e:
        return f"Hata: {e}"


def resim_kucult(yol: str, genislik: int, cikis: str) -> str:
    try:
        from PIL import Image
        with Image.open(yol) as img:
            oran = genislik / img.width
            yeni = img.resize((genislik, int(img.height * oran)))
            yeni.save(cikis)
        return cikis
    except ImportError:
        return "Hata: pip install pillow"
    except Exception as e:
        return f"Hata: {e}"
