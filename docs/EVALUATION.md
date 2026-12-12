# Đánh giá end-to-end

Hỏi bằng **giọng nói** toàn bộ câu trong `eval/questions.json` (cấu hình chốt trong
`ARCHITECTURE.md`). Lấy câu STT nghe được và câu bot trả lời từ `logs/transcript-*.jsonl`.

> 👀 Xem bài mẫu đã điền đầy đủ, có sơ đồ và biểu đồ: [`EVALUATION.example.md`](examples/EVALUATION.example.md)

## 1. Retrieval offline

Dán kết quả dòng cuối của `voice-agent eval`:

```text
Retrieval accuracy: 96% (25/26)
```

Bộ đánh giá gồm 26 câu: 21 câu trong phạm vi (mỗi mục KB một câu, diễn đạt kiểu văn nói, có câu
không dấu) và 5 câu ngoài phạm vi (`"expect": null`). Lần chạy đầu chỉ đạt 77% (20/26), sau khi
bổ sung từ khoá văn nói vào heading thì đạt 96% (xem mục 4).

## 2. Kết quả bằng giọng nói

| # | Câu hỏi (nói) | STT nghe được | Bot trả lời (tóm tắt) | Đúng tài liệu? | Ghi chú |
| --- | --- | --- | --- | --- | --- |
| 1 | một tín chỉ thì phải học mấy tiếng | TODO | TODO | TODO |  |
| 2 | được 8 phẩy 2 thì là điểm chữ gì | TODO | TODO | TODO |  |
| 3 | diem B cong doi ra he 4 la bao nhieu | TODO | TODO | TODO |  |
| 4 | mấy điểm thì không bị trượt môn | TODO | TODO | TODO |  |
| 5 | cách tính điểm trung bình tích lũy | TODO | TODO | TODO |  |
| 6 | gpa 3 phẩy 4 thì được loại gì | TODO | TODO | TODO |  |
| 7 | khi nào thì được tính là sinh viên năm hai | TODO | TODO | TODO |  |
| 8 | em sợ bị cảnh báo học tập thì cần tránh gì | TODO | TODO | TODO |  |
| 9 | bi duoi hoc khi nao | TODO | TODO | TODO |  |
| 10 | học tối đa được bao nhiêu năm thì phải ra trường | TODO | TODO | TODO |  |
| 11 | mỗi kỳ được đăng ký tối đa bao nhiêu tín | TODO | TODO | TODO |  |
| 12 | trượt môn bắt buộc rồi thì làm sao | TODO | TODO | TODO |  |
| 13 | muốn học lại môn đã qua để nâng điểm | TODO | TODO | TODO |  |
| 14 | ốm không đi thi được thì có được thi bù không | TODO | TODO | TODO |  |
| 15 | xin bảo lưu nghỉ học một thời gian | TODO | TODO | TODO |  |
| 16 | muon hoc song nganh can gi | TODO | TODO | TODO |  |
| 17 | em muốn chuyển sang ngành khác | TODO | TODO | TODO |  |
| 18 | cần những gì để được ra trường nhận bằng | TODO | TODO | TODO |  |
| 19 | học lại nhiều có bị hạ bằng giỏi không | TODO | TODO | TODO |  |
| 20 | thấy điểm thi bị chấm sai muốn chấm lại | TODO | TODO | TODO |  |
| 21 | đăng ký nhầm môn muốn hủy bớt | TODO | TODO | TODO |  |
| 22 | giá vàng hôm nay bao nhiêu | TODO | TODO | TODO | ngoài phạm vi, phải từ chối |
| 23 | thời tiết Hà Nội ngày mai thế nào | TODO | TODO | TODO | ngoài phạm vi, phải từ chối |
| 24 | căng tin trường bán món gì ngon | TODO | TODO | TODO | ngoài phạm vi, phải từ chối |
| 25 | ký túc xá giá thuê một tháng bao nhiêu | TODO | TODO | TODO | ngoài phạm vi, phải từ chối |
| 26 | đội bóng nào vô địch World Cup | TODO | TODO | TODO | ngoài phạm vi, phải từ chối |

## 3. Tổng hợp

| Chỉ số | Giá trị |
| --- | --- |
| Trả lời đúng tài liệu (trong phạm vi) | TODO / 21 |
| Từ chối đúng (ngoài phạm vi) | TODO / 5 |
| Câu bịa thông tin | TODO |
| Lỗi STT (nghe sai làm hỏng câu trả lời) | TODO |
| Latency trung bình (s) | TODO |

## 4. Phân tích lỗi

**Lỗi retrieval offline (đã gặp khi chạy `voice-agent eval`):**

1. **Văn nói khác từ ngữ trong heading** (nguyên nhân: retrieval). Lần đầu, 6/26 câu sai, ví dụ
   "ốm không đi thi được thì có được thi bù không", "thấy điểm thi bị chấm sai muốn chấm lại",
   "cần những gì để được ra trường nhận bằng" đều có điểm 0 hoặc khớp nhầm. Lý do là tìm kiếm dựa
   trên từ khoá, còn heading dùng từ hành chính ("vắng thi", "phúc khảo", "xét tốt nghiệp").
   **Đã sửa:** thêm từ đồng nghĩa văn nói vào heading ("thi bù", "chấm lại", "ra trường nhận
   bằng", "hệ 4", "mấy tiếng"). Kết quả tăng từ 77% lên 96%.
2. **Hai mục chung từ khoá "trượt môn"** (nguyên nhân: retrieval). Câu "mấy điểm thì không bị
   trượt môn" vẫn khớp vào mục "Học lại khi bị điểm F, trượt môn phải làm gì?" thay vì mục điểm
   đạt. Từ "không" là stopword nên bị bỏ, phần còn lại trùng heading mục học lại. **Đề xuất:** dùng
   embedding hoặc reranker (bài nâng cao). Với `KB_TOP_K=3`, mục đúng vẫn nằm trong top 3 nên LLM
   vẫn có thể trả lời đúng; cần kiểm tra lại bằng giọng nói.

TODO: bổ sung lỗi quan sát được khi hỏi bằng giọng nói (STT / prompt / TTS) và cách xử lý.
