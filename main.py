from __future__ import annotations

import asyncio

import astrbot.core.message.components as Comp
from astrbot import logger
from astrbot.api.event import filter
from astrbot.api.star import Context, Star
from astrbot.core import AstrBotConfig
from astrbot.core.platform import AstrMessageEvent

try:
    from .eva_title.catalog import load_layout_catalog
    from .eva_title.help_image import load_help_image_bytes
    from .eva_title.parser import ParseError, is_help_command, parse_command, parse_request
    from .eva_title.renderer_browser import BrowserRenderer
    from .eva_title.service import EvaRenderService
except ImportError:
    from eva_title.catalog import load_layout_catalog
    from eva_title.help_image import load_help_image_bytes
    from eva_title.parser import ParseError, is_help_command, parse_command, parse_request
    from eva_title.renderer_browser import BrowserRenderer
    from eva_title.service import EvaRenderService


class EvaTitlePlugin(Star):
    def __init__(self, context: Context, config: AstrBotConfig):
        super().__init__(context)
        self.conf = config
        self.catalog = load_layout_catalog()
        self.help_image_bytes = load_help_image_bytes()
        self.timeout_sec = max(3, int(self.conf.get("request_timeout_sec", 15)))
        self.browser_executable_path = str(
            self.conf.get("browser_executable_path", "")
        ).strip()
        self.service = EvaRenderService(
            catalog=self.catalog,
            renderer_factory=self._new_renderer,
        )

    def _new_renderer(self) -> BrowserRenderer:
        return BrowserRenderer(
            executable_path=self.browser_executable_path,
            timeout_sec=self.timeout_sec,
        )

    @filter.event_message_type(filter.EventMessageType.ALL)
    async def on_message(self, event: AstrMessageEvent):
        command, args = parse_command(event.get_message_str())
        if not command:
            return

        if is_help_command(command, args):
            async for result in self._handle_help(event):
                yield result
            return
        if command != "eva":
            return

        async for result in self._handle_render(event, args):
            yield result

    async def _handle_help(self, event: AstrMessageEvent):
        yield event.chain_result([Comp.Image.fromBytes(self.help_image_bytes)])
        event.should_call_llm(True)
        event.stop_event()

    async def _handle_render(self, event: AstrMessageEvent, args: list[str]):
        try:
            request = parse_request("eva", args, self.catalog)
        except ParseError as exc:
            yield event.plain_result(str(exc))
            event.should_call_llm(True)
            event.stop_event()
            return

        try:
            result = await asyncio.wait_for(
                self.service.render_once(request),
                timeout=self.timeout_sec + 3,
            )
            logger.info(
                "[eva] rendered style=%s latency=%.1fms",
                request.style_id,
                result.latency_ms,
            )
            chain = []
            if result.unmatched_chars:
                chain.append(Comp.Plain(f"未匹配字: {'、'.join(result.unmatched_chars)}"))
            chain.append(Comp.Image.fromBytes(result.image_bytes))
            yield event.chain_result(chain)
        except asyncio.TimeoutError:
            yield event.plain_result("EVA 生成超时，请稍后重试。")
        except Exception as exc:
            logger.exception("[eva] render failed")
            yield event.plain_result(f"EVA 生成失败: {exc}")
        finally:
            event.should_call_llm(True)
            event.stop_event()
