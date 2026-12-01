# Báo cáo cá nhân — DoQuangVinh-2A202604122

## 1. Thông tin thành viên

- Họ tên: Đỗ Quang Vinh
- MSSV: 2A202604122
- Email:

## 2. Phần việc phụ trách

Làm cá nhân (nhóm 1 thành viên), phụ trách toàn bộ lab: setup và baseline (CP1), tối ưu prompt/tool declaration (CP2), tool mới và unit test (CP3), eval nhóm (CP4), UI và báo cáo (CP5).

## 3. Đóng góp cụ thể

| Phần | Kết quả | File |
|---|---|---|
| Setup + baseline v0 | Preflight OpenRouter pass; run v0 hợp lệ, case_accuracy 0.75; phân tích 5 case FAIL | `starter_v0/runs/v0_B_base_openrouter_20261201T101201361213.json`, bảng B2 |
| Tối ưu v1–v5 | v1 `system_prompt.md` (bỏ 3 chỉ dẫn xấu), v2–v3 `tools.yaml` (description + convention args, sửa mâu thuẫn `clarify`), v4 thêm tool mới, v5 `system_prompt.md` (hết hỏi lại thừa ở G03). Base 0.75 → 1.00 | `starter_v0/artifacts/version_log.csv`, `starter_v0/runs/v*_B_base_*.json`, bảng B1 |
| Tool mới `current_time` | Ngày/giờ/thứ theo múi giờ IANA, trả error dict khi input xấu; 5 hàm unit test (9 test case); thêm `tzdata` cho Windows | `starter_v0/tools/current_time/`, `starter_v0/tests/test_tools_todo.py`, bảng B5a |
| Eval nhóm | 10 case (5 single + 5 multi), 3 case route tới `current_time`; group 0.90 ở v4 và v5 | `starter_v0/data/eval_group.json`, `starter_v0/runs/v*_B_group_*.json`, bảng B3 |
| UI + báo cáo | Streamlit `app.py` hiện tool call và lỗi tool; Phần A, poster, mục 3, mục 5 của báo cáo nhóm | `starter_v0/app.py`, `report/team/group_report.md`, `report/team/poster.html` |

## 4. Bằng chứng

- File/commit/PR: commit `def15d5` trên nhánh `main` (repo `K5-L3B-DAY03-DoQuangVinh-2A202604122-ResearchAgentToolEval`); các file liệt kê ở mục 3.
- AI/công cụ đã dùng và cách tự kiểm tra kết quả:
  - **Claude Code (Claude Opus 5.5)**, dùng xuyên suốt lab. Claude đã: viết code (`tools/current_time/`, unit test, `app.py`), viết lại `system_prompt.md` và `tools.yaml` cho từng version, chạy eval/pytest, đọc run JSON để phân tích lỗi, soạn các bảng B1, B2, B3, B5a, mục 3, mục 5, Phần A và poster của báo cáo nhóm. Commit có dòng `Co-Authored-By: Claude`.
  - Phần mình làm: _(tự ghi: chọn hướng nào, quyết định gì, sửa/bác bỏ gì trong đề xuất của Claude)_
  - Kiểm tra tự động đã chạy: `pytest` (76 passed, 0 failed), `tests/test_tool_contract.py` xanh sau mỗi lần sửa `tools.yaml`, mọi run dùng làm bằng chứng có `provider_error_cases == 0` và `measured_cases == total_cases`, quét run/transcript không chứa API key trước khi commit.
  - Cách mình tự kiểm tra: _(tự ghi: đã tự đọc lại file nào, đối chiếu run JSON nào, tự chạy lại lệnh nào, thử UI ra sao)_

## 5. Tự đánh giá

_(Phần này tự viết — RULES cấm dùng AI viết phần tự đánh giá.)_
