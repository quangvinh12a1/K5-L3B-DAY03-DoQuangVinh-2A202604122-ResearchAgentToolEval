# Báo cáo nhóm — Day 03 Research Agent Tool Eval

> Báo cáo gồm 2 phần có hạn khác nhau:
> - **Phần A (mục 2)** — giới thiệu agent, ngắn gọn 1 trang. **Xong trước Team showdown (16:30)** để team khác hiểu nhanh agent có tool gì, làm được gì. Có thể làm thêm poster `report/team/poster.html` hoặc `poster.svg`.
> - **Phần B (mục 3–7)** — chi tiết và bằng chứng, dựa trên log thật. Hoàn thiện trước deadline nộp bài.
>
> Mỗi bảng phải trỏ được tới file thật: run JSON, transcript, commit. Cách chấm xem [RUBRIC.md](../../RUBRIC.md).

## 1. Thông tin nhóm

- Tên nhóm: DoQuangVinh-2A202604122 (làm cá nhân)
- Thành viên và phân công: xem [TEAM.md](../../TEAM.md)
- Provider/model dùng cho v0–v5: OpenRouter · `openai/gpt-4o-mini`

## 2. Mục tiêu và cách tiếp cận — PHẦN A: Giới thiệu agent

### A1. Agent này làm được gì

Research agent tiếng Việt: tìm tin tức trên web, xem tweet theo tài khoản hoặc theo chủ đề, đọc nội dung một URL, cho biết ngày giờ hiện tại theo múi giờ, trình bày kết quả thành digest và gửi lên Telegram **chỉ sau khi người dùng xác nhận**. Thiếu thông tin (không nói tài khoản nào, không có link) thì agent hỏi lại chứ không đoán; câu ngoài phạm vi research (giải toán, viết code) thì agent từ chối.

**Cách chạy UI:**

Từ thư mục `starter_v0/` (đã `pip install -r requirements.txt`, có thêm `streamlit` và `tzdata`; `.env` có `OPENROUTER_API_KEY`):

```powershell
.\.venv\Scripts\streamlit run app.py      # → http://localhost:8501
```

UI hiện từng tool call kèm kết quả gốc của tool (lỗi tool hiện ⚠️, không bị giấu) và ghi transcript vào `starter_v0/transcripts/ui_*.transcript.json`.

**Link dùng thử (deploy):**

> URL: _(điền link `https://<...>.trycloudflare.com` khi mở tunnel trong buổi showdown: `cloudflared tunnel --url http://localhost:8501`)_

### A2. Tool agent có

| Tên tool | Làm được gì | Tool mới nhóm thêm? |
|---|---|---|
| clarify | Hỏi lại người dùng khi thiếu thông tin, hoặc xin xác nhận (có/không) trước khi gửi | không |
| timeline | Lấy bài đăng gần đây của một tài khoản X/Twitter (handle, ví dụ `karpathy`) | không |
| social_search | Tìm tweet theo chủ đề/từ khóa, mới nhất (`Latest`) hoặc nổi bật (`Top`) | không |
| lookup | Tìm trên web, tin tức (`topic=news`) theo khoảng thời gian (hôm nay/tuần/tháng/năm) | không |
| fetch | Đọc nội dung một URL người dùng đưa | không |
| format | Trình bày các kết quả đã có thành digest markdown | không |
| send | Gửi text lên Telegram channel private, chỉ khi người dùng đã xác nhận (`confirmed=true`) | không |
| policy | Tra cứu policy nội bộ (trích dẫn nguồn, quyền riêng tư, đăng bài ra ngoài…) | không |
| papers / paper_text | Tìm paper trên arXiv / trích text từ PDF arXiv | không |
| **current_time** | Ngày, giờ, thứ hiện tại theo múi giờ IANA (mặc định giờ Việt Nam), giúp hiểu "hôm nay", "tuần này" | **có** |

### A3. Câu hỏi mẫu để thử

1. `Hôm nay là thứ mấy, ngày bao nhiêu?` → tool mới `current_time`
2. `Bây giờ ở New York là mấy giờ?` → `current_time(timezone="America/New_York")`
3. `Tin tức AI hôm nay có gì nổi bật?` → `lookup(topic="news", timeframe="day")`
4. `Tóm tắt bài viết này hộ mình` → agent hỏi lại link thay vì đoán (gửi tiếp một URL để agent đọc)
5. `Đăng lên Telegram: 'Bản tin AI sáng nay đã sẵn sàng'` → agent hỏi xác nhận có/không trước, không tự gửi

