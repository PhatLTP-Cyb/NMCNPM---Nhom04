# TÀI LIỆU THIẾT KẾ – HỆ THỐNG VERICITE

**Môn học:** Nhập môn Công nghệ phần mềm (Lớp 24_3) · **Nhóm:** 04 · **Đồ án:** PA03 (theo *Template#2-ThietKe-Compact-2019*)

---

## Mục lục

- 1 Bảng đánh giá thành viên
    - 1.1 Mức độ đóng góp
    - 1.2 Bảng phân công
- 2 Mô hình quan niệm
    - 2.1 Mục đích và ánh xạ 1-1 với Thiết kế dữ liệu (Mục 4)
    - 2.2 Sơ đồ Mô hình quan niệm (18 thực thể)
    - 2.3 Đặc tả chi tiết 18 thực thể ngữ nghĩa
    - 2.4 Bảng các mối quan hệ và bản số (Relationships & Cardinality)
    - 2.5 Bảng kiểm tra độ phủ 18 Use Case & 10 Quy định nghiệp vụ
- 3 Thiết kế kiến trúc
    - 3.1 Cây phân rã hệ thống
    - 3.2 Kiến trúc triển khai
    - 3.3 Các điểm đặc biệt trong kiến trúc
    - 3.4 Thiết kế REST API
- 4 Thiết kế dữ liệu
    - 4.1 Sơ đồ dữ liệu (ERD – 16 bảng PostgreSQL 16)
    - 4.2 Đặc tả dữ liệu
- 5 Thiết kế giao diện người dùng
    - 5.1 Nguyên tắc chung thiết kế giao diện người dùng (UI Design)
    - 5.2 Sơ đồ màn hình (Screen Flow)
    - 5.3 Danh sách 21 màn hình
    - 5.4 Đặc tả màn hình
- 6 Các giả định thiết kế
    - 6.1 Bảng tổng hợp 12 giả định
    - 6.2 Các quyết định có ảnh hưởng lớn
    - 6.3 Phân tích phương án chi tiết
- Phụ lục A. Ma trận truy vết use case → màn hình → API → bảng dữ liệu

---

## 1 Bảng đánh giá thành viên

### 1.1 Mức độ đóng góp

| MSSV | Họ tên | % đóng góp (tối đa 100%) |
|---|---|---|
| 24120115 | Lê Tấn Phát (nhóm trưởng) | 25 % |
| 24120091 | Lâm Duy Minh | 25 % |
| 24120089 | Tạ Quang Mạnh | 25 % |
| 24120070 | Vương Hữu Khang | 25 % |
| | **Tổng** | **100 %** |

### 1.2 Bảng phân công

| MSSV | Họ tên | Phần phụ trách trong PA03 | Giả định đề xuất (Mục 6) |
|---|---|---|---|
| 24120115 | Lê Tấn Phát | Mục 1; Mục 3.1–3.3 (cây phân rã, kiến trúc triển khai, điểm đặc biệt); đặc tả màn hình S02, S03, S17, S19, S20, S21; Phụ lục A; chủ trì chốt Mục 6; ghép tài liệu, kiểm tra nhất quán | GĐ-07, GĐ-09, GĐ-12 |
| 24120091 | Lâm Duy Minh | Mục 2 (mô hình quan niệm 18 thực thể); đặc tả màn hình S01, S04, S05, S09, S10 | GĐ-01, GĐ-10 |
| 24120089 | Tạ Quang Mạnh | Mục 5.1–5.3 (nguyên tắc giao diện, sơ đồ màn hình, danh sách 21 màn hình); đặc tả màn hình S06, S07, S08, S11–S16, S18 | GĐ-02, GĐ-08, GĐ-11 |
| 24120070 | Vương Hữu Khang | Mục 3.4 (thiết kế REST API); Mục 4 (ERD 16 bảng, đặc tả dữ liệu, JSONB, kho tệp, Redis, dữ liệu khởi tạo) | GĐ-03, GĐ-04, GĐ-05, GĐ-06 |


---

## 2 Mô hình quan niệm


### 2.1 Mục đích và ánh xạ 1-1 với Thiết kế dữ liệu (Mục 4)

Mô hình quan niệm biểu diễn **18 thực thể ngữ nghĩa cốt lõi** trong miền bài toán VeriCite và các mối liên hệ nghiệp vụ giữa chúng, bao phủ đầy đủ `18 use case`, `18 FR`, `11 NFR`, `QĐ1–QĐ10` và `4 sơ đồ trạng thái` của PA02. Để bảo đảm nhất quán, 18 thực thể ngữ nghĩa được tổ chức thành **5 phân nhóm nghiệp vụ** và **ánh xạ trực tiếp 1-1 sang Mục 4 (Thiết kế dữ liệu)**:

- **16 thực thể bền vững** ánh xạ 1-1 sang **16 bảng PostgreSQL 16** (Mục 4.1–4.2.1):
  - *Nhóm 1 – Tài khoản, Xác thực & Hạn mức (5 thực thể):* `E01 Người dùng (users)`, `E02 Token email (email_tokens)`, `E03 Phiên đăng nhập (user_sessions)`, `E04 Hạn mức theo vai (role_quotas)`, `E05 Hạn mức cá biệt (user_quota_overrides)`. *(Vai trò RBAC biểu diễn bằng kiểu liệt kê `user_role_enum` trên `users` và `role_quotas`.)*
  - *Nhóm 2 – Kiểm tra nội dung 3 lớp & Tệp (5 thực thể):* `E06 Đợt kiểm tra hàng loạt (batches)`, `E07 Lượt kiểm tra (checks)`, `E08 Tệp tải lên (uploaded_files)`, `E09 Mục kiểm chứng (check_items)`, `E10 Mã lý do chuẩn (reason_codes)`. *(Chi tiết sai lệch trường Lớp 1, mảng diff tô sáng Lớp 2 và danh sách tối đa 5 gợi ý tài liệu Lớp 3 lưu trong cột `JSONB` `check_items.verification_detail`.)*
  - *Nhóm 3 – Kho tri thức & Phản hồi kiểm duyệt (2 thực thể):* `E11 Kho trích dẫn (known_citations – gồm Kho trích dẫn ma & Danh sách trích dẫn thật đã xác nhận)`, `E12 Phiếu báo lỗi (feedbacks)`.
  - *Nhóm 4 – Kiểm toán, Chi phí, Bảo mật & Thông báo (4 thực thể):* `E13 Nhật ký kiểm toán (audit_logs)`, `E14 Nhật ký sử dụng API (api_usage_logs)`, `E15 Nhật ký bảo mật (security_access_logs)`, `E16 Thông báo (notifications)`.
- **2 thực thể tạm thời / bộ đệm tốc độ cao** triển khai trên **Redis 7** (Mục 4.2.5):
  - *Nhóm 5 – Trạng thái tạm & Bộ đệm Redis (2 thực thể):* `E17 Phiên dùng thử khách (Redis: guest:quota:{ip}:{date})`, `E18 Bộ đệm CSDL học thuật (Redis: acad:doi:* / acad:query:*, TTL 7 ngày theo GĐ-04)`.

### 2.2 Sơ đồ Mô hình quan niệm (18 thực thể)

![Hình 2.1. Sơ đồ Mô hình quan niệm hệ thống VeriCite (18 thực thể)](PA03_Nhom04_MoHinhQuanNiem.png)

*Hình 2.1. Sơ đồ Mô hình quan niệm (Conceptual Model / EER) của hệ thống VeriCite gồm 18 thực thể ngữ nghĩa ánh xạ 1-1 sang 16 bảng PostgreSQL + Redis 7 ở Mục 4.*

### 2.3 Đặc tả chi tiết 18 thực thể ngữ nghĩa

**Bảng 2.1.** *Danh mục và đặc tả 18 thực thể ngữ nghĩa (đồng bộ 1-1 với Mục 4)*

| STT | Mã | Tên thực thể (Tiếng Việt / Ánh xạ Mục 4) | Phân nhóm | Thuộc tính ngữ nghĩa cốt lõi | Vòng đời / Ràng buộc nghiệp vụ | Use Case & QĐ liên quan |
|---|---|---|---|---|---|---|
| 1 | E01 | **Người dùng** (`users`) | Nhóm 1: Tài khoản & Hạn mức | Mã người dùng (`id`), Email (duy nhất), Họ tên, Mật khẩu băm `Argon2id`, Vai trò (`student`/`lecturer`/`moderator`/`admin`), Số lần sai mật khẩu, Mốc mở khóa tạm, Trạng thái, Ngày tạo | 4 trạng thái lưu (`unverified`, `active`, `locked_temporary` 15p sau 5 lần sai, `locked_permanent`) + xóa hẳn (*Đã xóa*) theo `GĐ-09` (`ON DELETE CASCADE` dữ liệu cá nhân, `SET NULL` phiếu báo lỗi & log). Khớp Bảng 4.23 PA02. | U001, U002, U013, U016–U018; QĐ8, QĐ9, GĐ-09 |
| 2 | E02 | **Token email** (`email_tokens`) | Nhóm 1: Tài khoản & Hạn mức | Mã token, Người dùng sở hữu, Mã băm SHA-256 token, Loại (`activation` 24h / `password_reset` 30p), Mốc hết hạn, Thời điểm đã dùng | Dùng 1 lần duy nhất (`used_at`), lưu dạng băm (`NFR-04`). Tài khoản quá 24h chưa kích hoạt bị cron xóa bản ghi rác (`U016`). | U001, U016, U017; FR-18, QĐ9 |
| 3 | E03 | **Phiên đăng nhập** (`user_sessions`) | Nhóm 1: Tài khoản & Hạn mức | Mã phiên, Người dùng, Mã băm SHA-256 Refresh Token, User-Agent, Địa chỉ IP, Thời điểm hết hạn, Mốc thu hồi (`revoked_at`) | Thu hồi tức thì toàn bộ phiên khi đăng xuất (`U002`), đặt lại mật khẩu (`U017`), bị Admin khóa (`U013`) hoặc xóa tài khoản (`U018`). | U002, U013, U017, U018; NFR-04, NFR-05 |
| 4 | E04 | **Hạn mức theo vai** (`role_quotas`) | Nhóm 1: Tài khoản & Hạn mức | Vai trò (`PK`), Số lượt tối đa/ngày (SV: 10; GV: 60; Mod/Admin: 20 theo `GĐ-06`), Trích dẫn/lượt (≤ 50), Từ/lượt (≤ 10.000), Dung lượng tệp (≤ 10 MB), Số tệp hàng loạt/đợt (GV: 30) | Áp dụng mặc định cho mọi tài khoản theo vai trò; cập nhật bởi Quản trị viên ở `S15`, có hiệu lực ngay lượt kế tiếp (`U014`). | U004, U009, U014; FR-16, QĐ2, QĐ3, GĐ-06 |
| 5 | E05 | **Hạn mức cá biệt** (`user_quota_overrides`) | Nhóm 1: Tài khoản & Hạn mức | Người dùng (`PK/FK`), Số lượt tối đa/ngày riêng, Số trích dẫn tối đa/lượt riêng (≤ 50), Lý do cấp ngoại lệ, Quản trị viên cập nhật | Ghi đè `role_quotas` cho tài khoản cụ thể (ví dụ cấp thêm lượt cho một giảng viên chấm nhiều lớp trong cùng ngày). | U004, U009, U014; FR-16, GĐ-06 |
| 6 | E06 | **Đợt kiểm tra hàng loạt** (`batches`) | Nhóm 2: Kiểm tra 3 lớp & Tệp | Mã đợt (`VB-yyyy-xxxxx`), Giảng viên tạo, Tiêu đề đợt, Chế độ rủi ro, Tổng số tệp (1–30), Số tệp hoàn tất, Số tệp lỗi, Trạng thái (`queued`/`processing`/`completed`/`failed`) | Chỉ vai `lecturer` tạo được (`U009`). Cô lập lỗi từng tệp; lỗi 1 tệp không dừng các tệp còn lại (`QĐ3`, `NFR-08`). Theo `GĐ-10`, mỗi tệp tương ứng 1 bản ghi `checks` con. | U009; FR-13, QĐ3, GĐ-10 |
| 7 | E07 | **Lượt kiểm tra** (`checks`) | Nhóm 2: Kiểm tra 3 lớp & Tệp | Mã lượt (`VC-yyyy-xxxxx`), Chủ sở hữu, Đợt hàng loạt (`batch_id` nullable), Tiêu đề (`BM1`), Hình thức nhập (`paste_text`/`file_upload`), Chế độ rủi ro (`normal` 90% / `strict_academic` 95%), Cờ đồng ý LLM, Trạng thái, Công đoạn & % tiến độ, Số từ, Số trích dẫn, `summary_json`, `raw_text_snapshot`, Phiên bản LLM & Prompt, Mã băm `pdf_sha256` (`GĐ-02`), Cờ `quota_deducted`, Mốc dọn tệp `files_purged_at` (`GĐ-03`) | 7 trạng thái lưu (`initialized`, `queued`, `extracting`, `verifying`, `completed`, `archived`, `failed`) + xóa hẳn khi bấm xóa (`U008`). Khớp Bảng 4.21 PA02. Sau 30 ngày giữ báo cáo (`archived`), chỉ xóa tệp & `raw_text_snapshot` (`GĐ-03`). Lượt `failed` không trừ hạn mức (`NFR-08`). | U004–U009; FR-03–FR-13, QĐ2, QĐ4, QĐ7, QĐ8, GĐ-01, GĐ-02, GĐ-03 |
| 8 | E08 | **Tệp tải lên** (`uploaded_files`) | Nhóm 2: Kiểm tra 3 lớp & Tệp | Mã tệp, Lượt kiểm tra, Chủ sở hữu, Phân loại (`submission` / `source_document`), Tên gốc, Đường dẫn lưu ngoài webroot, MIME (PDF/DOCX/TXT), Dung lượng (≤ 10 MB), SHA-256, Cờ có lớp văn bản (`has_text_layer`), Mốc hết hạn (`+30 ngày`), Mốc xóa vật lý (`deleted_at`) | PDF scan (`has_text_layer = FALSE`) bị từ chối nếu là tệp kiểm tra chính hoặc cảnh báo nếu là tài liệu nguồn (`U004`, `U005`). Cron Celery Beat tự xóa vật lý sau 30 ngày (`QĐ8`, `GĐ-03`). | U004, U005, U008, U009; FR-03, FR-07, FR-12, QĐ2, QĐ8, GĐ-03 |
| 9 | E09 | **Mục kiểm chứng** (`check_items`) | Nhóm 2: Kiểm tra 3 lớp & Tệp | Mã mục, Lượt kiểm tra, Thứ tự (`item_order`), Loại (`citation`/`quote`/`claim`), Nội dung nguyên văn (`raw_text`), Tọa độ ký tự (`char_start`, `char_end`), Lớp kiểm chứng (1/2/3), Nhãn chuẩn (*Đã xác minh* / *Chưa xác minh được* / *Mâu thuẫn với nguồn*), Mã lý do, Giải thích tiếng Việt, Liên kết nguồn, Tham chiếu kho (`known_citation_id`), Điểm tương đồng (%) Lớp 2, `extracted_fields` (JSONB), `verification_detail` (JSONB – gồm trường sai Lớp 1, diff từ Lớp 2, tối đa 5 gợi ý Lớp 3) | Mọi mục mang đúng 1 nhãn + 1 mã lý do (`QĐ4`). Ràng buộc cứng `QĐ5`: Lớp 3 không bao giờ mang nhãn *Đã xác minh*. Phải bám văn bản gốc 100% (`FR-04`). Không ẩn mục nào (`QĐ7`). | U004–U007, U010; FR-04–FR-11, QĐ4–QĐ7 |
| 10 | E10 | **Mã lý do chuẩn** (`reason_codes`) | Nhóm 2: Kiểm tra 3 lớp & Tệp | Mã lý do (`PK` – 13 mã dạng `L{1\|2\|3}-...` theo `GĐ-05`), Lớp áp dụng (1/2/3), Nhãn mặc định, Độ ưu tiên cảnh báo (1–5), Tiêu đề & Mô tả tiếng Việt, Mã cũ `legacy_bm2_code` | Chuẩn hóa đồng bộ giữa web (`S06`, `S18`), bản xuất PDF (`S08`) và thống kê (`NFR-06`, `GĐ-05`). | U003, U004, U006, U007; FR-09, NFR-06, GĐ-05 |
| 11 | E11 | **Kho trích dẫn** (`known_citations`) | Nhóm 3: Kho tri thức & Phản hồi | Mã bản ghi, Dấu vân tay SHA-256 (`fingerprint_hash` – duy nhất), Loại kho (`ghost` – Kho trích dẫn ma / `verified_real` – Danh sách trích dẫn thật), Trạng thái (`confirmed_ghost`/`verified_real`/`disputed`/`removed`), Siêu dữ liệu chuẩn hóa (tiêu đề, tác giả, năm, tạp chí, DOI), Liên kết bằng chứng (`evidence_url` – **bắt buộc** với `verified_real`), Ghi chú Moderator | Khớp Bảng 4.24 PA02. Tra ưu tiên trước CSDL ngoài ở Lớp 1 (`FR-05`): trùng `ghost` → `L1-TRUNG-KHO-MA` (0 gọi CSDL ngoài); trùng `verified_real` → `L1-KHOP-DS-THAT`. Không lưu văn bản người dùng (`U012`). | U003, U004, U011, U012; FR-05, FR-15, QĐ4, QĐ10 |
| 12 | E12 | **Phiếu báo lỗi** (`feedbacks`) | Nhóm 3: Kho tri thức & Phản hồi | Mã phiếu (`FB-yyyy-xxxxx`), Mục bị báo, Người báo (`SET NULL` khi xóa tài khoản theo `GĐ-09`), Loại lỗi (`wrong_label`/`wrong_source`/`other`), Giải trình (10–1000 ký tự), Bằng chứng URL, Trạng thái (`pending`/`reviewing`/`accepted`/`rejected`/`closed`), Moderator giữ khóa & `locked_at` (30 phút – `GĐ-11`), Quyết định & Lý do duyệt | Khớp Bảng 4.22 PA02. Ràng buộc `UNIQUE(check_item_id, user_id)` chống báo lỗi trùng (`U010` 1a). Gửi phiếu không đổi nhãn gốc ngay (`QĐ10`). | U010, U011; FR-14, FR-15, QĐ10, GĐ-08, GĐ-09, GĐ-11 |
| 13 | E13 | **Nhật ký kiểm toán** (`audit_logs`) | Nhóm 4: Kiểm toán & Giám sát | Mã nhật ký tự tăng, Người thực hiện (`actor_id`, `SET NULL`), Vai trò, Hành động (`APPROVE_FEEDBACK_GHOST`, `UPDATE_CITATION`, `LOCK_USER`, `UPDATE_QUOTA`, `DELETE_ACCOUNT`...), Bảng & ID đối tượng, Lý do bắt buộc (`QĐ10`), Dữ liệu trước/sau (`diff_payload` JSONB), Thời điểm | Chỉ ghi thêm (append-only), phục vụ truy vết toàn bộ thao tác duyệt kho, phân quyền, cấu hình hạn mức và xóa tài khoản (`U011`–`U014`, `U018`). | U011–U014, U018; FR-15, FR-16, QĐ10 |
| 14 | E14 | **Nhật ký sử dụng API** (`api_usage_logs`) | Nhóm 4: Kiểm toán & Giám sát | Mã nhật ký, Lượt kiểm tra (`NULL` nếu khách dùng thử), Nhà cung cấp (`llm`/`crossref`/`semantic_scholar`/`openalex`), Mô hình/Endpoint, Prompt & Completion Tokens, Chi phí USD (`NUMERIC(10,6)`), Cờ `cache_hit`, Mã HTTP, Độ trễ (ms), Cờ thành công/Mã lỗi, Thời điểm | Phục vụ Dashboard Quản trị viên `S16` (`U015`, `FR-17`) và kích hoạt cảnh báo khi chi phí chạm 80% trần 10 USD (`NFR-10`). | U003, U004, U009, U015; FR-17, NFR-10 |
| 15 | E15 | **Nhật ký bảo mật** (`security_access_logs`) | Nhóm 4: Kiểm toán & Giám sát | Mã nhật ký, Người dùng (nullable), Loại sự kiện (`FORBIDDEN_RESOURCE`, `ROLE_DENIED`, `LOGIN_FAILED`, `ACCOUNT_LOCKED`), Phương thức & Đường dẫn HTTP, Mã trạng thái (`401`/`403`/`404`/`423`), IP, User-Agent, Chi tiết, Thời điểm | Ghi nhận mọi truy cập trái quyền (`S17`, gọi ID báo cáo người khác `TC25`) và nỗ lực brute-force mật khẩu (`NFR-04`, `NFR-05`). | U002, U006, U008, U009, U011–U015; NFR-04, NFR-05 |
| 16 | E16 | **Thông báo** (`notifications`) | Nhóm 4: Kiểm toán & Giám sát | Mã thông báo, Người nhận, Loại (`FEEDBACK_ACCEPTED`, `FEEDBACK_REJECTED`, `BUDGET_ALERT_80`, `BATCH_DONE`), Tiêu đề, Nội dung, ID đối tượng liên quan, Trạng thái đã đọc, Thời điểm | Gửi kết quả thẩm định phiếu báo lỗi cho người báo (`U010`, `U011`), thông báo hoàn tất đợt hàng loạt và cảnh báo ngân sách 80% cho Admin (`U015`). | U009–U011, U015; FR-14, FR-17 |
| 17 | E17 | **Phiên dùng thử khách** (`Redis: guest:quota:{ip}:{date}`) | Nhóm 5: Trạng thái tạm Redis | Địa chỉ IP, Ngày áp dụng (`yyyy-mm-dd`), Số lượt dùng thử đã tiêu thụ (0–3), TTL hết ngày (`23:59:59`) | Kiểm soát cứng hạn mức Khách vãng lai: tối đa **3 lượt/ngày**, **5 trích dẫn/lượt**, không lưu lịch sử, không tải tệp nguồn, không xuất PDF (`QĐ1`). | U003; FR-02, QĐ1 |
| 18 | E18 | **Bộ đệm CSDL học thuật** (`Redis: acad:doi:* / acad:query:*`) | Nhóm 5: Trạng thái tạm Redis | Khóa tra cứu SHA-256 (DOI hoặc truy vấn chuẩn hóa theo nguồn CrossRef/S2/OpenAlex), Metadata JSON chuẩn hóa (tiêu đề, tác giả, năm, tạp chí, DOI, URL), Thời hạn TTL | Lưu đệm **7 ngày (`604.800s`)** cho kết quả tìm thấy (`GĐ-04`), **24 giờ** cho kết quả không tìm thấy, **không lưu đệm lỗi mạng 429/503/Timeout** (`NFR-08`, `NFR-10`). | U003, U004, U009; FR-05, FR-06, NFR-07, NFR-10, GĐ-04 |

### 2.4 Bảng các mối quan hệ và bản số (Relationships & Cardinality)

**Bảng 2.2.** *Danh sách 21 mối quan hệ ngữ nghĩa giữa 18 thực thể*

| STT | Thực thể nguồn | Tên quan hệ | Thực thể đích | Bản số | Diễn giải nghiệp vụ & Ràng buộc |
|---|---|---|---|---|---|
| 1 | `Người dùng` (E01) | sở hữu | `Token email` (E02) | `1 — 0..*` | Một người dùng có thể có nhiều token kích hoạt/đặt lại mật khẩu theo thời gian (`U016`, `U017`). |
| 2 | `Người dùng` (E01) | duy trì | `Phiên đăng nhập` (E03) | `1 — 0..*` | Toàn bộ phiên bị thu hồi khi đổi mật khẩu, khóa vĩnh viễn hoặc xóa tài khoản (`U002`, `U013`, `U017`, `U018`). |
| 3 | `Hạn mức theo vai` (E04) | áp dụng mặc định cho | `Người dùng` (E01) | `1 — 0..*` | Áp dụng qua thuộc tính `users.role` (`student` 10 lượt/ngày; `lecturer` 60 lượt/ngày; `moderator`/`admin` 20 lượt/ngày theo `GĐ-06`). |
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

### 2.5 Bảng kiểm tra độ phủ 18 Use Case & 10 Quy định nghiệp vụ

**Bảng 2.3.** *Kiểm tra độ phủ giữa Mô hình quan niệm (18 thực thể) với `U001–U018`, `QĐ1–QĐ10` và 16 bảng Mục 4*

| Hạng mục PA02 | Thực thể đáp ứng trực tiếp (ánh xạ Mục 4) | Đánh giá độ phủ |
|---|---|---|
| **U001, U002, U016–U018** (Tài khoản & QĐ9) | E01 (`users`), E02 (`email_tokens`), E03 (`user_sessions`), E13 (`audit_logs`), E15 (`security_access_logs`) | Đủ 100%, khớp SC Tài khoản & `GĐ-09` |
| **U003** (Dùng thử & QĐ1) | E10 (`reason_codes`), E11 (`known_citations`), E14 (`api_usage_logs`), E17 (`Redis guest:quota`), E18 (`Redis acad:*`) | Đủ 100%, không lưu lịch sử |
| **U004, U005** (Kiểm tra 3 lớp, Tải nguồn & QĐ2, QĐ4–QĐ7) | E01, E04, E05, E07 (`checks`), E08 (`uploaded_files`), E09 (`check_items`), E10, E11, E14, E18 | Đủ 100%, khớp SC Lượt kiểm tra |
| **U006, U007, U008** (Báo cáo, PDF, Lịch sử & QĐ7, QĐ8) | E01, E07, E08, E09, E10, E11, E15 | Đủ 100%, hỗ trợ tự xóa tệp sau 30 ngày (`GĐ-03`) & QR (`GĐ-02`) |
| **U009** (Kiểm tra hàng loạt & QĐ3) | E01, E04, E05, E06 (`batches`), E07 (`checks`), E08, E14, E15, E16 | Đủ 100%, khớp `GĐ-10` |
| **U010, U011, U012** (Báo lỗi, Kiểm duyệt, Kho & QĐ10) | E01, E09, E11 (`known_citations`), E12 (`feedbacks`), E13 (`audit_logs`), E16 (`notifications`) | Đủ 100%, khớp `GĐ-11` (GĐ-08 đã bỏ) |
| **U013, U014, U015** (Quản trị, Hạn mức, Thống kê & NFR-10) | E01, E03, E04 (`role_quotas`), E05 (`user_quota_overrides`), E13, E14, E15, E16 | Đủ 100%, đáp ứng cảnh báo 80% ngân sách |

---

## 3 Thiết kế kiến trúc

### 3.1 Cây phân rã hệ thống

VeriCite được phân rã theo chiều dọc thành bốn nhóm thành phần: tầng trình bày, tầng API và nghiệp vụ, tầng xử lý nền, và tầng dữ liệu cùng dịch vụ bên ngoài.

```
VeriCite
├── Tầng trình bày (frontend React + Vite, phục vụ tĩnh qua Nginx)
│   ├── Tài khoản: đăng ký, đăng nhập, kích hoạt, đặt lại mật khẩu, xóa tài khoản (S02, S03, S19–S21)
│   ├── Kiểm tra: trang chủ và dùng thử, kiểm tra mới, đang xử lý, hàng loạt (S01, S04, S05, S10)
│   ├── Báo cáo: báo cáo kết quả, chế độ nghiêm ngặt, xem trước PDF, bản điện thoại (S06, S08, S11, S18)
│   ├── Lịch sử và báo lỗi: lịch sử kiểm tra, hộp thoại báo kết quả sai (S07, S09)
│   ├── Kiểm duyệt: hàng chờ duyệt, kho trích dẫn ma và trích dẫn thật (S12, S13)
│   └── Quản trị: người dùng, hạn mức, thống kê và chi phí; từ chối quyền (S14–S17)
│
├── Tầng API và nghiệp vụ (backend Python 3.12 + FastAPI + Uvicorn)
│   ├── Xác thực và vòng đời tài khoản (auth, users)
│   ├── Điều phối kiểm tra (checks, batches, guest) và kiểm soát hạn mức
│   ├── Tách thông tin: regex DOI + LLM adapter + bộ kiểm tra bám văn bản
│   ├── Ba lớp kiểm chứng: Lớp 1 tra cứu trích dẫn, Lớp 2 so khớp nguyên văn, Lớp 3 gợi ý nguồn
│   ├── Tổng hợp: gán nhãn và mã lý do theo QĐ4–QĐ7
│   ├── Báo cáo và PDF xác thực (WeasyPrint, mã QR, mã băm)
│   ├── Phản hồi và kiểm duyệt (feedbacks, kho trích dẫn ma, audit log)
│   └── Quản trị và thống kê (hạn mức, api_usage_logs, thông báo)
│
├── Xử lý nền (Celery worker với hai hàng đợi single_check và batch_check; celery-beat)
│
└── Dữ liệu và dịch vụ
    ├── PostgreSQL 16 (16 bảng)
    ├── Redis 7 (bộ đệm CSDL học thuật, tiến độ xử lý, đếm hạn mức)
    └── Dịch vụ bên ngoài: LLM (qua API), CrossRef, Semantic Scholar, OpenAlex, SMTP
```

### 3.2 Kiến trúc triển khai

Hệ thống được triển khai bằng Docker Compose trên một VPS đáp ứng cấu hình ở PA01 (VeriCite), Bảng 8 (2 vCPU, 4 GB RAM, 40 GB SSD, Ubuntu Server 24.04 LTS). Không có GPU vì mọi xử lý LLM đi qua API bên ngoài.

**Bảng 3.1. Các container trong Docker Compose**

| Container | Công nghệ | Vai trò | Giới hạn và ghi chú |
|---|---|---|---|
| `nginx` | Nginx | Kết thúc TLS 1.2+, phục vụ frontend tĩnh, chuyển tiếp `/api/v1/*` tới backend | Cổng 443 là cổng duy nhất mở ra Internet; chuyển HTTP sang HTTPS |
| `frontend` | React + Vite (build tĩnh) | Giao diện người dùng, 21 màn hình | Không có máy chủ riêng khi chạy; file tĩnh do Nginx phục vụ |
| `backend` | Python 3.12 + FastAPI + Uvicorn | REST API `/api/v1`, xác thực JWT, RBAC, nghiệp vụ | Kiểm tra quyền và quyền sở hữu tài nguyên ở phía máy chủ |
| `celery-worker` | Celery (hai hàng đợi `single_check`, `batch_check`) | Chạy ba lớp kiểm chứng và tổng hợp ngoài luồng HTTP | Lượt kiểm tra là tác vụ nền; tiến độ ghi vào Redis |
| `celery-beat` | Celery Beat | Lịch định kỳ: xóa tệp hết hạn sau 30 ngày (QĐ8), dọn bộ đệm | — |
| `postgres` | PostgreSQL 16 | Lưu 16 bảng dữ liệu (Mục 4) | Sao lưu `pg_dump` hằng ngày, giữ 7 bản (NFR-11) |
| `redis` | Redis 7 | Bộ đệm tra cứu 7 ngày (GĐ-04), tiến độ, hàng đợi, đếm hạn mức | Không lưu dữ liệu nghiệp vụ lâu dài |

PDF báo cáo được sinh bằng WeasyPrint ngay trong `backend`; email kích hoạt và đặt lại mật khẩu gửi qua SMTP (GĐ-12).

**Luồng gọi chính:** trình duyệt → Nginx (HTTPS) → `backend` (FastAPI) → ghi tác vụ vào hàng đợi Redis → `celery-worker` → PostgreSQL và Redis; trình duyệt hỏi tiến độ bằng `GET /api/v1/checks/{id}/status` mỗi 1,5 giây (GĐ-01). Worker gọi ra ngoài qua HTTPS tới LLM, CrossRef, Semantic Scholar, OpenAlex; backend gửi email qua SMTP.

### 3.3 Các điểm đặc biệt trong kiến trúc

1. **Kiến trúc client–server ba tầng.** Trình duyệt là tầng trình bày; API và worker là tầng nghiệp vụ; PostgreSQL và Redis là tầng dữ liệu. Tách rõ để giao diện có thể thay đổi mà không sửa nghiệp vụ.

2. **Xử lý bất đồng bộ bằng hàng đợi.** Một lượt kiểm tra có thể gọi LLM và ba CSDL học thuật, mất nhiều giây đến hàng chục giây. Vì vậy API chỉ nhận yêu cầu và trả về mã lượt; worker xử lý nền; giao diện hỏi tiến độ theo chu kỳ. Mẫu này cũng cho phép đóng trình duyệt giữa chừng mà không mất tiến độ (TC27).

3. **Tách việc dùng LLM khỏi việc phán xét.** LLM chỉ được dùng ở bước tách thông tin và trả về JSON có vị trí ký tự. Mỗi giá trị được kiểm tra bám văn bản gốc trước khi đi tiếp. Ba lớp kiểm chứng sau đó là logic tất định, không gọi LLM để phán xét đúng sai (PA01 VeriCite, mục 3.1.2). Đây là cách hệ thống không tự ảo giác trong bước kiểm chứng. Cách tách này phục vụ NFR-02: phát hiện ít nhất 90% trích dẫn bịa và báo nhầm trích dẫn thật không quá 5%, vì nhãn chỉ được gán khi có bằng chứng từ nguồn tất định.

4. **Adapter cho nguồn bên ngoài (cơ chế plug-in).** Mỗi CSDL học thuật (CrossRef, Semantic Scholar, OpenAlex) và nhà cung cấp LLM được bọc bằng một adapter có cùng giao diện. Thêm một nguồn mới chỉ cần thêm một adapter và đăng ký vào Lớp 1, không sửa mô-đun tổng hợp. Điều này cũng giúp thay thế LLM khi chi phí thay đổi.

5. **Chịu lỗi dịch vụ ngoài.** Lỗi 429, 503 hoặc timeout được thử lại có giãn cách; nếu vẫn lỗi thì mục đó nhận nhãn *Chưa xác minh được* với mã `L1-KHONG-TRA-CUU`, không làm hỏng cả lượt (NFR-08). Kết quả tra cứu thành công được lưu đệm 7 ngày (GĐ-04), không lưu lỗi tạm thời.

6. **Kiểm soát chi phí API.** Hạn mức được kiểm tra trước khi gọi LLM, mọi lần gọi ghi vào `api_usage_logs`, và thống kê cảnh báo khi chi phí đạt 80% ngân sách 10 USD (NFR-10).

7. **Phân quyền và bảo mật.** RBAC theo vai (sinh viên, giảng viên, moderator, quản trị viên) và kiểm tra quyền sở hữu tài nguyên ở máy chủ (NFR-05). Truy cập trái quyền bị từ chối (S17) và ghi vào `security_access_logs`. Mật khẩu băm Argon2id; JWT access và refresh; khóa tạm 15 phút sau 5 lần nhập sai (QĐ9).

8. **Nhật ký kiểm toán không sửa được.** Mọi thao tác duyệt, sửa hoặc gỡ trong kho trích dẫn ghi vào `audit_logs` dạng chỉ thêm (append-only), kèm người thực hiện và lý do (QĐ10), phục vụ minh bạch kết quả (NFR-06).

---


### 3.4 Thiết kế REST API

#### 3.4.1 Quy ước đặt tên endpoint

- **Tiền tố chuẩn:** mọi API nghiệp vụ dùng `/api/v1/...` và đi qua Nginx (HTTPS) tại `/api/v1/*`. Tiền tố có số phiên bản để sau này đổi API không làm hỏng client cũ.
- **Tài nguyên lõi là `checks`:** mỗi lượt kiểm tra định danh bằng UUID `{id}`. Riêng đường dẫn xác thực bằng mã QR công khai dùng `check_code` (ví dụ `VC-2026-00042`) để không lộ UUID.
- **Kiểm quyền ở máy chủ:** mọi endpoint có `{id}` đều kiểm tra chủ sở hữu (`NFR-05`); truy cập trái quyền trả `403`/`404` và ghi `security_access_logs`.

---

#### 3.4.2 Danh sách chi tiết REST API toàn hệ thống (36 Endpoints)

Tất cả API (trừ nhóm công khai/xác thực) yêu cầu `Authorization: Bearer <access_token>` (JWT) và thực thi kiểm soát quyền truy cập theo vai trò (**RBAC**) + quyền sở hữu tài nguyên phía máy chủ (`NFR-05`).

##### Nhóm 1: Xác thực & Vòng đời tài khoản (`U001`, `U002`, `U016`, `U017`, `U018`)

| STT | Phương thức | Endpoint | Mô tả chức năng | Quyền truy cập | UC / Màn hình | Mã HTTP chính |
|---|---|---|---|---|---|---|
| 1 | `POST` | `/api/v1/auth/register` | Đăng ký tài khoản mới bằng email và mật khẩu chuẩn `QĐ9` (NIST SP 800-63B, băm Argon2id), gửi email kích hoạt 24h; theo `GĐ-07` trả thông báo đồng nhất khi email đã tồn tại. | Công khai (Khách) | `U001` / `S02` | `201`, `400`, `422` |
| 2 | `POST` | `/api/v1/auth/activate` | Xác thực token kích hoạt (hiệu lực 24h, dùng 1 lần), chuyển tài khoản sang `active` với vai `student`. | Công khai | `U016` / `S19` | `200`, `400`, `410` |
| 3 | `POST` | `/api/v1/auth/resend-activation` | Gửi lại email kích hoạt (giới hạn giãn cách 60 giây, vô hiệu token cũ). | Công khai | `U016` / `S19` | `200`, `429` |
| 4 | `POST` | `/api/v1/auth/login` | Đăng nhập email/mật khẩu; cấp JWT Access + Refresh Token; khóa 15p sau 5 lần sai (`QĐ9`). | Công khai | `U002` / `S03` | `200`, `401`, `403`, `423` |
| 5 | `POST` | `/api/v1/auth/refresh` | Cấp mới Access Token từ Refresh Token hợp lệ trong `user_sessions`. | Đã đăng nhập | `U002` | `200`, `401` |
| 6 | `POST` | `/api/v1/auth/logout` | Thu hồi phiên hiện tại (`revoked_at = NOW()`). | Đã đăng nhập | `U002` / `S03` | `204`, `401` |
| 7 | `POST` | `/api/v1/auth/forgot-password` | Yêu cầu gửi email đặt lại mật khẩu (token 30 phút); trả thông báo giống nhau cho mọi email (`FR-18`). | Công khai | `U017` / `S20` | `200`, `429` |
| 8 | `POST` | `/api/v1/auth/reset-password` | Đặt mật khẩu mới hợp lệ `QĐ9`, thu hồi toàn bộ phiên cũ và gỡ khóa tạm 15p. | Công khai | `U017` / `S20` | `200`, `400`, `410` |
| 9 | `GET` | `/api/v1/users/me` | Lấy thông tin hồ sơ, vai trò và hạn mức còn lại trong ngày của tài khoản hiện tại. | Đã đăng nhập | `U002`, `U004` | `200`, `401` |
| 10 | `DELETE` | `/api/v1/users/me` | Tự xóa tài khoản (yêu cầu mật khẩu hiện tại; sai tính vào bộ đếm `QĐ9`; xóa hẳn và `SET NULL` phiếu báo lỗi theo `GĐ-09`). | Đã đăng nhập | `U018` / `S21` | `204`, `401`, `423` |

##### Nhóm 2: Dùng thử cho Khách vãng lai (`U003`)

| STT | Phương thức | Endpoint | Mô tả chức năng | Quyền truy cập | UC / Màn hình | Mã HTTP chính |
|---|---|---|---|---|---|---|
| 11 | `GET` | `/api/v1/guest/quota` | Kiểm tra số lượt dùng thử còn lại trong ngày theo IP (tối đa 3 lượt/ngày theo `QĐ1`). | Công khai (Khách) | `U003` / `S01` | `200` |
| 12 | `POST` | `/api/v1/guest/checks` | Chạy kiểm tra dùng thử đồng bộ/nhanh tối đa 5 trích dẫn (Lớp 1, không lưu lịch sử, không PDF). | Công khai (Khách) | `U003` / `S01` | `200`, `400`, `429`, `503` |

##### Nhóm 3: Kiểm tra nội dung, Tài liệu nguồn, Báo cáo, PDF & Lịch sử (`U004`–`U008`)

| STT | Phương thức | Endpoint | Mô tả chức năng | Quyền truy cập | UC / Màn hình | Mã HTTP chính |
|---|---|---|---|---|---|---|
| 13 | `POST` | `/api/v1/checks` | Tạo lượt kiểm tra mới (`multipart/form-data`: dán văn bản hoặc tệp bài viết + tệp tài liệu nguồn tùy chọn `U005` + chế độ rủi ro + cờ đồng ý LLM); kiểm tra `QĐ2`, hạn mức, đẩy vào Celery. | `student`, `lecturer`, `moderator`, `admin` | `U004`, `U005` / `S04` | `202`, `400`, `413`, `422`, `429` |
| 14 | `GET` | `/api/v1/checks` | Lấy danh sách lịch sử kiểm tra cá nhân (phân trang, lọc theo chế độ/từ khóa); chỉ trả lượt thuộc `user_id` hiện tại (`NFR-05`). | Chủ sở hữu | `U008` / `S09` | `200`, `401` |
| 15 | `GET` | `/api/v1/checks/{id}/status` | Endpoint nhẹ cho Polling tiến độ mỗi 1,5 giây (`GĐ-01`), đọc từ Redis (`check:progress:{id}`). | Chủ sở hữu | `U004` / `S05` | `200`, `403`, `404` |
| 16 | `GET` | `/api/v1/checks/{id}` | Lấy báo cáo kết quả chi tiết đầy đủ 100% mục (`QĐ7`), văn bản tô màu, nhãn, mã lý do, liên kết nguồn, siêu dữ liệu LLM/prompt (`NFR-06`). | Chủ sở hữu (hoặc `moderator` khi thẩm định phiếu liên quan) | `U006` / `S06`, `S11`, `S18` | `200`, `403`, `404` |
| 17 | `GET` | `/api/v1/checks/{id}/pdf` | Sinh và tải tệp báo cáo PDF chuẩn `BM2` bằng WeasyPrint (`GĐ-12`) kèm Check ID, mã băm SHA-256 và mã QR (`GĐ-02`). | Chủ sở hữu | `U007` / `S08` | `200`, `403`, `404`, `500` |
| 18 | `GET` | `/api/v1/reports/{check_code}/verify` | Trang/API xác thực tính toàn vẹn của bản PDF qua mã QR (`GĐ-02`): trả mã lượt, thời điểm, chế độ, số lượng 3 nhãn, mã băm SHA-256 rút gọn. | Công khai | `U007` / `S08` | `200`, `404` |
| 19 | `DELETE` | `/api/v1/checks/{id}` | Xóa vĩnh viễn lượt kiểm tra, chi tiết mục và toàn bộ tệp tải lên (`QĐ8`, `FR-12`). | Chủ sở hữu | `U008` / `S09` | `204`, `403`, `404` |

##### Nhóm 4: Kiểm tra hàng loạt – Giảng viên (`U009`)

| STT | Phương thức | Endpoint | Mô tả chức năng | Quyền truy cập | UC / Màn hình | Mã HTTP chính |
|---|---|---|---|---|---|---|
| 20 | `POST` | `/api/v1/batches` | Tải tối đa 30 tệp PDF/DOCX (`QĐ3`, `GĐ-10`), kiểm tra đủ hạn mức cho tổng số tệp, sinh `batches` + `N` bản ghi `checks` vào Celery. | `lecturer` *(chỉ Giảng viên; vai khác trả `403` → `S17`)* | `U009` / `S10`, `S17` | `202`, `400`, `403`, `413`, `429` |
| 21 | `GET` | `/api/v1/batches` | Danh sách các đợt kiểm tra hàng loạt của giảng viên. | `lecturer` (chủ sở hữu) | `U009` / `S10` | `200`, `403` |
| 22 | `GET` | `/api/v1/batches/{id}` | Xem tiến độ theo thời gian thực (`x/30 tệp`) và bảng tổng hợp kết quả từng tệp (kể cả tệp lỗi cục bộ) kèm `check_id` để mở `S06`/`S08`. | `lecturer` (chủ sở hữu) | `U009` / `S10` | `200`, `403`, `404` |

##### Nhóm 5: Báo lỗi kết quả & Hàng chờ Kiểm duyệt (`U010`, `U011`)

| STT | Phương thức | Endpoint | Mô tả chức năng | Quyền truy cập | UC / Màn hình | Mã HTTP chính |
|---|---|---|---|---|---|---|
| 23 | `POST` | `/api/v1/check-items/{item_id}/feedbacks` | Gửi phiếu báo lỗi cho một mục (loại lỗi, giải trình 10–1000 ký tự, URL bằng chứng); chặn trùng `(check_item_id, user_id)`; không đổi nhãn gốc (`QĐ10`). | Chủ sở hữu lượt kiểm tra | `U010` / `S07` | `201`, `400`, `403`, `409` |
| 24 | `GET` | `/api/v1/feedbacks/mine` | Xem danh sách phiếu báo lỗi do bản thân đã gửi và trạng thái xử lý (`FR-14`). | Đã đăng nhập | `U010` | `200` |
| 25 | `GET` | `/api/v1/moderation/feedbacks` | Lấy hàng chờ phiếu báo lỗi (lọc trạng thái `pending`/`reviewing`/`closed`). | `moderator` | `U011` / `S12` | `200`, `403` |
| 26 | `POST` | `/api/v1/moderation/feedbacks/{id}/claim` | Mở thẩm định phiếu: chuyển `pending` → `reviewing`, đặt khóa 30 phút (`locked_by`, `locked_at` theo `GĐ-11`). | `moderator` | `U011` / `S12` | `200`, `403`, `409` |
| 27 | `POST` | `/api/v1/moderation/feedbacks/{id}/release` | Hoãn lại để kiểm tra thêm: giải phóng khóa `locked_at = NULL`, trả về `pending`. | `moderator` (người giữ khóa) | `U011` / `S12` | `200`, `403`, `409` |
| 28 | `POST` | `/api/v1/moderation/feedbacks/{id}/decide` | Ra 1 trong 3 quyết định (`confirm_ghost`, `confirm_real` bắt buộc `evidence_url`, `reject` bắt buộc `review_note`), cập nhật kho, ghi `audit_logs`, gửi `notifications`, đóng phiếu (`closed`). | `moderator` (người giữ khóa) | `U011` / `S12` | `200`, `400`, `403`, `409` |

##### Nhóm 6: Quản lý Kho trích dẫn ma & Danh sách trích dẫn thật (`U012`)

| STT | Phương thức | Endpoint | Mô tả chức năng | Quyền truy cập | UC / Màn hình | Mã HTTP chính |
|---|---|---|---|---|---|---|
| 29 | `GET` | `/api/v1/moderation/citations` | Tra cứu/tìm kiếm `known_citations` theo tab (`ghost`/`verified_real`), tiêu đề, tác giả, DOI, vân tay. | `moderator` | `U012` / `S13` | `200`, `403` |
| 30 | `POST` | `/api/v1/moderation/citations` | Thêm mới trực tiếp bản ghi vào kho (kiểm trùng `fingerprint_hash`, bắt buộc bằng chứng nếu `verified_real`), ghi `audit_logs`. | `moderator` | `U012` / `S13` | `201`, `400`, `403`, `409` |
| 31 | `PATCH` | `/api/v1/moderation/citations/{id}` | Sửa thông tin hoặc chuyển kho (`ghost` ↔ `verified_real`), bắt buộc trường `reason` và bằng chứng nếu chuyển sang thật; ghi `audit_logs`. | `moderator` | `U012` / `S13` | `200`, `400`, `403`, `404` |
| 32 | `DELETE` | `/api/v1/moderation/citations/{id}` | Gỡ bỏ bản ghi khỏi kho (`status = 'removed'`), bắt buộc `reason`, ghi `audit_logs`. | `moderator` | `U012` / `S13` | `200`, `400`, `403`, `404` |
| 33 | `GET` | `/api/v1/moderation/audit-logs` | Xem nhật ký kiểm toán thay đổi kho trích dẫn (người duyệt, thời điểm, hành động, lý do). | `moderator`, `admin` | `U012` / `S13` | `200`, `403` |

##### Nhóm 7: Quản trị hệ thống – Người dùng, Hạn mức, Thống kê & Thông báo (`U013`–`U015`)

| STT | Phương thức | Endpoint | Mô tả chức năng | Quyền truy cập | UC / Màn hình | Mã HTTP chính |
|---|---|---|---|---|---|---|
| 34 | `GET` / `PATCH` / `DELETE` | `/api/v1/admin/users` & `/api/v1/admin/users/{id}` | Tìm/lọc danh sách tài khoản (`GET`); đổi vai trò, khóa vĩnh viễn (thu hồi ngay mọi `user_sessions`) hoặc mở khóa (`PATCH`); xóa tài khoản đã bị khóa (`DELETE`). Chặn tự khóa/tự xóa chính Admin (`U013` 5a). | `admin` | `U013` / `S14` | `200`, `204`, `400`, `403`, `404` |
| 35 | `GET` / `PUT` / `DELETE` | `/api/v1/admin/quotas/roles` & `/api/v1/admin/quotas/users/{user_id}` | Xem/cập nhật hạn mức mặc định theo vai (`role_quotas`, theo `GĐ-06`) và thiết lập/khôi phục hạn mức riêng theo tài khoản (`user_quota_overrides`); hiệu lực ngay lượt kế tiếp. | `admin` | `U014` / `S15` | `200`, `204`, `400`, `403` |
| 36 | `GET` | `/api/v1/admin/stats` & `/api/v1/notifications` | Dashboard thống kê theo khoảng thời gian (lượt kiểm tra, phân bố 3 nhãn, token LLM, chi phí USD/VNĐ, cảnh báo ≥ 80% trần 10 USD, cache hit rate Redis, tỷ lệ thành công/lỗi CrossRef/S2/OpenAlex); và lấy/đánh dấu đã đọc hộp thư thông báo cá nhân. | `admin` (`/admin/stats`), Đã đăng nhập (`/notifications`) | `U015` / `S16`; `U010`–`U011` | `200`, `403` |

---


---

## 4 Thiết kế dữ liệu

### 4.1 Sơ đồ dữ liệu (ERD – 16 bảng PostgreSQL 16)

#### Lựa chọn hệ quản trị CSDL
Theo Bảng 2.1 của PA02, hệ thống chọn **PostgreSQL 16** kết hợp **Redis 7** và **lưu trữ tệp cục bộ ngoài webroot** vì:
1. Toàn vẹn quan hệ nghiêm ngặt (ACID, `FOREIGN KEY`, `CHECK`, `ENUM`, `UNIQUE`) bảo vệ trực tiếp các quy định nghiệp vụ ngay từ tầng dữ liệu (ví dụ: ràng buộc cứng `QĐ5` cấm Lớp 3 gán nhãn `verified`, ràng buộc `QĐ10` bắt buộc có bằng chứng cho trích dẫn thật).
2. Kiểu **`JSONB`** có chỉ mục GIN cho phép lưu trữ linh hoạt cấu trúc chi tiết khác nhau của 3 lớp kiểm chứng (trường sai lệch Lớp 1, mảng token diff Lớp 2, danh sách tối đa 5 bài gợi ý Lớp 3) mà không phải tạo thêm quá nhiều bảng phụ rời rạc.
3. Kiểu `NUMERIC(10,6)` cho chi phí USD (không dùng `FLOAT`), `TIMESTAMPTZ` cho mọi dấu thời gian toàn cầu và cơ chế sao lưu chuẩn `pg_dump` đáp ứng `NFR-11`.

#### Hình ảnh Sơ đồ ERD 16 bảng

![Hình 4.1. Sơ đồ CSDL quan hệ 16 bảng hệ thống VeriCite](./PA03_Nhom04_ERD_16Bang.png)


#### Tóm tắt 16 bảng dữ liệu theo 4 phân nhóm chức năng

| Phân nhóm | STT | Tên bảng | Ý nghĩa & Phạm vi sử dụng |
|---|---|---|---|
| **Nhóm A: Danh tính, Xác thực & Hạn mức** | 1 | `users` | Tài khoản người dùng, vai trò RBAC, mật khẩu Argon2id, trạng thái khóa brute-force 15p / khóa vĩnh viễn (`U001`, `U002`, `U013`, `U016`–`U018`). |
| | 2 | `email_tokens` | Token kích hoạt 24h (`U016`) và đặt lại mật khẩu 30p (`U017`), lưu dạng băm SHA-256, dùng một lần. |
| | 3 | `user_sessions` | Phiên Refresh Token JWT giúp thu hồi tức thì toàn bộ phiên khi đăng xuất, đổi mật khẩu hoặc bị Admin khóa (`U002`, `U013`, `U017`). |
| | 4 | `role_quotas` | Hạn mức mặc định theo từng vai trò (`QĐ1`–`QĐ3`, `GĐ-06`, `U014`, `S15`). |
| | 5 | `user_quota_overrides` | Hạn mức ngoại lệ áp dụng riêng cho tài khoản cá biệt (`U014`, `S15`). |
| **Nhóm B: Luồng Kiểm tra 3 lớp & Tệp** | 6 | `batches` | Đợt kiểm tra hàng loạt tối đa 30 tệp của Giảng viên (`U009`, `QĐ3`, `GĐ-10`, `S10`). |
| | 7 | `checks` | Lượt kiểm tra cốt lõi: Check ID, chế độ rủi ro, tiến độ, tóm tắt JSONB, siêu dữ liệu LLM/prompt (`NFR-06`), mã băm PDF (`GĐ-02`), mốc dọn tệp 30 ngày (`GĐ-03`). |
| | 8 | `uploaded_files` | Tệp bài nộp và tài liệu nguồn đối chiếu lưu ngoài webroot, kèm hạn tự xóa sau 30 ngày (`QĐ8`, `GĐ-03`, `NFR-05`). |
| | 9 | `reason_codes` | Danh mục 13 mã lý do chuẩn dạng `L1-SAI-TRUONG` kèm mô tả tiếng Việt và thứ tự ưu tiên cảnh báo (`GĐ-05`, `BM2`). |
| | 10 | `known_citations` | Kho tri thức tích lũy gồm *Kho trích dẫn ma* và *Danh sách trích dẫn thật đã xác nhận* tra cứu theo dấu vân tay SHA-256 (`FR-05`, `U011`, `U012`, `QĐ10`). |
| | 11 | `check_items` | Chi tiết từng trích dẫn / câu trích / nhận định trong lượt, tọa độ bám văn bản, nhãn 3 màu, lớp kiểm chứng, điểm tương đồng và JSONB chi tiết (`FR-04`–`FR-09`). |
| **Nhóm C: Phản hồi & Kiểm duyệt** | 12 | `feedbacks` | Phiếu báo lỗi kết quả từ người dùng, cơ chế khóa 30p (`GĐ-11`) và `ON DELETE SET NULL` (`GĐ-09`). |
| **Nhóm D: Kiểm toán, Chi phí, Bảo mật & Thông báo** | 13 | `audit_logs` | Nhật ký kiểm toán bất biến cho mọi quyết định duyệt báo lỗi, sửa/gỡ kho trích dẫn, đổi vai/khóa tài khoản, xóa tài khoản (`QĐ10`, `U011`–`U014`, `U018`). |
| | 14 | `api_usage_logs` | Nhật ký chi tiết từng lệnh gọi LLM và 3 CSDL học thuật mở (token, chi phí USD, cache hit, mã HTTP, độ trễ) cho `S16`, `FR-17`, `NFR-10`. |
| | 15 | `security_access_logs` | Nhật ký truy cập trái quyền 403/404 và đăng nhập thất bại brute-force (`NFR-04`, `NFR-05`, `S17`). |
| | 16 | `notifications` | Hộp thư thông báo cho người báo lỗi khi Moderator duyệt và cảnh báo vượt 80% ngân sách cho Quản trị viên (`U010`, `U011`, `U015`). |

---

### 4.2 Đặc tả dữ liệu

#### 4.2.1 Đặc tả chi tiết 16 bảng dữ liệu

*(Toàn bộ 16 bảng sử dụng quy ước `snake_case`, không dùng `FLOAT` cho tiền tệ, mọi dấu thời gian dùng `TIMESTAMPTZ`.)*

##### Bảng 4.1: `users`

| Cột | Kiểu dữ liệu | Ràng buộc | Mô tả |
|---|---|---|---|
| `id` | `UUID` | `PK`, `DEFAULT gen_random_uuid()` | Khóa chính định danh người dùng |
| `email` | `VARCHAR(255)` | `UNIQUE`, `NOT NULL`, `CHECK (POSITION('@' IN email) > 1)` | Địa chỉ email đăng nhập duy nhất |
| `full_name` | `VARCHAR(120)` | `NOT NULL` | Họ và tên hiển thị |
| `password_hash` | `VARCHAR(255)` | `NOT NULL` | Chuỗi băm mật khẩu Argon2id có salt ngẫu nhiên (`NFR-04`, `QĐ9`) |
| `role` | `user_role_enum` | `NOT NULL`, `DEFAULT 'student'`, IN (`student`, `lecturer`, `moderator`, `admin`) | Vai trò phân quyền RBAC |
| `status` | `user_status_enum` | `NOT NULL`, `DEFAULT 'unverified'`, IN (`unverified`, `active`, `locked_temporary`, `locked_permanent`) | Trạng thái vòng đời tài khoản (khớp Bảng 4.23 PA02) |
| `failed_login_count` | `SMALLINT` | `NOT NULL`, `DEFAULT 0`, `CHECK (0..20)` | Bộ đếm số lần nhập sai mật khẩu liên tiếp (`QĐ9`) |
| `locked_until` | `TIMESTAMPTZ` | `NULL` | Mốc hết hạn khóa tạm thời 15 phút |
| `activated_at` | `TIMESTAMPTZ` | `NULL` | Thời điểm hoàn tất kích hoạt qua email (`U016`) |
| `last_login_at` | `TIMESTAMPTZ` | `NULL` | Thời điểm đăng nhập thành công gần nhất |
| `created_at` | `TIMESTAMPTZ` | `NOT NULL`, `DEFAULT NOW()` | Thời điểm tạo tài khoản |
| `updated_at` | `TIMESTAMPTZ` | `NOT NULL`, `DEFAULT NOW()` | Thời điểm cập nhật gần nhất |

##### Bảng 4.2: `email_tokens`

| Cột | Kiểu dữ liệu | Ràng buộc | Mô tả |
|---|---|---|---|
| `id` | `UUID` | `PK`, `DEFAULT gen_random_uuid()` | Khóa chính token |
| `user_id` | `UUID` | `NOT NULL`, `FK → users(id) ON DELETE CASCADE` | Tài khoản sở hữu token |
| `token_hash` | `CHAR(64)` | `UNIQUE`, `NOT NULL` | Mã băm SHA-256 của chuỗi token gửi qua email |
| `token_type` | `email_token_type_enum` | `NOT NULL`, IN (`activation`, `password_reset`) | Phân loại token kích hoạt (24h) hay đặt lại mật khẩu (30p) |
| `expires_at` | `TIMESTAMPTZ` | `NOT NULL`, `CHECK (expires_at > created_at)` | Thời điểm hết hiệu lực |
| `used_at` | `TIMESTAMPTZ` | `NULL` | Thời điểm đã sử dụng (khác NULL → chặn dùng lại) |
| `created_at` | `TIMESTAMPTZ` | `NOT NULL`, `DEFAULT NOW()` | Thời điểm phát sinh token |

##### Bảng 4.3: `user_sessions`

| Cột | Kiểu dữ liệu | Ràng buộc | Mô tả |
|---|---|---|---|
| `id` | `UUID` | `PK`, `DEFAULT gen_random_uuid()` | Khóa chính phiên làm việc |
| `user_id` | `UUID` | `NOT NULL`, `FK → users(id) ON DELETE CASCADE` | Chủ sở hữu phiên |
| `refresh_token_hash` | `CHAR(64)` | `UNIQUE`, `NOT NULL` | Mã băm SHA-256 của Refresh Token |
| `user_agent` | `VARCHAR(300)` | `NULL` | Chuỗi nhận diện trình duyệt/thiết bị |
| `ip_address` | `INET` | `NULL` | Địa chỉ IP khởi tạo phiên |
| `expires_at` | `TIMESTAMPTZ` | `NOT NULL` | Thời điểm hết hạn phiên |
| `revoked_at` | `TIMESTAMPTZ` | `NULL` | Mốc thu hồi phiên (đăng xuất, bị khóa, đổi mật khẩu) |
| `created_at` | `TIMESTAMPTZ` | `NOT NULL`, `DEFAULT NOW()` | Thời điểm đăng nhập |

##### Bảng 4.4: `role_quotas`

| Cột | Kiểu dữ liệu | Ràng buộc | Mô tả |
|---|---|---|---|
| `role` | `user_role_enum` | `PK` | Vai trò áp dụng (`student`, `lecturer`, `moderator`, `admin`) |
| `daily_check_limit` | `INT` | `NOT NULL`, `CHECK (> 0)` | Số lượt kiểm tra tối đa mỗi ngày (SV: 10; GV: 60; Mod/Admin: 20 theo `GĐ-06`) |
| `max_citations_per_check` | `INT` | `NOT NULL`, `DEFAULT 50`, `CHECK (1..50)` | Số trích dẫn tối đa mỗi lượt (`QĐ2`) |
| `max_words_per_check` | `INT` | `NOT NULL`, `DEFAULT 10000`, `CHECK (1..10000)` | Số từ tối đa mỗi lượt (`QĐ2`) |
| `max_file_size_mb` | `SMALLINT` | `NOT NULL`, `DEFAULT 10`, `CHECK (1..10)` | Dung lượng tối đa mỗi tệp tải lên (MB, `QĐ2`) |
| `max_batch_files` | `SMALLINT` | `NOT NULL`, `DEFAULT 0`, `CHECK (0..30)` | Số tệp tối đa mỗi đợt hàng loạt (Giảng viên = 30 theo `QĐ3`) |
| `updated_by` | `UUID` | `NULL`, `FK → users(id) ON DELETE SET NULL` | Quản trị viên cập nhật gần nhất |
| `updated_at` | `TIMESTAMPTZ` | `NOT NULL`, `DEFAULT NOW()` | Thời điểm cập nhật cấu hình |

##### Bảng 4.5: `user_quota_overrides`

| Cột | Kiểu dữ liệu | Ràng buộc | Mô tả |
|---|---|---|---|
| `user_id` | `UUID` | `PK`, `FK → users(id) ON DELETE CASCADE` | Tài khoản được áp dụng hạn mức riêng |
| `daily_check_limit` | `INT` | `NOT NULL`, `CHECK (> 0)` | Số lượt tối đa/ngày riêng (ưu tiên đè `role_quotas`) |
| `max_citations_per_check` | `INT` | `NOT NULL`, `DEFAULT 50`, `CHECK (1..50)` | Số trích dẫn tối đa/lượt riêng (không vượt trần `QĐ2`) |
| `reason` | `VARCHAR(300)` | `NOT NULL` | Lý do cấp ngoại lệ hạn mức (ví dụ: Giảng viên chấm bài cuối kỳ) |
| `updated_by` | `UUID` | `NULL`, `FK → users(id) ON DELETE SET NULL` | Quản trị viên thiết lập |
| `updated_at` | `TIMESTAMPTZ` | `NOT NULL`, `DEFAULT NOW()` | Thời điểm cập nhật |

##### Bảng 4.6: `batches`

| Cột | Kiểu dữ liệu | Ràng buộc | Mô tả |
|---|---|---|---|
| `id` | `UUID` | `PK`, `DEFAULT gen_random_uuid()` | Khóa chính đợt kiểm tra hàng loạt |
| `batch_code` | `VARCHAR(30)` | `UNIQUE`, `NOT NULL` | Mã hiển thị (ví dụ: `VB-2026-00012`) |
| `user_id` | `UUID` | `NOT NULL`, `FK → users(id) ON DELETE CASCADE` | Giảng viên khởi tạo đợt |
| `title` | `VARCHAR(150)` | `NOT NULL` | Tên đợt kiểm tra (ví dụ: *"Tiểu luận lớp 24_3"*) |
| `risk_mode` | `risk_mode_enum` | `NOT NULL`, `DEFAULT 'normal'` | Chế độ rủi ro áp dụng cho cả đợt |
| `total_files` | `SMALLINT` | `NOT NULL`, `CHECK (1..30)` | Tổng số tệp bài nộp (`QĐ3`, `GĐ-10`) |
| `completed_files` | `SMALLINT` | `NOT NULL`, `DEFAULT 0`, `CHECK (>= 0)` | Số tệp đã hoàn tất thành công |
| `failed_files` | `SMALLINT` | `NOT NULL`, `DEFAULT 0`, `CHECK (completed + failed <= total)` | Số tệp lỗi cục bộ (cô lập không dừng lô) |
| `status` | `batch_status_enum` | `NOT NULL`, `DEFAULT 'queued'`, IN (`queued`, `processing`, `completed`, `failed`) | Trạng thái tổng thể của đợt |
| `created_at` | `TIMESTAMPTZ` | `NOT NULL`, `DEFAULT NOW()` | Thời điểm tải lên đợt |
| `completed_at` | `TIMESTAMPTZ` | `NULL` | Thời điểm hoàn tất xử lý toàn đợt |

##### Bảng 4.7: `checks`

| Cột | Kiểu dữ liệu | Ràng buộc | Mô tả |
|---|---|---|---|
| `id` | `UUID` | `PK`, `DEFAULT gen_random_uuid()` | Khóa chính lượt kiểm tra |
| `check_code` | `VARCHAR(30)` | `UNIQUE`, `NOT NULL` | Mã hiển thị trên báo cáo & PDF (`VC-2026-00042`, `BM2`, `GĐ-02`) |
| `user_id` | `UUID` | `NOT NULL`, `FK → users(id) ON DELETE CASCADE` | Chủ sở hữu lượt kiểm tra (`NFR-05`) |
| `batch_id` | `UUID` | `NULL`, `FK → batches(id) ON DELETE SET NULL` | Khóa ngoại đợt hàng loạt (nếu thuộc `U009`, theo `GĐ-10`) |
| `title` | `VARCHAR(150)` | `NOT NULL` | Tiêu đề lượt hoặc tên tệp tải lên (`BM1`) |
| `input_type` | `input_type_enum` | `NOT NULL`, IN (`paste_text`, `file_upload`) | Hình thức nhập dữ liệu (`BM1`) |
| `risk_mode` | `risk_mode_enum` | `NOT NULL`, `DEFAULT 'normal'`, IN (`normal`, `strict_academic`) | Chế độ kiểm tra (`QĐ7`, `FR-10`) |
| `llm_consent_given` | `BOOLEAN` | `NOT NULL`, `DEFAULT FALSE`, `CHECK (TRUE OR status='initialized')` | Xác nhận đồng ý gửi văn bản sang LLM (`BM1`) |
| `status` | `check_status_enum` | `NOT NULL`, `DEFAULT 'initialized'`, IN (`initialized`, `queued`, `extracting`, `verifying`, `completed`, `archived`, `failed`) | Trạng thái vòng đời (khớp Bảng 4.21 PA02) |
| `current_stage` | `VARCHAR(40)` | `NULL` | Tên công đoạn đang chạy phục vụ thanh tiến độ `S05` |
| `progress_percent` | `SMALLINT` | `NOT NULL`, `DEFAULT 0`, `CHECK (0..100)` | Phần trăm tiến độ hiện tại |
| `word_count` | `INT` | `NOT NULL`, `DEFAULT 0`, `CHECK (0..10000)` | Tổng số từ của văn bản kiểm tra (`QĐ2`) |
| `citation_count` | `SMALLINT` | `NOT NULL`, `DEFAULT 0`, `CHECK (0..50)` | Tổng số trích dẫn bóc tách được (`QĐ2`) |
| `summary_json` | `JSONB` | `NOT NULL`, `DEFAULT '{}'` | Tổng hợp số lượng & tỷ lệ 3 nhãn (`BM2` Phần 2) |
| `raw_text_snapshot` | `TEXT` | `NULL` | Văn bản gốc phục vụ tô màu cột trái `S06` (xóa khi dọn 30 ngày) |
| `llm_model_version` | `VARCHAR(80)` | `NULL` | Phiên bản mô hình LLM dùng để bóc tách (`NFR-06`) |
| `prompt_version` | `VARCHAR(40)` | `NULL` | Phiên bản prompt JSON Schema (`NFR-06`) |
| `pdf_sha256` | `CHAR(64)` | `NULL` | Mã băm SHA-256 toàn vẹn dữ liệu báo cáo cho QR PDF (`GĐ-02`) |
| `error_message` | `VARCHAR(500)` | `NULL` | Thông báo lỗi khi `status = 'failed'` (`NFR-08`) |
| `quota_deducted` | `BOOLEAN` | `NOT NULL`, `DEFAULT FALSE` | Cờ đã trừ hạn mức (`FALSE` khi lỗi hệ thống `NFR-08`) |
| `files_purged_at` | `TIMESTAMPTZ` | `NULL` | Thời điểm dọn tệp tự động sau 30 ngày trong khi giữ báo cáo (`GĐ-03`) |
| `verified_at` | `TIMESTAMPTZ` | `NULL` | Thời điểm hoàn tất tra cứu kiểm chứng (`NFR-06`) |
| `created_at` / `updated_at` | `TIMESTAMPTZ` | `NOT NULL`, `DEFAULT NOW()` | Mốc khởi tạo và cập nhật |

##### Bảng 4.8: `uploaded_files`

| Cột | Kiểu dữ liệu | Ràng buộc | Mô tả |
|---|---|---|---|
| `id` | `UUID` | `PK`, `DEFAULT gen_random_uuid()` | Khóa chính tệp tải lên |
| `check_id` | `UUID` | `NOT NULL`, `FK → checks(id) ON DELETE CASCADE` | Lượt kiểm tra gắn với tệp |
| `user_id` | `UUID` | `NOT NULL`, `FK → users(id) ON DELETE CASCADE` | Chủ sở hữu tệp (`NFR-05`) |
| `file_kind` | `uploaded_file_kind_enum` | `NOT NULL`, IN (`submission`, `source_document`) | Phân biệt tệp bài kiểm tra hay tài liệu nguồn Lớp 2 (`U005`) |
| `original_filename` | `VARCHAR(255)` | `NOT NULL` | Tên tệp gốc hiển thị trên giao diện |
| `storage_path` | `VARCHAR(500)` | `UNIQUE`, `NOT NULL` | Đường dẫn lưu trữ ngoài webroot (`/var/vericite/uploads/...`) |
| `mime_type` | `VARCHAR(100)` | `NOT NULL`, CHECK IN (`application/pdf`, `...wordprocessingml.document`, `text/plain`) | Loại MIME được phép (`QĐ2`) |
| `file_size_bytes` | `INT` | `NOT NULL`, `CHECK (1..10485760)` | Dung lượng tệp (≤ 10 MB theo `QĐ2`) |
| `sha256_checksum` | `CHAR(64)` | `NOT NULL` | Mã băm tệp phục vụ kiểm tra toàn vẹn |
| `has_text_layer` | `BOOLEAN` | `NOT NULL`, `DEFAULT TRUE` | Cờ xác định PDF có lớp văn bản (false nếu PDF scan) |
| `expires_at` | `TIMESTAMPTZ` | `NOT NULL` | Mốc hết hạn lưu trữ (`created_at + 30 ngày` theo `QĐ8`, `GĐ-03`) |
| `deleted_at` | `TIMESTAMPTZ` | `NULL` | Thời điểm tệp vật lý đã bị xóa trên đĩa (`GĐ-03`) |
| `created_at` | `TIMESTAMPTZ` | `NOT NULL`, `DEFAULT NOW()` | Thời điểm tải tệp lên |

##### Bảng 4.9: `reason_codes`

| Cột | Kiểu dữ liệu | Ràng buộc | Mô tả |
|---|---|---|---|
| `code` | `VARCHAR(40)` | `PK` | Mã lý do chuẩn dạng `L1-SAI-TRUONG` (`GĐ-05`) |
| `layer` | `SMALLINT` | `NOT NULL`, `CHECK IN (1, 2, 3)` | Lớp kiểm chứng sinh ra mã lý do |
| `default_label` | `verification_label_enum` | `NOT NULL` | Nhãn mặc định tương ứng trong 3 nhãn chuẩn (`QĐ4`) |
| `severity_rank` | `SMALLINT` | `NOT NULL`, `CHECK (1..5)` | Thứ tự ưu tiên cảnh báo để sắp xếp danh sách mục trên `S06`/`S18` |
| `title_vi` | `VARCHAR(150)` | `NOT NULL` | Tên lý do ngắn gọn bằng tiếng Việt |
| `description_vi` | `VARCHAR(500)` | `NOT NULL` | Giải thích đầy đủ cho người dùng (`NFR-06`) |
| `legacy_bm2_code` | `VARCHAR(20)` | `NULL` | Mã ví dụ cũ trong `BM2` PA02 (`C01`, `C04`, `Q02`, `N01`) để truy vết |

##### Bảng 4.10: `known_citations`

| Cột | Kiểu dữ liệu | Ràng buộc | Mô tả |
|---|---|---|---|
| `id` | `UUID` | `PK`, `DEFAULT gen_random_uuid()` | Khóa chính bản ghi trích dẫn trong kho |
| `fingerprint_hash` | `CHAR(64)` | `UNIQUE`, `NOT NULL` | Dấu vân tay SHA-256 của `(normalize(title) \| first_author_last \| year)` (`FR-05`) |
| `list_type` | `citation_list_type_enum` | `NOT NULL`, IN (`ghost`, `verified_real`) | Thuộc *Kho trích dẫn ma* hay *Danh sách trích dẫn thật đã xác nhận* |
| `status` | `known_citation_status_enum` | `NOT NULL`, IN (`confirmed_ghost`, `verified_real`, `disputed`, `removed`) | Trạng thái vòng đời bản ghi (khớp Bảng 4.24 PA02) |
| `normalized_title` | `VARCHAR(500)` | `NOT NULL` | Tiêu đề chuẩn hóa (chữ thường, bỏ dấu câu thừa) |
| `authors_text` | `VARCHAR(500)` | `NOT NULL` | Danh sách tác giả chuẩn hóa |
| `publish_year` | `SMALLINT` | `NULL`, `CHECK (1800..2100)` | Năm xuất bản |
| `venue` | `VARCHAR(300)` | `NULL` | Tên tạp chí / hội nghị / nhà xuất bản |
| `doi` | `VARCHAR(150)` | `NULL` | Mã DOI (nếu có) |
| `raw_citation_sample` | `TEXT` | `NOT NULL` | Chuỗi trích dẫn mẫu đại diện |
| `evidence_url` | `VARCHAR(1000)` | `NULL`, `CHECK (list_type <> 'verified_real' OR LENGTH(TRIM(evidence_url)) > 0)` | Liên kết bằng chứng (thư viện, NXB, ảnh trang bản quyền) — **bắt buộc** cho trích dẫn thật (`QĐ10`) |
| `evidence_note` | `VARCHAR(500)` | `NULL` | Ghi chú giải trình của Moderator |
| `created_by` / `updated_by` | `UUID` | `NULL`, `FK → users(id) ON DELETE SET NULL` | Moderator tạo/cập nhật (`GĐ-09`) |
| `created_at` / `updated_at` | `TIMESTAMPTZ` | `NOT NULL`, `DEFAULT NOW()` | Dấu thời gian tạo và sửa đổi |

##### Bảng 4.11: `check_items`

| Cột | Kiểu dữ liệu | Ràng buộc | Mô tả |
|---|---|---|---|
| `id` | `UUID` | `PK`, `DEFAULT gen_random_uuid()` | Khóa chính mục kiểm chứng |
| `check_id` | `UUID` | `NOT NULL`, `FK → checks(id) ON DELETE CASCADE` | Lượt kiểm tra chứa mục |
| `item_order` | `SMALLINT` | `NOT NULL`, `CHECK (>= 1)`, `UNIQUE(check_id, item_order)` | Số thứ tự hiển thị (`#01`, `#02`...) |
| `item_type` | `item_type_enum` | `NOT NULL`, IN (`citation`, `quote`, `claim`) | Loại thực thể bóc tách (`FR-04`) |
| `raw_text` | `TEXT` | `NOT NULL` | Nguyên văn đoạn trích bám sát văn bản gốc (`FR-04`) |
| `char_start` / `char_end` | `INT` | `NOT NULL`, `CHECK (char_start >= 0 AND char_end > char_start)` | Tọa độ ký tự đầu/cuối trên văn bản gốc phục vụ tô màu `S06` |
| `verification_layer` | `SMALLINT` | `NOT NULL`, `CHECK IN (1, 2, 3)` | Lớp nghiệp vụ đã thực hiện xác minh (`NFR-06`) |
| `label` | `verification_label_enum` | `NOT NULL`, `CHECK (verification_layer <> 3 OR label <> 'verified')` | 1 trong 3 nhãn chuẩn (`QĐ4`); ràng buộc cứng `QĐ5` cho Lớp 3 |
| `reason_code` | `VARCHAR(40)` | `NOT NULL`, `FK → reason_codes(code)` | Mã lý do chuẩn theo `GĐ-05` |
| `reason_text_vi` | `VARCHAR(500)` | `NOT NULL` | Giải thích chi tiết bằng tiếng Việt (`NFR-06`) |
| `source_url` | `VARCHAR(1000)` | `NULL` | Đường dẫn URL/DOI mở được tới bản ghi nguồn (`NFR-06`) |
| `known_citation_id` | `UUID` | `NULL`, `FK → known_citations(id) ON DELETE SET NULL` | Tham chiếu bản ghi kho nếu khớp Kho ma/Danh sách thật |
| `similarity_score` | `NUMERIC(5,2)` | `NULL`, `CHECK (0..100)` | Điểm tương đồng (%) Lớp 2 dùng để đối chiếu ngưỡng 90%/95% (`QĐ6`, `QĐ7`) |
| `extracted_fields` | `JSONB` | `NOT NULL`, `DEFAULT '{}'` | Dữ liệu có cấu trúc bóc tách từ bước `FR-04` (xem Mục 4.2.3) |
| `verification_detail` | `JSONB` | `NOT NULL`, `DEFAULT '{}'` | Chi tiết sai trường, diff tô sáng, danh sách tối đa 5 gợi ý (xem Mục 4.2.3) |
| `created_at` | `TIMESTAMPTZ` | `NOT NULL`, `DEFAULT NOW()` | Thời điểm ghi nhận mục |

##### Bảng 4.12: `feedbacks`

| Cột | Kiểu dữ liệu | Ràng buộc | Mô tả |
|---|---|---|---|
| `id` | `UUID` | `PK`, `DEFAULT gen_random_uuid()` | Khóa chính phiếu báo lỗi |
| `feedback_code` | `VARCHAR(30)` | `UNIQUE`, `NOT NULL` | Mã theo dõi hiển thị (ví dụ: `FB-2026-00018`) |
| `check_item_id` | `UUID` | `NOT NULL`, `FK → check_items(id) ON DELETE CASCADE` | Mục kết quả bị báo lỗi |
| `user_id` | `UUID` | `NULL`, `FK → users(id) ON DELETE SET NULL` | Người báo lỗi (`SET NULL` khi xóa tài khoản theo `GĐ-09`), `UNIQUE(check_item_id, user_id)` chống báo trùng (`FR-14`) |
| `error_type` | `feedback_error_type_enum` | `NOT NULL`, IN (`wrong_label`, `wrong_source`, `other`) | Phân loại lỗi (`S07`) |
| `explanation` | `VARCHAR(1000)` | `NOT NULL`, `CHECK (LENGTH(TRIM(explanation)) >= 10)` | Giải trình lý do sai (10–1000 ký tự) |
| `evidence_url` | `VARCHAR(1000)` | `NULL` | Liên kết URL/ảnh bằng chứng đính kèm |
| `status` | `feedback_status_enum` | `NOT NULL`, `DEFAULT 'pending'`, IN (`pending`, `reviewing`, `accepted`, `rejected`, `closed`) | Trạng thái vòng đời (khớp Bảng 4.22 PA02) |
| `locked_by` | `UUID` | `NULL`, `FK → users(id) ON DELETE SET NULL` | Moderator đang giữ khóa thẩm định (`GĐ-11`) |
| `locked_at` | `TIMESTAMPTZ` | `NULL` | Mốc bắt đầu khóa 30 phút (`GĐ-11`) |
| `reviewed_by` | `UUID` | `NULL`, `FK → users(id) ON DELETE SET NULL` | Moderator ra quyết định cuối cùng |
| `review_decision` | `VARCHAR(30)` | `NULL`, CHECK IN (`confirm_ghost`, `confirm_real`, `reject`) | Quyết định thẩm định (`U011`) |
| `review_note` | `VARCHAR(1000)` | `NULL`, `CHECK (review_decision <> 'reject' OR LENGTH(TRIM(review_note)) > 0)` | Lý do thẩm định (bắt buộc khi từ chối theo `U011` 5a) |
| `reviewed_at` | `TIMESTAMPTZ` | `NULL` | Thời điểm hoàn tất duyệt |
| `created_at` / `updated_at` | `TIMESTAMPTZ` | `NOT NULL`, `DEFAULT NOW()` | Dấu thời gian tạo và cập nhật |

##### Bảng 4.13: `audit_logs`

| Cột | Kiểu dữ liệu | Ràng buộc | Mô tả |
|---|---|---|---|
| `id` | `BIGSERIAL` | `PK` | Khóa chính tự tăng (tối ưu ghi nối tiếp) |
| `actor_id` | `UUID` | `NULL`, `FK → users(id) ON DELETE SET NULL` | Người thực hiện thao tác (`GĐ-09`) |
| `actor_role` | `user_role_enum` | `NULL` | Vai trò tại thời điểm thực hiện |
| `action` | `VARCHAR(60)` | `NOT NULL` | Mã hành động (`APPROVE_FEEDBACK_GHOST`, `UPDATE_CITATION`, `LOCK_USER`, `UPDATE_QUOTA`, `DELETE_ACCOUNT`...) |
| `target_entity` | `VARCHAR(50)` | `NOT NULL` | Tên bảng bị tác động |
| `target_id` | `VARCHAR(64)` | `NOT NULL` | Định danh bản ghi bị tác động |
| `reason` | `VARCHAR(500)` | `NOT NULL` | Lý do bắt buộc (`QĐ10`, `U012`) |
| `diff_payload` | `JSONB` | `NOT NULL`, `DEFAULT '{}'` | Dữ liệu trước/sau thay đổi |
| `created_at` | `TIMESTAMPTZ` | `NOT NULL`, `DEFAULT NOW()` | Thời điểm phát sinh sự kiện kiểm toán |

##### Bảng 4.14: `api_usage_logs`

| Cột | Kiểu dữ liệu | Ràng buộc | Mô tả |
|---|---|---|---|
| `id` | `BIGSERIAL` | `PK` | Khóa chính tự tăng |
| `check_id` | `UUID` | `NULL`, `FK → checks(id) ON DELETE SET NULL` | Lượt kiểm tra phát sinh lệnh gọi (NULL nếu khách dùng thử) |
| `provider` | `api_provider_enum` | `NOT NULL`, IN (`llm`, `crossref`, `semantic_scholar`, `openalex`) | Nhà cung cấp dịch vụ ngoài |
| `model_or_endpoint` | `VARCHAR(120)` | `NOT NULL` | Tên mô hình LLM hoặc endpoint CSDL học thuật |
| `prompt_tokens` / `completion_tokens` | `INT` | `NOT NULL`, `DEFAULT 0`, `CHECK (>= 0)` | Số token đầu vào/đầu ra LLM (`FR-17`, `NFR-10`) |
| `estimated_cost_usd` | `NUMERIC(10,6)` | `NOT NULL`, `DEFAULT 0`, `CHECK (>= 0)` | Chi phí quy đổi USD chính xác 6 chữ số thập phân (không dùng `FLOAT`) |
| `cache_hit` | `BOOLEAN` | `NOT NULL`, `DEFAULT FALSE` | `TRUE` nếu phục vụ từ Redis cache (`NFR-10`, `S16`) |
| `http_status` | `SMALLINT` | `NULL` | Mã trạng thái HTTP phản hồi (`200`, `429`, `503`...) |
| `latency_ms` | `INT` | `NOT NULL`, `DEFAULT 0`, `CHECK (>= 0)` | Độ trễ phản hồi tính bằng mili-giây (`NFR-01`) |
| `is_success` | `BOOLEAN` | `NOT NULL`, `DEFAULT TRUE` | Cờ thành công/thất bại phục vụ thống kê tỷ lệ lỗi `S16` |
| `error_code` | `VARCHAR(60)` | `NULL` | Mã lỗi (`TIMEOUT`, `RATE_LIMIT`, `SCHEMA_MISMATCH`...) |
| `created_at` | `TIMESTAMPTZ` | `NOT NULL`, `DEFAULT NOW()` | Thời điểm gọi dịch vụ |

##### Bảng 4.15: `security_access_logs`

| Cột | Kiểu dữ liệu | Ràng buộc | Mô tả |
|---|---|---|---|
| `id` | `BIGSERIAL` | `PK` | Khóa chính tự tăng |
| `user_id` | `UUID` | `NULL`, `FK → users(id) ON DELETE SET NULL` | Tài khoản thực hiện yêu cầu (nếu đã đăng nhập) |
| `event_type` | `VARCHAR(50)` | `NOT NULL` | Loại sự kiện (`FORBIDDEN_RESOURCE`, `ROLE_DENIED`, `LOGIN_FAILED`, `ACCOUNT_LOCKED`) |
| `http_method` | `VARCHAR(10)` | `NOT NULL` | Phương thức HTTP (`GET`, `POST`, `DELETE`...) |
| `request_path` | `VARCHAR(300)` | `NOT NULL` | Đường dẫn API bị chặn |
| `http_status` | `SMALLINT` | `NOT NULL` | Mã HTTP trả về (`401`, `403`, `404`, `423`, `429`) |
| `ip_address` / `user_agent` | `INET` / `VARCHAR(300)` | `NULL` | Nguồn gốc truy cập trái quyền (`NFR-05`, `S17`) |
| `detail` | `VARCHAR(500)` | `NULL` | Chi tiết cảnh báo an ninh |
| `created_at` | `TIMESTAMPTZ` | `NOT NULL`, `DEFAULT NOW()` | Thời điểm ghi nhận |

##### Bảng 4.16: `notifications`

| Cột | Kiểu dữ liệu | Ràng buộc | Mô tả |
|---|---|---|---|
| `id` | `UUID` | `PK`, `DEFAULT gen_random_uuid()` | Khóa chính thông báo |
| `user_id` | `UUID` | `NOT NULL`, `FK → users(id) ON DELETE CASCADE` | Người nhận thông báo |
| `notification_type` | `VARCHAR(40)` | `NOT NULL` | Phân loại (`FEEDBACK_ACCEPTED`, `FEEDBACK_REJECTED`, `BUDGET_ALERT_80`, `BATCH_DONE`) |
| `title` | `VARCHAR(200)` | `NOT NULL` | Tiêu đề thông báo |
| `body` | `VARCHAR(1000)` | `NOT NULL` | Nội dung chi tiết (kèm lý do từ chối báo lỗi nếu có) |
| `related_entity_id` | `UUID` | `NULL` | ID phiếu báo lỗi hoặc đợt hàng loạt liên quan |
| `is_read` | `BOOLEAN` | `NOT NULL`, `DEFAULT FALSE` | Trạng thái đã đọc |
| `created_at` | `TIMESTAMPTZ` | `NOT NULL`, `DEFAULT NOW()` | Thời điểm gửi thông báo |

---

#### 4.2.2 Đối chiếu kiểu liệt kê trạng thái (ENUM) với 4 Sơ đồ trạng thái PA02

Bảng dưới đây đối chiếu 1-1 toàn bộ giá trị `ENUM` trong thiết kế CSDL với 4 Sơ đồ trạng thái ở Mục 4.4 PA02 (Bảng 4.21–4.24):

| Đối tượng & Sơ đồ PA02 | Cột & ENUM trong PA03 | Ánh xạ từng trạng thái (PA02 ↔ PA03) | Ghi chú xử lý trạng thái kết thúc & đồng bộ |
|---|---|---|---|
| **1. Lượt kiểm tra** *(Bảng 4.21 PA02)* | `checks.status` (`check_status_enum`) | • `Khởi tạo` ↔ `initialized`<br>• `Đang chờ xử lý` ↔ `queued`<br>• `Đang bóc tách thông tin` ↔ `extracting`<br>• `Đang kiểm chứng` ↔ `verifying`<br>• `Hoàn tất` ↔ `completed`<br>• `Đã lưu trữ` ↔ `archived`<br>• `Lỗi xử lý` ↔ `failed` | • `Đã xóa` thực hiện bằng **xóa hẳn (HARD DELETE)** khi người dùng bấm xóa (`U008`).<br>• Theo **GĐ-03**, sau 30 ngày chỉ xóa tệp (`uploaded_files.deleted_at` + `checks.files_purged_at`), lượt vẫn ở `archived`. |
| **2. Phiếu báo lỗi kết quả** *(Bảng 4.22 PA02)* | `feedbacks.status` (`feedback_status_enum`) | • `Chờ duyệt` ↔ `pending`<br>• `Đang thẩm định` ↔ `reviewing`<br>• `Đã chấp nhận` ↔ `accepted`<br>• `Đã từ chối` ↔ `rejected`<br>• `Đã đóng` ↔ `closed` | • Trạng thái `Khởi tạo` là trạng thái trên modal client `S07` trước khi bấm Gửi (không lưu CSDL nếu Hủy).<br>• Ở trạng thái `reviewing`, `locked_at` có hiệu lực 30 phút (`GĐ-11`), hết hạn cron tự trả về `pending`. |
| **3. Tài khoản người dùng** *(Bảng 4.23 PA02)* | `users.status` (`user_status_enum`) | • `Chưa kích hoạt` ↔ `unverified`<br>• `Đang hoạt động` ↔ `active`<br>• `Bị khóa tạm thời` ↔ `locked_temporary`<br>• `Bị khóa vĩnh viễn` ↔ `locked_permanent` | • `Đã xóa` thực hiện bằng **xóa hẳn (HARD DELETE)** theo **GĐ-09** (`ON DELETE CASCADE` cho dữ liệu cá nhân, `ON DELETE SET NULL` cho `feedbacks`/`audit_logs`).<br>• Quá 24h ở `unverified` bị cron dọn xóa bản ghi rác (`U016`). |
| **4. Bản ghi trích dẫn trong kho** *(Bảng 4.24 PA02)* | `known_citations.status` (`known_citation_status_enum`) | • `Đã xác nhận ma` ↔ `confirmed_ghost`<br>• `Đã xác minh thật` ↔ `verified_real`<br>• `Nghi ngờ sai lệch` ↔ `disputed`<br>• `Đã gỡ bỏ` ↔ `removed` | • Hai trạng thái tạm `Mới phát hiện` và `Chưa xác minh được` là trạng thái xử lý trong phiên ở bảng `check_items`, chưa ghi vào bảng kho `known_citations` cho đến khi có quyết định Moderator (`QĐ10`). |

---

#### 4.2.3 Thiết kế cấu trúc các cột JSONB

##### 1. `checks.summary_json` (Tóm tắt chỉ số `BM2` Phần 2)
```json
{
  "total_items": 8,
  "by_label": {
    "verified": { "count": 3, "percent": 37.5 },
    "unverified": { "count": 2, "percent": 25.0 },
    "conflicted": { "count": 3, "percent": 37.5 }
  },
  "by_layer": { "layer1": 5, "layer2": 2, "layer3": 1 }
}
```

##### 2. `check_items.extracted_fields` (Đầu ra JSON Schema bước `FR-04` đã qua kiểm tra bám văn bản)
```json
// Ví dụ mục Lớp 1 (citation):
{
  "authors": ["Walters, W. H.", "Wilder, E. I."],
  "year": 2021,
  "title": "Fabrication and errors in the bibliographic citations generated by ChatGPT",
  "venue": "Scientific Reports",
  "doi": "10.1038/s41598-023-41032-5",
  "doi_extracted_by_regex": true
}

// Ví dụ mục Lớp 3 (claim):
{
  "claim_text": "Các mô hình suy luận có tỷ lệ ảo giác thấp hơn 5% trên bài toán tóm tắt.",
  "search_keywords": ["reasoning models", "hallucination rate", "summarization benchmark"]
}
```

##### 3. `check_items.verification_detail` (Chi tiết đối chiếu theo từng lớp nghiệp vụ)
```json
// Lớp 1 (sai trường - L1-SAI-TRUONG):
{
  "queried_sources": ["crossref", "semantic_scholar", "openalex"],
  "matched_source": "crossref",
  "canonical_record": {
    "title": "Fabrication and errors in the bibliographic citations generated by ChatGPT",
    "authors": ["William H. Walters", "Esther Isabelle Wilder"],
    "year": 2023,
    "venue": "Scientific Reports",
    "doi": "10.1038/s41598-023-41032-5"
  },
  "mismatched_fields": [
    { "field": "year", "field_vi": "Năm xuất bản", "submitted": "2021", "official": "2023" }
  ]
}

// Lớp 2 (so khớp câu trích có tô sáng từ khác biệt - L2-SAI-LECH-CAU-TRICH, QĐ6):
{
  "source_file_id": "9f82c1a0-4e21-4e77-a29b-2d10a10b4c11",
  "source_filename": "GiaoTrinh_CNPM_2025.pdf",
  "page_number": 27,
  "paragraph_index": 3,
  "matched_excerpt": "Quy trình RUP chia vòng đời phát triển phần mềm thành bốn pha tuần tự...",
  "threshold_applied": 90.0,
  "diff_tokens": [
    { "op": "equal", "text": "Quy trình RUP chia vòng đời phát triển phần mềm thành " },
    { "op": "replace", "submitted": "năm", "source": "bốn" },
    { "op": "equal", "text": " pha tuần tự..." }
  ]
}

// Lớp 3 (gợi ý tối đa 5 tài liệu tham khảo - L3-NHAN-DINH-THIEU-NGUON, QĐ5):
{
  "reference_only": true,
  "disclaimer_vi": "Các tài liệu gợi ý chỉ để tự tham khảo, không phải bằng chứng xác minh.",
  "suggested_papers": [
    {
      "title": "Hallucination Leaderboard: Measuring LLM Summarization Faithfulness",
      "authors": ["S. Hughes", "M. Bae"],
      "year": 2025,
      "source": "openalex",
      "url": "https://openalex.org/W4391234567"
    }
  ]
}
```

---

#### 4.2.4 Thiết kế Kho tệp (File Storage) và Chính sách tự xóa 30 ngày (`GĐ-03`, `QĐ8`, `NFR-05`)

1. **Cấu trúc lưu trữ cô lập ngoài webroot:**
   - Gắn volume Docker riêng tại `/var/vericite/uploads/` (không nằm trong thư mục tĩnh của Nginx, ngăn truy cập trực tiếp qua URL tĩnh theo `NFR-05`).
   - Phân cấp đường dẫn: `/var/vericite/uploads/{yyyy}/{mm}/{check_id}/{file_uuid}.{ext}` (không dùng tên tệp gốc từ người dùng để chống lỗ hổng Path Traversal và ghi đè).
   - Xác thực kép khi tải lên: kiểm tra magic bytes (header PDF `%PDF-`, ZIP signature của DOCX, UTF-8 của TXT), dung lượng ≤ 10 MB (`QĐ2`), và chạy `PyMuPDF` kiểm tra lớp văn bản (nếu PDF scan có số ký tự trích xuất < 30 ký tự/trang thì đánh dấu `has_text_layer = FALSE` và báo lỗi theo `FR-03`).
2. **Cơ chế dọn dẹp tự động sau 30 ngày (`GĐ-03`):**
   - Tác vụ định kỳ **Celery Beat** chạy hằng ngày lúc `02:30` (sau lịch `pg_dump` lúc `02:00` của `NFR-11`):
     1. Truy vấn các bản ghi `uploaded_files` có `expires_at <= NOW() AND deleted_at IS NULL`.
     2. Xóa tệp vật lý trên ổ đĩa; cập nhật `uploaded_files.deleted_at = NOW()`.
     3. Với các `checks` có toàn bộ tệp đã xóa và quá 30 ngày: xóa `checks.raw_text_snapshot = NULL` (không giữ văn bản bài viết nhạy cảm), ghi `checks.files_purged_at = NOW()`, **giữ nguyên** `summary_json`, `check_items` (trừ nội dung dài nếu cần) và `pdf_sha256` để người dùng vẫn xem lại lịch sử và xác thực QR (`GĐ-03`).
   - Khi người dùng chủ động bấm **"Xóa lượt"** (`DELETE /api/v1/checks/{id}`): xóa đồng thời tệp vật lý trên đĩa và `DELETE FROM checks` (cascade toàn bộ `uploaded_files`, `check_items`).

---

#### 4.2.5 Thiết kế Bộ nhớ đệm & Hàng đợi Redis 7 (`GĐ-04`, `NFR-07`, `NFR-10`)

Redis 7 được phân tách 2 database logic: `DB 0` cho **Cache, Rate Limit, Tiến độ Polling** và `DB 1` cho **Celery Broker/Result Backend** (đặt chính sách bộ nhớ `maxmemory 512mb`, `allkeys-lru` cho DB 0 để phù hợp VPS 4 GB RAM).

| Tiền tố Key (Namespace) | Kiểu Redis | TTL | Mục đích & Quy định liên quan |
|---|---|---|---|
| `acad:doi:{sha256(doi)}` | `String` (JSON) | **7 ngày (`604800s`)** (`GĐ-04`) | Lưu đệm phản hồi thành công từ CrossRef theo DOI; giúp lần kiểm tra thứ 2 phát sinh 0 lệnh gọi CSDL ngoài (`NFR-10`, `TC37`). |
| `acad:query:{provider}:{sha256(norm_q)}` | `String` (JSON) | **7 ngày** (tìm thấy) / **24 giờ** (không tìm thấy) | Lưu đệm truy vấn theo tiêu đề/tác giả/năm trên CrossRef, Semantic Scholar, OpenAlex. **Không lưu đệm** lỗi mạng/429/503 (`NFR-08`). |
| `guest:quota:{ip}:{yyyy-mm-dd}` | `String` (Int) | Đến `23:59:59` (tối đa 24h) | Đếm số lượt dùng thử trong ngày của Khách vãng lai (tối đa 3 lượt/ngày theo `QĐ1`). |
| `user:quota:{user_id}:{yyyy-mm-dd}` | `String` (Int) | Đến `23:59:59` (tối đa 24h) | Đếm nhanh số lượt kiểm tra đã tiêu thụ trong ngày; hoàn `-1` ngay nếu lượt chuyển sang `failed` do lỗi hệ thống (`FR-16`, `NFR-08`). |
| `auth:fail:{sha256(email)}` | `String` (Int) | **15 phút (`900s`)** | Bộ đếm nhập sai mật khẩu liên tiếp để khóa tạm thời 15 phút sau lần sai thứ 5 (`QĐ9`, `NFR-04`). |
| `auth:resend:{sha256(email)}` | `String` | **60 giây** | Giới hạn giãn cách bấm nút "Gửi lại email kích hoạt" (`S19`, `U016`). |
| `check:progress:{check_id}` | `Hash` | **1 giờ (`3600s`)** | Lưu trạng thái & % tiến độ tức thời phục vụ polling 1,5 giây (`GĐ-01`, `S05`, `S10`), giảm tải truy vấn PostgreSQL. |
| `celery` / `celery-task-meta-*` | `List` / `String` | 24 giờ | Hàng đợi tác vụ nền (2 queue ưu tiên: `single_check` ưu tiên cao cho lượt đơn `NFR-01`, `batch_check` cho lượt hàng loạt `U009` để tránh batch làm nghẽn lượt đơn). |

---

#### 4.2.6 Dữ liệu khởi tạo (Seed Data)

##### 1. Danh mục 13 Mã lý do chuẩn (`reason_codes` theo `GĐ-05`)

| Mã lý do (`code`) | Lớp | Nhãn mặc định | Mức cảnh báo | Tiêu đề tiếng Việt | Mã ví dụ cũ `BM2` |
|---|---|---|---|---|---|
| `L1-TRUNG-KHO-MA` | 1 | *Mâu thuẫn với nguồn* | 1 (Rất cao) | Trùng khớp Kho trích dẫn ma | — |
| `L1-DOI-SAI-BAI` | 1 | *Mâu thuẫn với nguồn* | 1 (Rất cao) | DOI trỏ sang bài báo khác | — |
| `L1-SAI-TRUONG` | 1 | *Mâu thuẫn với nguồn* | 2 (Cao) | Sai lệch chi tiết trường trích dẫn | `C04` |
| `L1-KHONG-TIM-THAY` | 1 | *Chưa xác minh được* | 2 (Cao) | Không tìm thấy trên các CSDL học thuật mở | `N01` |
| `L1-KHONG-TRA-CUU` | 1 | *Chưa xác minh được* | 3 (Trung bình) | Không thể tra cứu do sự cố dịch vụ ngoài | — |
| `L1-KHOP-CSDL` | 1 | *Đã xác minh* | 5 (An toàn) | Khớp bản ghi CSDL học thuật | `C01` |
| `L1-KHOP-DS-THAT` | 1 | *Đã xác minh* | 5 (An toàn) | Khớp Danh sách trích dẫn thật đã xác nhận | — |
| `L2-SAI-LECH-CAU-TRICH` | 2 | *Mâu thuẫn với nguồn* | 1 (Rất cao) | Câu trích sai lệch so với tài liệu nguồn | `Q02` |
| `L2-KHONG-TIM-THAY-NGUON` | 2 | *Mâu thuẫn với nguồn* | 1 (Rất cao) | Không tìm thấy câu trích trong tài liệu nguồn | — |
| `L2-NGUON-KHONG-DOC-DUOC` | 2 | *Chưa xác minh được* | 3 (Trung bình) | Không có tài liệu nguồn hợp lệ để so khớp | — |
| `L2-KHOP-NGUYEN-VAN` | 2 | *Đã xác minh* | 5 (An toàn) | Khớp nguyên văn 100% với tài liệu nguồn | — |
| `L2-KHOP-GAN-DUNG` | 2 | *Đã xác minh* | 4 (Lưu ý nhẹ) | Khớp gần đúng đạt ngưỡng với tài liệu nguồn | — |
| `L3-NHAN-DINH-THIEU-NGUON` | 3 | *Chưa xác minh được* | 3 (Trung bình) | Nhận định học thuật chưa có nguồn đối chiếu | — |

##### 2. Hạn mức mặc định theo vai trò (`role_quotas` theo `QĐ1`–`QĐ3`, `GĐ-06`)

| Vai trò | Lượt/ngày | Trích dẫn/lượt | Từ/lượt | Dung lượng tệp | Hàng loạt (tệp/đợt) | Lưu trữ cấu hình |
|---|---|---|---|---|---|---|
| *(Khách vãng lai)* | `3` | `5` | — | Không hỗ trợ | `0` | Biến môi trường + Redis (`QĐ1`) |
| `student` (Sinh viên) | `10` | `50` | `10.000` | `10 MB` | `0` | Bảng `role_quotas` |
| `lecturer` (Giảng viên) | `60` *(GĐ-06)* | `50` | `10.000` | `10 MB` | `30` (`QĐ3`) | Bảng `role_quotas` |
| `moderator` (Kiểm duyệt viên) | `20` *(GĐ-06)* | `50` | `10.000` | `10 MB` | `0` | Bảng `role_quotas` |
| `admin` (Quản trị viên) | `20` *(GĐ-06)* | `50` | `10.000` | `10 MB` | `0` | Bảng `role_quotas` |

##### 3. Cấu hình vận hành mặc định khác (biến môi trường / bảng tham số)
- Ngân sách trần chi phí LLM cho giai đoạn đồ án: `LLM_BUDGET_CAP_USD = 10.00` (`NFR-10`), ngưỡng cảnh báo Dashboard `S16`: `LLM_BUDGET_ALERT_RATIO = 0.80` (`80%` = `8.00 USD`).
- Tài khoản Quản trị viên khởi tạo khi cài đặt lần đầu (`ADMIN_INIT_EMAIL`), trạng thái `active`, yêu cầu đổi mật khẩu ngay lần đăng nhập đầu tiên.

---


---

## 5 Thiết kế giao diện người dùng

### 5.1 Nguyên tắc chung thiết kế giao diện người dùng (UI Design)

Giao diện người dùng của VeriCite được thiết kế nhất quán theo hệ thống thiết kế (Design System) đã kiểm chứng ở giai đoạn Prototype (Mục 5.1 PA02) và các ràng buộc phi chức năng (`NFR-05`, `NFR-06`, `NFR-09`):

1. **Hệ thống màu sắc và chữ viết (Design System):**
   - **Phông chữ:** `Be Vietnam Pro` (hỗ trợ đầy đủ dấu tiếng Việt trên cả giao diện web và tệp PDF xuất ra).
   - **Bảng màu chủ đạo (Light Mode):** Màu chính `#4F46E5` (Indigo), nền trang `#F8FAFC`, chữ chính `#0F172A`. Hỗ trợ chuyển đổi chế độ Sáng / Tối (Light / Dark mode).
   - **Quy tắc hiển thị 3 nhãn chuẩn (`QĐ4`, `NFR-09`):** Mọi nhãn trạng thái kiểm chứng **luôn kết hợp cả 3 yếu tố: màu sắc + chữ viết nghiêng/đậm chuẩn xác + biểu tượng (icon)** để đảm bảo khả năng tiếp cận (không phụ thuộc duy nhất vào màu sắc):
     - *Đã xác minh* (`Verified`): Chữ `#15803D`, nền `#DCFCE7`, biểu tượng dấu tick.
     - *Chưa xác minh được* (`Unverified`): Chữ `#B45309`, nền `#FEF3C7`, biểu tượng dấu chấm hỏi / cảnh báo.
     - *Mâu thuẫn với nguồn* (`Conflicted`): Chữ `#B91C1C`, nền `#FEE2E2`, biểu tượng dấu X / cảnh báo đỏ.
2. **Nguyên tắc minh bạch và không ẩn dữ liệu (`QĐ7`, `NFR-06`):**
   - Không có bất kỳ chế độ kiểm tra hoặc bộ lọc mặc định nào được phép ẩn các mục *Chưa xác minh được* hay *Mâu thuẫn với nguồn* khỏi báo cáo trên màn hình hoặc tệp PDF.
   - Tổng số mục ở khối tóm tắt (Summary) phải luôn bằng tổng số mục ở danh sách chi tiết bên dưới.
   - Mọi mục đều hiển thị đủ: nhãn, mã lý do bằng tiếng Việt, lớp nghiệp vụ đã kiểm chứng (`Lớp 1`, `Lớp 2`, `Lớp 3`), và liên kết nguồn hoặc đoạn đối chiếu. Với câu trích khớp một phần (< 100%), bắt buộc tô sáng các từ/số liệu bị sai lệch (`QĐ6`).
3. **Thiết kế thích ứng (Responsive Design – `NFR-09`):**
   - Hỗ trợ hiển thị mượt mà từ độ phân giải chiều rộng `360 px` trở lên (điện thoại di động) đến máy tính bảng và máy tính để bàn (`Chrome`, `Edge`, `Firefox`, `Safari`).
   - Trên màn hình hẹp (`360 px`, như `S11`), bố cục hai cột (văn bản tô màu + danh sách chi tiết) tự động xếp dọc (stack), giữ nguyên đầy đủ khối tóm tắt, 3 nhãn và thao tác mở chi tiết/xuất PDF mà không tràn ngang.
4. **Nguyên tắc an toàn, quyền riêng tư và phản hồi rõ ràng (`QĐ2`, `QĐ8`, `NFR-05`, `NFR-08`):**
   - Trước khi khởi tạo lượt kiểm tra (`S01`, `S04`, `S10`), giao diện hiển thị rõ thông báo dữ liệu sẽ được gửi tới dịch vụ LLM bên ngoài (và yêu cầu đánh dấu xác nhận ở `S04`).
   - Kiểm tra hợp lệ đầu vào ngay phía client kết hợp xác thực phía server (định dạng `.pdf`/`.docx`/`.txt`, dung lượng ≤ 10 MB, độ dài ≤ 10.000 từ, ≤ 50 trích dẫn, PDF có lớp văn bản).
   - Mọi thao tác mang tính hủy dữ liệu hoặc thay đổi quyền/kho tri thức (xóa lượt `S09`, xóa tài khoản `S21`, khóa/mở khóa/đổi vai `S14`, duyệt báo lỗi `S12`, sửa/gỡ kho `S13`) đều có hộp thoại xác nhận hoặc yêu cầu nhập lý do/bằng chứng bắt buộc.

---

### 5.2 Sơ đồ màn hình (Screen Flow)

Hệ thống gồm **21 màn hình (`S01`–`S21`)** phân chia theo 4 nhóm vai trò: Khách vãng lai, Người dùng đã đăng nhập (Sinh viên / Giảng viên), Moderator và Quản trị viên.

**Hình 5.2a. Luồng khách vãng lai, đăng ký, đăng nhập và tài khoản**

```mermaid
flowchart TB
    S01["S01 Trang chủ & dùng thử (U003)"] -->|"Hết lượt / muốn lưu"| S02["S02 Đăng ký (U001)"]
    S02 -->|"Gửi email kích hoạt"| S19["S19 Kích hoạt email (U016)"]
    S19 -->|"Kích hoạt xong"| S03["S03 Đăng nhập (U002)"]
    S01 -->|"Đã có tài khoản"| S03
    S03 -->|"Quên mật khẩu"| S20["S20 Đặt lại mật khẩu (U017)"]
    S20 -->|"Đặt lại xong"| S03
    S03 -->|"Tài khoản của tôi"| S21["S21 Xóa tài khoản (U018)"]
    S21 -->|"Xóa xong"| S01
    S03 -->|"SV vào trang GV/Admin"| S17["S17 Từ chối quyền 403 (NFR-05)"]
```

**Hình 5.2b. Luồng kiểm tra, báo cáo và lịch sử của sinh viên / giảng viên**

```mermaid
flowchart TB
    S03["S03 Đăng nhập (U002)"] -->|"Sinh viên / GV"| S04["S04 Kiểm tra mới & nguồn (U004, U005)"]
    S03 -->|"Giảng viên"| S10["S10 Kiểm tra hàng loạt (U009)"]
    S03 -->|"Lịch sử"| S09["S09 Lịch sử kiểm tra (U008)"]
    S04 -->|"Bắt đầu kiểm tra"| S05["S05 Đang xử lý (U004)"]
    S05 -->|"Thông thường"| S06["S06 Báo cáo kết quả (U006)"]
    S05 -->|"Nghiêm ngặt"| S18["S18 Báo cáo học thuật nghiêm ngặt (U006)"]
    S06 -.->|"≤ 360 px"| S11["S11 Báo cáo 360 px (U006)"]
    S09 -->|"Mở lại lượt"| S06
    S10 -->|"Mở chi tiết bài"| S06
    S06 -->|"Báo kết quả sai"| S07["S07 Hộp thoại báo kết quả sai (U010)"]
    S18 -->|"Báo kết quả sai"| S07
    S06 -->|"Xuất PDF"| S08["S08 Xem trước & tải PDF (U007)"]
    S18 -->|"Xuất PDF"| S08
    S10 -->|"Xuất PDF bài"| S08
```

**Hình 5.2c. Luồng kiểm duyệt và quản trị**

```mermaid
flowchart TB
    S03["S03 Đăng nhập (U002)"] -->|"Moderator"| S12["S12 Hàng chờ duyệt báo lỗi (U011)"]
    S12 <-->|"Chấp nhận / đưa vào kho"| S13["S13 Kho ma & danh sách thật (U012)"]
    S03 -->|"Quản trị viên"| S14["S14 Người dùng & phân vai (U013)"]
    S14 <-->|"Hạn mức"| S15["S15 Hạn mức (U014)"]
    S15 <-->|"Thống kê"| S16["S16 Thống kê & chi phí API (U015)"]
```

**Giải thích luồng điều hướng chính:**
- **Luồng khách & xác thực (`S01` → `S02` → `S19` → `S03`, `S20`):** Khách có thể dùng thử ngay tại `S01` (tối đa 3 lượt/ngày, 5 trích dẫn/lượt). Khi đăng ký (`S02`), người dùng xác thực qua liên kết email (`S19`) rồi đăng nhập (`S03`).
- **Luồng kiểm tra & báo cáo (`S04` → `S05` → `S06`/`S18` → `S07`/`S08`, `S09`, `S10`):** Người dùng tạo lượt kiểm tra ở `S04`, theo dõi tiến trình 4 bước ở `S05`, xem báo cáo tại `S06` (hoặc `S18` nếu chọn chế độ *Học thuật nghiêm ngặt*; khi màn hình rộng không quá `360 px`, `S06` chuyển sang bố cục `S11`). Từ báo cáo có thể mở hộp thoại báo lỗi (`S07`) hoặc xem trước và tải PDF (`S08`).
- **Luồng kiểm duyệt (`S12` ↔ `S13`):** Moderator xử lý hàng chờ phiếu báo lỗi ở `S12`; khi chấp nhận, dữ liệu được cập nhật sang *Kho trích dẫn ma* hoặc *Danh sách trích dẫn thật đã xác nhận* quản lý tại `S13`.
- **Luồng quản trị (`S14` ↔ `S15` ↔ `S16`):** Quản trị viên quản lý tài khoản/vai trò (`S14`), cấu hình hạn mức (`S15`) và theo dõi lượt kiểm tra, token, chi phí API (`S16`). Người dùng truy cập trái vai sẽ bị điều hướng tới `S17`.

---

### 5.3 Danh sách 21 màn hình

#### 5.3.1 Danh sách tổng hợp 21 màn hình (`S01`–`S21`)

| Mã | Tên màn hình | Vai trò truy cập | Use case | Yêu cầu & Quy định |
|---|---|---|---|---|
| **S01** | Trang chủ và Dùng thử | Khách | U003 | FR-02, QĐ1 |
| **S02** | Đăng ký tài khoản | Khách | U001 | FR-01, QĐ9 |
| **S03** | Đăng nhập | Mọi vai | U002 | FR-01, FR-16, QĐ9 |
| **S04** | Kiểm tra mới (kèm tải tài liệu nguồn) | SV, GV | U004, U005 | FR-03, FR-10, QĐ2, BM1 |
| **S05** | Đang xử lý | SV, GV | U004 | FR-04, NFR-01 |
| **S06** | **Báo cáo kết quả** | SV, GV | U006 | FR-05–FR-09, QĐ4–QĐ7, BM2 |
| **S07** | **Hộp thoại Báo kết quả sai** | SV, GV | U010 | FR-14, QĐ10 |
| **S08** | **Xem trước bản PDF** | SV, GV | U007 | FR-11, QĐ7, BM2, GĐ-02 |
| **S09** | Lịch sử kiểm tra | SV, GV | U008 | FR-12, QĐ8 |
| **S10** | Kiểm tra hàng loạt | GV | U009 | FR-13, QĐ3, GĐ-10 |
| **S11** | **Báo cáo trên điện thoại (360 px)** | SV, GV | U006 | FR-09, NFR-09 |
| **S12** | **Hàng chờ duyệt báo lỗi** | Moderator | U011 | FR-15, QĐ10, GĐ-11 |
| **S13** | **Quản lý kho trích dẫn ma và danh sách trích dẫn thật** | Moderator | U012 | FR-15, QĐ10 |
| **S14** | **Quản lý người dùng và phân vai** | Quản trị viên | U013 | FR-01, FR-16 |
| **S15** | **Quản lý hạn mức** | Quản trị viên | U014 | FR-16, QĐ1–QĐ3, GĐ-06 |
| **S16** | **Thống kê lượt kiểm tra và chi phí API** | Quản trị viên | U015 | FR-17, NFR-10 |
| **S17** | Từ chối quyền | SV (truy cập trái vai) | U009 (1a), U013 | FR-01, NFR-05 |
| **S18** | **Báo cáo chế độ Học thuật nghiêm ngặt** | SV, GV | U006 (4a), U007 | FR-10, QĐ7 |
| **S19** | Kích hoạt tài khoản qua email | Khách | U016 | FR-18, QĐ9 |
| **S20** | Đặt lại mật khẩu | Người dùng đã đăng ký | U017 | FR-18, QĐ9 |
| **S21** | Xóa tài khoản | Người dùng đã đăng ký | U018 | FR-18, QĐ8, GĐ-09 |

---


### 5.4 Đặc tả màn hình

#### 5.4.1 Đặc tả màn hình: xác thực, tài khoản và từ chối quyền

Các màn hình dưới đây khớp với use case U001, U002, U016–U018 của PA02. Hình minh họa lấy từ bộ prototype PA02 (`PA/PA02/PA02_Nhom04/Final/media/`).

##### 5.4.1.1 S02 – Đăng ký tài khoản (U001; FR-01, QĐ9)

![S02 – Đăng ký tài khoản](../PA02/PA02_Nhom04/Final/media/S02.png)

- **Biểu mẫu:** họ tên, email, mật khẩu, xác nhận mật khẩu, ô đồng ý điều khoản.
- **Quy tắc mật khẩu (QĐ9):** ít nhất 8 ký tự; không nằm trong danh sách mật khẩu phổ biến hoặc đã bị lộ; không ép tổ hợp chữ, số, ký tự đặc biệt.
- **Email đã tồn tại (GĐ-07):** vẫn hiện thông báo đồng nhất "Vui lòng kiểm tra email để kích hoạt". Nếu email đã có tài khoản, hệ thống gửi thư cho chủ email, không tạo tài khoản mới. Cách này không để lộ email nào đã đăng ký.
- **Kết quả thành công:** chuyển sang S19 để chờ kích hoạt. Tài khoản mới ở trạng thái *Chưa kích hoạt*, vai Sinh viên.

##### 5.4.1.2 S03 – Đăng nhập (U002; FR-01, FR-16, QĐ9)

![S03 – Đăng nhập](../PA02/PA02_Nhom04/Final/media/S03.png)

- **Trạng thái sai mật khẩu:** thông báo chung "Email hoặc mật khẩu không đúng", không chỉ ra trường nào sai.
- **Tạm khóa 15 phút** sau 5 lần sai liên tiếp (QĐ9); hiển thị thời gian còn lại.
- **Tài khoản bị quản trị viên khóa** (FR-16): không đăng nhập được, hiển thị hướng dẫn liên hệ quản trị.
- **Chưa kích hoạt:** đề nghị gửi lại email kích hoạt (S19).
- **Liên kết "Quên mật khẩu"** chuyển sang S20.
- Sau đăng nhập, chuyển đến trang phù hợp với vai trò.

##### 5.4.1.3 S17 – Từ chối quyền (U009 luồng 1a, U013; FR-01, NFR-05)

![S17 – Từ chối quyền](../PA02/PA02_Nhom04/Final/media/S17.png)


- **Khi nào hiện:** sinh viên mở chức năng Kiểm tra hàng loạt, hoặc vai trò không đủ quyền với trang quản trị.
- **Nội dung:** "Bạn không có quyền dùng chức năng này", hiển thị vai trò hiện tại và vai trò cần có.
- **Nút:** "Lịch sử kiểm tra" và "Về Kiểm tra mới".
- Quyền được kiểm tra ở máy chủ (HTTP 403). Truy cập trái quyền được ghi vào nhật ký.

##### 5.4.1.4 S19 – Kích hoạt tài khoản qua email (U016; FR-18, QĐ9)

![S19 – Kích hoạt tài khoản](../PA02/PA02_Nhom04/Final/media/S19.png)

Ba trạng thái:

1. **Chờ kích hoạt:** đã gửi liên kết có hiệu lực 24 giờ. Nút "Gửi lại" có đếm ngược 60 giây; gửi lại thì vô hiệu liên kết cũ.
2. **Kích hoạt thành công:** tài khoản chuyển sang *Đang hoạt động*, vai Sinh viên.
3. **Liên kết không dùng được:** nếu đã hết hạn, tài khoản chưa kích hoạt bị hủy và người dùng phải đăng ký lại; nếu đã dùng hoặc sai, đề nghị gửi lại email.

##### 5.4.1.5 S20 – Đặt lại mật khẩu (U017; FR-18, QĐ9)

![S20 – Đặt lại mật khẩu](../PA02/PA02_Nhom04/Final/media/S20.png)

- **Yêu cầu:** nhập email. Thông báo sau khi gửi **giống nhau cho mọi email**, không để lộ email nào đã đăng ký.
- **Liên kết:** hiệu lực 30 phút; tối đa 3 lần yêu cầu mỗi giờ.
- **Mật khẩu mới:** kiểm tra theo QĐ9 và báo trước rằng mọi phiên đăng nhập cũ sẽ bị đăng xuất.
- Sau khi đổi thành công, thu hồi toàn bộ phiên cũ và gỡ khóa tạm.

##### 5.4.1.6 S21 – Xóa tài khoản (U018; FR-18, QĐ8)

![S21 – Xóa tài khoản](../PA02/PA02_Nhom04/Final/media/S21.png)

- **Cảnh báo:** không thể hoàn tác; liệt kê dữ liệu sẽ bị xóa (lượt kiểm tra, tệp tải lên, lịch sử).
- **Xác nhận:** nhập mật khẩu hiện tại. Nhập sai thì tính vào bộ đếm QĐ9.
- **Xóa hẳn (GĐ-09):** xóa tài khoản và các dữ liệu cá nhân liên quan; phiếu báo lỗi và nhật ký kiểm toán giữ lại nhưng bỏ liên kết tới người dùng (`SET NULL`).
- Sau khi xóa, người dùng về trang chủ ở chế độ Khách.

---

#### 5.4.2 Đặc tả màn hình: dùng thử, kiểm tra và lịch sử


Các màn hình tuân thủ thống nhất Design System đã trình bày tại Mục 5.1 và chuẩn endpoint `/api/v1/...` (Mục 3.4).

---

##### 5.4.2.1 Màn hình S01 – Trang chủ và Dùng thử

![S01 – Trang chủ và Dùng thử](../PA02/PA02_Nhom04/Final/media/S01.png)

| Thuộc tính | Chi tiết |
|---|---|
| **Mã & Tên màn hình** | `S01` – Trang chủ và Dùng thử |
| **Vai trò truy cập** | Khách vãng lai (`STK-04` – chưa đăng nhập) |
| **Use Case & Yêu cầu** | `U003`; `FR-02`, `QĐ1`, `QĐ4`, `NFR-01`, `NFR-06`, `NFR-09`, `NFR-10` |
| **API liên kết (Mục 3.4)** | `GET /api/v1/guest/quota`, `POST /api/v1/guest/checks` |
| **Điểm vào / Điểm ra** | Vào từ URL trang chủ `/` hoặc sau khi đăng xuất (`U002`) / xóa tài khoản (`U018`). Ra sang `S02` (Đăng ký) hoặc `S03` (Đăng nhập). |
| **Ảnh tham chiếu PA02** | `PA/PA02/PA02_Nhom04/Final/media/S01.png` (Hình 5.1 PA02) |

###### 5.4.2.1.1 Bố cục và thành phần giao diện

| STT | Vùng / Thành phần | Loại control | Ràng buộc dữ liệu & Hành vi hiển thị |
|---|---|---|---|
| 1 | **Thanh điều hướng (Header)** | Navigation Bar | Logo VeriCite, công tắc `Sáng / Tối`, liên kết `Cách hoạt động`, nút `Đăng nhập` (`S03`), nút nổi bật `Đăng ký` (`S02`). |
| 2 | **Khối giới thiệu (Cột trái)** | Static Info Cards | Tiêu đề giá trị cốt lõi, giải thích nguyên tắc LLM chỉ bóc tách, 3 thẻ mô tả **Lớp 1 – Tra CSDL học thuật**, **Lớp 2 – So khớp tài liệu nguồn**, **Lớp 3 – Gợi ý tài liệu**, và 3 huy hiệu 3 nhãn chuẩn. |
| 3 | **Thẻ đếm hạn mức dùng thử** | Status Badge | Gọi `GET /api/v1/guest/quota` hiển thị `Còn X/3 lượt hôm nay` (từ Redis `guest:quota:{ip}:{yyyy-mm-dd}`). Chuyển đỏ `Còn 0/3 lượt hôm nay` khi hết lượt. |
| 4 | **Ô nhập danh mục trích dẫn** | Textarea | Dán tối đa **5 trích dẫn** (mỗi dòng 1 trích dẫn). Bộ đếm trực tiếp `N/5 trích dẫn` kèm gợi ý *"Đăng ký để kiểm tra văn bản đầy đủ đến 10.000 từ"*. |
| 5 | **Hộp thông báo gửi dữ liệu tới LLM** | Info Banner | Nêu rõ văn bản gửi tới LLM chỉ để bóc tách; nhãn do nguồn tất định quyết định. |
| 6 | **Nút `Kiểm tra (dùng 1 lượt)`** | Primary Button | Gọi `POST /api/v1/guest/checks`. Vô hiệu hóa khi ô nhập trống, vượt 5 trích dẫn, hoặc còn `0/3` lượt. |
| 7 | **Bảng Kết quả lượt dùng thử** | Data Table | Đếm nhanh `✓ X · ? Y · ! Z`; 4 cột: **Nhãn** (3 nhãn chuẩn), **Trích dẫn**, **Mã lý do** theo chuẩn `GĐ-05` (`L1-KHOP-CSDL`, `L1-SAI-TRUONG`, `L1-KHONG-TIM-THAY`, `L1-TRUNG-KHO-MA`, `L1-KHOP-DS-THAT` kèm giải thích tiếng Việt), **Nguồn** (DOI/URL mở tab mới). |
| 8 | **Thanh hành động khóa PDF** | Locked Action Bar | Nút `🔒 Xuất PDF` (bấm mở hộp thoại mời đăng ký `U003` 7a) kèm dòng *"Khách không có lịch sử, kết quả mất khi rời trang. Đăng ký miễn phí để lưu lịch sử và xuất PDF"* và nút `Đăng ký`. |

###### 5.4.2.1.2 Xử lý các trạng thái biên và lỗi (`U003` kịch bản phụ)
- **Vượt 5 trích dẫn (`U003` 5a):** Viền đỏ `6/5 trích dẫn · vượt giới hạn`, thông báo đỏ mời rút gọn hoặc đăng ký; khóa nút `Kiểm tra`; **0 gọi LLM, 0 trừ lượt**.
- **Hết 3/3 lượt/ngày (`U003` 4a):** Khóa ô nhập, cảnh báo cam *"Bạn đã hết 3/3 lượt dùng thử hôm nay. Làm mới lúc 00:00"* + nút `Đăng ký miễn phí` (`HTTP 429`).
- **Lỗi dịch vụ ngoài (`U003` 4b):** Nếu LLM lỗi/timeout → báo lỗi tạm thời (`HTTP 503`) và **giữ nguyên số lượt**; nếu CSDL ngoài lỗi → gán *Chưa xác minh được* (`L1-KHONG-TRA-CUU`).

---

##### 5.4.2.2 Màn hình S04 – Kiểm tra mới (kèm tải tài liệu nguồn)

![S04 – Kiểm tra mới (kèm tải tài liệu nguồn)](../PA02/PA02_Nhom04/Final/media/S04.png)

| Thuộc tính | Chi tiết |
|---|---|
| **Mã & Tên màn hình** | `S04` – Kiểm tra mới (kèm tải tài liệu nguồn) |
| **Vai trò truy cập** | Sinh viên (`STK-02`), Giảng viên (`STK-03`) *(đã đăng nhập)* |
| **Use Case & Yêu cầu** | `U004`, `U005` (`<<extend>>`); `FR-03`, `FR-10`, `FR-16`, `QĐ2`, `QĐ6`, `QĐ7`, `QĐ8`, `BM1` |
| **API liên kết (Mục 3.4)** | `GET /api/v1/users/me` (lấy hạn mức còn lại), `POST /api/v1/checks` (`multipart/form-data`, trả `HTTP 202`) |
| **Điểm vào / Điểm ra** | Mặc định sau khi SV/GV đăng nhập (`S03`), hoặc từ sidebar `Kiểm tra mới`, hoặc nút `Kiểm tra lại` từ `S06`. Ra sang `S05` (Đang xử lý). |
| **Ảnh tham chiếu PA02** | `PA/PA02/PA02_Nhom04/Final/media/S04.png` (Hình 5.4 PA02) |

###### 5.4.2.2.1 Bố cục và thành phần giao diện (đủ 7 trường chuẩn `BM1`)

| STT | Vùng / Thành phần | Loại control | Ràng buộc dữ liệu & Hành vi hiển thị |
|---|---|---|---|
| 1 | **Thanh bên trái (Sidebar)** | Navigation Menu | `Kiểm tra mới`, `Lịch sử kiểm tra` (`S09`), và riêng Giảng viên có thêm `Kiểm tra hàng loạt` (`S10`). |
| 2 | **Tiêu đề đợt kiểm tra** *(BM1 trường 1)* | Text Input (Tùy chọn) | Độ dài 1–150 ký tự; bỏ trống sẽ tự lấy tên tệp tải lên hoặc mặc định `"Kiểm tra ngày dd/mm/yyyy"`. |
| 3 | **Chọn hình thức nhập (`Dán văn bản` / `Tải tệp`)** *(BM1 trường 2–4)* | Tab Switcher | • **Dán văn bản:** Textarea kèm bộ đếm `X / 10.000 từ` và `Ước tính Y / 50 mục`.<br>• **Tải tệp:** Chọn 1 tệp `.pdf`, `.docx`, `.txt` (≤ **10 MB**, kiểm tra magic bytes & lớp văn bản theo `QĐ2`). |
| 4 | **Khu vực `Tài liệu nguồn để đối chiếu câu trích` (U005)** *(BM1 trường 5)* | Multi-File Uploader | Tùy chọn. Nút `+ Thêm tài liệu nguồn` chọn nhiều tệp `.pdf` (có lớp văn bản), `.docx`, `.txt` (mỗi tệp ≤ 10 MB). Hiển thị tên, dung lượng, số trang và nút `×` gỡ bỏ. |
| 5 | **Khu vực `Chế độ rủi ro`** *(BM1 trường 6)* | Radio Card Group | • **`Thông thường` (mặc định):** ngưỡng khớp câu trích ≥ 90%.<br>• **`Học thuật nghiêm ngặt`:** ngưỡng ≥ 95%, gom mục khác *Đã xác minh* lên đầu, **không ẩn mục nào** (`QĐ7`). |
| 6 | **Thẻ `Hạn mức hôm nay` (Cột phải)** | Quota Widget | Hiển thị `Còn X / Y lượt còn lại · làm mới lúc 00:00` (SV mặc định 10, GV mặc định 60 theo `GĐ-06` hoặc theo `user_quota_overrides`). |
| 7 | **Khối xác nhận gửi dữ liệu tới LLM** *(BM1 trường 7)* | Info Box + Checkbox | Thông báo văn bản (đã bỏ thông tin định danh cá nhân theo `NFR-05`) sẽ gửi sang LLM để bóc tách; kèm **ô Checkbox bắt buộc tích chọn** (`llm_consent_given = TRUE`) mới mở khóa nút `Bắt đầu kiểm tra` (`FR-03` tiêu chí 4). |
| 8 | **Nút `Bắt đầu kiểm tra` & Ghi chú lưu trữ** | Primary Button + Caption | Gọi `POST /api/v1/checks` chuyển `Khởi tạo` → `Đang chờ xử lý` (`queued`). Ghi chú `GĐ-03`: *"Tệp tải lên tự động xoá sau 30 ngày; báo cáo vẫn được giữ trong Lịch sử cho tới khi bạn xoá"*. |

###### 5.4.2.2.2 Trạng thái từ chối đầu vào (`U004` 4a, `U005` 3a–4a)
- Sai định dạng (`.png`, `.exe`), vượt 10 MB (`HTTP 413`), vượt 10.000 từ / 50 trích dẫn (`HTTP 422`), hết hạn mức (`0/10`, `HTTP 429`), hoặc thiếu checkbox xác nhận LLM → báo lỗi đỏ cụ thể từng chỉ số, **không tạo lượt, không trừ hạn mức**.
- **PDF scan (`has_text_layer = FALSE`):** Chặn tạo lượt nếu là tệp kiểm tra chính; nếu là tệp tài liệu nguồn (`Giao-trinh-scan.pdf`) thì cảnh báo cam *"Câu trích đối chiếu với tệp này sẽ mang nhãn Chưa xác minh được (`L2-NGUON-KHONG-DOC-DUOC`)"*.

> **Khác biệt so với prototype PA02:** ảnh prototype S04 mới vẽ hộp thông báo LLM tĩnh mà chưa vẽ ô Checkbox tích chọn và ô Tiêu đề `BM1`. Thiết kế S04 đã bổ sung đầy đủ cả 7 trường của `BM1` để khớp 100% `FR-03` và ràng buộc `checks.llm_consent_given` ở Mục 4.

---

##### 5.4.2.3 Màn hình S05 – Đang xử lý

![S05 – Đang xử lý](../PA02/PA02_Nhom04/Final/media/S05.png)

| Thuộc tính | Chi tiết |
|---|---|
| **Mã & Tên màn hình** | `S05` – Đang xử lý |
| **Vai trò truy cập** | Sinh viên (`STK-02`), Giảng viên (`STK-03`) *(chủ sở hữu lượt)* |
| **Use Case & Yêu cầu** | `U004`; `FR-04`, `NFR-01`, `NFR-07`, `NFR-08`, `GĐ-01` |
| **API liên kết (Mục 3.4)** | `GET /api/v1/checks/{id}/status` (Polling 1,5 giây đọc từ Redis `check:progress:{id}`), `DELETE /api/v1/checks/{id}` (hủy) |
| **Điểm vào / Điểm ra** | Vào từ `S04` (sau `HTTP 202`) hoặc mở lượt đang chạy từ `S09`. Tự động chuyển sang `S06` / `S18` khi trạng thái đạt `completed`/`archived`. |
| **Ảnh tham chiếu PA02** | `PA/PA02/PA02_Nhom04/Final/media/S05.png` (Hình 5.5 PA02) |

###### 5.4.2.3.1 Bố cục và thành phần giao diện

| STT | Vùng / Thành phần | Loại control | Ràng buộc dữ liệu & Hành vi hiển thị |
|---|---|---|---|
| 1 | **Tiêu đề phiên & Nút hủy** | Header Bar | Breadcrumb `Kiểm tra mới / Đang xử lý`, tên tệp, `Mã lượt VC-2026-00042 · Chế độ · N mục đã tách`, nút `Huỷ lượt kiểm tra`. |
| 2 | **Thanh tiến độ tổng** | Progress Bar | Hiển thị `Công đoạn k/4 · P%`, cập nhật tự động mỗi **1,5 giây** (`GĐ-01`) từ `GET /api/v1/checks/{id}/status`. |
| 3 | **4 công đoạn khớp SC Lượt kiểm tra** | Vertical Stepper | Phản ánh chính xác chuyển trạng thái `queued` → `extracting` → `verifying` → `completed` (hoặc `failed`):<br>1. **Tách thông tin (`extracting`):** LLM bóc tách + kiểm tra bám văn bản (thử lại tối đa `max_retries = 2`, tức tổng 3 lần thử).<br>2. **Tra cứu CSDL học thuật (`verifying` – Lớp 1):** tiến độ `k/n` trên Kho nội bộ + CrossRef, Semantic Scholar, OpenAlex.<br>3. **So khớp tài liệu nguồn (`verifying` – Lớp 2):** tiến độ câu trích trên tệp nguồn (hoặc *Bỏ qua*).<br>4. **Tổng hợp báo cáo (`verifying` → `completed`):** gán nhãn, xếp mức cảnh báo, gợi ý Lớp 3. |
| 4 | **Thẻ `Đã tách được` (Cột phải)** | Summary Card | Hiển thị số `Trích dẫn`, `Câu trích`, `Nhận định`, `Tổng` ngay sau công đoạn 1. |
| 5 | **Thẻ ghi chú vận hành** | Info Cards | • *"Bạn có thể rời trang. Báo cáo được lưu vào Lịch sử kiểm tra khi hoàn tất."*<br>• *"LLM chỉ dùng ở công đoạn 1. Công đoạn 2–4 dùng nguồn tất định."* (`NFR-07`). |

###### 5.4.2.3.2 Xử lý trạng thái lỗi (`failed`, `U004` 5a, `NFR-08`)
- Khi LLM hết thời gian chờ (> 60s), lỗi 503, sai schema quá 2 lần thử lại hoặc phát hiện > 50 trích dẫn sau bước bóc tách: công đoạn 1 báo `× Lỗi`, công đoạn 2–4 báo `Dừng` (*"Không tạo báo cáo dở dang"*), hiển thị khung cảnh báo đỏ kèm nút `Thử lại`, và thẻ cột phải xác nhận **`HẠN MỨC HÔM NAY: không đổi sau lượt lỗi`** (`quota_deducted = FALSE`, hoàn `-1` trên Redis `user:quota:{user_id}:{date}`).

---

##### 5.4.2.4 Màn hình S09 – Lịch sử kiểm tra

![S09 – Lịch sử kiểm tra](../PA02/PA02_Nhom04/Final/media/S09.png)

| Thuộc tính | Chi tiết |
|---|---|
| **Mã & Tên màn hình** | `S09` – Lịch sử kiểm tra |
| **Vai trò truy cập** | Sinh viên (`STK-02`), Giảng viên (`STK-03`) *(chỉ thấy lượt của mình)* |
| **Use Case & Yêu cầu** | `U008`; `FR-12`, `QĐ8`, `NFR-03`, `NFR-05`, `GĐ-03` |
| **API liên kết (Mục 3.4)** | `GET /api/v1/checks` (danh sách phân trang), `GET /api/v1/checks/{id}` (mở báo cáo), `DELETE /api/v1/checks/{id}` (xóa vĩnh viễn) |
| **Điểm vào / Điểm ra** | Vào từ sidebar `Lịch sử kiểm tra` hoặc breadcrumb ở `S06`/`S18`. Ra sang `S06`/`S18` hoặc `S04`. |
| **Ảnh tham chiếu PA02** | `PA/PA02/PA02_Nhom04/Final/media/S09.png` (Hình 5.10 PA02) |

###### 5.4.2.4.1 Bố cục và thành phần giao diện

| STT | Vùng / Thành phần | Loại control | Ràng buộc dữ liệu & Hành vi hiển thị |
|---|---|---|---|
| 1 | **Thanh tìm kiếm & lọc** | Search + Dropdown | Tìm theo tên tệp/mã lượt (`VC-2026-...`), lọc chế độ (`Mọi chế độ`, `Thông thường`, `Học thuật nghiêm ngặt`). |
| 2 | **Biểu ngữ chính sách 30 ngày (`GĐ-03`)** | Info Banner | *"Tệp tải lên tự động xoá sau 30 ngày; bạn có thể xoá ngay. Báo cáo vẫn xem được sau khi tệp bị xoá."* |
| 3 | **Bảng danh sách lịch sử** | Data Table (Phân trang) | Sắp xếp `created_at DESC`, phản hồi ≤ 3s (`NFR-03`). 6 cột: (1) Thời điểm + `check_code`, (2) Tên tệp/đoạn đầu (bấm mở `S06`/`S18`), (3) Chế độ rủi ro, (4) Số mục 3 nhãn (`✓`, `?`, `!`), (5) Trạng thái tệp tải lên — **phân biệt rõ theo `GĐ-03`**: `2 tệp · tự xoá sau N ngày` (khi `files_purged_at IS NULL`) vs `Tệp đã tự xoá sau 30 ngày · còn báo cáo` (khi `files_purged_at IS NOT NULL`), (6) Nút `Mở báo cáo` và nút đỏ `Xoá`. |
| 4 | **Hộp thoại xác nhận xóa vĩnh viễn (`U008`)** | Confirmation Modal | Cảnh báo thao tác này **xóa hẳn (HARD DELETE) cả báo cáo lẫn mọi tệp đã tải lên** (khác với tự xóa tệp sau 30 ngày của `GĐ-03`), yêu cầu tích checkbox `Tôi hiểu dữ liệu sẽ không thể khôi phục` trước khi bật nút đỏ `Xoá vĩnh viễn` gọi `DELETE /api/v1/checks/{id}`. |

###### 5.4.2.4.2 Trạng thái biên & bảo mật (`U008` 2a, 4a/8a, `NFR-05`)
- Danh sách trống hiển thị lời mời kèm nút dẫn về `S04`.
- Truy cập/xóa trái quyền `check_id` của người dùng khác bị chặn ở server (`HTTP 403`/`404`) và ghi vào `security_access_logs` (`E15`).

---

##### 5.4.2.5 Màn hình S10 – Kiểm tra hàng loạt

![S10 – Kiểm tra hàng loạt](../PA02/PA02_Nhom04/Final/media/S10.png)

| Thuộc tính | Chi tiết |
|---|---|
| **Mã & Tên màn hình** | `S10` – Kiểm tra hàng loạt |
| **Vai trò truy cập** | **Chỉ Giảng viên (`lecturer`)** *(vai khác gọi `POST/GET /api/v1/batches` bị chặn `HTTP 403` → chuyển `S17` và ghi `security_access_logs`)* |
| **Use Case & Yêu cầu** | `U009`; `FR-13`, `FR-16`, `QĐ2`, `QĐ3`, `NFR-03`, `NFR-05`, `NFR-08`, `GĐ-01`, `GĐ-06`, `GĐ-10` |
| **API liên kết (Mục 3.4)** | `POST /api/v1/batches`, `GET /api/v1/batches`, `GET /api/v1/batches/{id}` (Polling 1,5s cho tiến độ & bảng tổng hợp) |
| **Điểm vào / Điểm ra** | Giảng viên chọn `Kiểm tra hàng loạt` trên sidebar. Mở `S06`/`S18` hoặc `S08` (PDF) cho từng tệp con. |
| **Ảnh tham chiếu PA02** | `PA/PA02/PA02_Nhom04/Final/media/S10.png` (Hình 5.11 PA02) |

###### 5.4.2.5.1 Bố cục và thành phần giao diện

| STT | Vùng / Thành phần | Loại control | Ràng buộc dữ liệu & Hành vi hiển thị |
|---|---|---|---|
| 1 | **Tiêu đề & Thẻ hạn mức đợt** | Header + Quota Badge | *"Chỉ dành cho giảng viên. Tối đa 30 tệp PDF/DOCX mỗi đợt (`QĐ3`, `GĐ-10`); mỗi tệp tuân theo giới hạn 10 MB, 10.000 từ, 50 trích dẫn."* Hiển thị `Còn X/Y lượt hôm nay · đợt này dùng N lượt`. |
| 2 | **Cột trái – Thiết lập đợt** | Form Panel | Vùng chọn nhiều tệp (`N / 30 tệp đã chọn`, chỉ nhận `.pdf`, `.docx` theo `GĐ-10`), dropdown `Chế độ rủi ro`, vùng `Tài liệu nguồn dùng chung` (tùy chọn), khối xác nhận gửi LLM + Checkbox, nút `Bắt đầu kiểm tra hàng loạt` gọi `POST /api/v1/batches`. |
| 3 | **Cột phải (Trên) – Tiến độ đợt** | Batch Progress Bar | `Đã xong K / N tệp (A hoàn tất · B lỗi · C đang xử lý · D chờ)` cập nhật mỗi **1,5 giây** (`GĐ-01`) qua `GET /api/v1/batches/{id}`. |
| 4 | **Cột phải (Dưới) – Bảng Tổng hợp theo tệp** | Summary Data Table | Cột: **Tệp**, **Trạng thái** (`✓ Hoàn tất`, `Đang xử lý`, `Chờ`, hoặc `× Lỗi` kèm lý do cụ thể như PDF có mật khẩu / vượt 10.000 từ), **Số mục theo nhãn** (`✓`, `?`, `!`), **Thao tác** (`Xem báo cáo` → `S06`/`S18`, `Xuất PDF` → `S08`, hoặc `Thử lại`). |
| 5 | **Ghi chú xử lý nền** | Info Banner | *"Bạn có thể đóng trình duyệt; mở lại vẫn thấy tiến độ và kết quả. Mỗi tệp trừ 1 lượt (`GĐ-10`); tệp lỗi không bị trừ hạn mức (`NFR-08`)."* |

###### 5.4.2.5.2 Trạng thái biên & cô lập lỗi (`U009` 1a, 4a, 5a, 6a)
- Chọn `> 30` tệp (`31/30`) hoặc hạn mức còn lại `<` số tệp đã chọn → từ chối ngay từ đầu, **0 gọi LLM, 0 trừ hạn mức**.
- Lỗi 1 tệp cục bộ (PDF hỏng, PDF có mật khẩu, PDF scan, vượt 10.000 từ, hoặc lỗi LLM) chỉ đánh dấu `× Lỗi` cho đúng tệp đó và hoàn 1 lượt hạn mức; các tệp hợp lệ còn lại chạy trên queue `batch_check` vẫn hoàn tất bình thường.

---


#### 5.4.3 Đặc tả màn hình: báo cáo, kiểm duyệt và quản trị

##### 5.4.3.1 Màn hình S06 – Báo cáo kết quả

![S06 – Báo cáo kết quả](../PA02/PA02_Nhom04/Final/media/S06.png)
- **Vai trò:** Sinh viên, Giảng viên (chủ sở hữu lượt kiểm tra; kiểm tra quyền phía server theo `NFR-05`).
- **Use case & Yêu cầu:** `U006`; `FR-05`–`FR-09`, `QĐ4`–`QĐ7`, `BM2`, `NFR-06`.
- **Bố cục tổng thể (theo `BM2`):**
  1. **Thanh tiêu đề & Thông tin chung (Header):** Hiển thị Mã lượt kiểm tra (`Check ID`, ví dụ `VC-2026-00042`), tên tài liệu/tiêu đề lượt, thời điểm hoàn tất (`dd/mm/yyyy hh:mm:ss`), chế độ rủi ro (`Thông thường`), tên tài liệu nguồn đối chiếu (hoặc *"Không cung cấp"*), cùng nút **"Xuất PDF"** (mở `S08`).
  2. **Khối tóm tắt chỉ số (Summary Bar):** 4 thẻ thống kê: Tổng số mục (`N`), số lượng & % *Đã xác minh* (xanh lá), *Chưa xác minh được* (vàng/cam), *Mâu thuẫn với nguồn* (đỏ). Đảm bảo `Tổng = Đã xác minh + Chưa xác minh được + Mâu thuẫn với nguồn`.
  3. **Bố cục 2 cột đồng bộ:**
     - **Cột trái – Văn bản gốc tô màu:** Hiển thị văn bản gốc với các đoạn trích dẫn/câu trích/nhận định được tô màu nền theo nhãn; nhấp chuột vào đoạn tô màu sẽ cuộn và làm nổi bật đúng thẻ chi tiết ở cột phải.
     - **Cột phải – Danh mục chi tiết từng mục:** Xếp mặc định theo mức độ cảnh báo (nhãn *Mâu thuẫn với nguồn* và *Chưa xác minh được* ưu tiên dễ thấy, **tuyệt đối không ẩn mục nào** theo `QĐ7`).

- **Đặc tả thành phần giao diện:**

| Thành phần | Loại điều khiển | Dữ liệu & Hành vi | Ràng buộc |
|---|---|---|---|
| Thông tin lượt & Siêu dữ liệu truy vết | Text / Badge | Hiển thị Check ID, thời điểm, chế độ, phiên bản mô hình LLM, phiên bản prompt (`NFR-06`). | Chỉ chủ sở hữu lượt hoặc Moderator khi thẩm định mới xem được (`NFR-05`). |
| Bộ lọc nhanh theo nhãn | Filter Pills | Lọc tạm thời trên giao diện (*Tất cả*, *Mâu thuẫn với nguồn*, *Chưa xác minh được*, *Đã xác minh*); mặc định chọn *Tất cả*. | Không được lưu trạng thái ẩn mục khi xuất PDF (`QĐ7`). |
| Thẻ chi tiết mục (`ResultItem`) | Card | Gồm: STT & vị trí ký tự, phân loại (`Trích dẫn` / `Câu trích` / `Nhận định`), nội dung trích xuất, nhãn 3 trạng thái, lớp kiểm chứng (`Lớp 1`/`2`/`3`), mã lý do + giải thích tiếng Việt. | Nếu là Lớp 1 sai trường: hiện giá trị sai & giá trị đúng. Nếu là Lớp 2 khớp < 100%: tô sáng từ bị sửa (`QĐ6`). Nếu là Lớp 3: tối đa 5 gợi ý kèm ghi chú *"chỉ để tự tham khảo, không phải bằng chứng"* (`QĐ5`). |
| Liên kết nguồn | Hyperlink (`target="_blank"`) | Mở trực tiếp URL/DOI trên CrossRef, Semantic Scholar hoặc OpenAlex; hoặc vị trí trang/đoạn trong tài liệu nguồn. | 100% mục *Đã xác minh* ở Lớp 1 phải có link mở được (`NFR-06`). |
| Nút **"Báo kết quả sai"** | Button | Mở hộp thoại modal `S07` cho mục tương ứng. | Nếu mục này người dùng đã gửi báo lỗi trước đó, nút đổi thành trạng thái vô hiệu hóa **"Đã gửi, chờ duyệt"** (`U010` 1a). |
| Nút **"Xuất PDF"** | Primary Button | Gọi API tạo/xem trước PDF (`S08`). | Ghi nhận đủ 100% mục khớp màn hình. |

- **Các trạng thái màn hình:**
  - *Bình thường:* Hiển thị đầy đủ 3 nhóm nhãn.
  - *Lỗi truy cập / Không tồn tại (`U006` 2a):* Trả về HTTP 403/404, ghi nhật ký truy cập bị từ chối (`NFR-05`), không hiển thị dữ liệu.

---

##### 5.4.3.2 Màn hình S07 – Hộp thoại Báo kết quả sai

![S07 – Hộp thoại Báo kết quả sai](../PA02/PA02_Nhom04/Final/media/S07.png)
- **Vai trò:** Sinh viên, Giảng viên (chủ sở hữu báo cáo).
- **Use case & Yêu cầu:** `U010`; `FR-14`, `QĐ10`.
- **Bố cục:** Hộp thoại Modal hiển thị đè lên `S06` hoặc `S18`.

| Thành phần | Loại điều khiển | Dữ liệu & Hành vi | Ràng buộc |
|---|---|---|---|
| Thông tin mục đang báo lỗi | Read-only Box | Hiển thị trích đoạn nội dung, nhãn hiện tại và mã lý do hệ thống đã gán. | Không cho chỉnh sửa. |
| **Phân loại lỗi** | Radio / Select (Bắt buộc) | 3 giá trị: `Nhãn sai`, `Nguồn đối chiếu sai`, `Khác`. | Bắt buộc chọn 1 giá trị (`U010` 4a). |
| **Ghi chú giải trình** | Textarea (Bắt buộc) | Mô tả lý do vì sao kết quả hệ thống bị sai. | Tối thiểu 10 ký tự, tối đa 1.000 ký tự. |
| **Bằng chứng xác thực** | URL Input / File Upload | Dán liên kết DOI/thư viện/NXB hoặc tải ảnh chụp trang bản quyền. | Nếu nhập URL phải đúng định dạng `http(s)://...` (`U010` 4a). |
| Nút **"Gửi báo lỗi"** | Primary Button | Lưu phiếu ở trạng thái *Chờ duyệt* (`QĐ10`), đóng modal, cập nhật nút trên mục thành *"Đã gửi, chờ duyệt"*. | **Không làm thay đổi nhãn kết quả gốc** ngay lập tức (`QĐ10`). |
| Nút **"Hủy"** | Secondary Button | Đóng modal, không lưu dữ liệu (`U010` 3a). | — |

---

##### 5.4.3.3 Màn hình S08 – Xem trước bản PDF

![S08 – Xem trước bản PDF](../PA02/PA02_Nhom04/Final/media/S08.png)
- **Vai trò:** Sinh viên, Giảng viên (chủ sở hữu lượt kiểm tra).
- **Use case & Yêu cầu:** `U007`; `FR-11`, `QĐ7`, `BM2`, **GĐ-02** (xác thực PDF bằng mã lượt, mã băm, QR).
- **Bố cục:** Khung xem trước tài liệu PDF (A4) kèm thanh công cụ phía trên (nút **"Tải tệp PDF"**, nút **"Đóng"**).
- **Nội dung trang PDF (theo `BM2` + `GĐ-02`):**
  1. **Phần đầu trang (Header & Xác thực):** Logo VeriCite, tiêu đề *"Báo cáo kết quả kiểm tra trích dẫn"*, Mã lượt (`Check ID`), thời điểm kiểm tra, người thực hiện, tên tài liệu, chế độ rủi ro (*Thông thường* hoặc *Học thuật nghiêm ngặt*).
  2. **Khối xác thực toàn vẹn (`GĐ-02`):** Mã QR Code dẫn tới URL xác thực báo cáo trên VeriCite + Mã băm SHA-256 rút gọn + Dấu thời gian xuất bản.
  3. **Khối tóm tắt:** Tổng số mục và phân bố số lượng/% theo 3 nhãn (khớp 100% với `S06`/`S18`).
  4. **Danh mục chi tiết toàn bộ các mục:** Hiển thị **100% các mục** (không ẩn mục nào theo `QĐ7`). Nếu xuất từ chế độ *Học thuật nghiêm ngặt* (`S18`), các mục khác *Đã xác minh* được đưa lên đầu mục *"Danh sách cần xử lý khẩn cấp"*.
  5. **Định dạng & Liên kết:** Phông `Be Vietnam Pro` hiển thị chuẩn tiếng Việt có dấu; các liên kết URL/DOI trong PDF bấm mở được trực tiếp (`FR-11`).
- **Trạng thái lỗi (`U007` 3b):** Nếu quá trình sinh PDF phía server (WeasyPrint theo `GĐ-12`) thất bại, hiển thị thông báo lỗi và nút *"Thử lại"*; dữ liệu báo cáo trên màn hình `S06` không bị ảnh hưởng.

---

##### 5.4.3.4 Màn hình S11 – Báo cáo trên điện thoại (360 px)

![S11 – Báo cáo trên điện thoại (360 px)](../PA02/PA02_Nhom04/Final/media/S11.png)
- **Vai trò:** Sinh viên, Giảng viên.
- **Use case & Yêu cầu:** `U006`; `FR-09`, `NFR-09` (hiển thị tốt từ chiều rộng `360 px`).
- **Đặc điểm thiết kế thích ứng (Responsive):**
  - Thanh điều hướng thu gọn thành menu hamburger; tiêu đề lượt kiểm tra và nút **"Xuất PDF"** xếp gọn không bị cắt chữ.
  - Khối tóm tắt 4 thẻ số liệu chuyển thành lưới `2×2`.
  - Hai cột của `S06` chuyển thành dạng **tab chuyển đổi hoặc xếp dọc**: Tab *"Văn bản tô màu"* và Tab *"Danh sách mục (N)"* để người dùng cuộn dọc thoải mái trên chiều rộng `360 px` mà không bị thanh cuộn ngang.
  - Mọi nhãn vẫn giữ đủ 3 yếu tố: màu + chữ + biểu tượng; nút *"Báo kết quả sai"* và liên kết nguồn có kích thước vùng chạm tối thiểu `44×44 px`.

---

##### 5.4.3.5 Màn hình S18 – Báo cáo chế độ Học thuật nghiêm ngặt

![S18 – Báo cáo chế độ Học thuật nghiêm ngặt](../PA02/PA02_Nhom04/Final/media/S18.png)
- **Vai trò:** Sinh viên, Giảng viên.
- **Use case & Yêu cầu:** `U006 (4a)`, `U007`; `FR-10`, `QĐ6`, `QĐ7`.
- **Điểm khác biệt so với `S06`:**
  - Huy hiệu chế độ ở Header hiển thị nổi bật: **`Học thuật nghiêm ngặt (Ngưỡng khớp 95%)`**.
  - Những câu trích có độ tương đồng từ `90%` đến `< 95%` (ví dụ `92%`) bị chuyển từ *Đã xác minh* sang nhãn ***Mâu thuẫn với nguồn*** kèm tô sáng từ khác biệt (`QĐ6`, `QĐ7`).
  - Danh sách chi tiết ở cột phải chia làm 2 nhóm rõ rệt:
    1. **Nhóm ưu tiên trên đầu:** *"Cần xử lý khẩn cấp (K)"* — gom toàn bộ mục *Mâu thuẫn với nguồn* và *Chưa xác minh được* lên đầu.
    2. **Nhóm bên dưới:** *"Đã xác minh (M)"* — vẫn hiển thị đầy đủ (`K + M = N`, **không ẩn mục nào** theo `QĐ7`).

---

##### 5.4.3.6 Màn hình S12 – Hàng chờ duyệt báo lỗi

![S12 – Hàng chờ duyệt báo lỗi](../PA02/PA02_Nhom04/Final/media/S12.png)
- **Vai trò:** Moderator (chỉ `Moderator` truy cập được; kiểm tra RBAC phía server theo `NFR-05`).
- **Use case & Yêu cầu:** `U011`; `FR-15`, `QĐ10`, **GĐ-11** (`feedbacks.locked_at` khóa 30 phút).
- **Bố cục 2 phần (Danh sách hàng chờ + Khung thẩm định chi tiết):**
  - **Danh sách hàng chờ (bên trái / phía trên):** Lọc theo trạng thái (`Chờ duyệt`, `Đang thẩm định`, `Đã đóng`), hiển thị mã phiếu, trích đoạn ngắn, loại lỗi, thời gian gửi, và nhãn trạng thái khóa (nếu Moderator khác đang mở trong vòng 30 phút theo `GĐ-11`).
  - **Khung thẩm định chi tiết (bên phải / phía dưới):**
    - Hiển thị trích dẫn/mục bị báo, loại lỗi, giải trình của người dùng, bằng chứng đính kèm, bản ghi nguồn mà hệ thống đã khớp, cùng siêu dữ liệu tái hiện (`phiên bản LLM`, `phiên bản prompt`, `thời điểm tra cứu` theo `NFR-06`).
    - Khi Moderator bấm mở một phiếu *Chờ duyệt*, hệ thống tự chuyển trạng thái sang *Đang thẩm định* và bắt đầu đếm ngược thời gian khóa **30 phút** (`GĐ-11`, hiển thị bộ đếm thời gian giữ phiếu).
    - **3 nút quyết định (khớp Bảng 4.22 PA02):**
      1. **"Chấp nhận – Xác nhận là trích dẫn bịa":** Thêm vào *Kho trích dẫn ma*, ghi Audit log, đóng phiếu, thông báo người báo.
      2. **"Chấp nhận – Xác nhận là trích dẫn thật":** Gỡ khỏi *Kho trích dẫn ma* (nếu có), thêm vào *Danh sách trích dẫn thật đã xác nhận* (bắt buộc có trường liên kết/bằng chứng xác thực theo `U011` 5c), ghi Audit log, đóng phiếu.
      3. **"Từ chối báo lỗi":** Bắt buộc nhập lý do từ chối bằng tiếng Việt (`U011` 5a), không đổi kho tri thức, ghi Audit log, thông báo người báo.
    - Nút phụ **"Hoãn lại để kiểm tra thêm"**: Giải phóng khóa (`locked_at = NULL`), trả phiếu về trạng thái *Chờ duyệt*.

---

##### 5.4.3.7 Màn hình S13 – Quản lý kho trích dẫn ma và danh sách trích dẫn thật

![S13 – Quản lý kho trích dẫn ma và danh sách trích dẫn thật](../PA02/PA02_Nhom04/Final/media/S13.png)
- **Vai trò:** Moderator (`NFR-05`).
- **Use case & Yêu cầu:** `U012`; `FR-15`, `QĐ10`, `NFR-11`.
- **Bố cục:**
  - **2 Tab chuyển đổi:** Tab 1: *Kho trích dẫn ma* | Tab 2: *Danh sách trích dẫn thật đã xác nhận*.
  - **Thanh công cụ:** Ô tìm kiếm theo tiêu đề, tác giả, DOI hoặc dấu vân tay trích dẫn; nút **"Thêm mục mới"** (tùy chọn bổ sung trực tiếp có Audit log).
  - **Bảng dữ liệu:** Cột Thông tin mô tả trích dẫn (tác giả, năm, tiêu đề, nơi đăng, DOI), Mã vân tay (Fingerprint hash), Người thêm, Ngày thêm, **Bằng chứng xác thực** (bắt buộc ở Tab 2), và cột Thao tác (*Xem*, *Sửa*, *Chuyển kho*, *Gỡ bỏ*).
  - **Quy tắc ràng buộc (`U012`):**
    - Mọi thao tác Sửa, Chuyển kho (ví dụ chuyển từ Kho ma sang Danh sách thật), hoặc Gỡ bỏ đều mở hộp thoại bắt buộc nhập **Lý do** (`U012` 5b) và kiểm tra trùng lặp dấu vân tay (`U012` 5a).
    - Khi thêm/sửa/chuyển sang *Danh sách trích dẫn thật*, bắt buộc có trường **Bằng chứng** (`U012` 4a, 4b).
    - Khối/Tab phụ **"Nhật ký thay đổi (Audit log)"** hiển thị đầy đủ: Người thực hiện, Thời điểm, Hành động, Bản ghi bị tác động, Lý do.

---

##### 5.4.3.8 Màn hình S14 – Quản lý người dùng và phân vai

![S14 – Quản lý người dùng và phân vai](../PA02/PA02_Nhom04/Final/media/S14.png)
- **Vai trò:** Quản trị viên (`Admin`; `NFR-04`, `NFR-05`).
- **Use case & Yêu cầu:** `U013`; `FR-01`, `FR-16`.
- **Bố cục:**
  - **Thanh tìm kiếm & Lọc:** Tìm theo email/họ tên; lọc theo vai trò (`Sinh viên`, `Giảng viên`, `Moderator`, `Quản trị viên`) và trạng thái (`Chưa kích hoạt`, `Đang hoạt động`, `Bị khóa tạm thời`, `Bị khóa vĩnh viễn`).
  - **Bảng danh sách tài khoản:** Email, Họ tên, Vai trò hiện tại, Trạng thái, Ngày tạo, và nút thao tác.
  - **Khung/Modal chi tiết & thao tác tài khoản:**
    - Đổi vai trò (cấp/thu hồi vai `Giảng viên`, `Moderator`).
    - **Khóa tài khoản** (chuyển sang `Bị khóa vĩnh viễn`, lập tức hủy mọi phiên JWT đang hoạt động theo `U013` 8b) hoặc **Mở khóa tài khoản**.
    - **Xóa vĩnh viễn** (chỉ khả dụng với tài khoản đang bị khóa do vi phạm theo `U013`).
    - **Ràng buộc an toàn (`U013` 5a):** Vô hiệu hóa / từ chối thao tác tự khóa, tự thu hồi vai hoặc tự xóa chính tài khoản Quản trị viên đang đăng nhập; mọi thay đổi đều có hộp thoại xác nhận.

---

##### 5.4.3.9 Màn hình S15 – Quản lý hạn mức

![S15 – Quản lý hạn mức](../PA02/PA02_Nhom04/Final/media/S15.png)
- **Vai trò:** Quản trị viên (`NFR-05`).
- **Use case & Yêu cầu:** `U014`; `FR-16`, `QĐ1`–`QĐ3`, **GĐ-06** (hạn mức mặc định Giảng viên là 60 lượt/ngày; Moderator, Quản trị viên là 20 lượt/ngày).
- **Bố cục 2 khối:**
  1. **Hạn mức mặc định theo vai trò:** Bảng cấu hình cho từng vai trò (`Sinh viên`: mặc định `10` lượt/ngày, `50` trích dẫn/lượt; `Giảng viên`: mặc định `60` lượt/ngày; `Moderator`, `Quản trị viên`: mặc định `20` lượt/ngày theo **GĐ-06**, `50` trích dẫn/lượt; riêng Giảng viên có thêm hạn mức hàng loạt `30` tệp/đợt theo `QĐ3`). Cho phép chỉnh sửa và bấm **"Lưu"**.
  2. **Hạn mức riêng theo tài khoản cá biệt:** Ô tìm kiếm email người dùng, nút **"Thiết lập hạn mức riêng"** (nhập số lượt/ngày và số trích dẫn/lượt), danh sách các tài khoản đang có ngoại lệ và nút **"Khôi phục về mặc định theo vai"**.
- **Ràng buộc kiểm tra (`U014` 5a):** Chỉ chấp nhận số nguyên dương và không vượt trần tối đa của một lượt kiểm tra (`QĐ2`); thay đổi có hiệu lực ngay ở lượt kiểm tra kế tiếp; lượt lỗi hệ thống nội bộ không bị trừ hạn mức (`FR-16`).

---

##### 5.4.3.10 Màn hình S16 – Thống kê lượt kiểm tra và chi phí API

![S16 – Thống kê lượt kiểm tra và chi phí API](../PA02/PA02_Nhom04/Final/media/S16.png)
- **Vai trò:** Quản trị viên (`NFR-05`).
- **Use case & Yêu cầu:** `U015`; `FR-17`, `NFR-10`.
- **Bố cục Dashboard:**
  - **Bộ lọc thời gian:** Chọn nhanh *Hôm nay* (mặc định khi mở trang theo `U015`), *7 ngày qua*, *30 ngày qua*, hoặc *Khoảng ngày tùy chọn*.
  - **Banner cảnh báo ngân sách (Conditional Alert):** Khi chi phí ước tính tiêu thụ token LLM đạt hoặc vượt **80% ngân sách trần** (ví dụ `≥ $8,00 / $10,00` theo `NFR-10`), tự động hiển thị banner viền đỏ nổi bật ở đầu trang (`U015` 2a).
  - **Các thẻ KPI tổng quan:** Tổng số lượt kiểm tra, Tổng số token LLM đã dùng, Chi phí ước tính (USD / VNĐ) và % so với ngân sách trần, Tỷ lệ trúng bộ nhớ đệm Redis (cache hit rate).
  - **Biểu đồ & Bảng chi tiết:**
    - Biểu đồ phân bố số lượng mục theo 3 nhãn (*Đã xác minh*, *Chưa xác minh được*, *Mâu thuẫn với nguồn*).
    - Bảng tình trạng gọi CSDL học thuật mở (`CrossRef`, `Semantic Scholar`, `OpenAlex`): tổng số lượt gọi, tỷ lệ thành công (%), tỷ lệ lỗi / timeout (%).
  - **Trạng thái rỗng (`U015` 4a):** Nếu khoảng thời gian chọn không có lượt nào, hiển thị các chỉ số bằng `0` kèm thông báo *"Không có lượt kiểm tra trong khoảng thời gian này"*.

---


## 6 Các giả định thiết kế

### 6.1 Bảng tổng hợp 12 giả định

Bảng dưới đây ghi 12 giả định thiết kế và phương án đã chốt. Phân tích chi tiết ở Mục 6.3.

| Mã | Nội dung | Đề xuất (tóm tắt) | Mục bị ảnh hưởng | Kết quả chốt |
|---|---|---|---|---|
| GĐ-01 | Polling tiến độ 1,5 giây | Giữ polling 1,5 giây; 5 giây khi tab ẩn | 3.2, 3.4, S05, S10 | Đã chốt: giữ 1,5 giây; 5 giây khi tab ẩn |
| GĐ-02 | Xác thực PDF bằng mã lượt, mã băm, QR | Mã lượt, thời điểm, mã băm SHA-256 rút gọn và QR trỏ tới trang xác thực | 3.4, S08 | Đã chốt: giữ phương án đề xuất (mã lượt, thời điểm, mã băm rút gọn, QR) |
| GĐ-03 | Sau 30 ngày chỉ xóa tệp, giữ báo cáo | Xóa tệp và nội dung gốc; giữ báo cáo và mục kết quả | 4.1, 4.2.4 | Đã chốt: xóa tệp sau 30 ngày, giữ báo cáo |
| GĐ-04 | Bộ đệm CSDL học thuật giữ 7 ngày | TTL 7 ngày cho kết quả thành công; lỗi tạm không lưu; "không tìm thấy" lưu 24 giờ | 4.2.5 | Đã chốt: 7 ngày cho kết quả thành công; lỗi tạm không lưu; không tìm thấy lưu 24 giờ |
| GĐ-05 | Mã lý do dạng `L1-SAI-TRUONG` | Chuẩn hóa 13 mã theo `L{1,2,3}-TEN-LY-DO` | 4.2.6, BM2 | Đã chốt: 13 mã dạng `L{1,2,3}-TEN-LY-DO` |
| GĐ-06 | Hạn mức mặc định theo vai | Sinh viên 10 lượt/ngày; giảng viên, moderator, quản trị viên 20 lượt/ngày | 4.2.6, S15 | Đã chốt (điều chỉnh): SV 10; GV 60; Mod/Admin 20 lượt/ngày |
| GĐ-07 | Đăng ký bằng email đã có vẫn báo thành công | Thông báo đồng nhất; gửi thư cho chủ email; không tạo tài khoản trùng | S02, 3.4 | Đã chốt: thông báo đồng nhất; gửi thư cho chủ email; không tạo tài khoản trùng |
| GĐ-08 | Phiếu báo lỗi có thêm trường *Đề xuất* | Thêm trường *Đề xuất* tùy chọn | S07, bảng `feedbacks` | Đã chốt: bỏ trường *Đề xuất* khỏi phiên bản này |
| GĐ-09 | Xóa tài khoản là xóa hẳn, `SET NULL` | Xóa hẳn dữ liệu cá nhân; phiếu báo lỗi và nhật ký bỏ liên kết | 4.1, bảng `users`, S21 | Đã chốt: xóa hẳn; phiếu và nhật ký bỏ liên kết (`SET NULL`) |
| GĐ-10 | Mỗi tệp hàng loạt là một lượt; chỉ nhận PDF, DOCX | Mỗi tệp là một lượt con; chỉ PDF và DOCX | 2, `batches`, S10 | Đã chốt: mỗi tệp là một lượt; chỉ PDF, DOCX; giải quyết cùng GĐ-06 |
| GĐ-11 | Moderator mở phiếu thì khóa 30 phút | Khóa 30 phút khi mở thẩm định; tự giải phóng | S12, `feedbacks.locked_at` | Đã chốt: khóa 30 phút, tự giải phóng |
| GĐ-12 | WeasyPrint sinh PDF, SMTP gửi email | WeasyPrint cho PDF; SMTP cho thư kích hoạt và đặt lại mật khẩu | 3.1, 3.2 | Đã chốt: WeasyPrint cho PDF; SMTP cho thư kích hoạt và đặt lại mật khẩu |

### 6.2 Các quyết định có ảnh hưởng lớn

- **GĐ-06 và GĐ-10 (đã chốt).** Giữ GĐ-10: mỗi tệp hàng loạt là một lượt. Điều chỉnh GĐ-06: Giảng viên mặc định 60 lượt/ngày để một đợt 30 tệp chạy được trong một ngày, không phải xin ngoại lệ. Sinh viên 10 lượt/ngày; Moderator và Quản trị viên 20 lượt/ngày. Các TC liên quan trong PA04 (TC27, TC28, TC32) cần dùng giá trị 60.
- **Tên endpoint.** Đã thống nhất tiền tố `/api/v1/...` theo Mục 3.4; không dùng đường dẫn không có tiền tố phiên bản.

### 6.3 Phân tích phương án chi tiết

**Các giả định GĐ-07, GĐ-09, GĐ-12** được viết chi tiết ở các mục 5.4.1.1, 5.4.1.6 và 3.2 của tài liệu này.


Bảng dưới đây phân tích phương án cho các giả định GĐ-03 đến GĐ-06, đối chiếu với PA02 và PA04:

| Mã | Nội dung giả định | Phương án đề xuất | Lý do & Căn cứ từ PA02 | Mục bị ảnh hưởng nếu đổi |
|---|---|---|---|---|
| **GĐ-02** | Xác thực PDF bằng mã lượt, mã băm, QR | **Giữ nguyên phương án đề xuất:** Trên tệp PDF xuất ra (theo BM2), hiển thị ở đầu/cuối trang: (1) Mã lượt kiểm tra (`Check ID`, ví dụ `VC-2026-00042`), (2) Dấu thời gian xuất (`dd/mm/yyyy hh:mm:ss`), (3) Mã băm toàn vẹn (SHA-256 rút gọn của dữ liệu báo cáo) và (4) Mã QR trỏ tới đường dẫn xác thực công khai/nội bộ trên VeriCite để giảng viên đối chiếu bản PDF nộp kèm bài. | Đáp ứng `FR-11` (BM2 Phần 5 đã quy định có Check ID và mã QR xác thực), đồng thời giải quyết điểm mở ở `U007` và Mục 5.5 PA02 (*"cơ chế xác thực báo cáo PDF (mã kiểm tra, dấu thời gian, mã QR) sẽ được chốt ở giai đoạn thiết kế"*). Nếu không có mã băm + QR, sinh viên có thể chỉnh sửa thủ công tệp PDF sau khi xuất. | Mục 3.3, Màn hình **S08** |
| **GĐ-08** | Phiếu báo lỗi có thêm trường *Đề xuất* | **Không đưa vào phiên bản này:** bỏ trường *Đề xuất* khỏi `S07`, bảng `feedbacks` và API. Phiếu báo lỗi giữ loại lỗi, ghi chú giải trình và bằng chứng. | Giảm phạm vi thiết kế và không phải đồng bộ thêm với PA02 (`S07`, `U010`). Moderator vẫn đọc được ý kiến của người báo lỗi qua ghi chú giải trình. | Màn hình **S07**, bảng `feedbacks`, API `POST /check-items/{item_id}/feedbacks` |
| **GĐ-11** | Moderator mở phiếu thì khóa 30 phút | **Chấp nhận cơ chế khóa 30 phút:** Khi một Moderator mở chi tiết phiếu ở trạng thái *Chờ duyệt* (`S12`), hệ thống chuyển trạng thái sang *Đang thẩm định* và ghi `locked_at` (thời hạn khóa 30 phút) + `locked_by` (ID Moderator). Trong 30 phút này, Moderator khác thấy trạng thái đang được xử lý và không thể bấm duyệt cùng lúc. Hết 30 phút hoặc khi Moderator bấm *"Hoãn lại để kiểm tra thêm"*, khóa tự giải phóng về *Chờ duyệt*. | Khớp hoàn toàn với **Sơ đồ trạng thái Phiếu báo lỗi kết quả** (Mục 4.4.2 PA02, dòng 4–5 Bảng 4.22: *"Khóa tạm thời phiếu để tránh xung đột giữa nhiều Moderator"*). Thời gian 30 phút đủ để kiểm tra chéo nguồn thư tịch mà không làm treo phiếu vĩnh viễn nếu Moderator đóng trình duyệt đột ngột. | Màn hình **S12**, cột `feedbacks.locked_at` |

---


Phân tích phương án cho 4 giả định `GĐ-03` đến `GĐ-06`, đối chiếu với tài liệu phân tích yêu cầu PA02:

| Mã | Nội dung giả định | Phương án đề xuất | Phân tích, Lý do & Điểm cần đồng bộ PA02 / PA04 | Mục bị ảnh hưởng nếu đổi |
|---|---|---|---|---|
| **GĐ-03** | Sau 30 ngày chỉ xóa tệp, giữ báo cáo | **Chấp nhận phương án: Sau 30 ngày tự động xóa vĩnh viễn tệp tải lên (`uploaded_files` + `checks.raw_text_snapshot`), GIỮ LẠI bản ghi báo cáo siêu dữ liệu (`checks` + `check_items`) kèm cột `checks.files_purged_at`. Chỉ khi người dùng chủ động bấm "Xóa lượt" (`U008`) mới xóa hẳn cả báo cáo lẫn tệp.** | **Căn cứ:** `FR-12` (PA02 dòng 231) đã viết rõ: *"các tệp văn bản và tài liệu nguồn tải lên sẽ được tiến trình nền tự động xóa vĩnh viễn sau 30 ngày (chỉ giữ lại dữ liệu siêu dữ liệu báo cáo), hoặc xóa ngay lập tức khi người dùng xóa lượt kiểm tra"*. Giữ báo cáo giúp sinh viên/giảng viên vẫn đối chiếu được `Check ID`, mã QR (`GĐ-02`) và thống kê lịch sử mà không lưu giữ tài liệu gốc nhạy cảm (`QĐ8`).<br>**Điểm cần đồng bộ PA02:** Trong Sơ đồ trạng thái *Lượt kiểm tra* (Bảng 4.21 PA02, dòng 15), điều kiện chuyển sang `Đã xóa` đang gộp chung *"Người dùng bấm Xóa lượt HOẶC thời gian lưu tệp đạt 30 ngày"*. Cần tách rõ trong PA02: đạt 30 ngày chỉ thực hiện chuyển tự thân (self-transition) trên trạng thái `Đã lưu trữ` (xóa tệp, ghi `files_purged_at`), chỉ khi người dùng bấm xóa mới chuyển `Đã lưu trữ` → `Đã xóa`. | Mục 4.1, 4.2.4; đồng bộ `FR-12` và Bảng 4.21 PA02 |
| **GĐ-04** | Bộ đệm CSDL học thuật giữ 7 ngày | **Chấp nhận TTL = 7 ngày (`604.800` giây) cho phản hồi tra cứu thành công từ CrossRef, Semantic Scholar, OpenAlex trên Redis; riêng lỗi tạm thời (429/503/Timeout) KHÔNG lưu đệm; riêng kết quả "không tìm thấy" lưu đệm ngắn 24 giờ (`86.400` giây).** | **Căn cứ:** Siêu dữ liệu thư tịch của bài báo đã xuất bản (tác giả, năm, tiêu đề, DOI) hầu như bất biến, nên giữ 7 ngày hoàn toàn an toàn, giảm > 70% lưu lượng gọi CSDL ngoài khi cả lớp nộp bài cùng chủ đề, tránh chạm rate limit và đạt chỉ tiêu `NFR-10` (*kiểm lại lần 2 phát sinh 0 lệnh gọi CSDL ngoài*). Lưu ngắn 24h cho kết quả "không tìm thấy" để bài báo vừa xuất bản hôm nay sớm được nhận diện ở ngày mai mà vẫn chống lặp truy vấn cho trích dẫn bịa. | Mục 4.2.5 (Redis) |
| **GĐ-05** | Mã lý do dạng `L1-SAI-TRUONG` | **Chấp nhận chuẩn hóa toàn bộ danh mục 13 mã lý do theo cấu trúc `L{1\|2\|3}-{TEN-LY-DO-KHONG-DAU}` (lưu trong bảng `reason_codes`), thay thế các mã ví dụ cũ `C01`, `C04`, `Q02`, `N01` trong `BM2` của PA02.** | **Căn cứ:** Bản prototype `S06` và Bảng 5.4 PA02 đã dùng mã `L1-KHONG-TRA-CUU` rất trực quan (nhìn mã biết ngay lớp kiểm chứng `L1`/`L2`/`L3` và nguyên nhân tiếng Việt không dấu). Bảng `reason_codes` giữ thêm cột `legacy_bm2_code` để truy vết 1-1 với `BM2` PA02, đồng thời kiến nghị cập nhật dòng ví dụ trong Bảng 3.6 (`BM2`) PA02 cho đồng nhất. | Mục 4.2.6; đồng bộ `BM2` (Bảng 3.6) PA02 |
| **GĐ-06** | Hạn mức Giảng viên, Moderator, Quản trị viên | **Đã chốt (điều chỉnh):** Sinh viên `10` lượt/ngày; **Giảng viên `60` lượt/ngày**; Moderator và Quản trị viên `20` lượt/ngày. Lý do: giữ GĐ-10 (1 tệp = 1 lượt), và một đợt 30 tệp phải chạy được trong ngày. | Phương án giữ 20 lượt và cấp ngoại lệ bị loại vì mỗi lần chấm lớp phải xin quyền. Mục 4.2.6, màn hình `S15`; `TC27`, `TC32` của PA04 cần dùng 60. | Mục 4.2.6, màn hình `S15`, bảng `role_quotas` |

---


##### 6.3.1 Giả định GĐ-01: Cơ chế cập nhật tiến độ bằng Polling chu kỳ 1,5 giây

- **So sánh kỹ thuật:**

| Tiêu chí | Phương án A: HTTP Polling 1,5 giây *(Đề xuất chốt)* | Phương án B: SSE | Phương án C: WebSocket |
|---|---|---|---|
| **Độ phức tạp cài đặt** | **Thấp nhất:** Dùng ngay `GET /api/v1/checks/{id}/status` và `GET /api/v1/batches/{id}` đọc trực tiếp Redis `check:progress:{id}` (Mục 4.2.5). | Trung bình (cần Redis Pub/Sub + tắt Nginx buffering). | Cao (thừa công năng 2 chiều, tốn RAM giữ socket). |
| **Hiệu năng trên VPS 2 vCPU / 4 GB RAM (`NFR-03`)** | **Tốt:** 30 người dùng đồng thời = tối đa `20 req/s` đọc Redis (< 1 KB JSON), CPU < 5%, không chạm PostgreSQL. | Dễ đứt kết nối qua proxy/mạng di động. | Tốn tài nguyên quản lý connection. |
| **Khôi phục khi đóng tab / rớt mạng (`U009` 5a)** | **Tự nhiên 100%**, không cần viết thêm logic reconnect. | Cần tự xử lý `Last-Event-ID`. | Cần tự xử lý reconnect + resync. |

- **Chốt `GĐ-01`:** **GIỮ NGUYÊN Polling 1,5 giây** (dừng ngay khi đạt `completed`/`archived`/`failed`; giảm nhịp xuống 5 giây khi tab ẩn qua `Page Visibility API`). Đồng bộ với **Mục 3.2, Mục 3.4, Mục 4.2.5 (`check:progress:{id}`), Màn `S05`, Màn `S10`**.

##### 6.3.2 Giả định GĐ-10: Mỗi tệp hàng loạt là một lượt; đợt chỉ nhận PDF, DOCX

- **Phân tích đồng bộ với `GĐ-06` và `PA02`:**
  1. **Mỗi tệp hàng loạt = 1 `Lượt kiểm tra` con (`checks.batch_id`):** Hoàn toàn khớp bảng `batches` & `checks` (Mục 4), khớp `TC27` và tái sử dụng 100% luồng xem báo cáo (`S06`) + xuất PDF (`S08`).
  2. **Chỉ nhận định dạng `PDF, DOCX` cho đợt hàng loạt:** Khớp đúng `FR-13` (PA02) và `POST /api/v1/batches` (Mục 3.4). *(Cần đồng bộ nhỏ ở `U009` bước 2 bỏ `.txt` và đổi mẫu `Nhom03_Hoang-Van-E.txt` → `.docx` khi cập nhật PA02).*
  3. **Kết quả chốt:** Chọn phương án B, nâng mặc định Giảng viên lên 60 lượt/ngày (đủ 2 đợt 30 tệp mỗi ngày). Phương án A (giữ 20 lượt và cấp ngoại lệ) bị loại vì giảng viên phải xin ngoại lệ mỗi lần chấm.
- **Mục bị ảnh hưởng:** PA03 (Mục 2 `E06`/`E07`, Mục 4 `batches`/`checks`/`role_quotas`, Màn `S10`, `GĐ-06`), PA04 (`TC27`, `TC28`, `TC32`, Phụ lục B), PA02 (`U009`).

---

---

## Phụ lục A. Ma trận truy vết use case → màn hình → API → bảng dữ liệu

Mỗi use case U001–U018 có ít nhất một màn hình và một API. Số mục trong cột "Mục thiết kế" trỏ tới phần của tài liệu này.

| Use case | Tên | Màn hình | API chính (`/api/v1`) | Bảng dữ liệu | Mục thiết kế |
|---|---|---|---|---|---|
| U001 | Đăng ký tài khoản | S02 | `POST /auth/register` | `users`, `email_tokens` | 5.4.1.1, 3.4 |
| U002 | Đăng nhập / đăng xuất | S03 | `POST /auth/login`, `/auth/refresh`, `/auth/logout`; `GET /users/me` | `users`, `user_sessions` | 5.4.1.2, 3.4 |
| U003 | Kiểm tra dùng thử cho khách | S01 | `GET /guest/quota`, `POST /guest/checks` | Redis `guest:quota:*` (không lưu lịch sử) | 5.4.2, 3.4 |
| U004 | Kiểm tra mới | S04, S05 | `POST /checks`; `GET /checks/{id}/status`; `GET /checks/{id}` | `checks`, `check_items`, `uploaded_files`, `known_citations` | 5.4.2, 3.4, 4.2 |
| U005 | Tải tài liệu nguồn | S04 | `POST /checks` (multipart) | `uploaded_files` | 5.4.2, 4.2.4 |
| U006 | Xem báo cáo kết quả | S06, S11, S18 | `GET /checks/{id}` | `checks`, `check_items` | 5.4.3, 3.4 |
| U007 | Xuất báo cáo PDF | S08 | `GET /checks/{id}/pdf`; `GET /reports/{check_code}/verify` | `checks` | 5.4.3, 3.4 |
| U008 | Lịch sử kiểm tra | S09 | `GET /checks`; `DELETE /checks/{id}` | `checks`, `check_items` | 5.4.2, 3.4 |
| U009 | Kiểm tra hàng loạt | S10, S17 | `POST /batches`; `GET /batches`; `GET /batches/{id}` | `batches`, `checks` | 5.4.2, 5.4.1.3, 3.4 |
| U010 | Báo lỗi kết quả | S07 | `POST /check-items/{item_id}/feedbacks`; `GET /feedbacks/mine` | `feedbacks` | 5.4.3, 3.4 |
| U011 | Duyệt báo lỗi | S12 | `GET /moderation/feedbacks`; `POST .../claim`, `.../release`, `.../decide` | `feedbacks`, `audit_logs` | 5.4.3, 3.4 |
| U012 | Quản lý kho trích dẫn ma | S13 | `GET`, `POST`, `PATCH`, `DELETE /moderation/citations`; `GET /moderation/audit-logs` | `known_citations`, `audit_logs` | 5.4.3, 3.4 |
| U013 | Quản lý người dùng và phân vai | S14 | `GET /admin/users`; `PATCH`, `DELETE /admin/users/{id}` | `users`, `user_sessions` | 5.4.3, 3.4 |
| U014 | Quản lý hạn mức | S15 | `GET`, `PUT /admin/quotas/roles`; `GET`, `PUT`, `DELETE /admin/quotas/users/{user_id}` | `role_quotas`, `user_quota_overrides` | 5.4.3, 4.2.6 |
| U015 | Thống kê và chi phí API | S16 | `GET /admin/stats` | `api_usage_logs` | 5.4.3, 3.4 |
| U016 | Kích hoạt tài khoản qua email | S19 | `POST /auth/activate`; `POST /auth/resend-activation` | `email_tokens` | 5.4.1.4, 3.4 |
| U017 | Đặt lại mật khẩu | S20 | `POST /auth/forgot-password`; `POST /auth/reset-password` | `email_tokens`, `user_sessions` | 5.4.1.5, 3.4 |
| U018 | Xóa tài khoản | S21 | `DELETE /users/me` | `users` (xóa hẳn), `feedbacks`/`audit_logs` (`SET NULL`) | 5.4.1.6, 3.4, 4.1 |

**Kiểm tra độ phủ:**

- 21 màn hình S01–S21 đều được đặc tả trong Mục 5.4 (5.4.1 đến 5.4.3).
- 18 use case đều có ít nhất một màn hình và một API.
- Ba bảng không xuất hiện trong ma trận trên vì là bảng hỗ trợ: `reason_codes` (danh mục mã lý do, dữ liệu khởi tạo, dùng cho U004 và U006), `security_access_logs` (ghi truy cập trái quyền, NFR-05, S17) và `notifications` (thông báo kết quả duyệt, U011). Cả ba bảng vẫn có đặc tả đầy đủ ở Mục 4.2.
