import asyncio
from typing import Callable, List
from ..logger import log


class Dispatcher:
    def __init__(self):
        self._handlers: List[tuple] = []

    def message(self, *filters):
        def decorator(func: Callable):
            self._handlers.append((filters, func))
            log.debug(f"Handler: {func.__name__}")
            return func
        return decorator

    async def _handle(self, message):
        for filters, func in self._handlers:
            if not filters:
                await func(message)
                return
            if all(f.check(message) for f in filters):
                await func(message)
                return

    async def start_polling(self, bot, timeout: int = 25):
        log.info("Polling başlıyor...")
        await bot.delete_webhook()
        while True:
            updates = await bot.get_updates(timeout=timeout)
            for raw in updates:
                upd = bot.parse_update(raw)
                bot._offset = raw["update_id"] + 1
                if upd.message:
                    try:
                        await self._handle(upd.message)
                    except Exception as e:
                        log.error(f"Handler hata: {e}")
            await asyncio.sleep(0.1)