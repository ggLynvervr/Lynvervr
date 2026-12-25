"""
Lynvervr tool geliştirme yardımcıları
"""

import os
import re
import json
import csv
import socket
import ssl
import random
import hashlib
import argparse
import ipaddress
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


def http_get(url: str, headers: dict = None, timeout: int = 10) -> dict:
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


def port_kontrol(host: str, port: int, timeout: float = 1.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False


def port_tara(host: str, portlar: list = None) -> list:
    portlar = portlar or [21, 22, 23, 25, 53, 80, 110, 143, 443, 445, 3306, 3389, 8080]
    return [p for p in portlar if port_kontrol(host, p)]


def dns_coz(domain: str) -> dict:
    try:
        return {"domain": domain, "ip": socket.gethostbyname(domain)}
    except Exception as e:
        return {"hata": str(e)}


def hash_al(metin: str, tur: str = "md5") -> str:
    h = hashlib.new(tur)
    h.update(metin.encode())
    return h.hexdigest()


def dosya_hash(yol: str, tur: str = "sha256") -> str:
    h = hashlib.new(tur)
    with open(yol, "rb") as f:
        for parca in iter(lambda: f.read(8192), b""):
            h.update(parca)
    return h.hexdigest()


def banner(yazi: str, renk: str = "cyan") -> None:
    from .core import renkli_yaz
    cizgi = "═" * (len(yazi) + 4)
    renkli_yaz(f"╔{cizgi}╗", renk)
    renkli_yaz(f"║  {yazi}  ║", renk)
    renkli_yaz(f"╚{cizgi}╝", renk)


def tablo_yaz(basliklar: list, satirlar: list, renk: str = "cyan") -> None:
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


def rastgele_ua() -> str:
    return random.choice(USER_AGENTS)


def arg_parser(aciklama: str) -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description=f"{VIP} - {aciklama}")
    p.add_argument("-v", "--verbose", action="store_true", help="Detaylı çıktı")
    return p


# ============ YENİ TOOL FONKSİYONLARI ============

def banner_grab(host: str, port: int, timeout: float = 3.0) -> str:
    try:
        with socket.create_connection((host, port), timeout=timeout) as s:
            s.settimeout(timeout)
            try:
                return s.recv(1024).decode("utf-8", errors="ignore").strip()
            except Exception:
                s.sendall(b"GET / HTTP/1.0\r\n\r\n")
                return s.recv(1024).decode("utf-8", errors="ignore").split("\r\n")[0]
    except Exception as e:
        return f"Hata: {e}"


def ssl_bilgi(host: str, port: int = 443) -> dict:
    try:
        ctx = ssl.create_default_context()
        with socket.create_connection((host, port), timeout=10) as sock:
            with ctx.wrap_socket(sock, server_hostname=host) as ssock:
                cert = ssock.getpeercert()
                return {
                    "konu": dict(x[0] for x in cert.get("subject", [])),
                    "sahibi": dict(x[0] for x in cert.get("issuer", [])),
                    "gecerlilik": cert.get("notAfter"),
                    "san": cert.get("subjectAltName", []),
                }
    except Exception as e:
        return {"hata": str(e)}


def header_analiz(url: str) -> dict:
    sonuc = http_get(url)
    if "hata" in sonuc:
        return sonuc
    basliklar = {k.lower(): v for k, v in sonuc.get("basliklar", {}).items()}
    guvenlik = {
        "strict-transport-security": "HSTS",
        "x-frame-options": "Clickjacking",
        "x-content-type-options": "MIME Sniffing",
        "content-security-policy": "CSP",
        "x-xss-protection": "XSS",
        "referrer-policy": "Referrer Politikası",
    }
    return {
        "url": url,
        "durum": sonuc.get("durum"),
        "mevcut": {k: basliklar[k] for k in guvenlik if k in basliklar},
        "eksik": [guvenlik[k] for k in guvenlik if k not in basliklar],
    }


def robots_oku(url: str) -> dict:
    if not url.startswith("http"):
        url = "https://" + url
    sonuc = http_get(url.rstrip("/") + "/robots.txt")
    if "hata" in sonuc:
        return sonuc
    satirlar = [s.strip() for s in sonuc.get("govde", "").splitlines() if s.strip()]
    return {
        "url": url,
        "durum": sonuc.get("durum"),
        "satirlar": satirlar,
        "user_agent": [s for s in satirlar if s.lower().startswith("user-agent")],
        "disallow": [s for s in satirlar if s.lower().startswith("disallow")],
        "sitemap": [s for s in satirlar if s.lower().startswith("sitemap")],
    }


def subdomain_brute(domain: str, kelimeler: list = None, timeout: float = 1.0) -> list:
    kelimeler = kelimeler or [
        "www", "mail", "ftp", "admin", "api", "dev", "test", "staging",
        "blog", "shop", "cdn", "static", "img", "vpn", "portal", "app",
        "mobile", "m", "web", "secure", "auth", "ns1", "ns2",
    ]
    bulunan = []
    for k in kelimeler:
        sub = f"{k}.{domain}"
        try:
            ip = socket.gethostbyname(sub)
            bulunan.append({"subdomain": sub, "ip": ip})
        except Exception:
            pass
    return bulunan


def mac_vendor(mac: str) -> dict:
    temiz = mac.upper().replace(":", "").replace("-", "")[:6]
    try:
        req = urllib.request.Request(
            f"https://api.macvendors.com/{temiz}",
            headers={"User-Agent": f"{VIP}/0.1"},
        )
        with urllib.request.urlopen(req, timeout=10) as r:
            return {"mac": mac, "uretici": r.read().decode("utf-8", errors="ignore")}
    except Exception as e:
        return {"mac": mac, "hata": str(e)}


def cidr_hesapla(cidr: str) -> dict:
    try:
        net = ipaddress.ip_network(cidr, strict=False)
        return {
            "cidr": cidr,
            "ag": str(net.network_address),
            "yayin": str(net.broadcast_address),
            "mask": str(net.netmask),
            "host_sayisi": max(0, net.num_addresses - 2),
            "ilk_ip": str(next(net.hosts())) if net.num_addresses > 2 else str(net.network_address),
            "son_ip": str(list(net.hosts())[-1]) if net.num_addresses > 2 else str(net.network_address),
        }
    except Exception as e:
        return {"hata": str(e)}


def whois_metin(domain: str) -> dict:
    return http_get(f"https://rdap.org/domain/{domain}")
