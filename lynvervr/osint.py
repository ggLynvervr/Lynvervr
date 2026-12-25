"""
Lynvervr OSINT modülü
Sadece açık kaynaklardan bilgi toplar, zararsız işlemler yapar.
"""

import json
import re
import urllib.request
import urllib.parse
import urllib.error

VIP = "Lynvervr"


def _istek(url: str, timeout: int = 10) -> dict:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": f"{VIP}/0.1"})
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read().decode("utf-8", errors="ignore"))
    except Exception as e:
        return {"hata": str(e)}


# ============ IP / GEOLOKASYON ============

def ip_geolokasyon(ip: str = "") -> dict:
    url = f"https://ipapi.co/{ip}/json/" if ip else "https://ipapi.co/json/"
    return _istek(url)


def ip_whois(ip: str) -> dict:
    return _istek(f"https://ipinfo.io/{ip}/json")


# ============ DOMAIN ============

def domain_whois(domain: str) -> dict:
    return _istek(f"https://rdap.org/domain/{domain}")


def domain_dns(domain: str) -> dict:
    return _istek(f"https://dns.google/resolve?name={domain}&type=A")


def domain_alt_alanlar(domain: str) -> dict:
    url = f"https://crt.sh/?q=%25.{domain}&output=json"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": f"{VIP}/0.1"})
        with urllib.request.urlopen(req, timeout=15) as r:
            veri = json.loads(r.read().decode("utf-8", errors="ignore"))
        alanlar = sorted({kayit.get("name_value", "") for kayit in veri})
        return {"domain": domain, "alt_alanlar": alanlar[:50], "toplam": len(alanlar)}
    except Exception as e:
        return {"hata": str(e)}


# ============ E-POSTA ============

def eposta_sizinti(email: str) -> dict:
    if "@" not in email:
        return {"hata": "Geçersiz e-posta"}
    return {
        "email": email,
        "not": "HIBP API anahtarı gerekli. https://haveibeenpwned.com/API/Key",
    }


def eposta_mx(email: str) -> dict:
    domain = email.split("@")[-1] if "@" in email else email
    return _istek(f"https://dns.google/resolve?name={domain}&type=MX")


def eposta_hesap_bul(email: str) -> dict:
    if "@" not in email:
        return {"hata": "Geçersiz e-posta"}
    domain = email.split("@")[1].lower()
    servisler = {
        "gmail.com": "Google", "outlook.com": "Microsoft", "hotmail.com": "Microsoft",
        "yahoo.com": "Yahoo", "protonmail.com": "ProtonMail", "yandex.com": "Yandex",
        "icloud.com": "Apple", "mail.ru": "Mail.ru",
    }
    return {
        "email": email,
        "domain": domain,
        "servis": servisler.get(domain, "Bilinmeyen / Özel domain"),
        "mx": _istek(f"https://dns.google/resolve?name={domain}&type=MX").get("Answer", []),
    }


# ============ KULLANICI ADI ============

def kullanici_ara(kullanici_adi: str) -> dict:
    platformlar = {
        "github": f"https://github.com/{kullanici_adi}",
        "twitter": f"https://twitter.com/{kullanici_adi}",
        "instagram": f"https://instagram.com/{kullanici_adi}",
        "reddit": f"https://reddit.com/user/{kullanici_adi}",
        "youtube": f"https://youtube.com/@{kullanici_adi}",
        "tiktok": f"https://tiktok.com/@{kullanici_adi}",
        "twitch": f"https://twitch.tv/{kullanici_adi}",
        "steam": f"https://steamcommunity.com/id/{kullanici_adi}",
        "gitlab": f"https://gitlab.com/{kullanici_adi}",
        "pinterest": f"https://pinterest.com/{kullanici_adi}",
    }
    sonuclar = {}
    for isim, url in platformlar.items():
        try:
            req = urllib.request.Request(url, headers={"User-Agent": f"{VIP}/0.1"})
            with urllib.request.urlopen(req, timeout=8) as r:
                sonuclar[isim] = {"var": True, "durum": r.status, "url": url}
        except urllib.error.HTTPError as e:
            sonuclar[isim] = {"var": False, "durum": e.code, "url": url}
        except Exception as e:
            sonuclar[isim] = {"var": None, "hata": str(e), "url": url}
    return {"kullanici": kullanici_adi, "sonuclar": sonuclar}


