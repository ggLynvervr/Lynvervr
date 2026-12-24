"""
Lynvervr tool geliştirme yardımcıları
HTTP, port, DNS, hash, banner, tablo, kayıt, UA, CLI
"""

import os
import re
import json
import csv
import socket
import random
import hashlib
import argparse
import urllib.request
import urllib.error

VIP = "Lynvervr"

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) Safari/605.1.15",
    "Mozilla/5.0 (X11; Linux x86_64) Firefox/121.0",
    "Mozilla/5.0 (Linux; Android 13) Chrome/120.0 Mobile Safari/537.36",
    "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0) AppleWebKit/605.1.15",
]


# ============ HTTP ============

def http_get(url: str, headers: dict = None, timeout: int = 10) -> dict:
    """GET isteği atar; durum, başlık ve gövde döndürür."""
    hdrs = {"User-Agent": rastgele_ua()}
    if headers:
        hdrs.update(headers)
    req = urllib.request.Request(url, headers=hdrs)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return {
                "durum": r.status,
                "basliklar": dict(r.headers),
                "govde": r.read().decode("utf-8", errors="ignore"),
            }
    except urllib.error.HTTPError as e:
        return {"durum": e.code, "hata": str(e)}
    except Exception as e:
        return {"hata": str(e)}


# ============ PORT / DNS ============

def port_kontrol(host: str, port: int, timeout: float = 1.0) -> bool:
    """Port açık mı kontrol eder."""
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False


def port_tara(host: str, portlar: list = None) -> list:
    """Verilen portları tarar, açık olanları döndürür."""
    portlar = portlar or [21, 22, 23, 25, 53, 80, 110, 143, 443, 445, 3306, 3389, 8080]
    return [p for p in portlar if port_kontrol(host, p)]


def dns_coz(domain: str) -> dict:
    """Domainin A kaydını çözer."""
    try:
        return {"domain": domain, "ip": socket.gethostbyname(domain)}
    except Exception as e:
        return {"hata": str(e)}


# ============ HASH ============

def hash_al(metin: str, tur: str = "md5") -> str:
    """md5, sha1, sha256, sha512 hash döndürür."""
    h = hashlib.new(tur)
    h.update(metin.encode())
    return h.hexdigest()


def dosya_hash(yol: str, tur: str = "sha256") -> str:
    """Dosyanın hash'ini hesaplar."""
    h = hashlib.new(tur)
    with open(yol, "rb") as f:
        for parca in iter(lambda: f.read(8192), b""):
            h.update(parca)
    return h.hexdigest()


# ============ ÇIKTI ============

def banner(yazi: str, renk: str = "cyan") -> None:
    """Çerçeveli banner yazdırır."""
    from .core import renkli_yaz
    cizgi = "═" * (len(yazi) + 4)
    renkli_yaz(f"╔{cizgi}╗", renk)
    renkli_yaz(f"║  {yazi}  ║", renk)
    renkli_yaz(f"╚{cizgi}╝", renk)


def tablo_yaz(basliklar: list, satirlar: list, renk: str = "cyan") -> None:
    """Basit tablo yazdırır."""
    from .core import renkli_yaz
    if not satirlar:
        print("(boş)")
        return
    genislikler = [
        max(len(str(b)), max(len(str(s[i])) for s in satirlar))
        for i, b in enumerate(basliklar)
    ]
    cizgi = "+".join("-" * (g + 2) for g in genislikler)
    renkli_yaz("+" + cizgi + "+", renk)
    renkli_yaz("| " + " | ".join(str(b).ljust(g) for b, g in zip(basliklar, genislikler)) + " |", renk)
    renkli_yaz("+" + cizgi + "+", renk)
    for s in satirlar:
        print("| " + " | ".join(str(x).ljust(g) for x, g in zip(s, genislikler)) + " |")
    print("+" + cizgi + "+")


def sonuc_kaydet(veri, yol: str, format: str = "json") -> str:
    """Sonuçları json/csv/txt olarak kaydeder."""
    if format == "json":
        with open(yol, "w", encoding="utf-8") as f:
            json.dump(veri, f, ensure_ascii=False, indent=2)
    elif format == "csv":
        if isinstance(veri, list) and veri:
            with open(yol, "w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=veri[0].keys())
                writer.writeheader()
                writer.writerows(veri)
    else:
        with open(yol, "w", encoding="utf-8") as f:
            f.write(str(veri))
    return yol


# ============ YARDIMCI ============

def rastgele_ua() -> str:
    """Rastgele User-Agent döndürür."""
    return random.choice(USER_AGENTS)


def arg_parser(aciklama: str) -> argparse.ArgumentParser:
    """Hazır argparse döndürür."""
    p = argparse.ArgumentParser(description=f"{VIP} - {aciklama}")
    p.add_argument("-v", "--verbose", action="store_true", help="Detaylı çıktı")
    return p
