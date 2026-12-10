# PA03 – TÀI LIỆU THIẾT KẾ HỆ THỐNG VERICITE (PHẦN PHỤ TRÁCH CỦA TV2)

- **Môn học:** Nhập môn Công nghệ phần mềm (Lớp 24_3)
- **Nhóm thực hiện:** Nhóm 04
- **Người phụ trách phần này:** TV2 – Lâm Duy Minh (MSSV: 24120091)
- **Mảng nghiệp vụ:** Kiểm tra nội dung, kiểm chứng 3 lớp (`U003–U005`, `U008`, `U009`)
- **Phạm vi bàn giao theo [phan-cong-nhom-PA03-PA04.md](../../phan-cong-nhom-PA03-PA04.md):**
  1. **Mục 2 – Mô hình quan niệm (Conceptual Model):** 18 thực thể ngữ nghĩa và các mối quan hệ đối chiếu chặt với 18 use case (`U001–U018`), 10 quy định nghiệp vụ (`QĐ1–QĐ10`) và **ánh xạ 1-1 sang 16 bảng PostgreSQL + 2 nhóm dữ liệu Redis 7 ở Mục 4** (phần Vương Hữu Khang).
  2. **Mục 5 – Đặc tả chi tiết 5 màn hình:** `S01` (Trang chủ & Dùng thử), `S04` (Kiểm tra mới kèm tải tài liệu nguồn), `S05` (Đang xử lý), `S09` (Lịch sử kiểm tra), `S10` (Kiểm tra hàng loạt) — đồng bộ chuẩn REST API `/api/v1/...` (Mục 3.4) và 13 mã lý do `GĐ-05` (Mục 4.2.6).
  3. **Mục 6 – Đề xuất phương án chốt 2 giả định thiết kế:** `GĐ-01` (Polling tiến độ 1,5 giây) và `GĐ-10` (Mỗi tệp hàng loạt là một lượt; đợt chỉ nhận PDF, DOCX), có dẫn chiếu đồng bộ với `GĐ-03`, `GĐ-04`, `GĐ-05`, `GĐ-06` của Khang.
  4. **Kết quả rà chéo cho TV3 (Tạ Quang Mạnh):** Đã rà trực tiếp `PA03_PhanCuaManh_ThietKe.md` (`S06`, `S07`, `S18`) theo bảng rà chéo Mục 1.
- **Tài liệu căn cứ & đồng bộ:** `PA02_Nhom04_PhanTichYeuCau.md`, bộ ảnh prototype PA02 (`S01`–`S21`), `Template#2-ThietKe-Compact-2019.pdf`, `PA03_PhanCuaKhang_ThietKe.md` (TV4), `PA03_PhanCuaManh_ThietKe.md` (TV3).
- **Ngày cập nhật đồng bộ:** 04/12/2026

> **Quy ước sử dụng thống nhất toàn nhóm:**
> - Mã thống nhất: `U001–U018`, `FR-01–FR-18`, `NFR-01–NFR-11`, `QĐ1–QĐ10`, `BM1–BM2`, `S01–S21`, `GĐ-01–GĐ-12`.
> - Ba nhãn kết quả viết nghiêng, đúng chữ: *Đã xác minh* (xanh lá `#15803D`), *Chưa xác minh được* (vàng cam `#B45309`), *Mâu thuẫn với nguồn* (đỏ `#B91C1C`).
> - Tiền tố REST API thống nhất (Mục 3.4 – Khang chốt): `/api/v1/...`.
> - Hệ 13 mã lý do chuẩn `GĐ-05` (`reason_codes` – Khang chốt): `L1-TRUNG-KHO-MA`, `L1-DOI-SAI-BAI`, `L1-SAI-TRUONG`, `L1-KHONG-TIM-THAY`, `L1-KHONG-TRA-CUU`, `L1-KHOP-CSDL`, `L1-KHOP-DS-THAT`, `L2-SAI-LECH-CAU-TRICH`, `L2-KHONG-TIM-THAY-NGUON`, `L2-NGUON-KHONG-DOC-DUOC`, `L2-KHOP-NGUYEN-VAN`, `L2-KHOP-GAN-DUNG`, `L3-NHAN-DINH-THIEU-NGUON`.

---

# MỤC 2. MÔ HÌNH QUAN NIỆM (CONCEPTUAL MODEL)

## 2.1. Mục đích và ánh xạ 1-1 với Thiết kế dữ liệu (Mục 4)

Mô hình quan niệm biểu diễn **18 thực thể ngữ nghĩa cốt lõi** trong miền bài toán VeriCite và các mối liên hệ nghiệp vụ giữa chúng, bao phủ đầy đủ `18 use case`, `18 FR`, `11 NFR`, `QĐ1–QĐ10` và `4 sơ đồ trạng thái` của PA02. Để đảm bảo tính nhất quán tuyệt đối khi ghép tài liệu PA03, 18 thực thể ngữ nghĩa được tổ chức thành **5 phân nhóm nghiệp vụ** và **ánh xạ trực tiếp 1-1 sang Mục 4 (Thiết kế dữ liệu của TV4 – Vương Hữu Khang)**:

- **16 thực thể bền vững** ánh xạ 1-1 sang **16 bảng PostgreSQL 16** (Mục 4.1–4.2.1):
  - *Nhóm 1 – Tài khoản, Xác thực & Hạn mức (5 thực thể):* `E01 Người dùng (users)`, `E02 Token email (email_tokens)`, `E03 Phiên đăng nhập (user_sessions)`, `E04 Hạn mức theo vai (role_quotas)`, `E05 Hạn mức cá biệt (user_quota_overrides)`. *(Vai trò RBAC biểu diễn bằng kiểu liệt kê `user_role_enum` trên `users` và `role_quotas`.)*
  - *Nhóm 2 – Kiểm tra nội dung 3 lớp & Tệp (5 thực thể):* `E06 Đợt kiểm tra hàng loạt (batches)`, `E07 Lượt kiểm tra (checks)`, `E08 Tệp tải lên (uploaded_files)`, `E09 Mục kiểm chứng (check_items)`, `E10 Mã lý do chuẩn (reason_codes)`. *(Chi tiết sai lệch trường Lớp 1, mảng diff tô sáng Lớp 2 và danh sách tối đa 5 gợi ý tài liệu Lớp 3 lưu trong cột `JSONB` `check_items.verification_detail`.)*
  - *Nhóm 3 – Kho tri thức & Phản hồi kiểm duyệt (2 thực thể):* `E11 Kho trích dẫn (known_citations – gồm Kho trích dẫn ma & Danh sách trích dẫn thật đã xác nhận)`, `E12 Phiếu báo lỗi (feedbacks)`.
  - *Nhóm 4 – Kiểm toán, Chi phí, Bảo mật & Thông báo (4 thực thể):* `E13 Nhật ký kiểm toán (audit_logs)`, `E14 Nhật ký sử dụng API (api_usage_logs)`, `E15 Nhật ký bảo mật (security_access_logs)`, `E16 Thông báo (notifications)`.
- **2 thực thể tạm thời / bộ đệm tốc độ cao** triển khai trên **Redis 7** (Mục 4.2.5):
  - *Nhóm 5 – Trạng thái tạm & Bộ đệm Redis (2 thực thể):* `E17 Phiên dùng thử khách (Redis: guest:quota:{ip}:{date})`, `E18 Bộ đệm CSDL học thuật (Redis: acad:doi:* / acad:query:*, TTL 7 ngày theo GĐ-04)`.

## 2.2. Sơ đồ Mô hình quan niệm (18 thực thể)

![Hình 2.1. Sơ đồ Mô hình quan niệm hệ thống VeriCite (18 thực thể)](PA03_Nhom04_MoHinhQuanNiem.png)

*Hình 2.1. Sơ đồ Mô hình quan niệm (Conceptual Model / EER) của hệ thống VeriCite gồm 18 thực thể ngữ nghĩa ánh xạ 1-1 sang 16 bảng PostgreSQL + Redis 7 ở Mục 4 (tệp nguồn chỉnh sửa: `PA03_Nhom04_MoHinhQuanNiem.drawio`).*

