# Bộ công cụ Kiểm thử Chấp nhận Người dùng (UAT) cho 10 Sinh viên (`TC40` – `NFR-09`)

- **Người chuẩn bị:** Vương Hữu Khang (TV4 – MSSV: `24120070`)
- **Mục tiêu đo lường (`NFR-09`):** Ít nhất **8/10 sinh viên** chưa từng dùng VeriCite tự hoàn tất 01 lượt kiểm tra văn bản và giải thích đúng ý nghĩa 3 nhãn màu trên báo cáo kết quả trong vòng **$\le 5$ phút** mà không cần trợ giúp.

---

## 1. Danh sách tuyển chọn 10 sinh viên tham gia UAT (Mẫu theo dõi ẩn danh)

> **Tiêu chí tuyển chọn:** Sinh viên đại học đang học hoặc làm tiểu luận/khóa luận có dùng công cụ AI (ChatGPT/Gemini/Claude), **chưa từng xem hướng dẫn hay sử dụng VeriCite trước buổi thử nghiệm**. Đảm bảo đa dạng thiết bị (tối thiểu 3 người dùng điện thoại độ rộng màn hình `360–412 px` để kiểm chứng đồng thời giao diện responsive `S11` của `NFR-09`).

| Mã SV | Ngành / Khóa | Thiết bị & Trình duyệt | Đã từng dùng VeriCite? | Thời gian hoàn tất (phút:giây) | Tự hoàn tất không cần trợ giúp? | Giải thích đúng 3 nhãn? | Kết quả cá nhân (`Đạt`/`Không đạt`) |
|---|---|---|---|---|---|---|---|
| `UAT-01` | CNTT – K24 | Laptop – Chrome | Không | __:__ | [ ] Có / [ ] Không | [ ] Có / [ ] Không | ____ |
| `UAT-02` | CNTT – K24 | Laptop – Edge | Không | __:__ | [ ] Có / [ ] Không | [ ] Có / [ ] Không | ____ |
| `UAT-03` | KTPM – K23 | Laptop – Firefox | Không | __:__ | [ ] Có / [ ] Không | [ ] Có / [ ] Không | ____ |
| `UAT-04` | HTTT – K23 | MacBook – Safari | Không | __:__ | [ ] Có / [ ] Không | [ ] Có / [ ] Không | ____ |
| `UAT-05` | KHMT – K24 | Laptop – Chrome | Không | __:__ | [ ] Có / [ ] Không | [ ] Có / [ ] Không | ____ |
| `UAT-06` | Kinh tế – K23 | Laptop – Edge | Không | __:__ | [ ] Có / [ ] Không | [ ] Có / [ ] Không | ____ |
| `UAT-07` | Ngôn ngữ – K24 | Laptop – Chrome | Không | __:__ | [ ] Có / [ ] Không | [ ] Có / [ ] Không | ____ |
| `UAT-08` | CNTT – K24 | Điện thoại (360 px) – Chrome | Không | __:__ | [ ] Có / [ ] Không | [ ] Có / [ ] Không | ____ |
| `UAT-09` | Sinh học – K23 | Điện thoại (390 px) – Safari | Không | __:__ | [ ] Có / [ ] Không | [ ] Có / [ ] Không | ____ |
| `UAT-10` | Toán-Tin – K24 | Điện thoại (375 px) – Chrome | Không | __:__ | [ ] Có / [ ] Không | [ ] Có / [ ] Không | ____ |

*(Trạng thái hiện tại: **Chưa thực hiện** — Đã chuẩn bị sẵn biểu mẫu và kịch bản; sẽ tiến hành tuyển đủ 10 sinh viên và ghi số liệu thật ngay khi có bản dựng chạy được trên môi trường Staging).*

---

## 2. Kịch bản nhiệm vụ thực hành (15 phút/người — Nhiệm vụ chính giới hạn 5 phút)

1. **Giới thiệu (2 phút):** Người điều phối chỉ mở đường dẫn trang chủ VeriCite và cấp sẵn 01 tài khoản sinh viên thử nghiệm + 01 đoạn văn mẫu (chứa 5 trích dẫn có đủ cả 3 loại nhãn). **Không hướng dẫn cách bấm nút hay giải thích trước ý nghĩa 3 nhãn.**
2. **Nhiệm vụ bấm giờ (tối đa 5 phút — căn cứ chấm `NFR-09`):**
   - *Bước 1:* Đăng nhập vào hệ thống (`S03`), mở trang *Kiểm tra mới* (`S04`).
   - *Bước 2:* Dán đoạn văn mẫu, đọc và xác nhận gửi văn bản tới LLM, bấm bắt đầu kiểm tra (`S05`).
   - *Bước 3:* Khi báo cáo `S06`/`S11` hiện ra, người tham gia tự đọc kết quả và trả lời miệng 3 câu hỏi kiểm chứng:
     1. Nhãn ***Đã xác minh*** (xanh lá) cho biết điều gì? Làm sao để tự kiểm tra lại nguồn?
     2. Nhãn ***Chưa xác minh được*** (vàng/cam) có nghĩa là trích dẫn đó chắc chắn bịa đặt hay không? Vì sao?
     3. Nhãn ***Mâu thuẫn với nguồn*** (đỏ) ở mục mẫu đang báo sai ở điểm nào?
3. **Khảo sát & phỏng vấn nhanh (5 phút):** Người tham gia điền phiếu khảo sát ở Mục 3.

---

## 3. Phiếu khảo sát sau trải nghiệm (Thang đo Likert 1–5)

*(1 = Hoàn toàn không đồng ý · 2 = Không đồng ý · 3 = Trung lập · 4 = Đồng ý · 5 = Hoàn toàn đồng ý)*

| STT | Nhận định đánh giá | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|---|
| 1 | Giao diện tiếng Việt rõ ràng, dễ tìm thấy nơi nhập văn bản và bắt đầu kiểm tra mà không cần hướng dẫn. | [ ] | [ ] | [ ] | [ ] | [ ] |
| 2 | Thanh tiến độ trong lúc chờ giúp tôi biết hệ thống đang làm gì và không cảm thấy bị treo. | [ ] | [ ] | [ ] | [ ] | [ ] |
| 3 | Tôi phân biệt rõ ràng sự khác nhau giữa 3 nhãn *Đã xác minh*, *Chưa xác minh được* và *Mâu thuẫn với nguồn* (nhờ màu sắc, chữ và biểu tượng). | [ ] | [ ] | [ ] | [ ] | [ ] |
| 4 | Mã lý do tiếng Việt và liên kết nguồn giúp tôi biết chính xác cần sửa trường nào trong bài viết. | [ ] | [ ] | [ ] | [ ] | [ ] |
| 5 | Bố cục hiển thị gọn gàng, không bị vỡ chữ hay khó bấm trên thiết bị tôi đang dùng. | [ ] | [ ] | [ ] | [ ] | [ ] |
| 6 | Tôi sẵn sàng sử dụng VeriCite để rà soát tiểu luận/khóa luận trước khi nộp bài. | [ ] | [ ] | [ ] | [ ] | [ ] |

**Câu hỏi mở:**
- *Điểm nào trên màn hình khiến bạn lúng túng hoặc mất nhiều thời gian nhất?* `................................................`
- *Bạn đề xuất cải thiện gì về cách trình bày báo cáo kết quả?* `................................................`