def instagram_profil_bilgi(kullanici_adi: str) -> dict:
    kullanici_adi = kullanici_adi.lstrip("@")
    url = f"https://www.instagram.com/{kullanici_adi}/?__a=1&__d=dis"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=10) as r:
            veri = json.loads(r.read().decode("utf-8", errors="ignore"))
            user = veri.get("graphql", {}).get("user", {})
            return {
                "kullanici": kullanici_adi,
                "var": True,
                "takipci": user.get("edge_followed_by", {}).get("count"),
                "takip": user.get("edge_follow", {}).get("count"),
                "bio": user.get("biography"),
            }
    except Exception:
        return {"kullanici": kullanici_adi, "var": None, "not": "Instagram engelledi veya hesap yok"}


def github_profil_bilgi(kullanici_adi: str) -> dict:
    veri = _istek(f"https://api.github.com/users/{kullanici_adi}")
    if "hata" in veri or veri.get("message") == "Not Found":
        return {"kullanici": kullanici_adi, "var": False}
    return {
        "kullanici": kullanici_adi,
        "var": True,
        "isim": veri.get("name"),
        "bio": veri.get("bio"),
        "repo_sayisi": veri.get("public_repos"),
        "takipci": veri.get("followers"),
        "olusturma": veri.get("created_at"),
        "lokasyon": veri.get("location"),
        "blog": veri.get("blog"),
    }


# ============ TELEFON ============

def telefon_bilgi(tel: str) -> dict:
    temiz = "".join(c for c in tel if c.isdigit() or c == "+")
    if not temiz.startswith("+"):
        temiz = "+" + temiz
    return _istek(f"https://numverify.com/validate?number={urllib.parse.quote(temiz)}")


def telefon_operator(tel: str) -> dict:
    temiz = re.sub(r"[^\d+]", "", tel)
    if not temiz.startswith("+"):
        temiz = "+90" + temiz.lstrip("0") if len(temiz) >= 10 else temiz
    kodlar = {"+90": "Türkiye", "+1": "ABD/Kanada", "+44": "İngiltere", "+49": "Almanya", "+7": "Rusya"}
    for kod, ulke in kodlar.items():
        if temiz.startswith(kod):
            return {"tel": tel, "ulke": ulke, "kod": kod}
    return {"tel": tel, "ulke": "Bilinmiyor"}


# ============ DOMAIN GEÇMİŞ ============

def domain_gecmis(domain: str) -> dict:
    return {
        "domain": domain,
        "wayback": f"https://web.archive.org/web/*/{domain}",
        "dns_gecmis": _istek(f"https://dns.google/resolve?name={domain}&type=A"),
        "whois": _istek(f"https://rdap.org/domain/{domain}"),
    }


# ============ KAYNAK LİSTESİ ============

def osint_kaynaklari() -> dict:
    return {
        "eposta": [
            ("Hunter.io", "https://hunter.io/email-finder"),
            ("Have I Been Pwned", "https://haveibeenpwned.com/"),
            ("EPIEOS", "https://epieos.com"),
        ],
        "kullanici": [
            ("Instant Username", "https://instantusername.com/"),
            ("Namechk", "https://namechk.com"),
            ("KnowEm", "https://knowem.com"),
        ],
        "ip_domain": [
            ("IPinfo", "https://ipinfo.io"),
            ("Shodan", "https://shodan.io"),
            ("Censys", "https://censys.io"),
            ("MXToolbox", "https://mxtoolbox.com"),
        ],
        "gorsel": [
            ("Yandex Images", "https://yandex.com/images/"),
            ("TinEye", "https://tineye.com"),
            ("Google Lens", "https://lens.google/"),
        ],
        "telefon": [
            ("TrueCaller", "https://www.truecaller.com"),
            ("NumLookup", "https://www.numlookup.com"),
        ],
    }