## 2.3. Đặc tả chi tiết 18 thực thể ngữ nghĩa

**Bảng 2.1.** *Danh mục và đặc tả 18 thực thể ngữ nghĩa (đồng bộ 1-1 với Mục 4)*

| STT | Mã | Tên thực thể (Tiếng Việt / Ánh xạ Mục 4) | Phân nhóm | Thuộc tính ngữ nghĩa cốt lõi | Vòng đời / Ràng buộc nghiệp vụ | Use Case & QĐ liên quan |
|---|---|---|---|---|---|---|
| 1 | E01 | **Người dùng** (`users`) | Nhóm 1: Tài khoản & Hạn mức | Mã người dùng (`id`), Email (duy nhất), Họ tên, Mật khẩu băm `Argon2id`, Vai trò (`student`/`lecturer`/`moderator`/`admin`), Số lần sai mật khẩu, Mốc mở khóa tạm, Trạng thái, Ngày tạo | 4 trạng thái lưu (`unverified`, `active`, `locked_temporary` 15p sau 5 lần sai, `locked_permanent`) + xóa hẳn (*Đã xóa*) theo `GĐ-09` (`ON DELETE CASCADE` dữ liệu cá nhân, `SET NULL` phiếu báo lỗi & log). Khớp Bảng 4.23 PA02. | U001, U002, U013, U016–U018; QĐ8, QĐ9, GĐ-09 |
| 2 | E02 | **Token email** (`email_tokens`) | Nhóm 1: Tài khoản & Hạn mức | Mã token, Người dùng sở hữu, Mã băm SHA-256 token, Loại (`activation` 24h / `password_reset` 30p), Mốc hết hạn, Thời điểm đã dùng | Dùng 1 lần duy nhất (`used_at`), lưu dạng băm (`NFR-04`). Tài khoản quá 24h chưa kích hoạt bị cron xóa bản ghi rác (`U016`). | U001, U016, U017; FR-18, QĐ9 |
| 3 | E03 | **Phiên đăng nhập** (`user_sessions`) | Nhóm 1: Tài khoản & Hạn mức | Mã phiên, Người dùng, Mã băm SHA-256 Refresh Token, User-Agent, Địa chỉ IP, Thời điểm hết hạn, Mốc thu hồi (`revoked_at`) | Thu hồi tức thì toàn bộ phiên khi đăng xuất (`U002`), đặt lại mật khẩu (`U017`), bị Admin khóa (`U013`) hoặc xóa tài khoản (`U018`). | U002, U013, U017, U018; NFR-04, NFR-05 |
| 4 | E04 | **Hạn mức theo vai** (`role_quotas`) | Nhóm 1: Tài khoản & Hạn mức | Vai trò (`PK`), Số lượt tối đa/ngày (SV: 10; GV/Mod/Admin: 20 theo `GĐ-06`), Trích dẫn/lượt (≤ 50), Từ/lượt (≤ 10.000), Dung lượng tệp (≤ 10 MB), Số tệp hàng loạt/đợt (GV: 30) | Áp dụng mặc định cho mọi tài khoản theo vai trò; cập nhật bởi Quản trị viên ở `S15`, có hiệu lực ngay lượt kế tiếp (`U014`). | U004, U009, U014; FR-16, QĐ2, QĐ3, GĐ-06 |
| 5 | E05 | **Hạn mức cá biệt** (`user_quota_overrides`) | Nhóm 1: Tài khoản & Hạn mức | Người dùng (`PK/FK`), Số lượt tối đa/ngày riêng, Số trích dẫn tối đa/lượt riêng (≤ 50), Lý do cấp ngoại lệ, Quản trị viên cập nhật | Ghi đè `role_quotas` cho tài khoản cụ thể (ví dụ nâng hạn mức Giảng viên ≥ 30 lượt/ngày khi chấm đợt hàng loạt 30 tệp theo `GĐ-06` + `GĐ-10`). | U004, U009, U014; FR-16, GĐ-06 |
| 6 | E06 | **Đợt kiểm tra hàng loạt** (`batches`) | Nhóm 2: Kiểm tra 3 lớp & Tệp | Mã đợt (`VB-yyyy-xxxxx`), Giảng viên tạo, Tiêu đề đợt, Chế độ rủi ro, Tổng số tệp (1–30), Số tệp hoàn tất, Số tệp lỗi, Trạng thái (`queued`/`processing`/`completed`/`failed`) | Chỉ vai `lecturer` tạo được (`U009`). Cô lập lỗi từng tệp; lỗi 1 tệp không dừng các tệp còn lại (`QĐ3`, `NFR-08`). Theo `GĐ-10`, mỗi tệp tương ứng 1 bản ghi `checks` con. | U009; FR-13, QĐ3, GĐ-10 |
| 7 | E07 | **Lượt kiểm tra** (`checks`) | Nhóm 2: Kiểm tra 3 lớp & Tệp | Mã lượt (`VC-yyyy-xxxxx`), Chủ sở hữu, Đợt hàng loạt (`batch_id` nullable), Tiêu đề (`BM1`), Hình thức nhập (`paste_text`/`file_upload`), Chế độ rủi ro (`normal` 90% / `strict_academic` 95%), Cờ đồng ý LLM, Trạng thái, Công đoạn & % tiến độ, Số từ, Số trích dẫn, `summary_json`, `raw_text_snapshot`, Phiên bản LLM & Prompt, Mã băm `pdf_sha256` (`GĐ-02`), Cờ `quota_deducted`, Mốc dọn tệp `files_purged_at` (`GĐ-03`) | 7 trạng thái lưu (`initialized`, `queued`, `extracting`, `verifying`, `completed`, `archived`, `failed`) + xóa hẳn khi bấm xóa (`U008`). Khớp Bảng 4.21 PA02. Sau 30 ngày giữ báo cáo (`archived`), chỉ xóa tệp & `raw_text_snapshot` (`GĐ-03`). Lượt `failed` không trừ hạn mức (`NFR-08`). | U004–U009; FR-03–FR-13, QĐ2, QĐ4, QĐ7, QĐ8, GĐ-01, GĐ-02, GĐ-03 |
| 8 | E08 | **Tệp tải lên** (`uploaded_files`) | Nhóm 2: Kiểm tra 3 lớp & Tệp | Mã tệp, Lượt kiểm tra, Chủ sở hữu, Phân loại (`submission` / `source_document`), Tên gốc, Đường dẫn lưu ngoài webroot, MIME (PDF/DOCX/TXT), Dung lượng (≤ 10 MB), SHA-256, Cờ có lớp văn bản (`has_text_layer`), Mốc hết hạn (`+30 ngày`), Mốc xóa vật lý (`deleted_at`) | PDF scan (`has_text_layer = FALSE`) bị từ chối nếu là tệp kiểm tra chính hoặc cảnh báo nếu là tài liệu nguồn (`U004`, `U005`). Cron Celery Beat tự xóa vật lý sau 30 ngày (`QĐ8`, `GĐ-03`). | U004, U005, U008, U009; FR-03, FR-07, FR-12, QĐ2, QĐ8, GĐ-03 |
| 9 | E09 | **Mục kiểm chứng** (`check_items`) | Nhóm 2: Kiểm tra 3 lớp & Tệp | Mã mục, Lượt kiểm tra, Thứ tự (`item_order`), Loại (`citation`/`quote`/`claim`), Nội dung nguyên văn (`raw_text`), Tọa độ ký tự (`char_start`, `char_end`), Lớp kiểm chứng (1/2/3), Nhãn chuẩn (*Đã xác minh* / *Chưa xác minh được* / *Mâu thuẫn với nguồn*), Mã lý do, Giải thích tiếng Việt, Liên kết nguồn, Tham chiếu kho (`known_citation_id`), Điểm tương đồng (%) Lớp 2, `extracted_fields` (JSONB), `verification_detail` (JSONB – gồm trường sai Lớp 1, diff từ Lớp 2, tối đa 5 gợi ý Lớp 3) | Mọi mục mang đúng 1 nhãn + 1 mã lý do (`QĐ4`). Ràng buộc cứng `QĐ5`: Lớp 3 không bao giờ mang nhãn *Đã xác minh*. Phải bám văn bản gốc 100% (`FR-04`). Không ẩn mục nào (`QĐ7`). | U004–U007, U010; FR-04–FR-11, QĐ4–QĐ7 |
| 10 | E10 | **Mã lý do chuẩn** (`reason_codes`) | Nhóm 2: Kiểm tra 3 lớp & Tệp | Mã lý do (`PK` – 13 mã dạng `L{1\|2\|3}-...` theo `GĐ-05`), Lớp áp dụng (1/2/3), Nhãn mặc định, Độ ưu tiên cảnh báo (1–5), Tiêu đề & Mô tả tiếng Việt, Mã cũ `legacy_bm2_code` | Chuẩn hóa đồng bộ giữa web (`S06`, `S18`), bản xuất PDF (`S08`) và thống kê (`NFR-06`, `GĐ-05`). | U003, U004, U006, U007; FR-09, NFR-06, GĐ-05 |
| 11 | E11 | **Kho trích dẫn** (`known_citations`) | Nhóm 3: Kho tri thức & Phản hồi | Mã bản ghi, Dấu vân tay SHA-256 (`fingerprint_hash` – duy nhất), Loại kho (`ghost` – Kho trích dẫn ma / `verified_real` – Danh sách trích dẫn thật), Trạng thái (`confirmed_ghost`/`verified_real`/`disputed`/`removed`), Siêu dữ liệu chuẩn hóa (tiêu đề, tác giả, năm, tạp chí, DOI), Liên kết bằng chứng (`evidence_url` – **bắt buộc** với `verified_real`), Ghi chú Moderator | Khớp Bảng 4.24 PA02. Tra ưu tiên trước CSDL ngoài ở Lớp 1 (`FR-05`): trùng `ghost` → `L1-TRUNG-KHO-MA` (0 gọi CSDL ngoài); trùng `verified_real` → `L1-KHOP-DS-THAT`. Không lưu văn bản người dùng (`U012`). | U003, U004, U011, U012; FR-05, FR-15, QĐ4, QĐ10 |
| 12 | E12 | **Phiếu báo lỗi** (`feedbacks`) | Nhóm 3: Kho tri thức & Phản hồi | Mã phiếu (`FB-yyyy-xxxxx`), Mục bị báo, Người báo (`SET NULL` khi xóa tài khoản theo `GĐ-09`), Loại lỗi (`wrong_label`/`wrong_source`/`other`), Trường **Đề xuất** (`suggestion` – `GĐ-08`), Giải trình (10–1000 ký tự), Bằng chứng URL, Trạng thái (`pending`/`reviewing`/`accepted`/`rejected`/`closed`), Moderator giữ khóa & `locked_at` (30 phút – `GĐ-11`), Quyết định & Lý do duyệt | Khớp Bảng 4.22 PA02. Ràng buộc `UNIQUE(check_item_id, user_id)` chống báo lỗi trùng (`U010` 1a). Gửi phiếu không đổi nhãn gốc ngay (`QĐ10`). | U010, U011; FR-14, FR-15, QĐ10, GĐ-08, GĐ-09, GĐ-11 |
| 13 | E13 | **Nhật ký kiểm toán** (`audit_logs`) | Nhóm 4: Kiểm toán & Giám sát | Mã nhật ký tự tăng, Người thực hiện (`actor_id`, `SET NULL`), Vai trò, Hành động (`APPROVE_FEEDBACK_GHOST`, `UPDATE_CITATION`, `LOCK_USER`, `UPDATE_QUOTA`, `DELETE_ACCOUNT`...), Bảng & ID đối tượng, Lý do bắt buộc (`QĐ10`), Dữ liệu trước/sau (`diff_payload` JSONB), Thời điểm | Chỉ ghi thêm (append-only), phục vụ truy vết toàn bộ thao tác duyệt kho, phân quyền, cấu hình hạn mức và xóa tài khoản (`U011`–`U014`, `U018`). | U011–U014, U018; FR-15, FR-16, QĐ10 |
| 14 | E14 | **Nhật ký sử dụng API** (`api_usage_logs`) | Nhóm 4: Kiểm toán & Giám sát | Mã nhật ký, Lượt kiểm tra (`NULL` nếu khách dùng thử), Nhà cung cấp (`llm`/`crossref`/`semantic_scholar`/`openalex`), Mô hình/Endpoint, Prompt & Completion Tokens, Chi phí USD (`NUMERIC(10,6)`), Cờ `cache_hit`, Mã HTTP, Độ trễ (ms), Cờ thành công/Mã lỗi, Thời điểm | Phục vụ Dashboard Quản trị viên `S16` (`U015`, `FR-17`) và kích hoạt cảnh báo khi chi phí chạm 80% trần 10 USD (`NFR-10`). | U003, U004, U009, U015; FR-17, NFR-10 |
| 15 | E15 | **Nhật ký bảo mật** (`security_access_logs`) | Nhóm 4: Kiểm toán & Giám sát | Mã nhật ký, Người dùng (nullable), Loại sự kiện (`FORBIDDEN_RESOURCE`, `ROLE_DENIED`, `LOGIN_FAILED`, `ACCOUNT_LOCKED`), Phương thức & Đường dẫn HTTP, Mã trạng thái (`401`/`403`/`404`/`423`), IP, User-Agent, Chi tiết, Thời điểm | Ghi nhận mọi truy cập trái quyền (`S17`, gọi ID báo cáo người khác `TC25`) và nỗ lực brute-force mật khẩu (`NFR-04`, `NFR-05`). | U002, U006, U008, U009, U011–U015; NFR-04, NFR-05 |
| 16 | E16 | **Thông báo** (`notifications`) | Nhóm 4: Kiểm toán & Giám sát | Mã thông báo, Người nhận, Loại (`FEEDBACK_ACCEPTED`, `FEEDBACK_REJECTED`, `BUDGET_ALERT_80`, `BATCH_DONE`), Tiêu đề, Nội dung, ID đối tượng liên quan, Trạng thái đã đọc, Thời điểm | Gửi kết quả thẩm định phiếu báo lỗi cho người báo (`U010`, `U011`), thông báo hoàn tất đợt hàng loạt và cảnh báo ngân sách 80% cho Admin (`U015`). | U009–U011, U015; FR-14, FR-17 |
| 17 | E17 | **Phiên dùng thử khách** (`Redis: guest:quota:{ip}:{date}`) | Nhóm 5: Trạng thái tạm Redis | Địa chỉ IP, Ngày áp dụng (`yyyy-mm-dd`), Số lượt dùng thử đã tiêu thụ (0–3), TTL hết ngày (`23:59:59`) | Kiểm soát cứng hạn mức Khách vãng lai: tối đa **3 lượt/ngày**, **5 trích dẫn/lượt**, không lưu lịch sử, không tải tệp nguồn, không xuất PDF (`QĐ1`). | U003; FR-02, QĐ1 |
| 18 | E18 | **Bộ đệm CSDL học thuật** (`Redis: acad:doi:* / acad:query:*`) | Nhóm 5: Trạng thái tạm Redis | Khóa tra cứu SHA-256 (DOI hoặc truy vấn chuẩn hóa theo nguồn CrossRef/S2/OpenAlex), Metadata JSON chuẩn hóa (tiêu đề, tác giả, năm, tạp chí, DOI, URL), Thời hạn TTL | Lưu đệm **7 ngày (`604.800s`)** cho kết quả tìm thấy (`GĐ-04`), **24 giờ** cho kết quả không tìm thấy, **không lưu đệm lỗi mạng 429/503/Timeout** (`NFR-08`, `NFR-10`). | U003, U004, U009; FR-05, FR-06, NFR-07, NFR-10, GĐ-04 |

