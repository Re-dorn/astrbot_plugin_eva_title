from __future__ import annotations

import asyncio
import base64
import importlib.util
from pathlib import Path

from .models import RenderRequest


class BrowserRenderer:
    """Playwright renderer for the original EVA browser implementation."""

    def __init__(
        self,
        executable_path: str | None = None,
        timeout_sec: int = 15,
        assets_dir: str | None = None,
    ):
        self.executable_path = executable_path or ""
        self.timeout_sec = timeout_sec
        self.assets_dir = (
            Path(assets_dir)
            if assets_dir
            else Path(__file__).resolve().parent / "browser_assets"
        )

        self._playwright = None
        self._browser = None
        self._context = None
        self._page = None
        self._lock = asyncio.Lock()

    @staticmethod
    def is_runtime_available() -> bool:
        return importlib.util.find_spec("playwright") is not None

    async def _ensure_ready(self):
        if self._page is not None:
            return
        if not self.is_runtime_available():
            raise RuntimeError(
                "Playwright 未安装。请先执行: pip install playwright && playwright install chromium"
            )

        from playwright.async_api import async_playwright  # type: ignore

        self._playwright = await async_playwright().start()

        launch_kwargs = {
            "headless": True,
            "args": ["--no-sandbox", "--disable-setuid-sandbox"],
        }
        if self.executable_path and Path(self.executable_path).exists():
            launch_kwargs["executable_path"] = self.executable_path

        self._browser = await self._playwright.chromium.launch(**launch_kwargs)
        self._context = await self._browser.new_context(device_scale_factor=1)
        self._page = await self._context.new_page()

        page_file = (self.assets_dir / "render.html").resolve()
        if not page_file.exists():
            raise RuntimeError(f"Browser render page missing: {page_file}")

        await self._page.goto(page_file.as_uri())
        await self._page.wait_for_function(
            "() => typeof window.__eva_render === 'function'",
            timeout=self.timeout_sec * 1000,
        )

    async def render(self, request: RenderRequest) -> bytes:
        async with self._lock:
            await self._ensure_ready()
            assert self._page is not None

            payload = {
                "style": request.style_id,
                "plan": request.plan,
                "texts": list(request.texts),
            }
            result = await self._page.evaluate(
                "(payload) => window.__eva_render(payload)", payload
            )
            if not isinstance(result, dict) or not result.get("ok"):
                message = result.get("error") if isinstance(result, dict) else "unknown error"
                raise RuntimeError(f"Browser render failed: {message}")

            data_url = str(result.get("data_url", ""))
            if "," not in data_url:
                raise RuntimeError("Browser renderer returned invalid data URL")
            return base64.b64decode(data_url.split(",", 1)[1])

    async def close(self):
        if self._page is not None:
            await self._page.close()
            self._page = None
        if self._context is not None:
            await self._context.close()
            self._context = None
        if self._browser is not None:
            await self._browser.close()
            self._browser = None
        if self._playwright is not None:
            await self._playwright.stop()
            self._playwright = None
