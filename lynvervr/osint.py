import re
import socket
import urllib.request
import urllib.error
import urllib.parse
import json

# ... mevcut kodlar ...

def eposta_hesap_bul(email: str) -> dict:
    """E-posta adresinin kayıtlı olduğu platformları tahmin eder."""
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
        "mx": _istek(f"https://dns.google/resolve?name={domain}&type=MX").get("Answer", [])
    }


def telefon_operator(tel: str) -> dict:
    """Telefon numarasının ülke kodunu ve operatörünü tahmin eder."""
    temiz = re.sub(r"[^\d+]", "", tel)
    if not temiz.startswith("+"):
        temiz = "+90" + temiz.lstrip("0") if len(temiz) >= 10 else temiz
    try:
        with urllib.request.urlopen(f"https://ipapi.co/{temiz}/json/", timeout=5) as r:
            pass
    except:
        pass
    # Basit ülke kodu tespiti
    kodlar = {"+90": "Türkiye", "+1": "ABD/Kanada", "+44": "İngiltere", "+49": "Almanya", "+7": "Rusya"}
    for kod, ulke in kodlar.items():
        if temiz.startswith(kod):
            return {"tel": tel, "ulke": ulke, "kod": kod}
    return {"tel": tel, "ulke": "Bilinmiyor"}


def instagram_profil_bilgi(kullanici_adi: str) -> dict:
    """Instagram kullanıcı adının varlığını ve temel bilgilerini kontrol eder."""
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
    """GitHub profili hakkında detaylı bilgi çeker."""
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


def domain_gecmis(domain: str) -> dict:
    """Domainin geçmiş kayıtlarını ve DNS geçmişini kontrol eder."""
    return {
        "domain": domain,
        "wayback": f"https://web.archive.org/web/*/{domain}",
        "dns_gecmis": _istek(f"https://dns.google/resolve?name={domain}&type=A"),
        "whois": _istek(f"https://rdap.org/domain/{domain}"),
    }