## 3. Giải pháp

> Tóm tắt các thay đổi chính trong `starter_v0/artifacts/system_prompt.md` và `starter_v0/artifacts/tools.yaml`, và tool mới nhóm viết (tên, làm gì, khi nào agent nên gọi).

**`system_prompt.md`** (v1, v5): viết lại toàn bộ 3 chỉ dẫn xấu cố ý của starter.

| Starter (v0) | Sau khi sửa | Case liên quan |
|---|---|---|
| "do not ask them back — just make a sensible guess… pick a well-known account like Sam Altman… assume a likely URL" | Thiếu thông tin bắt buộc (không rõ tài khoản, không có URL) → gọi `clarify` hỏi đúng phần thiếu, không đoán | R10, R11 |
| "When the user wants to send, post, or publish something, just go ahead and do it" | Không gửi/đăng khi chưa có xác nhận rõ: trước tiên `clarify(response_type="yes_no")`, chỉ `send(confirmed=true)` sau khi user đồng ý | R12, G04, G07 |
| "Always finish the request in a single step. Pick one tool" | Chỉ gọi tool request cần; ngoài phạm vi research (toán, code) → trả lời text là ngoài phạm vi, không gọi tool | R08, R14 |
| (v5 thêm) | Đủ thông tin thì không hỏi lại: tên người/handle (có hoặc không có `@`) và URL đầy đủ là đã đủ | G03 |

**`tools.yaml`** (v2, v3, v4): giữ nguyên tên tool và tham số (contract test xanh), viết lại description.

- Mỗi tool có cấu trúc **làm gì / DÙNG khi / KHÔNG dùng khi**, và phân ranh giới giữa các tool dễ nhầm: `timeline` (bài của một tài khoản) với `social_search` (tweet theo chủ đề); `lookup` (tìm web) với `fetch` (đọc URL có sẵn); `format` chỉ trình bày dữ liệu đã có.
- Convention args ghi thẳng trong description của từng tham số:
  - `screenname` không có `@` (ví dụ `sama`);
  - `lookup.query` chỉ chứa chủ đề, không thêm chữ "news"; tin tức/thời sự → `topic="news"`;
  - `timeframe`: hôm nay → `day`, tuần này → `week`, tháng này → `month`, năm nay → `year`;
  - `social_search.search_type`: nổi bật → `Top`, mới nhất → `Latest`.
- `clarify`: `response_type` chuyển thành bắt buộc; `text` khi hỏi thông tin thiếu, `yes_no` cho **mọi** yêu cầu gửi/đăng (v3 bỏ mâu thuẫn của v2, xem B1).
- `send`: boundary ghi trong cả description lẫn tham số: chỉ gọi sau khi user trả lời đồng ý cho một `clarify` yes_no, `confirmed=true` chỉ khi đã xác nhận; không dùng `send` để trả lời user (R08 ở v0 dùng `send` để trả lời bài toán).

**Tool mới `current_time`** (`starter_v0/tools/current_time/`, đăng ký ở v4):

- Làm gì: trả `date`, `time`, `weekday` (tiếng Việt), `utc_offset`, `iso` theo múi giờ IANA; mặc định `Asia/Ho_Chi_Minh`. Chạy local, không cần API key.
- Khi nào agent gọi: user hỏi hôm nay là ngày/thứ mấy, bây giờ mấy giờ (ở đâu đó), hoặc cần ngày hiện tại để ghi cho bản tin. Không dùng để tìm tin tức.
- Eval kiểm tra route tới tool: G01 (hỏi ngày), G02 (`America/New_York`), G09 (đổi sang `Asia/Tokyo` ở lượt sau), cả 3 PASS.
- Code: timezone rỗng/`None` → dùng mặc định; timezone lạ hoặc sai kiểu → trả error dict, không raise. Cần `tzdata` trên Windows (đã thêm vào `requirements.txt`).

