"""
Lynvervr async scanner
"""

import asyncio
import socket
from typing import List

VIP = "Lynvervr"


async def async_port_kontrol(host: str, port: int, timeout: float = 1.0) -> bool:
    def _check():
        try:
            with socket.create_connection((host, port), timeout=timeout):
                return True
        except Exception:
            return False
    return await asyncio.to_thread(_check)


async def async_port_tara(
    host: str,
    portlar: List[int] = None,
    timeout: float = 1.0,
) -> List[int]:
    portlar = portlar or [21, 22, 23, 25, 53, 80, 110, 143, 443, 445, 3306, 3389, 8080]
    gorevler = [async_port_kontrol(host, p, timeout) for p in portlar]
    sonuclar = await asyncio.gather(*gorevler)
    return [p for p, acik in zip(portlar, sonuclar) if acik]


async def async_dns_coz(domain: str) -> dict:
    def _coz():
        try:
            return {"domain": domain, "ip": socket.gethostbyname(domain)}
        except Exception as e:
            return {"hata": str(e)}
    return await asyncio.to_thread(_coz)