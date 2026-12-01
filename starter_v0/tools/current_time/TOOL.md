---
name: current_time
track: core
kind: local_knowledge
requires_env: []
inputs: [timezone]
outputs: [timezone, iso, date, time, weekday, utc_offset]
side_effect: false
---
# current_time

Returns the current date and time in an IANA timezone (default `Asia/Ho_Chi_Minh`),
so the agent can resolve relative dates like "hôm nay", "hôm qua", "tuần này"
before choosing `timeframe` or writing a dated digest.

- Local only, no API key, no network.
- Needs the `tzdata` package on Windows (no system timezone database).
- Unknown/invalid timezone returns `{"error": "unknown_timezone" | "invalid_timezone", ...}` instead of raising.