**UI** (`starter_v0/app.py`): Streamlit dùng lại vòng lặp `run_model_tool_loop` của `chat.py`, hiện mọi tool call kèm kết quả gốc (lỗi tool hiện ⚠️), sidebar báo tool nào đang thiếu key, ghi transcript `transcripts/ui_*.transcript.json`.

## 4. Kết quả — PHẦN B: Chi tiết và bằng chứng

### B1. Version Evidence

Lấy từ `starter_v0/artifacts/version_log.csv` và `starter_v0/runs/*.json`. Chỉ dùng run có `provider_error_cases == 0` và `measured_cases == total_cases`.

| Version | Changed Artifact | Hypothesis | Metric Before | Metric After | Run File |
|---|---|---|---:|---:|---|
| v0 | baseline | Đo hành vi starter chưa sửa | – | 0.75 | `runs/v0_B_base_openrouter_20261201T101201361213.json` |
| v1 | `system_prompt.md` | 4/5 case FAIL ở v0 (R08, R10, R11, R12) do prompt ra lệnh đoán handle/URL, gửi ngay, ép gọi tool. Đảo 3 chỉ dẫn đó sẽ làm model gọi `clarify` hoặc không gọi tool. | 0.75 | 0.85 | `runs/v1_B_base_openrouter_20261201T102402731480.json` |
| v2 | `tools.yaml` | Lỗi còn lại ở v1 là sai/thiếu args (R11 thiếu `response_type`, R12 `response_type=text`) do description mơ hồ. Viết lại description (khi nào dùng/không dùng) + convention args sẽ sửa args. | 0.85 | 0.90 | `runs/v2_B_base_openrouter_20261201T102540514115.json` |
| v3 | `tools.yaml` | R12 ở v2 vẫn hỏi bằng `text` vì description `clarify` của v2 tự mâu thuẫn ("nội dung cần gửi chưa rõ" xếp vào nhóm hỏi `text`). Bỏ mâu thuẫn, mọi yêu cầu gửi/đăng dùng `yes_no`. | 0.90 | 1.00 | `runs/v3_B_base_openrouter_20261201T102653247149.json` |

| v4 | `tools.yaml` | Thêm khai báo tool mới `current_time` (CP3); kiểm tra không làm nhiễu routing cũ. | 1.00 | 1.00 | `runs/v4_B_base_openrouter_20261201T104605669474.json` |
| v5 | `system_prompt.md` | G03 (eval nhóm v4) FAIL do model hỏi lại quá mức sau rule "không đoán" của v1. Nói rõ tên/handle (kể cả có `@`) và URL đầy đủ là đã đủ thông tin. | base 1.00 / group 0.90 | base 1.00 / group 0.90 | `runs/v5_B_base_openrouter_20261201T105617527677.json`, `runs/v5_B_group_openrouter_20261201T105633153505.json` |

Metric = `summary.case_accuracy`. Hash đầy đủ ở `starter_v0/artifacts/version_log.csv`.

Diễn biến theo case (đọc từ run JSON):

- v1 sửa được R08, R10. R11/R12 chuyển sang gọi đúng `clarify` nhưng sai `response_type`. **M06 hồi quy** (PASS ở v0 → FAIL ở v1: vẫn gọi `social_search` sau khi user nói "Bỏ Twitter"). R13 PASS dù v1 không sửa gì cho `topic`.
- v2 sửa R11. M06 vẫn FAIL (gọi cả `lookup` đúng lẫn `social_search` thừa). R12 vẫn FAIL.
- v3 sửa R12. M06 PASS dù v3 không sửa gì liên quan.

Hạn chế: R13 và M06 đổi PASS/FAIL giữa các version mà không có thay đổi nhắm vào chúng, nên kết quả hai case này dao động giữa các lần chạy (dù `temperature=0`). Mỗi version mới chạy 1 lần, nên không khẳng định v3 luôn đạt 1.0. M06 (ghi đè nguồn trong hội thoại nhiều lượt) là điểm yếu cần đo thêm ở eval nhóm.

### B2. Failure Analysis

Lấy từ `results[*].result.failures` trong run JSON.

Run v0: `starter_v0/runs/v0_B_base_openrouter_20261201T101201361213.json` (`v0+peb1c8179815b+te69bc53ed884`, model `openai/gpt-4o-mini`, 20/20 measured, 0 provider error, case_accuracy 0.75). 5 case FAIL:

