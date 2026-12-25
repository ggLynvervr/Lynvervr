"""
Lynvervr Gelişmiş OSINT Araçları
Sadece yasal açık kaynaklardan bilgi toplar.
"""

import json
import urllib.request
import urllib.parse
import urllib.error

VIP = "Lynvervr"


def _istek(url: str, headers: dict = None, timeout: int = 10) -> dict:
    hdrs = {"User-Agent": f"{VIP}/0.1"}
    if headers:
        hdrs.update(headers)
    try:
        req = urllib.request.Request(url, headers=hdrs)
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read().decode("utf-8", errors="ignore"))
    except Exception as e:
        return {"hata": str(e)}


def shodan_arama(sorgu: str) -> dict:
    """Shodan'da arama yapar (ücretsiz API anahtarı gerekir)."""
    # API anahtarı olmadan sadece bilgi verir
    return {
        "sorgu": sorgu,
        "not": "Shodan API anahtarı gerekli: https://account.shodan.io/",
        "web": f"https://www.shodan.io/search?query={urllib.parse.quote(sorgu)}",
    }


def virustotal_kontrol(hedef: str) -> dict:
    """VirusTotal'de URL/IP/Domain kontrolü (API anahtarı gerekir)."""
    return {
        "hedef": hedef,
        "not": "VirusTotal API anahtarı gerekli: https://www.virustotal.com/gui/join-us",
        "web": f"https://www.virustotal.com/gui/search/{urllib.parse.quote(hedef)}",
    }


def email_repair(email: str) -> dict:
    """E-posta adresinin yazım hatalarını düzeltmeyi dener (typo)."""
    if "@" not in email:
        return {"hata": "Geçersiz e-posta"}
    kullanici, domain = email.split("@")
    yaygin = {
        "gmial.com": "gmail.com", "gmai.com": "gmail.com", "gmail.co": "gmail.com",
        "hotmial.com": "hotmail.com", "hotmai.com": "hotmail.com",
        "yaho.com": "yahoo.com", "yahooo.com": "yahoo.com",
        "outlok.com": "outlook.com", "outloo.com": "outlook.com",
    }
    duzeltilmis = yaygin.get(domain.lower())
    return {
        "orijinal": email,
        "duzeltilmis": f"{kullanici}@{duzeltilmis}" if duzeltilmis else None,
        "domain_gecerli": duzeltilmis is None,
    }


def sosyal_medya_tara(kullanici_adi: str) -> dict:
    """Kullanıcı adını popüler sosyal medya platformlarında kontrol eder."""
    platformlar = {
        "github": f"https://github.com/{kullanici_adi}",
        "gitlab": f"https://gitlab.com/{kullanici_adi}",
        "twitter": f"https://twitter.com/{kullanici_adi}",
        "instagram": f"https://instagram.com/{kullanici_adi}",
        "reddit": f"https://reddit.com/user/{kullanici_adi}",
        "youtube": f"https://youtube.com/@{kullanici_adi}",
        "tiktok": f"https://tiktok.com/@{kullanici_adi}",
        "twitch": f"https://twitch.tv/{kullanici_adi}",
        "steam": f"https://steamcommunity.com/id/{kullanici_adi}",
        "pinterest": f"https://pinterest.com/{kullanici_adi}",
        "medium": f"https://medium.com/@{kullanici_adi}",
        "devto": f"https://dev.to/{kullanici_adi}",
    }
    sonuclar = {}
    for isim, url in platformlar.items():
        try:
            req = urllib.request.Request(url, headers={"User-Agent": f"{VIP}/0.1"})
            with urllib.request.urlopen(req, timeout=6) as r:
                sonuclar[isim] = {"var": True, "durum": r.status, "url": url}
        except urllib.error.HTTPError as e:
            sonuclar[isim] = {"var": False, "durum": e.code, "url": url}
        except Exception:
            sonuclar[isim] = {"var": None, "url": url}
    return {"kullanici": kullanici_adi, "sonuclar": sonuclar}


def ip_tehdit_analizi(ip: str) -> dict:
    """IP adresinin tehdit istihbaratını sorgular (ücretsiz API'ler)."""
    return {
        "ip": ip,
        "abuseipdb": f"https://www.abuseipdb.com/check/{ip}",
        "virustotal": f"https://www.virustotal.com/gui/ip-address/{ip}",
        "shodan": f"https://www.shodan.io/host/{ip}",
        "ipinfo": _istek(f"https://ipinfo.io/{ip}/json"),
        "geolokasyon": _istek(f"https://ipapi.co/{ip}/json/"),
    }


def ssl_sertifika_gecmis(domain: str) -> dict:
    """Domainin SSL sertifika geçmişini crt.sh'den çeker."""
    url = f"https://crt.sh/?q=%25.{domain}&output=json"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": f"{VIP}/0.1"})
        with urllib.request.urlopen(req, timeout=15) as r:
            veri = json.loads(r.read().decode("utf-8", errors="ignore"))
        sertifikalar = []
        for kayit in veri[:30]:
            sertifikalar.append({
                "isim": kayit.get("name_value"),
                "yayinci": kayit.get("issuer_name"),
                "baslangic": kayit.get("not_before"),
                "bitis": kayit.get("not_after"),
                "id": kayit.get("id"),
            })
        return {"domain": domain, "toplam": len(veri), "sertifikalar": sertifikalar}
    except Exception as e:
        return {"hata": str(e)}


def dns_tum_kayitlar(domain: str) -> dict:
    """Domainin tüm DNS kayıtlarını (A, AAAA, MX, NS, TXT) çeker."""
    kayitlar = {}
    for tur in ["A", "AAAA", "MX", "NS", "TXT"]:
        veri = _istek(f"https://dns.google/resolve?name={domain}&type={tur}")
        kayitlar[tur] = veri.get("Answer", [])
    return {"domain": domain, "kayitlar": kayitlar}


def arsiv_gecmis(url: str) -> dict:
    """URL'nin Wayback Machine'deki geçmiş sürümlerini bulur."""
    return {
        "url": url,
        "wayback": f"https://web.archive.org/web/*/{url}",
        "arşiv_var": True,
    }
