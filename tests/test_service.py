import unittest

from eva_title.catalog import load_layout_catalog
from eva_title.models import RenderRequest
from eva_title.service import EvaRenderService


class _FakeRenderer:
    def __init__(self, payload: bytes):
        self.payload = payload
        self.closed = False
        self.render_calls = 0
        self.last_request = None

    async def render(self, request):
        self.render_calls += 1
        self.last_request = request
        return self.payload

    async def close(self):
        self.closed = True


class _Factory:
    def __init__(self):
        self.instances = []

    def __call__(self):
        instance = _FakeRenderer(b"png-bytes")
        self.instances.append(instance)
        return instance


class ServiceTests(unittest.IsolatedAsyncioTestCase):
    async def test_service_creates_and_closes_one_renderer_per_request(self):
        catalog = load_layout_catalog()
        factory = _Factory()
        service = EvaRenderService(
            catalog=catalog,
            renderer_factory=factory,
        )

        req = RenderRequest(style_id="e13", plan=None, texts=("使徒", "侵入", "第拾参話"))
        result = await service.render_once(req)

        self.assertEqual(result.image_bytes, b"png-bytes")
        self.assertGreaterEqual(result.latency_ms, 0)
        self.assertEqual(len(factory.instances), 1)
        self.assertTrue(factory.instances[0].closed)

    async def test_service_transforms_texts_and_reports_unmatched_chars(self):
        catalog = load_layout_catalog()
        factory = _Factory()
        service = EvaRenderService(
            catalog=catalog,
            renderer_factory=factory,
        )

        req = RenderRequest(style_id="e26", plan=None, texts=("怎么办？", "只有杀"))
        result = await service.render_once(req)

        self.assertEqual(result.image_bytes, b"png-bytes")
        self.assertEqual(factory.instances[0].last_request.texts, ("怎么辦?", "只有殺"))
        self.assertEqual(result.unmatched_chars, ("辦",))


if __name__ == "__main__":
    unittest.main()
