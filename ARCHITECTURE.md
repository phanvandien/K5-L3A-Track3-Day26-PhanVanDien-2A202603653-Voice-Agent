# Voice Agent Architecture Record

Team cập nhật tài liệu này cùng source. Ghi quyết định kiểm chứng được (số liệu, file, lệnh),
không ghi API key. `voice-agent submission-check` fail nếu còn chữ `TODO`.

> 👀 Xem bài mẫu đã điền đầy đủ, có sơ đồ và biểu đồ: [`ARCHITECTURE.example.md`](docs/examples/ARCHITECTURE.example.md)

## 1. System overview

```text
Mic ─► WebRTC ─► Silero VAD ─► STT (gpt-4o-transcribe) ─► LLM (gpt-4.1-mini) ◄──► search_knowledge
                                                            │                       │
                                                            │              knowledge/faq.md (21 mục)
Loa ◄── WebRTC ◄──────────────── TTS (OpenAI, giọng marin) ◄┘
                                     └─► logs/transcript-<session>.jsonl (chỉ text, không audio)
```

Trình duyệt mở `http://localhost:7860/client`, gửi âm thanh qua SmallWebRTC vào pipeline Pipecat
(`src/voice_agent/bot.py`). VAD quyết định khi nào người dùng nói xong, STT chuyển thành chữ,
LLM gọi tool `search_knowledge` (`src/voice_agent/tools.py`) để tra knowledge base rồi trả lời
ngắn, TTS đọc câu trả lời. Mỗi lượt user/assistant được ghi vào JSONL bởi `TranscriptLogger`.

**Domain:** Quy chế học vụ đại học, dựa trên Quy chế đào tạo trình độ đại học ban hành kèm
Thông tư 08/2021/TT-BGDĐT của Bộ GD&ĐT.
**Người dùng mục tiêu:** sinh viên đại học cần tra nhanh quy định học vụ bằng giọng nói.
**Phạm vi được trả lời:** tín chỉ, thang điểm và quy đổi, điểm trung bình và xếp loại, xếp hạng
năm đào tạo, đăng ký và rút học phần, học lại, học cải thiện, vắng thi, phúc khảo, cảnh báo học
tập, buộc thôi học, thời gian học tối đa, tạm dừng học, học hai chương trình, chuyển ngành,
điều kiện và xếp loại tốt nghiệp. **Ngoài phạm vi:** học phí, ký túc xá, lịch học cụ thể, quy
định riêng của từng trường không có trong tài liệu, và mọi chủ đề không liên quan học vụ.

## 2. Thành phần và cấu hình chốt

| Thành phần | Provider / model | Tham số chính | Lý do chọn |
| --- | --- | --- | --- |
| STT | OpenAI `gpt-4o-transcribe` | `STT_PROVIDER=openai`, `AGENT_LANGUAGE=vi` | Nhận dạng tiếng Việt tốt, dùng chung một key OpenAI |
| LLM | OpenAI `gpt-4.1-mini` | `LLM_TEMPERATURE=0.3`, `LLM_MAX_TOKENS=300` | Gọi tool ổn định, TTFB thấp; temperature thấp để bám tài liệu |
| TTS | OpenAI `gpt-realtime-2.1-mini`, giọng `marin` | `TTS_SPEED=1.0`, `TTS_INSTRUCTIONS` đọc tiếng Việt giọng ấm | Streaming, giọng tiếng Việt tự nhiên |
| VAD / turn-taking | Silero VAD | `VAD_STOP_SECS=0.2`, `VAD_CONFIDENCE=0.7`, `ALLOW_INTERRUPTIONS=true` | Mặc định của Pipecat; cho phép ngắt lời (barge-in) |
| Knowledge base | 21 mục, nguồn Thông tư 08/2021/TT-BGDĐT | `KB_TOP_K=3`, `KB_MIN_SCORE=0.2` | Retrieval offline đạt 96% (25/26) trên `eval/questions.json` |

TODO: cập nhật bảng này theo cấu hình chốt sau CP4 (nếu khác baseline).

## 3. Grounding và an toàn

- **System prompt** (`src/voice_agent/prompts.py`) bắt buộc: trả lời bằng tiếng Việt; không dùng
  markdown hay emoji vì câu trả lời được đọc thành tiếng; tối đa 3 câu ngắn; **mọi câu hỏi kiến
  thức phải gọi `search_knowledge` trước** và chỉ dùng thông tin tool trả về.