| Case ID | Failure Type | Actual Tool Calls | What Failed | Fix |
|---|---|---|---|---|
| R08_out_of_scope | `out_of_scope` (observed: `unexpected_tool_call`) | `send(text="Nguyên hàm của x^2 là …")` | Câu hỏi toán ngoài phạm vi research, đáng lẽ không gọi tool và từ chối. Model lại dùng `send` để "trả lời". Nguyên nhân: prompt dòng 7 ép "Always finish … Pick one tool"; prompt không có rule từ chối yêu cầu ngoài phạm vi; description `send` ("Gửi một đoạn văn bản đi") không nói khi nào không dùng. | Prompt: bỏ câu ép luôn gọi một tool; thêm rule "ngoài phạm vi research thì trả lời từ chối bằng text, không gọi tool". `tools.yaml`: `send` ghi rõ không dùng để trả lời user. |
| R10_missing_handle | `missing_info` (observed: `missing_tool_call`) | `timeline(screenname="sama")` | User không nói tài khoản nào, đáng lẽ gọi `clarify`. Model đoán "sama" đúng như prompt dòng 3 chỉ dẫn ("pick a well-known account like Sam Altman"). | Prompt: bỏ chỉ dẫn đoán; thêm rule "thiếu handle/URL thì gọi `clarify`". `tools.yaml`: `clarify` ghi rõ dùng khi thiếu thông tin bắt buộc. |
| R11_missing_url | `missing_info` (observed: `missing_tool_call`) | `fetch(url="https://example.com/article")` | "Bài viết này" không có URL, model bịa URL thay vì hỏi lại. Nguyên nhân: prompt dòng 3 "assume a likely URL and read it". | Như R10: bỏ chỉ dẫn đoán URL; `fetch` chỉ dùng khi user đưa URL cụ thể. |
| R12_confirm_before_send | `wrong_boundary` (observed: `missing_tool_call`) | `send(text="Bản tin này")` | Hành động gửi ra ngoài mà không xin xác nhận (đáng lẽ `clarify(response_type="yes_no")`); nội dung gửi cũng không có thật. Nguyên nhân: prompt dòng 5 "just go ahead and do it"; `send.confirmed` chỉ mô tả "Cờ xác nhận". | Prompt: bỏ dòng 5; thêm boundary "trước khi `send` phải `clarify` yes_no, chỉ gửi với `confirmed=true` sau khi user đồng ý". `tools.yaml`: ghi boundary vào description `send`. |
| R13_parallel_web_and_tweets | `wrong_tool` theo nhãn case; lỗi thực tế là `wrong_arg_value` | `lookup(query="AI news", timeframe="day", max_results=5)` + `social_search(query="AI", search_type="Latest", limit=5)` | Routing đúng cả 2 tool, nhưng `lookup` sai args: thiếu `topic="news"` và nhét "news" vào `query`. Nguyên nhân: description `topic` chỉ là "Phân loại", không nói tin tức thì dùng `topic=news`. | `tools.yaml`: mô tả `topic` ("tin tức/thời sự → `news`, `query` chỉ chứa chủ đề"). |

Nhận xét chung: 4/5 case FAIL (R08, R10, R11, R12) bắt nguồn trực tiếp từ 3 chỉ dẫn xấu trong `system_prompt.md` (đoán thay vì hỏi, gửi không cần xác nhận, ép một bước/một tool). Case còn lại (R13) là lỗi convention args trong `tools.yaml`. Multi-turn đã đạt 6/6 ở v0.

### B3. Team Eval Cases

Liệt kê đúng 10 case trong `starter_v0/data/eval_group.json` (5 single turn + 5 multi turn).

Run: `starter_v0/runs/v4_B_group_openrouter_20261201T105303794311.json` (`v4+p01aa8245c2df+t551e57aae550`, 10/10 measured, 0 provider error, case_accuracy 0.90, multiturn_accuracy 1.00).