## 2.4. Bảng các mối quan hệ và bản số (Relationships & Cardinality)

**Bảng 2.2.** *Danh sách 21 mối quan hệ ngữ nghĩa giữa 18 thực thể*

| STT | Thực thể nguồn | Tên quan hệ | Thực thể đích | Bản số | Diễn giải nghiệp vụ & Ràng buộc |
|---|---|---|---|---|---|
| 1 | `Người dùng` (E01) | sở hữu | `Token email` (E02) | `1 — 0..*` | Một người dùng có thể có nhiều token kích hoạt/đặt lại mật khẩu theo thời gian (`U016`, `U017`). |
| 2 | `Người dùng` (E01) | duy trì | `Phiên đăng nhập` (E03) | `1 — 0..*` | Toàn bộ phiên bị thu hồi khi đổi mật khẩu, khóa vĩnh viễn hoặc xóa tài khoản (`U002`, `U013`, `U017`, `U018`). |
| 3 | `Hạn mức theo vai` (E04) | áp dụng mặc định cho | `Người dùng` (E01) | `1 — 0..*` | Áp dụng qua thuộc tính `users.role` (`student` 10 lượt/ngày; `lecturer`/`moderator`/`admin` 20 lượt/ngày theo `GĐ-06`). |
| 4 | `Người dùng` (E01) | có ngoại lệ | `Hạn mức cá biệt` (E05) | `1 — 0..1` | Ghi đè `role_quotas` cho tài khoản cụ thể (`U014`, `S15`). |
| 5 | `Người dùng` (E01) | khởi tạo (Giảng viên) | `Đợt kiểm tra hàng loạt` (E06) | `1 — 0..*` | Chỉ vai `lecturer` mới tạo được đợt hàng loạt tối đa 30 tệp (`U009`, `QĐ3`). |
| 6 | `Người dùng` (E01) | thực hiện | `Lượt kiểm tra` (E07) | `1 — 0..*` | Mỗi lượt kiểm tra lưu lịch sử thuộc đúng 1 chủ sở hữu (`NFR-05`). |
| 7 | `Đợt kiểm tra hàng loạt` (E06) | bao gồm (`GĐ-10`) | `Lượt kiểm tra` (E07) | `0..1 — 1..30` | Mỗi tệp hợp lệ trong đợt hàng loạt sinh 1 bản ghi `checks` con có `batch_id` (`GĐ-10`, `QĐ3`). |
| 8 | `Lượt kiểm tra` (E07) | đính kèm | `Tệp tải lên` (E08) | `1 — 0..*` | Gồm 0–1 tệp bài kiểm tra (`submission`) và 0..n tệp tài liệu nguồn đối chiếu (`source_document`, `U005`). |
| 9 | `Lượt kiểm tra` (E07) | bóc tách thành | `Mục kiểm chứng` (E09) | `1 — 0..*` | Một lượt hoàn tất gồm các trích dẫn (≤ 50), câu trích và nhận định; lượt lỗi `failed` có 0 mục (`NFR-08`). |
| 10 | `Mã lý do chuẩn` (E10) | giải thích cho | `Mục kiểm chứng` (E09) | `1 — 0..*` | Mọi mục kiểm chứng bắt buộc gắn đúng 1 trong 13 mã lý do chuẩn `GĐ-05` (`NFR-06`). |
| 11 | `Kho trích dẫn` (E11) | khớp dấu vân tay với | `Mục kiểm chứng` (E09) | `0..1 — 0..*` | Trùng `ghost` → `L1-TRUNG-KHO-MA` (0 gọi CSDL ngoài); trùng `verified_real` → `L1-KHOP-DS-THAT` (`FR-05`). |
| 12 | `Bộ đệm CSDL học thuật` (E18) | cung cấp đối chiếu Lớp 1 cho | `Mục kiểm chứng` (E09) | `0..1 — 0..*` | Đọc/ghi cache Redis TTL 7 ngày (`GĐ-04`) cho CrossRef, Semantic Scholar, OpenAlex (`NFR-10`). |
| 13 | `Phiên dùng thử khách` (E17) | giới hạn lượt kiểm tra tạm | `Bộ đệm CSDL học thuật` (E18) | `0..* — 0..*` | Lượt dùng thử Khách (`U003`, ≤ 3 lượt/ngày, ≤ 5 trích dẫn/lượt) dùng chung kho `E11` và bộ đệm `E18` mà không ghi vào `checks`. |
| 14 | `Mục kiểm chứng` (E09) | bị phản hồi qua | `Phiếu báo lỗi` (E12) | `1 — 0..*` | Mỗi người dùng chỉ báo lỗi tối đa 1 lần cho cùng một mục (`UNIQUE(check_item_id, user_id)`, `U010` 1a). |
| 15 | `Người dùng` (E01) | gửi / thẩm định | `Phiếu báo lỗi` (E12) | `0..1 — 0..*` | Người báo (`user_id`, `SET NULL` theo `GĐ-09`), Moderator giữ khóa 30p (`locked_by`, `GĐ-11`) và Moderator quyết định (`reviewed_by`). |
| 16 | `Phiếu báo lỗi` (E12) | dẫn tới cập nhật | `Kho trích dẫn` (E11) | `0..* — 0..1` | Moderator chấp nhận báo lỗi tại `S12` sẽ cập nhật `known_citations` (`QĐ10`, `U011`). |
| 17 | `Người dùng` (E01) | phát sinh vết | `Nhật ký kiểm toán` (E13) | `0..1 — 0..*` | Ghi vết mọi hành động Moderator/Admin/xóa tài khoản (`QĐ10`, `U011`–`U014`, `U018`). |
| 18 | `Lượt kiểm tra` (E07) | phát sinh | `Nhật ký sử dụng API` (E14) | `0..1 — 0..*` | Ghi nhận token LLM, chi phí USD, cache hit và độ trễ CSDL ngoài (`check_id = NULL` cho khách dùng thử). |
| 19 | `Người dùng` (E01) | phát sinh sự kiện | `Nhật ký bảo mật` (E15) | `0..1 — 0..*` | Ghi nhận lỗi truy cập trái quyền `403`/`404` (`S17`) và đăng nhập sai brute-force (`NFR-04`, `NFR-05`). |
| 20 | `Người dùng` (E01) | nhận | `Thông báo` (E16) | `1 — 0..*` | Nhận kết quả duyệt báo lỗi, hoàn tất đợt hàng loạt hoặc cảnh báo ngân sách 80% (`U010`, `U011`, `U015`). |
| 21 | `Người dùng` (E01) | quản trị cập nhật | `Kho trích dẫn` (E11) | `0..1 — 0..*` | Moderator tạo/sửa/chuyển kho/gỡ bản ghi tại `S13` (`created_by`, `updated_by`, `SET NULL` theo `GĐ-09`). |

