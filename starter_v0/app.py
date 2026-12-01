"""Streamlit UI for the Day 03 research agent.

Run from starter_v0/:
    streamlit run app.py

Reuses the same multi-turn loop as chat.py (run_model_tool_loop), so behaviour in the UI
matches the CLI. Every tool call and its raw result (including errors) is shown, and each
turn is written to transcripts/ui_<version>_<provider>_<timestamp>.transcript.json.
"""
from __future__ import annotations

import json
import os
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

import streamlit as st

from chat import ARTIFACTS_DIR, ROOT, now_iso, run_model_tool_loop, safe_slug, trim_history, write_transcript
from providers import make_provider
from tools import load_tool_declarations, to_openai_tools
from versioning import artifact_version_dict, build_artifact_version

# chat.run_model_tool_loop prints "🔧 tool(...)"; on Windows the server's stdout is often cp1252,
# which raises UnicodeEncodeError and kills the turn. Force UTF-8 so logging never breaks a turn.
for _stream in (sys.stdout, sys.stderr):
    if hasattr(_stream, "reconfigure"):
        _stream.reconfigure(encoding="utf-8", errors="replace")

PROVIDER = os.getenv("UI_PROVIDER", "openrouter")
VERSION_LABEL = os.getenv("UI_VERSION", "v5")
HISTORY_WINDOW = 5
MAX_TOOL_ROUNDS = 4
SYSTEM_PROMPT_PATH = ARTIFACTS_DIR / "system_prompt.md"
TOOLS_PATH = ARTIFACTS_DIR / "tools.yaml"
TOOL_KEYS = {
    "lookup": "TAVILY_API_KEY",
    "fetch": "FIRECRAWL_API_KEY",
    "timeline": "RAPIDAPI_KEY",
    "social_search": "RAPIDAPI_KEY",
    "send": "TELEGRAM_BOT_TOKEN",
}
SAMPLE_QUESTIONS = [
    "Hôm nay là thứ mấy, ngày bao nhiêu?",
    "Tin tức AI hôm nay có gì nổi bật?",
    "Lấy 3 tweet mới nhất của @karpathy",
    "Tóm tắt bài viết này hộ mình",
    "Đăng lên Telegram: 'Bản tin AI sáng nay đã sẵn sàng'",
]


@st.cache_resource
def load_agent_setup() -> dict[str, Any]:
    tool_declarations = load_tool_declarations(TOOLS_PATH)
    provider = make_provider(PROVIDER)
    return {
        "system_prompt": SYSTEM_PROMPT_PATH.read_text(encoding="utf-8"),
        "tool_names": [item["name"] for item in tool_declarations],
        "openai_tools": to_openai_tools(tool_declarations),
        "provider": provider,
        "model": getattr(provider, "default_model", None),
        "artifact_version": build_artifact_version(VERSION_LABEL, SYSTEM_PROMPT_PATH, TOOLS_PATH),
    }


def new_transcript(setup: dict[str, Any]) -> tuple[Path, dict[str, Any]]:
    timestamp = datetime.now().strftime("%Y%m%dT%H%M%S%f")
    transcript_id = "_".join(["ui", safe_slug(VERSION_LABEL), safe_slug(PROVIDER), timestamp])
    path = ROOT / "transcripts" / f"{transcript_id}.transcript.json"
    transcript = {
        "transcript_id": transcript_id,
        **artifact_version_dict(setup["artifact_version"]),
        "provider": PROVIDER,
        "model": setup["model"],
        "system_prompt": str(SYSTEM_PROMPT_PATH),
        "tools": str(TOOLS_PATH),
        "history_window": HISTORY_WINDOW,
        "max_tool_rounds": MAX_TOOL_ROUNDS,
        "interface": "streamlit",
        "created_at": now_iso(),
        "updated_at": now_iso(),
        "turns": [],
    }
    return path, transcript


