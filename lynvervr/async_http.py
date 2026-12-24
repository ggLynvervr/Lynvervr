"""
Lynvervr async HTTP
"""

import asyncio
import urllib.request
import urllib.error
from typing import Optional, Dict

VIP = "Lynvervr"

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0 Safari/537.36",
    "Mozilla/5.0 (X11; Linux x86_64) Firefox/121.0",
    "Mozilla/5.0 (Linux; Android 13) Chrome/120.0 Mobile Safari/537.36",
]


async def async_http_get(
    url: str,
    headers: Optional[Dict[str, str]] = None,
    timeout: int = 10,
) -> dict:
    def _get():
        hdrs = {"User-Agent": USER_AGENTS[0]}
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

    return await asyncio.to_thread(_get)