- **Khi nào gọi tool:** mọi câu hỏi về quy chế. Câu chào, cảm ơn, tạm biệt thì không cần gọi.
- **`found=false`:** khi không mục nào đạt `KB_MIN_SCORE`, tool trả `results=[]`, nên LLM không có
  dữ liệu để bịa. Prompt yêu cầu nói nguyên văn "Xin lỗi, mình chưa có thông tin này trong tài
  liệu." rồi gợi ý hỏi chủ đề khác.
- **Tránh trả lời ngoài tài liệu:** `LLM_TEMPERATURE=0.3`; nội dung KB viết thành câu hoàn chỉnh,
  có số liệu cụ thể để LLM đọc lại thay vì suy diễn; heading chứa từ khoá văn nói (ví dụ "thi
  bù", "chấm lại", "ra trường nhận bằng") để câu hỏi thật khớp đúng mục.
- **Log:** `logs/transcript-*.jsonl` chỉ ghi text lượt nói (role, text, interrupted), không ghi
  audio hay API key. Thư mục `logs/`, `.env`, `*.wav`, `*.mp3` nằm trong `.gitignore`.

## 4. Thí nghiệm tuning

Đo latency = từ lúc ngừng nói đến lúc nghe tiếng đầu tiên của bot (bấm giờ hoặc đọc TTFB
trong log). Mỗi cấu hình hỏi cùng 5 câu: (1) "được 8 phẩy 2 thì là điểm chữ gì", (2) "bị đuổi
học khi nào", (3) "muốn học song ngành cần gì", (4) "ốm không đi thi được thì có được thi bù
không", (5) "giá vàng hôm nay bao nhiêu". TTFB tổng hợp bằng
`python scripts/ttfb_summary.py logs/run-cfgN.log`.

| # | Thay đổi so với baseline | Latency TB (s) | Số lần bị cắt lời | Đúng / tổng | Nhận xét |
| --- | --- | ---: | ---: | ---: | --- |
| 0 | Baseline (`.env.example`) | TODO | TODO | TODO | TODO |
| 1 | `VAD_STOP_SECS=0.6` | TODO | TODO | TODO | TODO |
| 2 | `VAD_STOP_SECS=0.6`, `LLM_MAX_TOKENS=150` | TODO | TODO | TODO | TODO |
| 3 | `VAD_STOP_SECS=0.6`, `LLM_MODEL=gpt-4.1-nano` | TODO | TODO | TODO | TODO |

Kết luận cấu hình chốt và trade-off: TODO

## 5. Failure policy

| Tình huống | Hành vi mong muốn | Đã kiểm tra? |
| --- | --- | --- |
| Câu hỏi ngoài tài liệu | Từ chối lịch sự, gợi ý chủ đề khác | TODO |
| STT nghe sai / câu mơ hồ | Hỏi lại một câu ngắn | TODO |
| Người dùng ngắt lời | Bot dừng phát âm thanh ngay, nghe câu mới; lượt bị cắt ghi `interrupted=true` trong transcript | TODO |
| Provider lỗi 401/429/timeout | Key sai được chặn trước bằng `voice-agent check --online`; lỗi khi đang chạy được Pipecat ghi ra log terminal, phiên không trả lời lượt đó | TODO |
| Người dùng im lặng lâu | Bot không tự nói, chỉ chờ (code chưa có idle handler); người dùng nói tiếp là bot trả lời bình thường | TODO |

## 6. Reproducibility

- Python 3.12.12, `pipecat-ai` 1.18.0 (cài bằng `python -m pip install -e ".[dev]"`).
  Lưu ý: Python 3.11.1 lỗi import pydantic, Python 3.14 có thể lỗi cài `onnxruntime`.
- Model: STT `gpt-4o-transcribe`, LLM `gpt-4.1-mini`, TTS `gpt-realtime-2.1-mini` giọng `marin`.
- Lệnh: `voice-agent check --online` → `voice-agent run 2>&1 | Tee-Object -FilePath logs/run-cfg0.log`
  → mở `http://localhost:7860/client`.
- Retrieval offline: `voice-agent eval` → 96% (25/26).
- Máy đo latency: TODO (CPU, RAM, loại mạng, có dùng tai nghe không).
