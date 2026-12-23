"""
Lynvervr OSINT modülü
Sadece açık kaynaklardan bilgi toplar, zararsız işlemler yapar.
"""

import json
import urllib.request
import urllib.parse
import urllib.error

VIP = "Lynvervr"


def _istek(url: str, timeout: int = 10) -> dict:
    """Basit GET isteği, JSON döndürür."""
    try:
        req = urllib.request.Request(url, headers={"User-Agent": f"{VIP}/0.1"})
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read().decode("utf-8", errors="ignore"))
    except Exception as e:
        return {"hata": str(e)}


# ============ IP / GEOLOKASYON ============

def ip_geolokasyon(ip: str = "") -> dict:
    """IP adresinin konum bilgisini döndürür."""
    url = f"https://ipapi.co/{ip}/json/" if ip else "https://ipapi.co/json/"
    return _istek(url)


def ip_whois(ip: str) -> dict:
    """IP için WHOIS bilgisi döndürür."""
    return _istek(f"https://ipinfo.io/{ip}/json")


# ============ DOMAIN ============

def domain_whois(domain: str) -> dict:
    """Domain WHOIS bilgisi (RDAP)."""
    return _istek(f"https://rdap.org/domain/{domain}")


def domain_dns(domain: str) -> dict:
    """Domain DNS kayıtları (A)."""
    return _istek(f"https://dns.google/resolve?name={domain}&type=A")


def domain_alt_alanlar(domain: str) -> dict:
    """Alt alan adlarını arar (crt.sh)."""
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
    """E-posta sızıntı kontrolü (HIBP API anahtarı gerekir)."""
    if "@" not in email:
        return {"hata": "Geçersiz e-posta"}
    return {
        "email": email,
        "not": "HIBP API anahtarı gerekli. https://haveibeenpwned.com/API/Key",
    }


def eposta_mx(email: str) -> dict:
    """E-posta domaininin MX kayıtlarını döndürür."""
    domain = email.split("@")[-1] if "@" in email else email
    return _istek(f"https://dns.google/resolve?name={domain}&type=MX")


# ============ KULLANICI ADI ============

def kullanici_ara(kullanici_adi: str) -> dict:
    """Kullanıcı adının popüler platformlarda varlığını kontrol eder."""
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


# ============ TELEFON ============

def telefon_bilgi(tel: str) -> dict:
    """Telefon numarası hakkında temel bilgi (ülke, operatör)."""
    temiz = "".join(c for c in tel if c.isdigit() or c == "+")
    if not temiz.startswith("+"):
        temiz = "+" + temiz
    return _istek(f"https://numverify.com/validate?number={urllib.parse.quote(temiz)}")


# ============ KAYNAK LİSTESİ ============

def osint_kaynaklari() -> dict:
    """OSINT için faydalı sitelerin listesi."""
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