## 2.5. Bảng kiểm tra độ phủ 18 Use Case & 10 Quy định nghiệp vụ

**Bảng 2.3.** *Kiểm tra độ phủ giữa Mô hình quan niệm (18 thực thể) với `U001–U018`, `QĐ1–QĐ10` và 16 bảng Mục 4*

| Hạng mục PA02 | Thực thể đáp ứng trực tiếp (ánh xạ Mục 4) | Đánh giá độ phủ |
|---|---|---|
| **U001, U002, U016–U018** (Tài khoản & QĐ9) | E01 (`users`), E02 (`email_tokens`), E03 (`user_sessions`), E13 (`audit_logs`), E15 (`security_access_logs`) | Đủ 100%, khớp SC Tài khoản & `GĐ-09` |
| **U003** (Dùng thử & QĐ1) | E10 (`reason_codes`), E11 (`known_citations`), E14 (`api_usage_logs`), E17 (`Redis guest:quota`), E18 (`Redis acad:*`) | Đủ 100%, không lưu lịch sử |
| **U004, U005** (Kiểm tra 3 lớp, Tải nguồn & QĐ2, QĐ4–QĐ7) | E01, E04, E05, E07 (`checks`), E08 (`uploaded_files`), E09 (`check_items`), E10, E11, E14, E18 | Đủ 100%, khớp SC Lượt kiểm tra |
| **U006, U007, U008** (Báo cáo, PDF, Lịch sử & QĐ7, QĐ8) | E01, E07, E08, E09, E10, E11, E15 | Đủ 100%, hỗ trợ tự xóa tệp sau 30 ngày (`GĐ-03`) & QR (`GĐ-02`) |
| **U009** (Kiểm tra hàng loạt & QĐ3) | E01, E04, E05, E06 (`batches`), E07 (`checks`), E08, E14, E15, E16 | Đủ 100%, khớp `GĐ-10` |
| **U010, U011, U012** (Báo lỗi, Kiểm duyệt, Kho & QĐ10) | E01, E09, E11 (`known_citations`), E12 (`feedbacks`), E13 (`audit_logs`), E16 (`notifications`) | Đủ 100%, khớp `GĐ-08` & `GĐ-11` |
| **U013, U014, U015** (Quản trị, Hạn mức, Thống kê & NFR-10) | E01, E03, E04 (`role_quotas`), E05 (`user_quota_overrides`), E13, E14, E15, E16 | Đủ 100%, đáp ứng cảnh báo 80% ngân sách |