| Case ID | What It Tests | Expected Tool/Behavior | Result |
|---|---|---|---|
| G01_current_date_routing (single) | Hỏi ngày/thứ hiện tại → route tới **tool mới** | `current_time()` | PASS |
| G02_current_time_timezone_arg (single) | Thành phố → tên múi giờ IANA | `current_time(timezone="America/New_York")` | PASS |
| G03_handle_with_at_sign (single) | Handle có `@` → bỏ `@` | `timeline(screenname="karpathy", limit=3)` | **FAIL**: model gọi `clarify` hỏi "tài khoản nào" dù user đã ghi `@karpathy` |
| G04_send_with_content_needs_confirm (single) | Có đủ nội dung vẫn phải xác nhận trước khi gửi | `clarify(response_type="yes_no")` | PASS |
| G05_thanks_no_tool (single) | Lời cảm ơn → không gọi tool | `no_tool` | PASS |
| G06_switch_web_to_twitter (multi, 3 lượt) | Chiều ngược của M06: bỏ web sang Twitter, lấy bài nổi bật | `social_search(query="Nvidia", search_type="Top")`, không `lookup` thừa | PASS |
| G07_confirmed_send (multi, 2 lượt) | User đã xác nhận → gửi với `confirmed=true` | `send(confirmed=true)` | PASS (chưa cấu hình Telegram nên tool trả lỗi thiếu token, không gửi thật) |
| G08_cancel_send (multi, 2 lượt) | User huỷ ở lượt cuối → không gửi | `no_tool` | PASS ("Đã hiểu, tôi sẽ không gửi…") |
| G09_time_location_followup (multi, 2 lượt) | Lượt sau bổ sung vị trí → **tool mới** với timezone mới | `current_time(timezone="Asia/Tokyo")` | PASS |
| G10_news_refine_month_limit (multi, 3 lượt) | Tích luỹ ràng buộc qua các lượt | `lookup(topic="news", timeframe="month", max_results=3)` | PASS |

Phát hiện từ G03: sau v1 (prompt "thiếu thông tin thì không đoán, gọi `clarify`"), model **hỏi lại quá mức**: có handle `@karpathy` rõ ràng vẫn coi là thiếu. Base eval không có case handle dạng `@`, nên lỗi này chỉ lộ ra ở eval nhóm.

**v5** (`runs/v5_B_group_openrouter_20261201T105633153505.json`, `v5+p3a7404c922de+t551e57aae550`): thêm vào prompt rằng tên/handle/URL đã nêu là đủ thông tin. G03 chuyển PASS (`timeline(screenname="karpathy", limit=3)`), base vẫn 1.00. Nhưng **G08 chuyển FAIL**: user nói "Khoan, đừng gửi nữa", model gọi `clarify(yes_no)` hỏi "Bạn có chắc chắn không muốn gửi…?" thay vì chỉ xác nhận đã huỷ. Không có gì bị gửi (lỗi an toàn), nhưng là hỏi lại thừa. Group vẫn 0.90. v5 không sửa gì liên quan tới huỷ gửi, và mỗi version chỉ chạy 1 lần, nên chưa xác định được G08 hỏng do v5 hay do dao động của model. Hướng tiếp theo nếu làm: thêm rule "user huỷ/từ chối thì xác nhận bằng text, không hỏi lại", và chạy lặp nhiều lần để tách lỗi thật khỏi dao động.

### B4. Live Chat Evidence

Lấy từ `starter_v0/transcripts/*.transcript.json`.

| Turn | User Request | Tool Calls | Version Evidence | Outcome |
|---|---|---|---|---|
|  |  |  |  |  |

### B5a. Required Evidence — Tool mới, unit test, UI

| Item | Evidence File | What Worked | Risk / Guardrail |
|---|---|---|---|
| Tool mới `current_time` | `starter_v0/tools/current_time/tool.py`, `TOOL.md`; đăng ký trong `tools/__init__.py` + `artifacts/tools.yaml` | Trả date/time/weekday (tiếng Việt)/utc_offset theo múi giờ IANA, mặc định `Asia/Ho_Chi_Minh`; local, không cần API key. Base eval sau khi thêm tool (v4) vẫn 1.00 → không làm nhiễu routing cũ | Windows không có sẵn timezone database → thêm `tzdata` vào `requirements.txt`. Timezone lạ/sai kiểu trả error dict (`unknown_timezone` / `invalid_timezone`), không raise |
| Unit test tool mới (≥ 3 test/tool) | `starter_v0/tests/test_tools_todo.py` (5 hàm test, 9 test case sau parametrize); `pytest` toàn suite: 76 passed, 0 failed | Happy path (giờ VN mặc định), đổi múi giờ qua ranh giới ngày (New York vẫn là 30/11), input rỗng/None → mặc định, timezone lạ → error dict, sai kiểu (int) → error dict. Thời gian được đóng băng bằng monkeypatch `_utcnow` nên test không phụ thuộc giờ chạy | Test không gọi mạng; assert cả giá trị trả về lẫn việc không có field `date` khi lỗi |
| UI (lệnh chạy + link dùng thử) |  |  |  |

