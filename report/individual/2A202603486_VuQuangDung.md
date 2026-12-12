# Báo cáo cá nhân · Day26 Release gate — VuQuangDung-2A202603486

> Số liệu và trace id từ eval **có gửi Langfuse JP** (MSSV `2A202603486`). Host: `https://jp.cloud.langfuse.com`. Ảnh PR/Actions đã commit. Ảnh UI Langfuse (đăng nhập) chưa có.

## 1. Thông tin

- Họ tên: Vu Quang Dung
- MSSV (trùng `student.yaml`): 2A202603486
- Email: (không ghi)
- Link repository: https://github.com/qdung2003/K5-Track2-DAY26-VuQuangDung-2A202603486-LLMOps-AgentOps-Release-Observability
- Dataset version: `ds-d653be3efc` (main, 20 ticket); peak `ds-17e3bcba3c`
- Hệ điều hành / Python: Windows 11 / Python 3.13.15
- Ticket và lỗi CP5 chọn theo hash MSSV nên mỗi người một bộ; mock LLM deterministic nên coach chạy lại `submission/reports/` ra cùng số.

## 2. CP1 — Trace agent ADK

- Code TODO 2–7 đã điền trong `src/part1_adk_tracing.py`.
- Host EU/US: 401; JP `https://jp.cloud.langfuse.com`: 200. Đã đặt `LANGFUSE_BASE_URL` sang JP. Log: `submission/evidence/cp1-credentials-check-20261212.txt`.
- CP1 chạy thành công sau khi đổi host JP. Example 1 in tool greeting; Example 2/3 chạy pipeline; Example 4 `trace_id` **`3a853dab75b65810ed9097745d6f1018`** (score `user-feedback` = 1).
- Ảnh Example 1/2/3/4 trên Langfuse UI: chưa có (cần đăng nhập JP rồi chụp; không lộ key). Trace đã gửi; Example 4 id `3a853dab75b65810ed9097745d6f1018`.
- Vì sao Example 2 phải dùng `run_async()`: `propagate_attributes` gắn tên/tag/metadata qua OpenTelemetry context của task hiện tại. `runner.run()` chạy vòng lặp đồng bộ, cắt đứt context OTel nên attributes không vào span; `run_async()` giữ context xuyên suốt `async for`.

## 3. CP2 — Release unit và baseline

- Digest của v1: `sha256:417e8368e80dc27a`
- Trường trong digest: `model`, `params`, `prompt`, `tools` (quyết định hành vi). Ngoài digest: `name`, `description`, `commit_message` (chỉ mô tả).
- Metric baseline v1 (`submission/reports/eval-v1-baseline.json`, run `eval-main-90f548b8`, `traced=true`):
  - score 80.0% | category 95.0% | **priority 65.0%** | escalate 80.0%
  - json_valid 100% | tool_err 0% | p95 1062 ms | cost/item $0.000064
- Field yếu nhất: **priority** (65%). Hai ticket minh họa:
  - T003: output `priority` P3 (đúng category giao_tre). trace `ba8d588b8b2a8c17473ea380be1b95c4`
  - T014: output category `khac`, priority P3. trace `824c4afefedcac60f43dff90258deb62`
- Sửa `v1.yaml` sau khi đăng ký: `eval --label production` so digest file với registry và **dừng** — version bất biến; phải tạo bundle mới (v2).

## 4. CP3 — Eval gate

- Lần INCONCLUSIVE: `gate` baseline đầy đủ vs `eval --bundle v1.yaml --limit 10`. Kết quả INCONCLUSIVE vì `candidate n=10 < min_samples=15`. Log: `submission/evidence/cp3-gate-inconclusive.txt`.
- Lần scratch: `scratch/v1-temp.yaml` (temperature 0.9). Score 68.3% vs baseline 80.0% → FAIL, check `score_drop` 0.1167 ≰ 0.02. Log: `submission/evidence/cp3-gate-scratch.txt`.
- INCONCLUSIVE khác FAIL: chưa đủ mẫu/coverage/metric để kết luận; FAIL là đủ bằng chứng nhưng check hỏng. Coi INCONCLUSIVE là PASS sẽ đẩy bản chưa đo đủ lên production.
- `score_drop` so baseline: bắt regression “vẫn còn khá nhưng kém hơn production” (v1 80% vẫn “tốt” tuyệt đối nhưng drop 11.7 điểm phải FAIL).

## 5. CP4 — Candidate và phát hành

- `v2.yaml`: thêm luật P1/P2/P3 (dòng `P1: ...` đủ dài), luật escalate (`escalate ... khi ...`), từ `Ví dụ`. Nhắm **priority** (và luôn hóa escalate). Không đổi `logix-mini`.
- Metric v1 → v2:

| Metric | v1 | v2 |
|---|---|---|
| score | 80.0% | 95.0% |
| category / priority / escalate | 95 / **65** / 80 | 100 / **90** / 95 |
| p95 latency | 1062 ms | 1098 ms (tỉ lệ 1.0335 ≤ 1.3) |
| cost / item | $0.000064 | $0.000078 (tỉ lệ 1.2188 ≤ 2.0) |