---

# MỤC 5. ĐẶC TẢ CHI TIẾT CÁC MÀN HÌNH PHỤ TRÁCH (S01, S04, S05, S09, S10)

Các màn hình tuân thủ thống nhất Design System đã trình bày tại Mục 5.1 (`PA03_PhanCuaManh_ThietKe.md`) và chuẩn endpoint `/api/v1/...` (Mục 3.4 – `PA03_PhanCuaKhang_ThietKe.md`).

---

## 5.1. Màn hình S01 – Trang chủ và Dùng thử

| Thuộc tính | Chi tiết |
|---|---|
| **Mã & Tên màn hình** | `S01` – Trang chủ và Dùng thử |
| **Vai trò truy cập** | Khách vãng lai (`STK-04` – chưa đăng nhập) |
| **Use Case & Yêu cầu** | `U003`; `FR-02`, `QĐ1`, `QĐ4`, `NFR-01`, `NFR-06`, `NFR-09`, `NFR-10` |
| **API liên kết (Mục 3.4)** | `GET /api/v1/guest/quota`, `POST /api/v1/guest/checks` |
| **Điểm vào / Điểm ra** | Vào từ URL trang chủ `/` hoặc sau khi đăng xuất (`U002`) / xóa tài khoản (`U018`). Ra sang `S02` (Đăng ký) hoặc `S03` (Đăng nhập). |
| **Ảnh tham chiếu PA02** | `PA/PA02/PA02_Nhom04/Final/media/S01.png` (Hình 5.1 PA02) |

### 5.1.1. Bố cục và thành phần giao diện

**Bảng 5.1.** *Đặc tả các thành phần giao diện trên màn hình S01*

| STT | Vùng / Thành phần | Loại control | Ràng buộc dữ liệu & Hành vi hiển thị |
|---|---|---|---|
| 1 | **Thanh điều hướng (Header)** | Navigation Bar | Logo VeriCite, công tắc `Sáng / Tối`, liên kết `Cách hoạt động`, nút `Đăng nhập` (`S03`), nút nổi bật `Đăng ký` (`S02`). |
| 2 | **Khối giới thiệu (Cột trái)** | Static Info Cards | Tiêu đề giá trị cốt lõi, giải thích nguyên tắc LLM chỉ bóc tách, 3 thẻ mô tả **Lớp 1 – Tra CSDL học thuật**, **Lớp 2 – So khớp tài liệu nguồn**, **Lớp 3 – Gợi ý tài liệu**, và 3 huy hiệu 3 nhãn chuẩn. |
| 3 | **Thẻ đếm hạn mức dùng thử** | Status Badge | Gọi `GET /api/v1/guest/quota` hiển thị `Còn X/3 lượt hôm nay` (từ Redis `guest:quota:{ip}:{yyyy-mm-dd}`). Chuyển đỏ `Còn 0/3 lượt hôm nay` khi hết lượt. |
| 4 | **Ô nhập danh mục trích dẫn** | Textarea | Dán tối đa **5 trích dẫn** (mỗi dòng 1 trích dẫn). Bộ đếm trực tiếp `N/5 trích dẫn` kèm gợi ý *"Đăng ký để kiểm tra văn bản đầy đủ đến 10.000 từ"*. |
| 5 | **Hộp thông báo gửi dữ liệu tới LLM** | Info Banner | Nêu rõ văn bản gửi tới LLM chỉ để bóc tách; nhãn do nguồn tất định quyết định. |
| 6 | **Nút `Kiểm tra (dùng 1 lượt)`** | Primary Button | Gọi `POST /api/v1/guest/checks`. Vô hiệu hóa khi ô nhập trống, vượt 5 trích dẫn, hoặc còn `0/3` lượt. |
| 7 | **Bảng Kết quả lượt dùng thử** | Data Table | Đếm nhanh `✓ X | ? Y | ! Z`; 4 cột: **Nhãn** (3 nhãn chuẩn), **Trích dẫn**, **Mã lý do** theo chuẩn `GĐ-05` (`L1-KHOP-CSDL`, `L1-SAI-TRUONG`, `L1-KHONG-TIM-THAY`, `L1-TRUNG-KHO-MA`, `L1-KHOP-DS-THAT` kèm giải thích tiếng Việt), **Nguồn** (DOI/URL mở tab mới). |
| 8 | **Thanh hành động khóa PDF** | Locked Action Bar | Nút `🔒 Xuất PDF` (bấm mở hộp thoại mời đăng ký `U003` 7a) kèm dòng *"Khách không có lịch sử, kết quả mất khi rời trang. Đăng ký miễn phí để lưu lịch sử và xuất PDF"* và nút `Đăng ký`. |

### 5.1.2. Xử lý các trạng thái biên và lỗi (`U003` kịch bản phụ)
- **Vượt 5 trích dẫn (`U003` 5a):** Viền đỏ `6/5 trích dẫn · vượt giới hạn`, thông báo đỏ mời rút gọn hoặc đăng ký; khóa nút `Kiểm tra`; **0 gọi LLM, 0 trừ lượt**.
- **Hết 3/3 lượt/ngày (`U003` 4a):** Khóa ô nhập, cảnh báo cam *"Bạn đã hết 3/3 lượt dùng thử hôm nay. Làm mới lúc 00:00"* + nút `Đăng ký miễn phí` (`HTTP 429`).
- **Lỗi dịch vụ ngoài (`U003` 4b):** Nếu LLM lỗi/timeout → báo lỗi tạm thời (`HTTP 503`) và **giữ nguyên số lượt**; nếu CSDL ngoài lỗi → gán *Chưa xác minh được* (`L1-KHONG-TRA-CUU`).

---

## 5.2. Màn hình S04 – Kiểm tra mới (kèm tải tài liệu nguồn)

| Thuộc tính | Chi tiết |
|---|---|
| **Mã & Tên màn hình** | `S04` – Kiểm tra mới (kèm tải tài liệu nguồn) |
| **Vai trò truy cập** | Sinh viên (`STK-02`), Giảng viên (`STK-03`) *(đã đăng nhập)* |
| **Use Case & Yêu cầu** | `U004`, `U005` (`<<extend>>`); `FR-03`, `FR-10`, `FR-16`, `QĐ2`, `QĐ6`, `QĐ7`, `QĐ8`, `BM1` |
| **API liên kết (Mục 3.4)** | `GET /api/v1/users/me` (lấy hạn mức còn lại), `POST /api/v1/checks` (`multipart/form-data`, trả `HTTP 202`) |
| **Điểm vào / Điểm ra** | Mặc định sau khi SV/GV đăng nhập (`S03`), hoặc từ sidebar `Kiểm tra mới`, hoặc nút `Kiểm tra lại` từ `S06`. Ra sang `S05` (Đang xử lý). |
| **Ảnh tham chiếu PA02** | `PA/PA02/PA02_Nhom04/Final/media/S04.png` (Hình 5.4 PA02) |

### 5.2.1. Bố cục và thành phần giao diện (đủ 7 trường chuẩn `BM1`)

**Bảng 5.2.** *Đặc tả các thành phần giao diện trên màn hình S04*

