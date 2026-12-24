"""
Lynvervr Router — aiogram tarzı decorator ve CLI framework
"""

import sys
import asyncio
from typing import Callable, Dict, Optional
from .logger import log

VIP = "Lynvervr"


class Router:
    def __init__(self):
        self._komutlar: Dict[str, Callable] = {}

    def command(self, isim: Optional[str] = None):
        def decorator(func: Callable):
            komut_adi = isim or func.__name__
            self._komutlar[komut_adi] = func
            log.debug(f"Komut kaydedildi: {komut_adi}")
            return func
        return decorator

    def list_commands(self):
        return list(self._komutlar.keys())

    async def _calistir(self, komut: str, args: list):
        if komut not in self._komutlar:
            log.error(f"Bilinmeyen komut: {komut}")
            log.info(f"Mevcut komutlar: {', '.join(self.list_commands())}")
            return
        func = self._komutlar[komut]
        try:
            if asyncio.iscoroutinefunction(func):
                await func(*args)
            else:
                func(*args)
        except Exception as e:
            log.error(f"Komut hatası: {e}")

    def run(self, argv: Optional[list] = None):
        argv = argv or sys.argv[1:]
        if not argv or argv[0] in ("-h", "--help"):
            print(f"{VIP} CLI — komutlar:")
            for k in self.list_commands():
                print(f"  • {k}")
            return
        komut = argv[0]
        args = argv[1:]
        asyncio.run(self._calistir(komut, args))


router = Router()