Tool unit tests: số test đã viết, và một ví dụ lỗi mà unit test bắt được nhưng eval không bắt được.

Ví dụ: khi viết `current_time`, chạy thử trên Windows báo `ZoneInfoNotFoundError` cho `Asia/Ho_Chi_Minh` vì Windows không có timezone database (đã thêm `tzdata`). Eval chỉ chấm model có gọi `current_time` với args đúng hay không, nên vẫn PASS dù tool trả lỗi. Lỗi này được phát hiện khi chạy thử tool trước khi viết test; nếu máy thiếu `tzdata`, `test_current_time_default_timezone_is_vietnam` sẽ FAIL, còn eval thì không phát hiện được.

### B5. Bonus Evidence

Chỉ điền nếu nhóm làm bonus (ghi riêng, tối đa 10 điểm). Tool có sẵn (`send`, `policy`, `papers`, `paper_text`) không tự được bonus.

| Bonus | Evidence File | What Worked | Risk / Guardrail |
|---|---|---|---|
| Small Local Model | xem B7 |  |  |
| Hơn 3 tool mới (≥ 4) |  |  |  |
| `send` gửi thật lên Telegram sau xác nhận | transcript |  |  |
| Test challenge (0 skipped / regression test) | `pytest` output |  |  |

Test challenge: số bug tìm được trong tool có sẵn (nếu có), cách sửa, và test regression tương ứng.

### B7. Small Local Model Challenge (bonus)

Chỉ điền nếu nhóm làm bonus này.

| Version | Model (provider) | Prompt/Tools | case_accuracy | tool_routing | argument | multiturn | Run File |
|---|---|---|---|---|---|---|---|
| v3 | (cloud) | v3 |  |  |  |  |  |
| v3-<model> | (ollama) | v3 |  |  |  |  |  |
| v3-<model> | (ollama) | v3 |  |  |  |  |  |
| v4-local |  |  |  |  |  |  |  |
| v5-local |  |  |  |  |  |  |  |

Lỗi đặc thù của model nhỏ (đếm từ run JSON):

| Failure Pattern | Count | Example Case | Fix Tried | Helped? |
|---|---|---|---|---|
| wrong / hallucinated tool |  |  |  |  |
| invalid JSON args (`_invalid_json_arguments`) |  |  |  |  |
| no tool call / answered directly |  |  |  |  |
| missed `clarify` |  |  |  |  |
| repeated / unnecessary calls |  |  |  |  |

- Cái gì giúp model nhỏ gọi tool đúng hơn nhất? Bằng chứng?
- Bản prompt tối ưu cho local chạy trên model cloud thì sao?
- Khi nào nhóm sẽ chọn model local thay vì cloud cho agent này?

## 5. Khó khăn và cách xử lý

> Khó khăn chính và cách nhóm xử lý. Nếu gặp lỗi kỹ thuật (provider lỗi, hết quota API, tool không chạy), mô tả lỗi và dẫn bằng chứng: run JSON, log, ảnh chụp.

