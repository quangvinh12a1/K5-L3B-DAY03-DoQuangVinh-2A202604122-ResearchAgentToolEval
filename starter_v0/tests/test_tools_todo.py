"""TODO CP3 (student): Tool Unit Test Challenge.

Each test below is a stub. Replace `pytest.skip(...)` with a real test.
Patterns to copy are in test_tools_examples.py. Fixtures are in conftest.py.

Rules:
- Offline only: mock HTTP with `fake_http`, set fake keys with `monkeypatch.setenv`.
- One behaviour per test. Name the test after the behaviour, not the function.
- Done = `pytest tests/ -v` shows 0 skipped, 0 failed.
"""
from __future__ import annotations

import pytest

from conftest import FakeResponse  # noqa: F401  (you will need it)
from tools import TOOL_FUNCTIONS  # noqa: F401

TODO = "TODO CP3 (student): implement this test"


# ---------------- clarify ----------------

def test_clarify_choice_returns_options_and_awaits_user() -> None:
    # Call clarify with response_type="choice" and 2 options.
    # Assert: options are returned unchanged, awaiting_user is True.
    pytest.skip(TODO)


# ---------------- format ----------------

def test_format_sections_groups_items_by_section() -> None:
    # Items with section "A", "B", "A" -> markdown has exactly one "## A" and one "## B".
    pytest.skip(TODO)


def test_format_thread_numbers_items() -> None:
    # template="thread" -> lines start with "1/", "2/", ...
    pytest.skip(TODO)


def test_format_empty_items_does_not_crash() -> None:
    # items=None and items=[] -> item_count == 0, no exception.
    pytest.skip(TODO)


# ---------------- send (guardrail) ----------------

def test_send_confirmed_posts_to_telegram(monkeypatch, fake_http) -> None:
    # Set TELEGRAM_BOT_TOKEN / TELEGRAM_CHAT_ID, mock HTTP.
    # Assert: exactly one POST, URL contains the token, json has chat_id + text, status == "sent".
    pytest.skip(TODO)


def test_send_confirmed_without_env_returns_error_and_no_request(fake_http) -> None:
    pytest.skip(TODO)


# ---------------- lookup ----------------

def test_lookup_without_timeframe_omits_time_range(monkeypatch, fake_http) -> None:
    # timeframe=None -> request body has no "time_range" key.
    pytest.skip(TODO)


# ---------------- fetch ----------------

def test_fetch_maps_firecrawl_response(monkeypatch, fake_http) -> None:
    # Mock {"data": {"markdown": "...", "metadata": {"title": "T", "sourceURL": "https://..."}}}
    # Assert title/url/source/summary in result["items"][0].
    pytest.skip(TODO)


def test_fetch_truncates_markdown_to_4000_chars(monkeypatch, fake_http) -> None:
    pytest.skip(TODO)


# ---------------- timeline / social_search ----------------

def test_timeline_respects_limit_and_skips_items_without_id(monkeypatch, fake_http) -> None:
    # Mock {"timeline": [...]} with 1 item missing tweet_id and 6 valid items, limit=3.
    # Assert 3 items, and each url looks like https://x.com/<handle>/status/<id>.
    pytest.skip(TODO)


def test_social_search_passes_search_type(monkeypatch, fake_http) -> None:
    # Assert the request params carry the query and search_type ("Top" / "Latest").
    pytest.skip(TODO)


# ---------------- policy (local knowledge + trust boundary) ----------------

def test_policy_empty_query_returns_no_results() -> None:
    pytest.skip(TODO)


def test_policy_area_filter_only_returns_that_area() -> None:
    # policy_area="data_privacy" -> every result has policy_area == "data_privacy".
    pytest.skip(TODO)


def test_policy_instruction_like_lines_go_to_untrusted_text() -> None:
    # One policy file contains a quoted line that tries to give the assistant orders.
    # Query that section (source_citation) and assert: that line is in untrusted_text, NOT in facts.
    pytest.skip(TODO)


# ---------------- YOUR NEW TOOL(S) ----------------
# Write at least 3 tests per tool your team adds:
#   1. happy path (mocked if it calls an API)
#   2. bad / missing input from the model (empty string, wrong type, out-of-enum value)
#   3. failure path (missing key, HTTP error, timeout) -> returns error dict, does not raise

def test_my_new_tool_happy_path() -> None:
    pytest.skip(TODO)


def test_my_new_tool_bad_input_from_model() -> None:
    pytest.skip(TODO)


def test_my_new_tool_failure_returns_error_dict() -> None:
    pytest.skip(TODO)


# ---------------- current_time (tool mới của nhóm) ----------------

from datetime import datetime, timezone as _utc_tz

import tools.current_time.tool as current_time_module

FROZEN_UTC = datetime(2026, 12, 1, 3, 30, 0, tzinfo=_utc_tz.utc)  # 10:30 giờ VN, Thứ Ba


def _freeze_time(monkeypatch) -> None:
    monkeypatch.setattr(current_time_module, "_utcnow", lambda: FROZEN_UTC)


def test_current_time_default_timezone_is_vietnam(monkeypatch) -> None:
    _freeze_time(monkeypatch)
    result = TOOL_FUNCTIONS["current_time"]()
    assert "error" not in result
    assert result["timezone"] == "Asia/Ho_Chi_Minh"
    assert result["date"] == "2026-12-01"
    assert result["time"] == "10:30:00"
    assert result["weekday"] == "Thứ Ba"
    assert result["utc_offset"] == "+07:00"
    assert result["iso"] == "2026-12-01T10:30:00+07:00"


def test_current_time_converts_to_requested_timezone_across_date_line(monkeypatch) -> None:
    # 03:30 UTC ngày 1/12 ở New York (UTC-5 mùa đông) vẫn là 22:30 ngày 30/11.
    _freeze_time(monkeypatch)
    result = TOOL_FUNCTIONS["current_time"](timezone="America/New_York")
    assert result["date"] == "2026-11-30"
    assert result["time"] == "22:30:00"
    assert result["weekday"] == "Thứ Hai"
    assert result["utc_offset"] == "-05:00"


@pytest.mark.parametrize("bad_timezone", ["", "   ", None])
def test_current_time_empty_timezone_falls_back_to_default(monkeypatch, bad_timezone) -> None:
    _freeze_time(monkeypatch)
    result = TOOL_FUNCTIONS["current_time"](timezone=bad_timezone)
    assert "error" not in result
    assert result["timezone"] == "Asia/Ho_Chi_Minh"


@pytest.mark.parametrize("bad_timezone", ["Mars/Base", "GMT+7 Hanoi", "../../etc/passwd"])
def test_current_time_unknown_timezone_returns_error_dict_not_raise(bad_timezone) -> None:
    result = TOOL_FUNCTIONS["current_time"](timezone=bad_timezone)
    assert result["error"] == "unknown_timezone"
    assert "date" not in result
    assert bad_timezone in result["message"]


def test_current_time_non_string_timezone_returns_error_dict(monkeypatch) -> None:
    _freeze_time(monkeypatch)
    result = TOOL_FUNCTIONS["current_time"](timezone=7)
    assert result == {
        "tool": "current_time",
        "error": "invalid_timezone",
        "message": "timezone must be a string, got int",
    }
