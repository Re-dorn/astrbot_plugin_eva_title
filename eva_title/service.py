from __future__ import annotations

from time import perf_counter

from .models import RenderRequest, RenderResult
from .text_processing import prepare_request


class EvaRenderService:
    def __init__(self, catalog, renderer_factory):
        self.catalog = catalog
        self.renderer_factory = renderer_factory

    async def render_once(self, request: RenderRequest) -> RenderResult:
        renderer = self.renderer_factory()
        started = perf_counter()
        prepared = prepare_request(request)
        try:
            image_bytes = await renderer.render(prepared.request)
            latency_ms = (perf_counter() - started) * 1000
            return RenderResult(
                image_bytes=image_bytes,
                latency_ms=latency_ms,
                unmatched_chars=prepared.unmatched_chars,
            )
        finally:
            await renderer.close()