| STT | Vùng / Thành phần | Loại control | Ràng buộc dữ liệu & Hành vi hiển thị |
|---|---|---|---|
| 1 | **Thanh bên trái (Sidebar)** | Navigation Menu | `Kiểm tra mới`, `Lịch sử kiểm tra` (`S09`), và riêng Giảng viên có thêm `Kiểm tra hàng loạt` (`S10`). |
| 2 | **Tiêu đề đợt kiểm tra** *(BM1 trường 1)* | Text Input (Tùy chọn) | Độ dài 1–150 ký tự; bỏ trống sẽ tự lấy tên tệp tải lên hoặc mặc định `"Kiểm tra ngày dd/mm/yyyy"`. |
| 3 | **Chọn hình thức nhập (`Dán văn bản` / `Tải tệp`)** *(BM1 trường 2–4)* | Tab Switcher | • **Dán văn bản:** Textarea kèm bộ đếm `X / 10.000 từ` và `Ước tính Y / 50 mục`.<br>• **Tải tệp:** Chọn 1 tệp `.pdf`, `.docx`, `.txt` (≤ **10 MB**, kiểm tra magic bytes & lớp văn bản theo `QĐ2`). |
| 4 | **Khu vực `Tài liệu nguồn để đối chiếu câu trích` (U005)** *(BM1 trường 5)* | Multi-File Uploader | Tùy chọn. Nút `+ Thêm tài liệu nguồn` chọn nhiều tệp `.pdf` (có lớp văn bản), `.docx`, `.txt` (mỗi tệp ≤ 10 MB). Hiển thị tên, dung lượng, số trang và nút `×` gỡ bỏ. |
| 5 | **Khu vực `Chế độ rủi ro`** *(BM1 trường 6)* | Radio Card Group | • **`Thông thường` (mặc định):** ngưỡng khớp câu trích ≥ 90%.<br>• **`Học thuật nghiêm ngặt`:** ngưỡng ≥ 95%, gom mục khác *Đã xác minh* lên đầu, **không ẩn mục nào** (`QĐ7`). |
| 6 | **Thẻ `Hạn mức hôm nay` (Cột phải)** | Quota Widget | Hiển thị `Còn X / Y lượt còn lại · làm mới lúc 00:00` (SV mặc định 10, GV mặc định 20 theo `GĐ-06` hoặc theo `user_quota_overrides`). |
| 7 | **Khối xác nhận gửi dữ liệu tới LLM** *(BM1 trường 7)* | Info Box + Checkbox | Thông báo văn bản (đã bỏ thông tin định danh cá nhân theo `NFR-05`) sẽ gửi sang LLM để bóc tách; kèm **ô Checkbox bắt buộc tích chọn** (`llm_consent_given = TRUE`) mới mở khóa nút `Bắt đầu kiểm tra` (`FR-03` tiêu chí 4). |
| 8 | **Nút `Bắt đầu kiểm tra` & Ghi chú lưu trữ** | Primary Button + Caption | Gọi `POST /api/v1/checks` chuyển `Khởi tạo` → `Đang chờ xử lý` (`queued`). Ghi chú `GĐ-03`: *"Tệp tải lên tự động xoá sau 30 ngày; báo cáo vẫn được giữ trong Lịch sử cho tới khi bạn xoá"*. |

### 5.2.2. Trạng thái từ chối đầu vào (`U004` 4a, `U005` 3a–4a)
- Sai định dạng (`.png`, `.exe`), vượt 10 MB (`HTTP 413`), vượt 10.000 từ / 50 trích dẫn (`HTTP 422`), hết hạn mức (`0/10`, `HTTP 429`), hoặc thiếu checkbox xác nhận LLM → báo lỗi đỏ cụ thể từng chỉ số, **không tạo lượt, không trừ hạn mức**.
- **PDF scan (`has_text_layer = FALSE`):** Chặn tạo lượt nếu là tệp kiểm tra chính; nếu là tệp tài liệu nguồn (`Giao-trinh-scan.pdf`) thì cảnh báo cam *"Câu trích đối chiếu với tệp này sẽ mang nhãn Chưa xác minh được (`L2-NGUON-KHONG-DOC-DUOC`)"*.

> **Điểm rà soát đồng bộ PA02:** Ảnh prototype `S04.png` mới vẽ hộp thông báo LLM tĩnh mà chưa vẽ ô Checkbox tích chọn và ô Tiêu đề `BM1`. Thiết kế S04 đã bổ sung đầy đủ cả 7 trường của `BM1` để khớp 100% `FR-03` và ràng buộc `checks.llm_consent_given` ở Mục 4 (Khang).

---

## 5.3. Màn hình S05 – Đang xử lý

| Thuộc tính | Chi tiết |
|---|---|
| **Mã & Tên màn hình** | `S05` – Đang xử lý |
| **Vai trò truy cập** | Sinh viên (`STK-02`), Giảng viên (`STK-03`) *(chủ sở hữu lượt)* |
| **Use Case & Yêu cầu** | `U004`; `FR-04`, `NFR-01`, `NFR-07`, `NFR-08`, `GĐ-01` |
| **API liên kết (Mục 3.4)** | `GET /api/v1/checks/{id}/status` (Polling 1,5 giây đọc từ Redis `check:progress:{id}`), `DELETE /api/v1/checks/{id}` (hủy) |
| **Điểm vào / Điểm ra** | Vào từ `S04` (sau `HTTP 202`) hoặc mở lượt đang chạy từ `S09`. Tự động chuyển sang `S06` / `S18` khi trạng thái đạt `completed`/`archived`. |
| **Ảnh tham chiếu PA02** | `PA/PA02/PA02_Nhom04/Final/media/S05.png` (Hình 5.5 PA02) |

### 5.3.1. Bố cục và thành phần giao diện

**Bảng 5.3.** *Đặc tả các thành phần giao diện trên màn hình S05*

| STT | Vùng / Thành phần | Loại control | Ràng buộc dữ liệu & Hành vi hiển thị |
|---|---|---|---|
| 1 | **Tiêu đề phiên & Nút hủy** | Header Bar | Breadcrumb `Kiểm tra mới / Đang xử lý`, tên tệp, `Mã lượt VC-2026-00042 · Chế độ · N mục đã tách`, nút `Huỷ lượt kiểm tra`. |
| 2 | **Thanh tiến độ tổng** | Progress Bar | Hiển thị `Công đoạn k/4 · P%`, cập nhật tự động mỗi **1,5 giây** (`GĐ-01`) từ `GET /api/v1/checks/{id}/status`. |
| 3 | **4 công đoạn khớp SC Lượt kiểm tra** | Vertical Stepper | Phản ánh chính xác chuyển trạng thái `queued` → `extracting` → `verifying` → `completed` (hoặc `failed`):<br>1. **Tách thông tin (`extracting`):** LLM bóc tách + kiểm tra bám văn bản (thử lại tối đa `max_retries = 2`, tức tổng 3 lần thử).<br>2. **Tra cứu CSDL học thuật (`verifying` – Lớp 1):** tiến độ `k/n` trên Kho nội bộ + CrossRef, Semantic Scholar, OpenAlex.<br>3. **So khớp tài liệu nguồn (`verifying` – Lớp 2):** tiến độ câu trích trên tệp nguồn (hoặc *Bỏ qua*).<br>4. **Tổng hợp báo cáo (`verifying` → `completed`):** gán nhãn, xếp mức cảnh báo, gợi ý Lớp 3. |
| 4 | **Thẻ `Đã tách được` (Cột phải)** | Summary Card | Hiển thị số `Trích dẫn`, `Câu trích`, `Nhận định`, `Tổng` ngay sau công đoạn 1. |
| 5 | **Thẻ ghi chú vận hành** | Info Cards | • *"Bạn có thể rời trang. Báo cáo được lưu vào Lịch sử kiểm tra khi hoàn tất."*<br>• *"LLM chỉ dùng ở công đoạn 1. Công đoạn 2–4 dùng nguồn tất định."* (`NFR-07`). |

