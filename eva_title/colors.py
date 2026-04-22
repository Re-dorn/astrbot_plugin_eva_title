from __future__ import annotations

COLOR_LABEL_TO_PLAN: dict[str, str | None] = {
    "黑底白字": None,
    "白底黑字": "wb",
    "黑底红字": "br",
    "红底白字": "rw",
    "黑底黄字": "by",
}

PLAN_TO_COLOR_LABEL: dict[str | None, str] = {
    None: "黑底白字",
    "wb": "白底黑字",
    "br": "黑底红字",
    "rw": "红底白字",
    "by": "黑底黄字",
}


def plan_to_label(plan: str | None) -> str:
    return PLAN_TO_COLOR_LABEL.get(plan, "黑底白字")