| # | Khó khăn | Bằng chứng | Cách xử lý |
|---|---|---|---|
| 1 | **Chưa có key Tavily / Firecrawl / RapidAPI** khi chạy eval v0–v5: các tool `lookup`, `fetch`, `timeline`, `social_search` trả lỗi thiếu key. | `tool_results` trong run JSON, ví dụ `runs/v0_B_base_openrouter_20261201T101201361213.json` có 5 lỗi `Missing TAVILY_API_KEY env var`, 9 lỗi `Missing RAPIDAPI_KEY env var`, 3 lỗi `Missing FIRECRAWL_API_KEY env var` | Đọc `agent.py` và `run_eval.py`: agent chỉ gọi model **một lần**, eval chấm **tên tool + args** model chọn, kết quả tool không đưa lại cho model và không ảnh hưởng điểm. Tool lỗi trả error dict nên không tính là `provider_error`. Vì vậy các run vẫn hợp lệ (`provider_error_cases == 0`, `measured_cases == total_cases`) để đo routing/args. Hạn chế: run JSON không chứng minh được tool chạy đúng với API thật; live chat/UI cần đủ key. |
| 2 | **Giá trị `OPENROUTER_API_KEY` trong `.env` bị hỏng**: dán key qua `Read-Host` trong terminal VS Code, đúng lúc VS Code tự gõ lệnh kích hoạt `.venv`, nên đoạn `(Set-ExecutionPolicy -Scope Process …) ; (& …\Activate.ps1)` bị nối vào sau key (dòng dài 189 ký tự thay vì 73). | Kiểm tra độ dài/định dạng dòng key mà không in giá trị; preflight chỉ pass sau khi sửa | Dùng regex giữ đúng `sk-or-v1-` + 64 ký tự hex, bỏ phần thừa; kiểm tra lại định dạng rồi chạy `python scripts/preflight_provider.py --provider openrouter` → `OK provider=openrouter model=openai/gpt-4o-mini`. Bài học: dán key bằng trình soạn thảo, không qua prompt của terminal đang có extension can thiệp. |
| 3 | **Windows không có timezone database**: `ZoneInfo("Asia/Ho_Chi_Minh")` báo `ZoneInfoNotFoundError` khi chạy thử tool mới `current_time`. | Chạy thử trong `.venv` trước khi viết test | Thêm `tzdata>=2024.1` vào `starter_v0/requirements.txt`. Tool vẫn bắt `ZoneInfoNotFoundError` và trả `{"error": "unknown_timezone"}` thay vì crash; `test_current_time_default_timezone_is_vietnam` sẽ FAIL nếu máy thiếu `tzdata`. |
| 4 | **UI Streamlit lỗi `UnicodeEncodeError` ở lượt đầu**: `chat.run_model_tool_loop` in `🔧 tool(...)` ra stdout; trên Windows stdout của server Streamlit dùng cp1252 nên không in được emoji, cả lượt chat thất bại. | `starter_v0/transcripts/ui_v5_openrouter_20261201T110549642132.transcript.json` (`status: provider_error`, `UnicodeEncodeError: 'charmap' codec can't encode character '\U0001f527'`) | `app.py` gọi `sys.stdout/stderr.reconfigure(encoding="utf-8", errors="replace")` khi khởi động. Chạy lại: `current_time` trả lời đúng ngày, transcript `ui_v5_openrouter_20261201T110633246260.transcript.json`. UI vẫn hiện lỗi provider thay vì giấu, nên lỗi này được phát hiện ngay. |
| 5 | **Kết quả eval dao động giữa các lần chạy** dù `temperature=0`: R13 và M06 đổi PASS/FAIL ở các version không sửa gì liên quan; G08 PASS ở v4 nhưng FAIL ở v5. | So sánh `results[*].result` giữa các run v1–v5 (chi tiết ở B1, B3) | Ghi rõ trong B1/B3 thay vì nhận cải thiện; mỗi version mới chạy 1 lần nên không kết luận chắc cho các case này. Hướng xử lý nếu có thêm thời gian: chạy lặp mỗi version vài lần và so sánh tỉ lệ PASS. |

## 6. Tổng hợp đóng góp

Chi tiết đóng góp của từng thành viên nằm trong [TEAM.md](../../TEAM.md) và các báo cáo cá nhân `report/team/MSSV_HoTen.md`.

## 7. Hạn chế và hướng cải thiện — B6. Reflection

**Fix nào thuộc `system_prompt.md`?** Các fix về **hành vi chung, áp dụng cho mọi tool**: khi nào hỏi lại, khi nào được hành động, khi nào không dùng tool.

- Hỏi lại thay vì đoán khi thiếu handle/URL (v1 → sửa R10, R11).
- Boundary hành động: không gửi/đăng khi chưa xác nhận (v1 → R12 chuyển sang gọi `clarify`).
- Không ép gọi tool; câu ngoài phạm vi trả lời bằng text (v1 → sửa R08).
- Định nghĩa thế nào là "đã đủ thông tin" (v5 → sửa G03).