def render_tool_events(events: list[dict[str, Any]]) -> None:
    for event in events:
        result = event.get("result")
        failed = isinstance(result, dict) and "error" in result
        label = f"{'⚠️' if failed else '🔧'} {event.get('tool')}({json.dumps(event.get('args', {}), ensure_ascii=False)})"
        with st.expander(label, expanded=failed):
            if failed:
                st.error(f"Tool trả lỗi: {result.get('error')} — {result.get('message', '')}")
            st.json(result if result is not None else {})


def main() -> None:
    st.set_page_config(page_title="Research Agent — Day 03", page_icon="🔎")
    setup = load_agent_setup()

    if "messages" not in st.session_state:
        st.session_state.messages = []  # [{role, content, tool_events?}]
        st.session_state.history = []   # model context, same as chat.py
        st.session_state.transcript_path, st.session_state.transcript = new_transcript(setup)

    with st.sidebar:
        st.header("Research Agent")
        st.caption(f"Provider: `{PROVIDER}` · Model: `{setup['model']}`")
        st.caption(f"Artifact: `{setup['artifact_version'].artifact_version}`")
        st.subheader("Tools")
        for name in setup["tool_names"]:
            env = TOOL_KEYS.get(name)
            status = "" if env is None else (" ✅" if os.getenv(env) else f" ⛔ thiếu `{env}`")
            st.markdown(f"- `{name}`{status}")
        st.subheader("Câu hỏi mẫu")
        for question in SAMPLE_QUESTIONS:
            if st.button(question, use_container_width=True):
                st.session_state.pending = question
        if st.button("🗑️ Cuộc trò chuyện mới", use_container_width=True):
            for key in ("messages", "history", "transcript_path", "transcript"):
                st.session_state.pop(key, None)
            st.rerun()
        st.caption(f"Transcript: `{st.session_state.transcript_path.name}`")

    st.title("🔎 Research Agent")
    st.caption("Agent chọn tool, gọi API thật và hiện nguyên kết quả của tool (kể cả lỗi). "
               "Gửi Telegram luôn cần bạn xác nhận trước.")

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            render_tool_events(message.get("tool_events", []))

    user_text = st.chat_input("Hỏi agent…") or st.session_state.pop("pending", None)
    if not user_text:
        return

    st.session_state.messages.append({"role": "user", "content": user_text})
    with st.chat_message("user"):
        st.markdown(user_text)

    transcript = st.session_state.transcript
    turn_record: dict[str, Any] = {
        "turn_index": len(transcript["turns"]) + 1,
        "started_at": now_iso(),
        "user": user_text,
        "status": "started",
        "assistant_text": None,
        "rounds": [],
        "tool_events": [],
    }
    messages = [
        {"role": "system", "content": setup["system_prompt"]},
        *trim_history(st.session_state.history, HISTORY_WINDOW),
        {"role": "user", "content": user_text},
    ]

    with st.chat_message("assistant"):
        try:
            with st.spinner("Agent đang chọn tool…"):
                result = run_model_tool_loop(
                    provider=setup["provider"],
                    messages=messages,
                    tools=setup["openai_tools"],
                    model=None,
                    max_tool_rounds=MAX_TOOL_ROUNDS,
                )
            turn_record.update(result)
            answer = result["assistant_text"] or "(agent không trả lời bằng text)"
            st.markdown(answer)
            render_tool_events(result["tool_events"])
            st.session_state.messages.append(
                {"role": "assistant", "content": answer, "tool_events": result["tool_events"]})
            st.session_state.history += [
                {"role": "user", "content": user_text},
                {"role": "assistant", "content": answer},
            ]
        except Exception as exc:  # show provider errors instead of hiding them
            turn_record.update({"status": "provider_error", "error": f"{type(exc).__name__}: {exc}"})
            st.error(f"Lỗi provider: {turn_record['error']}")
            st.session_state.messages.append({"role": "assistant", "content": f"⚠️ {turn_record['error']}"})

    turn_record["ended_at"] = now_iso()
    transcript["turns"].append(turn_record)
    write_transcript(st.session_state.transcript_path, transcript)


if __name__ == "__main__":
    main()