- Đánh đổi: prompt dài hơn → cost +22%, p95 +3.4%, vẫn trong policy.
- `paused`: `rel-5b51aff4dd`, judge-timeout 0.3, coverage 60% < 0.9, production vẫn v1.
- `promoted`: `rel-4ff139f05f`, PASS, production v2.
- PR #1 đã **Merged**; check `eval-gate` xanh. Ảnh: `submission/evidence/cp4-pr-green.png`, `cp4-pr-checks.png`, `cp4-actions-green.png`. Run: https://github.com/qdung2003/K5-Track2-DAY26-VuQuangDung-2A202603486-LLMOps-AgentOps-Release-Observability/actions/runs/48956935253
- So cùng ticket T003: v1 trace `ba8d588b8b2a8c17473ea380be1b95c4` (priority sai P3) vs v2 run `eval-main-265ada44` trace `e0ef2feece3231c5f3a643ef95cd7378` (priority đúng). T014: v1 `824c4afefedcac60f43dff90258deb62` vs v2 `beb75387c59cdb87293339a99b28474f`.

## 6. CP5 — Báo cáo sự cố hotfix

- **Timeline** (UTC 2026-12-12):
  - `make-fault` → `v3-hotfix.yaml` digest `sha256:7ccd979ef2908ccd`, message “Tăng độ sáng tạo cho phần summary gửi khách”
  - 09:09:01 `rel-adc29b87b9` FAIL **blocked**, production v2
  - 09:09:01 `rel-9b252cfc65` FAIL **override-promoted** ticket INC-2601, production v3
  - eval production sau override: score 68.3%, json_valid 90%
  - 09:09:02 `rel-0a91052802` **rolled-back** → production v2
- **Thay đổi:** `params.temperature` 0.2 → 1.3 (các trường pinned khác không đổi).
- **Nguyên nhân gốc:** temperature 1.3 làm tăng xác suất JSON hỏng (`p_invalid` tăng khi temp > 1.0) và giảm accuracy. Check hỏng: `json_valid_rate` 0.90 < 0.95; `score_drop` 0.2667 > 0.02. Eval traced `eval-main-95be0a32`: **T011** trace `df5c6defca04fe26e73365d040b581d0`, **T026** trace `c1fd9e7f2741d97b653807624e18fda2` (`json_valid=false`, output `priority": P2"` thiếu dấu ngoặc).
- **Nếu policy chỉ có ngưỡng tuyệt đối:** `json_valid_rate` 0.90 vẫn bị bắt (0.90 < 0.95). Nhưng nếu chỉ nhìn “score ≥ 0.6” thì 68.3% có thể lọt; `score_drop` so baseline mới bắt regression 95% → 68%.
- **Override:** `emergency-promotion-v1`, reason Sales ép lên đêm, ticket INC-2601. Nên: tên override trong allowlist, bắt buộc reason+ticket, ghi audit, time-box, bắt buộc rollback plan.
- **Rollback:** `rollback --to-version 2 --ticket INC-2601`. Chỉ dời nhãn production, không deploy lại code; vài giây vs rebuild.
- **Phòng ngừa:** cấm merge khi CI `eval-gate` đỏ; override cần 2 người; cảnh báo khi digest production ≠ file đã review.
- PR #2 **Open, không merge**. Check `gate` đỏ. Ảnh: `submission/evidence/cp5-pr-red.png`, `cp5-pr-checks.png`, `cp5-actions-red.png`. Run: https://github.com/qdung2003/K5-Track2-DAY26-VuQuangDung-2A202603486-LLMOps-AgentOps-Release-Observability/actions/runs/48956935954

## 7. Bonus

- B1 — Canary: `tests/test_my_canary.py` kiểm tra (1) đổi % giữa chừng không đổi cohort session đang mở, (2) nhiều lượt không bốc thăm lại, (3) abort drain canary, session mới về stable. Hash ổn định theo session_id vẫn chưa đủ nếu mỗi lượt so `bucket < percent_hiện_tại`: tăng 5%→25% sẽ kéo session cũ sang canary giữa hội thoại.
- B2 — Drift: PSI = 0.7720 → `drift`. Peak lệch mạnh `hang_hong` 30%→5%, `giao_tre` 40%→57.5%. Eval v2 trên peak: score 83.3%, json_valid 90% (main: 95% / 100%) dù bundle không đổi. Cảnh báo: PSI > 0.2 = drift, 0.1–0.2 = watch; không alert chỉ vì score tụt nếu PSI cũng tăng.

## 8. Khó khăn và cách xử lý

- Langfuse EU/US 401; JP 200. Eval baseline/v2/v3/peak đã gửi trace (`traced=true`).
- Gemini generate timeout 30s: `504`; CP1 chạy xong trên JP.
- `pytest` Windows `PermissionError` `%TEMP%\pytest-of-LAPTOP`; `TMPDIR=.tmp` thì 12 test pass.
- Ảnh PR/Actions đã lưu. Ảnh Langfuse UI chưa có (cần đăng nhập).

## 9. Tự đánh giá

- C1: CP1 xong; Example 4 `3a853dab75b65810ed9097745d6f1018`; thiếu PNG Langfuse đã đăng nhập.
- C2–C5: report traced + audit; PNG PR/Actions xanh/đỏ đã có.
- C6: repo/MSSV đúng; JSON/audit/report đã push `main`. Còn nộp link LMS và (nếu muốn đủ C1) ảnh Langfuse.
- Bonus B1+B2: đã cài và chạy.
- Học được: gate phải tách thiếu bằng chứng (INCONCLUSIVE) khỏi FAIL; rollback = dời nhãn trên digest bất biến.

## 10. Tài liệu tham khảo

- CHECKPOINTS.md, RUBRIC.md, docstring `bundle.py` / `gate.py` / `release.py` / `mock_llm.py`
- Langfuse cookbook Google ADK (link trong `part1_adk_tracing.py`)
- Trợ lý Claude: gợi ý cài TODO và chạy CLI
