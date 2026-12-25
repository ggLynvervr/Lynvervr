import asyncio
from typing import Callable, List
from ..logger import log


class Router:
    def __init__(self):
        self._handlers: List[tuple] = []
        self._cb_handlers: List[tuple] = []

    def message(self, *filters):
        def decorator(func: Callable):
            self._handlers.append((filters, func))
            return func
        return decorator

    def callback_query(self, *filters):
        def decorator(func: Callable):
            self._cb_handlers.append((filters, func))
            return func
        return decorator


class Dispatcher:
    def __init__(self):
        self._handlers: List[tuple] = []
        self._cb_handlers: List[tuple] = []
        self._middlewares = []
        self.storage = None

    def message(self, *filters):
        def decorator(func: Callable):
            self._handlers.append((filters, func))
            log.debug(f"Message handler: {func.__name__}")
            return func
        return decorator

    def callback_query(self, *filters):
        def decorator(func: Callable):
            self._cb_handlers.append((filters, func))
            log.debug(f"Callback handler: {func.__name__}")
            return func
        return decorator

    def include_router(self, router):
        self._handlers.extend(router._handlers)
        self._cb_handlers.extend(router._cb_handlers)
        return self

    def middleware(self):
        def decorator(func: Callable):
            self._middlewares.append(func)
            return func
        return decorator

    async def _run_middlewares(self, data, func):
        if not self._middlewares:
            return await func()
        idx = 0
        async def call_next():
            nonlocal idx
            if idx < len(self._middlewares):
                mw = self._middlewares[idx]
                idx += 1
                return await mw(data, call_next)
            return await func()
        return await call_next()

    async def _handle_message(self, message):
        for filters, func in self._handlers:
            if not filters or all(f.check(message) for f in filters):
                await self._run_middlewares({"message": message}, lambda: func(message))
                return

    async def _handle_callback(self, cb):
        for filters, func in self._cb_handlers:
            if not filters:
                await self._run_middlewares({"callback_query": cb}, lambda: func(cb))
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
                        await self._handle_message(upd.message)
                    except Exception as e:
                        log.error(f"Handler hata: {e}")
                elif upd.callback_query:
                    try:
                        await self._handle_callback(upd.callback_query)
                    except Exception as e:
                        log.error(f"Callback hata: {e}")
            await asyncio.sleep(0.1)