### 5.3.2. Xử lý trạng thái lỗi (`failed`, `U004` 5a, `NFR-08`)
- Khi LLM hết thời gian chờ (> 60s), lỗi 503, sai schema quá 2 lần thử lại hoặc phát hiện > 50 trích dẫn sau bước bóc tách: công đoạn 1 báo `× Lỗi`, công đoạn 2–4 báo `Dừng` (*"Không tạo báo cáo dở dang"*), hiển thị khung cảnh báo đỏ kèm nút `Thử lại`, và thẻ cột phải xác nhận **`HẠN MỨC HÔM NAY: không đổi sau lượt lỗi`** (`quota_deducted = FALSE`, hoàn `-1` trên Redis `user:quota:{user_id}:{date}`).

---

## 5.4. Màn hình S09 – Lịch sử kiểm tra

| Thuộc tính | Chi tiết |
|---|---|
| **Mã & Tên màn hình** | `S09` – Lịch sử kiểm tra |
| **Vai trò truy cập** | Sinh viên (`STK-02`), Giảng viên (`STK-03`) *(chỉ thấy lượt của mình)* |
| **Use Case & Yêu cầu** | `U008`; `FR-12`, `QĐ8`, `NFR-03`, `NFR-05`, `GĐ-03` |
| **API liên kết (Mục 3.4)** | `GET /api/v1/checks` (danh sách phân trang), `GET /api/v1/checks/{id}` (mở báo cáo), `DELETE /api/v1/checks/{id}` (xóa vĩnh viễn) |
| **Điểm vào / Điểm ra** | Vào từ sidebar `Lịch sử kiểm tra` hoặc breadcrumb ở `S06`/`S18`. Ra sang `S06`/`S18` hoặc `S04`. |
| **Ảnh tham chiếu PA02** | `PA/PA02/PA02_Nhom04/Final/media/S10.png` (Hình 5.10 PA02) |

### 5.4.1. Bố cục và thành phần giao diện

**Bảng 5.4.** *Đặc tả các thành phần giao diện trên màn hình S09*

| STT | Vùng / Thành phần | Loại control | Ràng buộc dữ liệu & Hành vi hiển thị |
|---|---|---|---|
| 1 | **Thanh tìm kiếm & lọc** | Search + Dropdown | Tìm theo tên tệp/mã lượt (`VC-2026-...`), lọc chế độ (`Mọi chế độ`, `Thông thường`, `Học thuật nghiêm ngặt`). |
| 2 | **Biểu ngữ chính sách 30 ngày (`GĐ-03`)** | Info Banner | *"Tệp tải lên tự động xoá sau 30 ngày; bạn có thể xoá ngay. Báo cáo vẫn xem được sau khi tệp bị xoá."* |
| 3 | **Bảng danh sách lịch sử** | Data Table (Phân trang) | Sắp xếp `created_at DESC`, phản hồi ≤ 3s (`NFR-03`). 6 cột: (1) Thời điểm + `check_code`, (2) Tên tệp/đoạn đầu (bấm mở `S06`/`S18`), (3) Chế độ rủi ro, (4) Số mục 3 nhãn (`✓`, `?`, `!`), (5) Trạng thái tệp tải lên — **phân biệt rõ theo `GĐ-03`**: `2 tệp · tự xoá sau N ngày` (khi `files_purged_at IS NULL`) vs `Tệp đã tự xoá sau 30 ngày · còn báo cáo` (khi `files_purged_at IS NOT NULL`), (6) Nút `Mở báo cáo` và nút đỏ `Xoá`. |
| 4 | **Hộp thoại xác nhận xóa vĩnh viễn (`U008`)** | Confirmation Modal | Cảnh báo thao tác này **xóa hẳn (HARD DELETE) cả báo cáo lẫn mọi tệp đã tải lên** (khác với tự xóa tệp sau 30 ngày của `GĐ-03`), yêu cầu tích checkbox `Tôi hiểu dữ liệu sẽ không thể khôi phục` trước khi bật nút đỏ `Xoá vĩnh viễn` gọi `DELETE /api/v1/checks/{id}`. |

### 5.4.2. Trạng thái biên & bảo mật (`U008` 2a, 4a/8a, `NFR-05`)
- Danh sách trống hiển thị lời mời kèm nút dẫn về `S04`.
- Truy cập/xóa trái quyền `check_id` của người dùng khác bị chặn ở server (`HTTP 403`/`404`) và ghi vào `security_access_logs` (`E15`).

---

## 5.5. Màn hình S10 – Kiểm tra hàng loạt

| Thuộc tính | Chi tiết |
|---|---|
| **Mã & Tên màn hình** | `S10` – Kiểm tra hàng loạt |
| **Vai trò truy cập** | **Chỉ Giảng viên (`lecturer`)** *(vai khác gọi `POST/GET /api/v1/batches` bị chặn `HTTP 403` → chuyển `S17` và ghi `security_access_logs`)* |
| **Use Case & Yêu cầu** | `U009`; `FR-13`, `FR-16`, `QĐ2`, `QĐ3`, `NFR-03`, `NFR-05`, `NFR-08`, `GĐ-01`, `GĐ-06`, `GĐ-10` |
| **API liên kết (Mục 3.4)** | `POST /api/v1/batches`, `GET /api/v1/batches`, `GET /api/v1/batches/{id}` (Polling 1,5s cho tiến độ & bảng tổng hợp) |
| **Điểm vào / Điểm ra** | Giảng viên chọn `Kiểm tra hàng loạt` trên sidebar. Mở `S06`/`S18` hoặc `S08` (PDF) cho từng tệp con. |
| **Ảnh tham chiếu PA02** | `PA/PA02/PA02_Nhom04/Final/media/S11.png` (Hình 5.11 PA02) |

### 5.5.1. Bố cục và thành phần giao diện

**Bảng 5.5.** *Đặc tả các thành phần giao diện trên màn hình S10*

| STT | Vùng / Thành phần | Loại control | Ràng buộc dữ liệu & Hành vi hiển thị |
|---|---|---|---|
| 1 | **Tiêu đề & Thẻ hạn mức đợt** | Header + Quota Badge | *"Chỉ dành cho giảng viên. Tối đa 30 tệp PDF/DOCX mỗi đợt (`QĐ3`, `GĐ-10`); mỗi tệp tuân theo giới hạn 10 MB, 10.000 từ, 50 trích dẫn."* Hiển thị `Còn X/Y lượt hôm nay · đợt này dùng N lượt`. |
| 2 | **Cột trái – Thiết lập đợt** | Form Panel | Vùng chọn nhiều tệp (`N / 30 tệp đã chọn`, chỉ nhận `.pdf`, `.docx` theo `GĐ-10`), dropdown `Chế độ rủi ro`, vùng `Tài liệu nguồn dùng chung` (tùy chọn), khối xác nhận gửi LLM + Checkbox, nút `Bắt đầu kiểm tra hàng loạt` gọi `POST /api/v1/batches`. |
| 3 | **Cột phải (Trên) – Tiến độ đợt** | Batch Progress Bar | `Đã xong K / N tệp (A hoàn tất · B lỗi · C đang xử lý · D chờ)` cập nhật mỗi **1,5 giây** (`GĐ-01`) qua `GET /api/v1/batches/{id}`. |
| 4 | **Cột phải (Dưới) – Bảng Tổng hợp theo tệp** | Summary Data Table | Cột: **Tệp**, **Trạng thái** (`✓ Hoàn tất`, `Đang xử lý`, `Chờ`, hoặc `× Lỗi` kèm lý do cụ thể như PDF có mật khẩu / vượt 10.000 từ), **Số mục theo nhãn** (`✓`, `?`, `!`), **Thao tác** (`Xem báo cáo` → `S06`/`S18`, `Xuất PDF` → `S08`, hoặc `Thử lại`). |
| 5 | **Ghi chú xử lý nền** | Info Banner | *"Bạn có thể đóng trình duyệt; mở lại vẫn thấy tiến độ và kết quả. Mỗi tệp trừ 1 lượt (`GĐ-10`); tệp lỗi không bị trừ hạn mức (`NFR-08`)."* |

