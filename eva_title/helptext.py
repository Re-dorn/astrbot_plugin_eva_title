from __future__ import annotations

from .colors import COLOR_LABEL_TO_PLAN
from .models import LayoutMetadata
from .parser import DEFAULT_STYLE_ID


def build_help_text(catalog: dict[str, LayoutMetadata]) -> str:
    lines = [
        "EVA 标题生成器命令：",
        "- /eva [style] [color] <text...>",
        "- /eva help",
        "",
        f"默认样式: {DEFAULT_STYLE_ID}",
        "默认配色: 省略样式时默认红底白字；显式样式未声明时使用该样式原始默认色",
        "分段规则: 空格分段，不支持段内空格",
        "文字处理: 会按原项目规则自动尝试转繁体；若仍有缺字，会提示未匹配字。",
        "保留词提醒: 第一个 token 若命中样式 ID 会被当作样式，第二个 token 若命中配色名会被当作配色。",
        "",
        "配色:",
        "- " + " / ".join(COLOR_LABEL_TO_PLAN.keys()),
        "",
        "样式列表:",
    ]

    for metadata in catalog.values():
        lines.append(
            f"- {metadata.style_id} | {metadata.title} | {metadata.text_input_count} 段"
        )

    return "\n".join(lines)