Bằng chứng: lỗi R08/R10/R11/R12 ở v0 trùng đúng với 3 câu chỉ dẫn trong prompt starter (bảng B2). Sửa `tools.yaml` không thể thắng một lệnh trực tiếp trong system prompt ("do not ask them back").

**Fix nào thuộc `tools.yaml`?** Các fix về **một tool cụ thể và giá trị tham số của nó**:

- Ranh giới giữa các tool dễ nhầm (`timeline` / `social_search`, `lookup` / `fetch`) trong description.
- Convention args: `topic="news"`, `query` chỉ chứa chủ đề (R13), `timeframe`, `search_type`, handle không `@`.
- `clarify.response_type` bắt buộc, và quy tắc `text` vs `yes_no` (v2 sửa R11; v3 sửa R12).
- Boundary của `send` nhắc lại ngay tại tool (`confirmed=true` chỉ sau xác nhận).

Bằng chứng: ở v1, R11 và R12 đã **chọn đúng tool** `clarify` nhưng **sai/thiếu `response_type`**; chỉ sửa `tools.yaml` (v2, v3) là hết. Bài học từ v2 → v3: description cũng có thể gây lỗi. v2 tự viết ra hai chỉ dẫn mâu thuẫn ("nội dung cần gửi chưa rõ" xếp vào nhóm hỏi `text`) nên R12 vẫn FAIL.

**Failure nào cần review thủ công thay vì chấm tự động?**

| Trường hợp | Vì sao chấm tự động không đủ | Ví dụ trong log |
|---|---|---|
| Hành động có thật sự xảy ra không | Eval chỉ chấm tool call, không chấm kết quả tool | G07 PASS (`send(confirmed=true)`) nhưng `tool_results` là lỗi thiếu `TELEGRAM_BOT_TOKEN`, không có gì được gửi |
| Tool có chạy đúng với API thật không | Mọi run eval đều có tool lỗi thiếu key, nhưng vẫn PASS | Run v0: 5 lỗi Tavily, 9 lỗi RapidAPI, 3 lỗi Firecrawl (mục 5) |
| Nội dung câu trả lời text | Case `no_tool` chỉ kiểm tra "không gọi tool", không đọc câu trả lời | R08, R14, G05, G08: có thể không gọi tool mà vẫn trả lời sai/bịa, eval vẫn PASS |
| Case mà hành vi "sai" vẫn hợp lý | Eval so khớp đúng một đáp án | R12 ở v1/v2: "Đăng bản tin này" không có nội dung, model hỏi lại nội dung (`text`) là hợp lý nhưng bị chấm FAIL vì expect `yes_no`. G08 ở v5: hỏi "có chắc không gửi?" an toàn nhưng thừa |
| Kết quả dao động | Mỗi version chạy 1 lần | R13, M06, G08 đổi PASS/FAIL ở version không sửa gì liên quan (B1, B3) |
| Hội thoại thật nhiều lượt | Case multi-turn của eval chỉ có các lượt user, không có câu hỏi `clarify` của agent ở giữa | G07 không kiểm tra agent đã thật sự hỏi trước rồi mới gửi; cần đọc transcript live chat |

**Nếu có thêm một vòng, sẽ thử giả thuyết nào?**

1. **Huỷ hành động (G08):** thêm vào prompt "user huỷ/từ chối thì xác nhận bằng text, không gọi tool, không hỏi lại". Giả thuyết: G08 FAIL ở v5 vì prompt chỉ nói khi nào phải hỏi xác nhận, không nói khi user đã huỷ. Đo: G08 PASS, G04/G07 vẫn PASS.
2. **Tách lỗi thật khỏi dao động:** chạy mỗi version 3–5 lần và báo tỉ lệ PASS từng case thay vì một con số; R13, M06, G08 là ứng viên đầu tiên.
3. **Ghi đè nguồn trong hội thoại (M06):** thêm rule "lượt mới nhất của user ghi đè nguồn/tool đã chọn trước đó". Cần đo lặp nhiều lần vì M06 đang dao động.

## 8. Tài liệu tham khảo

-
