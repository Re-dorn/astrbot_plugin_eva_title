(function () {
  if (typeof baseFontFamilyName !== "undefined") {
    baseFontFamilyName =
      "EVA_Matisse_Classic-EB,MatissePro-EB,baseSplit,SourceHanSerifCN-Heavy,notdef,serif";
  }

  const BASE_CONFIG = {
    blur: true,
    height: 480,
    shadow: true,
    convolute: false,
    noise: true,
    outputRatio: 1.334,
    type95: false,
    plan: undefined,
  };

  const layoutsById = {};
  for (const layout of layouts) {
    layoutsById[layout.id] = layout;
  }

  function getTextInputCount(layout) {
    const inputs = Array.isArray(layout.inputs) ? layout.inputs : [];
    return inputs.filter((input) => (input && input.type) !== "tab").length;
  }

  function buildConfig(layout, plan) {
    const merged = Object.assign({}, BASE_CONFIG, layout.config || {});
    merged.plan = plan === null ? undefined : plan;
    return merged;
  }

  function normalizePayload(payload) {
    if (!payload || typeof payload !== "object") {
      throw new Error("Invalid payload");
    }

    const style = String(payload.style || "").trim().toLowerCase();
    const texts = Array.isArray(payload.texts)
      ? payload.texts.map((item) => String(item == null ? "" : item))
      : [];
    const plan = payload.plan == null ? null : String(payload.plan);

    if (!style) {
      throw new Error("Missing style");
    }

    const layout = layoutsById[style];
    if (!layout) {
      throw new Error("Layout not found: " + style);
    }

    const expectedCount = getTextInputCount(layout);
    if (texts.length !== expectedCount) {
      throw new Error(
        "Style " + style + " expects " + expectedCount + " text segments"
      );
    }

    return {
      layout,
      plan,
      texts,
    };
  }

  async function render(payload) {
    const req = normalizePayload(payload);
    if (document.fonts && document.fonts.load) {
      await Promise.all([
        document.fonts.load("900 32px baseSplit"),
        document.fonts.load("900 32px notdef"),
        document.fonts.load("900 32px SourceHanSerifCN-Heavy"),
      ]);
      await document.fonts.ready;
    }

    const outputCanvas = document.createElement("canvas");
    const scratchCanvas = document.createElement("canvas");

    make({
      outputCanvas,
      canvas: scratchCanvas,
      texts: req.texts,
      config: buildConfig(req.layout, req.plan),
      layout: req.layout,
    });

    return {
      ok: true,
      width: outputCanvas.width,
      height: outputCanvas.height,
      data_url: outputCanvas.toDataURL("image/png"),
    };
  }

  window.__eva_render = async function (payload) {
    try {
      return await render(payload);
    } catch (err) {
      return {
        ok: false,
        error: err && err.message ? String(err.message) : "render failed",
      };
    }
  };
})();