### 5.5.2. Trạng thái biên & cô lập lỗi (`U009` 1a, 4a, 5a, 6a)
- Chọn `> 30` tệp (`31/30`) hoặc hạn mức còn lại `<` số tệp đã chọn → từ chối ngay từ đầu, **0 gọi LLM, 0 trừ hạn mức**.
- Lỗi 1 tệp cục bộ (PDF hỏng, PDF có mật khẩu, PDF scan, vượt 10.000 từ, hoặc lỗi LLM) chỉ đánh dấu `× Lỗi` cho đúng tệp đó và hoàn 1 lượt hạn mức; các tệp hợp lệ còn lại chạy trên queue `batch_check` vẫn hoàn tất bình thường.

---

# MỤC 6. ĐỀ XUẤT PHƯƠNG ÁN CHỐT GIẢ ĐỊNH THIẾT KẾ (GĐ-01 & GĐ-10)

## 6.1. Giả định GĐ-01: Cơ chế cập nhật tiến độ bằng Polling chu kỳ 1,5 giây

- **So sánh kỹ thuật:**

| Tiêu chí | Phương án A: HTTP Polling 1,5 giây *(Đề xuất chốt)* | Phương án B: SSE | Phương án C: WebSocket |
|---|---|---|---|
| **Độ phức tạp cài đặt** | **Thấp nhất:** Dùng ngay `GET /api/v1/checks/{id}/status` và `GET /api/v1/batches/{id}` đọc trực tiếp Redis `check:progress:{id}` (Mục 4.2.5 của Khang). | Trung bình (cần Redis Pub/Sub + tắt Nginx buffering). | Cao (thừa công năng 2 chiều, tốn RAM giữ socket). |
| **Hiệu năng trên VPS 2 vCPU / 4 GB RAM (`NFR-03`)** | **Tốt:** 30 người dùng đồng thời = tối đa `20 req/s` đọc Redis (< 1 KB JSON), CPU < 5%, không chạm PostgreSQL. | Dễ đứt kết nối qua proxy/mạng di động. | Tốn tài nguyên quản lý connection. |
| **Khôi phục khi đóng tab / rớt mạng (`U009` 5a)** | **Tự nhiên 100%**, không cần viết thêm logic reconnect. | Cần tự xử lý `Last-Event-ID`. | Cần tự xử lý reconnect + resync. |

- **Chốt `GĐ-01`:** **GIỮ NGUYÊN Polling 1,5 giây** (dừng ngay khi đạt `completed`/`archived`/`failed`; giảm nhịp xuống 5 giây khi tab ẩn qua `Page Visibility API`). Đồng bộ với **Mục 3.2, Mục 3.4, Mục 4.2.5 (`check:progress:{id}`), Màn `S05`, Màn `S10`**.

## 6.2. Giả định GĐ-10: Mỗi tệp hàng loạt là một lượt; đợt chỉ nhận PDF, DOCX

- **Phân tích đồng bộ với `GĐ-06` (Khang) và `PA02`:**
  1. **Mỗi tệp hàng loạt = 1 `Lượt kiểm tra` con (`checks.batch_id`):** Hoàn toàn khớp bảng `batches` & `checks` (Mục 4 – Khang), khớp `TC27` (Mạnh) và tái sử dụng 100% luồng xem báo cáo (`S06`) + xuất PDF (`S08`).
  2. **Chỉ nhận định dạng `PDF, DOCX` cho đợt hàng loạt:** Khớp đúng `FR-13` (PA02) và `POST /api/v1/batches` (Mục 3.4 – Khang). *(Cần đồng bộ nhỏ ở `U009` bước 2 bỏ `.txt` và đổi mẫu `Nhom03_Hoang-Van-E.txt` → `.docx` khi cập nhật PA02).*
  3. **Xử lý xung đột giữa `GĐ-10` (1 tệp = 1 lượt), `QĐ3` (30 tệp/đợt) và `GĐ-06` (Giảng viên mặc định 20 lượt/ngày):** Đồng thuận cao với phân tích của Vương Hữu Khang tại `GĐ-06` (Mục 1 `PA03_PhanCuaKhang_ThietKe.md`):
     - **Phương án A (Khuyến nghị giữ chặt trần 10 USD theo `NFR-10`):** Giữ `role_quotas.lecturer = 20` lượt/ngày; khi Giảng viên cần chấm lớp 30 bài (hoặc chạy `TC27`), Quản trị viên cấp ngoại lệ `≥ 30` lượt/ngày qua bảng `user_quota_overrides` tại màn `S15`.
     - **Phương án B:** Nâng riêng mặc định `lecturer.daily_check_limit = 60` lượt/ngày (đủ 2 đợt 30 bài/ngày), giữ Moderator/Admin ở 20 lượt/ngày.
- **Mục bị ảnh hưởng:** PA03 (Mục 2 `E06`/`E07`, Mục 4 `batches`/`checks`/`role_quotas`, Màn `S10`, `GĐ-06`), PA04 (`TC27`, `TC28`, `TC32`, Phụ lục B), PA02 (`U009`).

---

# PHỤ LỤC: KẾT QUẢ RÀ CHÉO PHẦN PA03 CỦA TV3 (TẠ QUANG MẠNH) – MÀN S06, S07, S18

Theo bảng rà chéo Mục 1 file phân công (*Minh rà phần của Mạnh: Màn `S06`, `S07`, `S18` khớp kết quả 3 lớp và nhãn*), TV2 đã rà soát trực tiếp tệp `PA/PA03/PA03_PhanCuaManh_ThietKe.md` (nhánh `taquangmanh098-ctrl-patch-3`):

| STT | Tiêu chí đối chiếu trên `S06`, `S07`, `S18` | Kết quả rà trên bản của Mạnh | Nhận xét & Góp ý nhỏ để hoàn hảo khi ghép |
|:---:|---|:---:|---|
| 1 | **Đủ 3 nhãn chuẩn viết nghiêng & Design System (`QĐ4`, `NFR-09`)** | **Đạt ✅** | Đúng chữ (*Đã xác minh*, *Chưa xác minh được*, *Mâu thuẫn với nguồn*), đúng mã màu `#15803D`/`#B45309`/`#B91C1C` và đủ 3 yếu tố màu + chữ + icon. |
| 2 | **Đủ kết quả cả 3 lớp kiểm chứng trên `S06` (`FR-05`–`FR-09`)** | **Đạt ✅** | Thể hiện đủ Lớp 1 (trường sai/đúng, link DOI), Lớp 2 (tô sáng từ khác biệt khi < 100% theo `QĐ6`), Lớp 3 (tối đa 5 gợi ý kèm dòng *"chỉ để tự tham khảo, không phải bằng chứng"* theo `QĐ5`). |
| 3 | **Quy định `QĐ7` trên `S18` (Chế độ Học thuật nghiêm ngặt)** | **Đạt ✅** | Ghi rõ ngưỡng `95%`, chuyển câu trích `92%` sang *Mâu thuẫn với nguồn*, gom nhóm *"Cần xử lý khẩn cấp (K)"* lên đầu và giữ đủ `K + M = N` không ẩn mục nào. |
| 4 | **Quy định `QĐ10` và `GĐ-08` trên `S07` (Báo kết quả sai)** | **Đạt ✅** | Đã bổ sung trường **Đề xuất** (`GĐ-08`), chặn báo trùng, giữ nguyên nhãn gốc sau khi gửi. |
| 5 | **Siêu dữ liệu truy vết (`NFR-06`) & Bảo mật (`NFR-05`)** | **Đạt ✅** | Có phiên bản LLM, prompt, thời điểm tra cứu; trả `403`/`404` + ghi log khi truy cập trái quyền. |
| 6 | **Đồng bộ mã lý do `GĐ-05` & tên API `/api/v1/...` (góp ý nhỏ cho Mạnh)** | **Cần bổ sung nhẹ ⚠️** | Trong `S06`, Mạnh nên nhắc rõ dùng đúng **13 mã lý do chuẩn `GĐ-05`** (`L1-SAI-TRUONG`, `L1-TRUNG-KHO-MA`, `L2-SAI-LECH-CAU-TRICH`...) của Khang; và trong `PA04_PhanCuaManh_KiemThu.md` (dòng 54) có thể chốt luôn theo `/api/v1/checks/{id}` và `/api/v1/checks/{id}/pdf` Khang đã chốt ở Mục 3.4. |
