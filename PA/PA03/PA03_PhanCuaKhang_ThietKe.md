# Phần đóng góp PA03 – Tài liệu Thiết kế Hệ thống VeriCite

- **Thành viên phụ trách:** Vương Hữu Khang (TV4 – MSSV: `24120070`)
- **Mảng nghiệp vụ:** Yêu cầu, sơ đồ trạng thái, phi chức năng (NFR), danh sách REST API (Mục 3.4), toàn bộ Thiết kế dữ liệu (Mục 4: 16 bảng, ERD, JSONB, kho tệp, Redis, dữ liệu khởi tạo) và 4 giả định thiết kế `GĐ-03`–`GĐ-06`
- **Tài liệu căn cứ:** `PA02_Nhom04_PhanTichYeuCau.md`, `VeriCite.md`, `Template#2-ThietKe-Compact-2019.pdf`, `phan-cong-nhom-PA03-PA04.md`
- **Tệp kỹ thuật đi kèm trong thư mục `PA/PA03/`:**
  - Sơ đồ ERD 16 bảng (tệp gốc draw.io): [`PA03_Nhom04_ERD_16Bang.drawio`](./PA03_Nhom04_ERD_16Bang.drawio)
  - Sơ đồ ERD 16 bảng (ảnh PNG sáng, 300 DPI): [`PA03_Nhom04_ERD_16Bang.png`](./PA03_Nhom04_ERD_16Bang.png)
  - Lược đồ SQL PostgreSQL 16 + Dữ liệu khởi tạo: [`PA03_Nhom04_Schema_PostgreSQL16.sql`](./PA03_Nhom04_Schema_PostgreSQL16.sql)

---

## Phần 1. Đề xuất phương án 4 giả định thiết kế (Mục 6)

Theo phân công tại Mục 2.1 của `phan-cong-nhom-PA03-PA04.md`, dưới đây là phân tích phương án đề xuất cho 4 giả định `GĐ-03` đến `GĐ-06` (đối chiếu trực tiếp với `PA02_Nhom04_PhanTichYeuCau.md` và `PA04`) để cả nhóm thống nhất chốt:

| Mã | Nội dung giả định | Phương án đề xuất | Phân tích, Lý do & Điểm cần đồng bộ PA02 / PA04 | Mục bị ảnh hưởng nếu đổi |
|---|---|---|---|---|
| **GĐ-03** | Sau 30 ngày chỉ xóa tệp, giữ báo cáo | **Chấp nhận phương án: Sau 30 ngày tự động xóa vĩnh viễn tệp tải lên (`uploaded_files` + `checks.raw_text_snapshot`), GIỮ LẠI bản ghi báo cáo siêu dữ liệu (`checks` + `check_items`) kèm cột `checks.files_purged_at`. Chỉ khi người dùng chủ động bấm "Xóa lượt" (`U008`) mới xóa hẳn cả báo cáo lẫn tệp.** | **Căn cứ:** `FR-12` (PA02 dòng 231) đã viết rõ: *"các tệp văn bản và tài liệu nguồn tải lên sẽ được tiến trình nền tự động xóa vĩnh viễn sau 30 ngày (chỉ giữ lại dữ liệu siêu dữ liệu báo cáo), hoặc xóa ngay lập tức khi người dùng xóa lượt kiểm tra"*. Giữ báo cáo giúp sinh viên/giảng viên vẫn đối chiếu được `Check ID`, mã QR (`GĐ-02`) và thống kê lịch sử mà không lưu giữ tài liệu gốc nhạy cảm (`QĐ8`).<br>**Điểm cần đồng bộ PA02:** Trong Sơ đồ trạng thái *Lượt kiểm tra* (Bảng 4.21 PA02, dòng 15), điều kiện chuyển sang `Đã xóa` đang gộp chung *"Người dùng bấm Xóa lượt HOẶC thời gian lưu tệp đạt 30 ngày"*. Cần tách rõ trong PA02: đạt 30 ngày chỉ thực hiện chuyển tự thân (self-transition) trên trạng thái `Đã lưu trữ` (xóa tệp, ghi `files_purged_at`), chỉ khi người dùng bấm xóa mới chuyển `Đã lưu trữ` $\to$ `Đã xóa`. | Mục 4.1, 4.2.4; đồng bộ `FR-12` và Bảng 4.21 PA02 |
| **GĐ-04** | Bộ đệm CSDL học thuật giữ 7 ngày | **Chấp nhận TTL = 7 ngày (`604.800` giây) cho phản hồi tra cứu thành công từ CrossRef, Semantic Scholar, OpenAlex trên Redis; riêng lỗi tạm thời (429/503/Timeout) KHÔNG lưu đệm; riêng kết quả "không tìm thấy" lưu đệm ngắn 24 giờ (`86.400` giây).** | **Căn cứ:** Siêu dữ liệu thư tịch của bài báo đã xuất bản (tác giả, năm, tiêu đề, DOI) hầu như bất biến, nên giữ 7 ngày hoàn toàn an toàn, giảm > 70% lưu lượng gọi CSDL ngoài khi cả lớp nộp bài cùng chủ đề, tránh chạm rate limit và đạt chỉ tiêu `NFR-10` (*kiểm lại lần 2 phát sinh 0 lệnh gọi CSDL ngoài*). Lưu ngắn 24h cho kết quả "không tìm thấy" để bài báo vừa xuất bản hôm nay sớm được nhận diện ở ngày mai mà vẫn chống lặp truy vấn cho trích dẫn bịa. | Mục 4.2.5 (Redis) |
| **GĐ-05** | Mã lý do dạng `L1-SAI-TRUONG` | **Chấp nhận chuẩn hóa toàn bộ danh mục 13 mã lý do theo cấu trúc `L{1\|2\|3}-{TEN-LY-DO-KHONG-DAU}` (lưu trong bảng `reason_codes`), thay thế các mã ví dụ cũ `C01`, `C04`, `Q02`, `N01` trong `BM2` của PA02.** | **Căn cứ:** Bản prototype `S06` và Bảng 5.4 PA02 đã dùng mã `L1-KHONG-TRA-CUU` rất trực quan (nhìn mã biết ngay lớp kiểm chứng `L1`/`L2`/`L3` và nguyên nhân tiếng Việt không dấu). Bảng `reason_codes` giữ thêm cột `legacy_bm2_code` để truy vết 1-1 với `BM2` PA02, đồng thời kiến nghị cập nhật dòng ví dụ trong Bảng 3.6 (`BM2`) PA02 cho đồng nhất. | Mục 4.2.6; đồng bộ `BM2` (Bảng 3.6) PA02 |
| **GĐ-06** | Hạn mức Giảng viên, Moderator, Quản trị viên 20 lượt/ngày | **Chốt mặc định: Sinh viên `10` lượt/ngày, Giảng viên / Moderator / Quản trị viên `20` lượt/ngày (khớp GĐ-06 và kiểm soát ngân sách trần 10 USD theo `NFR-10`), kèm LƯU Ý QUAN TRỌNG về xung đột với `U009` (`QĐ3` + `GĐ-10`):** | **Phân tích xung đột kỹ thuật phát hiện:** Theo `QĐ3` (tối đa 30 tệp/đợt) kết hợp `GĐ-10` (*mỗi tệp hàng loạt là một lượt*), nếu Giảng viên chỉ có mặc định **20 lượt/ngày** thì **không thể** chạy một đợt đầy đủ 30 tệp (trong `TC27`) mà không bị chặn thiếu hạn mức!<br>**Hai phương án xử lý để nhóm chọn khi họp chốt:**<br>• **Phương án A (Khuyến nghị giữ chặt ngân sách `NFR-10`):** Giữ mặc định bảng `role_quotas` là `20` lượt/ngày cho Giảng viên (đúng GĐ-06); khi chạy kiểm thử `TC27` hoặc mở lớp chấm bài thật, Quản trị viên cấp hạn mức riêng $\ge 30$ lượt/ngày qua màn hình `S15` (`user_quota_overrides`).<br>• **Phương án B:** Nâng riêng mặc định `lecturer.daily_check_limit = 60` lượt/ngày (đủ 2 đợt 30 tệp/ngày), giữ Moderator/Admin ở mức `20` lượt/ngày. | Mục 4.2.6, màn hình `S15`; `TC27`, `TC32` của PA04 |

---

## Phần 2. Mục 3.4 – Danh sách REST API và Chốt đồng bộ PA03 – PA04

### 3.4.1 Chốt quy ước đặt tên Endpoint (Giải quyết mục 4 `phan-cong-nhom-PA03-PA04.md`)

Trong bản đầu, PA03 Mục 3.4 dùng đường dẫn ngắn không tiền tố (`GET /checks/{id}`, `DELETE /checks/{id}`), trong khi PA04 (`TC25`, Phụ lục B) và `NFR-05` dùng `/api/reports/{id}`, `/api/checks/{id}`. Để đảm bảo tính nhất quán RESTful, hỗ trợ đánh phiên bản API và tương thích ngược với kiểm thử, **chốt quy ước thống nhất toàn hệ thống như sau**:

- **Tiền tố chuẩn:** `/api/v1/...` (mọi API nghiệp vụ đều đi qua Nginx Reverse Proxy HTTPS tại `/api/v1/*`).
- **Tài nguyên lõi là `checks`:** Mỗi lượt kiểm tra định danh bằng UUID `{id}` (hoặc `check_code` ở đường dẫn xác thực QR công khai).
- **Bảng ánh xạ đồng bộ cho PA04 (gửi Lê Tấn Phát cập nhật `TC25`, `NFR-05`, Phụ lục B):**

| Endpoint cũ trong bản đầu PA03 / PA04 | Endpoint chốt chính thức (`/api/v1`) | Ghi chú |
|---|---|---|
| `GET /checks/{id}` / `GET /api/reports/{id}` | **`GET /api/v1/checks/{id}`** | Trả về trạng thái tiến độ (nếu đang chạy) hoặc toàn bộ dữ liệu báo cáo kết quả (`S05`, `S06`, `S18`). Kiểm quyền chủ sở hữu (`NFR-05`), trả `403`/`404` và ghi `security_access_logs` nếu trái quyền. |
| `DELETE /checks/{id}` / `DELETE /api/checks/{id}` | **`DELETE /api/v1/checks/{id}`** | Xóa vĩnh viễn lượt kiểm tra, kết quả và toàn bộ tệp tải lên (`U008`, `QĐ8`). |
| `GET /api/reports/{id}/pdf` | **`GET /api/v1/checks/{id}/pdf`** | Sinh và tải tệp báo cáo PDF chuẩn `BM2` + mã QR (`U007`, `GĐ-02`, `GĐ-12`). |
| *(Bổ sung cho GĐ-02)* | **`GET /api/v1/reports/{check_code}/verify`** | Endpoint công khai để mã QR trên PDF xác thực tính toàn vẹn (mã lượt, thời điểm, mã băm SHA-256 rút gọn, không lộ nội dung bài viết). |

---

### 3.4.2 Danh sách chi tiết REST API toàn hệ thống (36 Endpoints)

Tất cả API (trừ nhóm công khai/xác thực) yêu cầu `Authorization: Bearer <access_token>` (JWT) và thực thi kiểm soát quyền truy cập theo vai trò (**RBAC**) + quyền sở hữu tài nguyên phía máy chủ (`NFR-05`).

#### Nhóm 1: Xác thực & Vòng đời tài khoản (`U001`, `U002`, `U016`, `U017`, `U018`)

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

#### Nhóm 2: Dùng thử cho Khách vãng lai (`U003`)

| STT | Phương thức | Endpoint | Mô tả chức năng | Quyền truy cập | UC / Màn hình | Mã HTTP chính |
|---|---|---|---|---|---|---|
| 11 | `GET` | `/api/v1/guest/quota` | Kiểm tra số lượt dùng thử còn lại trong ngày theo IP (tối đa 3 lượt/ngày theo `QĐ1`). | Công khai (Khách) | `U003` / `S01` | `200` |
| 12 | `POST` | `/api/v1/guest/checks` | Chạy kiểm tra dùng thử đồng bộ/nhanh tối đa 5 trích dẫn (Lớp 1, không lưu lịch sử, không PDF). | Công khai (Khách) | `U003` / `S01` | `200`, `400`, `429`, `503` |

#### Nhóm 3: Kiểm tra nội dung, Tài liệu nguồn, Báo cáo, PDF & Lịch sử (`U004`–`U008`)

| STT | Phương thức | Endpoint | Mô tả chức năng | Quyền truy cập | UC / Màn hình | Mã HTTP chính |
|---|---|---|---|---|---|---|
| 13 | `POST` | `/api/v1/checks` | Tạo lượt kiểm tra mới (`multipart/form-data`: dán văn bản hoặc tệp bài viết + tệp tài liệu nguồn tùy chọn `U005` + chế độ rủi ro + cờ đồng ý LLM); kiểm tra `QĐ2`, hạn mức, đẩy vào Celery. | `student`, `lecturer`, `moderator`, `admin` | `U004`, `U005` / `S04` | `202`, `400`, `413`, `422`, `429` |
| 14 | `GET` | `/api/v1/checks` | Lấy danh sách lịch sử kiểm tra cá nhân (phân trang, lọc theo chế độ/từ khóa); chỉ trả lượt thuộc `user_id` hiện tại (`NFR-05`). | Chủ sở hữu | `U008` / `S09` | `200`, `401` |
| 15 | `GET` | `/api/v1/checks/{id}/status` | Endpoint nhẹ cho Polling tiến độ mỗi 1,5 giây (`GĐ-01`), đọc từ Redis (`check:progress:{id}`). | Chủ sở hữu | `U004` / `S05` | `200`, `403`, `404` |
| 16 | `GET` | `/api/v1/checks/{id}` | Lấy báo cáo kết quả chi tiết đầy đủ 100% mục (`QĐ7`), văn bản tô màu, nhãn, mã lý do, liên kết nguồn, siêu dữ liệu LLM/prompt (`NFR-06`). | Chủ sở hữu (hoặc `moderator` khi thẩm định phiếu liên quan) | `U006` / `S06`, `S11`, `S18` | `200`, `403`, `404` |
| 17 | `GET` | `/api/v1/checks/{id}/pdf` | Sinh và tải tệp báo cáo PDF chuẩn `BM2` bằng WeasyPrint (`GĐ-12`) kèm Check ID, mã băm SHA-256 và mã QR (`GĐ-02`). | Chủ sở hữu | `U007` / `S08` | `200`, `403`, `404`, `500` |
| 18 | `GET` | `/api/v1/reports/{check_code}/verify` | Trang/API xác thực tính toàn vẹn của bản PDF qua mã QR (`GĐ-02`): trả mã lượt, thời điểm, chế độ, số lượng 3 nhãn, mã băm SHA-256 rút gọn. | Công khai | `U007` / `S08` | `200`, `404` |
| 19 | `DELETE` | `/api/v1/checks/{id}` | Xóa vĩnh viễn lượt kiểm tra, chi tiết mục và toàn bộ tệp tải lên (`QĐ8`, `FR-12`). | Chủ sở hữu | `U008` / `S09` | `204`, `403`, `404` |

#### Nhóm 4: Kiểm tra hàng loạt – Giảng viên (`U009`)

| STT | Phương thức | Endpoint | Mô tả chức năng | Quyền truy cập | UC / Màn hình | Mã HTTP chính |
|---|---|---|---|---|---|---|
| 20 | `POST` | `/api/v1/batches` | Tải tối đa 30 tệp PDF/DOCX (`QĐ3`, `GĐ-10`), kiểm tra đủ hạn mức cho tổng số tệp, sinh `batches` + `N` bản ghi `checks` vào Celery. | `lecturer` *(chỉ Giảng viên; vai khác trả `403` → `S17`)* | `U009` / `S10`, `S17` | `202`, `400`, `403`, `413`, `429` |
| 21 | `GET` | `/api/v1/batches` | Danh sách các đợt kiểm tra hàng loạt của giảng viên. | `lecturer` (chủ sở hữu) | `U009` / `S10` | `200`, `403` |
| 22 | `GET` | `/api/v1/batches/{id}` | Xem tiến độ theo thời gian thực (`x/30 tệp`) và bảng tổng hợp kết quả từng tệp (kể cả tệp lỗi cục bộ) kèm `check_id` để mở `S06`/`S08`. | `lecturer` (chủ sở hữu) | `U009` / `S10` | `200`, `403`, `404` |

#### Nhóm 5: Báo lỗi kết quả & Hàng chờ Kiểm duyệt (`U010`, `U011`)

| STT | Phương thức | Endpoint | Mô tả chức năng | Quyền truy cập | UC / Màn hình | Mã HTTP chính |
|---|---|---|---|---|---|---|
| 23 | `POST` | `/api/v1/check-items/{item_id}/feedbacks` | Gửi phiếu báo lỗi cho một mục (loại lỗi, trường *Đề xuất* `GĐ-08`, giải trình 10–1000 ký tự, URL bằng chứng); chặn trùng `(check_item_id, user_id)`; không đổi nhãn gốc (`QĐ10`). | Chủ sở hữu lượt kiểm tra | `U010` / `S07` | `201`, `400`, `403`, `409` |
| 24 | `GET` | `/api/v1/feedbacks/mine` | Xem danh sách phiếu báo lỗi do bản thân đã gửi và trạng thái xử lý (`FR-14`). | Đã đăng nhập | `U010` | `200` |
| 25 | `GET` | `/api/v1/moderation/feedbacks` | Lấy hàng chờ phiếu báo lỗi (lọc trạng thái `pending`/`reviewing`/`closed`). | `moderator` | `U011` / `S12` | `200`, `403` |
| 26 | `POST` | `/api/v1/moderation/feedbacks/{id}/claim` | Mở thẩm định phiếu: chuyển `pending` $\to$ `reviewing`, đặt khóa 30 phút (`locked_by`, `locked_at` theo `GĐ-11`). | `moderator` | `U011` / `S12` | `200`, `403`, `409` |
| 27 | `POST` | `/api/v1/moderation/feedbacks/{id}/release` | Hoãn lại để kiểm tra thêm: giải phóng khóa `locked_at = NULL`, trả về `pending`. | `moderator` (người giữ khóa) | `U011` / `S12` | `200`, `403`, `409` |
| 28 | `POST` | `/api/v1/moderation/feedbacks/{id}/decide` | Ra 1 trong 3 quyết định (`confirm_ghost`, `confirm_real` bắt buộc `evidence_url`, `reject` bắt buộc `review_note`), cập nhật kho, ghi `audit_logs`, gửi `notifications`, đóng phiếu (`closed`). | `moderator` (người giữ khóa) | `U011` / `S12` | `200`, `400`, `403`, `409` |

#### Nhóm 6: Quản lý Kho trích dẫn ma & Danh sách trích dẫn thật (`U012`)

| STT | Phương thức | Endpoint | Mô tả chức năng | Quyền truy cập | UC / Màn hình | Mã HTTP chính |
|---|---|---|---|---|---|---|
| 29 | `GET` | `/api/v1/moderation/citations` | Tra cứu/tìm kiếm `known_citations` theo tab (`ghost`/`verified_real`), tiêu đề, tác giả, DOI, vân tay. | `moderator` | `U012` / `S13` | `200`, `403` |
| 30 | `POST` | `/api/v1/moderation/citations` | Thêm mới trực tiếp bản ghi vào kho (kiểm trùng `fingerprint_hash`, bắt buộc bằng chứng nếu `verified_real`), ghi `audit_logs`. | `moderator` | `U012` / `S13` | `201`, `400`, `403`, `409` |
| 31 | `PATCH` | `/api/v1/moderation/citations/{id}` | Sửa thông tin hoặc chuyển kho (`ghost` $\leftrightarrow$ `verified_real`), bắt buộc trường `reason` và bằng chứng nếu chuyển sang thật; ghi `audit_logs`. | `moderator` | `U012` / `S13` | `200`, `400`, `403`, `404` |
| 32 | `DELETE` | `/api/v1/moderation/citations/{id}` | Gỡ bỏ bản ghi khỏi kho (`status = 'removed'`), bắt buộc `reason`, ghi `audit_logs`. | `moderator` | `U012` / `S13` | `200`, `400`, `403`, `404` |
| 33 | `GET` | `/api/v1/moderation/audit-logs` | Xem nhật ký kiểm toán thay đổi kho trích dẫn (người duyệt, thời điểm, hành động, lý do). | `moderator`, `admin` | `U012` / `S13` | `200`, `403` |

#### Nhóm 7: Quản trị hệ thống – Người dùng, Hạn mức, Thống kê & Thông báo (`U013`–`U015`)

| STT | Phương thức | Endpoint | Mô tả chức năng | Quyền truy cập | UC / Màn hình | Mã HTTP chính |
|---|---|---|---|---|---|---|
| 34 | `GET` / `PATCH` / `DELETE` | `/api/v1/admin/users` & `/api/v1/admin/users/{id}` | Tìm/lọc danh sách tài khoản (`GET`); đổi vai trò, khóa vĩnh viễn (thu hồi ngay mọi `user_sessions`) hoặc mở khóa (`PATCH`); xóa tài khoản đã bị khóa (`DELETE`). Chặn tự khóa/tự xóa chính Admin (`U013` 5a). | `admin` | `U013` / `S14` | `200`, `204`, `400`, `403`, `404` |
| 35 | `GET` / `PUT` / `DELETE` | `/api/v1/admin/quotas/roles` & `/api/v1/admin/quotas/users/{user_id}` | Xem/cập nhật hạn mức mặc định theo vai (`role_quotas`, theo `GĐ-06`) và thiết lập/khôi phục hạn mức riêng theo tài khoản (`user_quota_overrides`); hiệu lực ngay lượt kế tiếp. | `admin` | `U014` / `S15` | `200`, `204`, `400`, `403` |
| 36 | `GET` | `/api/v1/admin/stats` & `/api/v1/notifications` | Dashboard thống kê theo khoảng thời gian (lượt kiểm tra, phân bố 3 nhãn, token LLM, chi phí USD/VNĐ, cảnh báo $\ge 80\%$ trần 10 USD, cache hit rate Redis, tỷ lệ thành công/lỗi CrossRef/S2/OpenAlex); và lấy/đánh dấu đã đọc hộp thư thông báo cá nhân. | `admin` (`/admin/stats`), Đã đăng nhập (`/notifications`) | `U015` / `S16`; `U010`–`U011` | `200`, `403` |

---

## Phần 3. Mục 4 – Thiết kế dữ liệu (16 Bảng, ERD, JSONB, Kho tệp, Redis, Dữ liệu khởi tạo)

### 4.1 Sơ đồ dữ liệu (ERD – 16 bảng PostgreSQL 16)

#### Lựa chọn hệ quản trị CSDL
Theo Bảng 2.1 của PA02, hệ thống chọn **PostgreSQL 16** kết hợp **Redis 7** và **lưu trữ tệp cục bộ ngoài webroot** vì:
1. Toàn vẹn quan hệ nghiêm ngặt (ACID, `FOREIGN KEY`, `CHECK`, `ENUM`, `UNIQUE`) bảo vệ trực tiếp các quy định nghiệp vụ ngay từ tầng dữ liệu (ví dụ: ràng buộc cứng `QĐ5` cấm Lớp 3 gán nhãn `verified`, ràng buộc `QĐ10` bắt buộc có bằng chứng cho trích dẫn thật).
2. Kiểu **`JSONB`** có chỉ mục GIN cho phép lưu trữ linh hoạt cấu trúc chi tiết khác nhau của 3 lớp kiểm chứng (trường sai lệch Lớp 1, mảng token diff Lớp 2, danh sách tối đa 5 bài gợi ý Lớp 3) mà không phải tạo thêm quá nhiều bảng phụ rời rạc.
3. Kiểu `NUMERIC(10,6)` cho chi phí USD (không dùng `FLOAT`), `TIMESTAMPTZ` cho mọi dấu thời gian toàn cầu và cơ chế sao lưu chuẩn `pg_dump` đáp ứng `NFR-11`.

#### Hình ảnh Sơ đồ ERD 16 bảng

![Sơ đồ CSDL quan hệ 16 bảng hệ thống VeriCite](./PA03_Nhom04_ERD_16Bang.png)

*(Tệp nguồn draw.io có thể chỉnh sửa trực tiếp tại [`PA03_Nhom04_ERD_16Bang.drawio`](./PA03_Nhom04_ERD_16Bang.drawio); mã nguồn SQL tạo bảng đầy đủ tại [`PA03_Nhom04_Schema_PostgreSQL16.sql`](./PA03_Nhom04_Schema_PostgreSQL16.sql)).*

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
| **Nhóm C: Phản hồi & Kiểm duyệt** | 12 | `feedbacks` | Phiếu báo lỗi kết quả từ người dùng, bổ sung trường *Đề xuất* (`GĐ-08`), cơ chế khóa 30p (`GĐ-11`) và `ON DELETE SET NULL` (`GĐ-09`). |
| **Nhóm D: Kiểm toán, Chi phí, Bảo mật & Thông báo** | 13 | `audit_logs` | Nhật ký kiểm toán bất biến cho mọi quyết định duyệt báo lỗi, sửa/gỡ kho trích dẫn, đổi vai/khóa tài khoản, xóa tài khoản (`QĐ10`, `U011`–`U014`, `U018`). |
| | 14 | `api_usage_logs` | Nhật ký chi tiết từng lệnh gọi LLM và 3 CSDL học thuật mở (token, chi phí USD, cache hit, mã HTTP, độ trễ) cho `S16`, `FR-17`, `NFR-10`. |
| | 15 | `security_access_logs` | Nhật ký truy cập trái quyền 403/404 và đăng nhập thất bại brute-force (`NFR-04`, `NFR-05`, `S17`). |
| | 16 | `notifications` | Hộp thư thông báo cho người báo lỗi khi Moderator duyệt và cảnh báo vượt 80% ngân sách cho Quản trị viên (`U010`, `U011`, `U015`). |

---

### 4.2.1 Đặc tả chi tiết 16 bảng dữ liệu

*(Toàn bộ 16 bảng sử dụng quy ước `snake_case`, không dùng `FLOAT` cho tiền tệ, mọi dấu thời gian dùng `TIMESTAMPTZ`.)*

#### Bảng 1: `users`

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

#### Bảng 2: `email_tokens`

| Cột | Kiểu dữ liệu | Ràng buộc | Mô tả |
|---|---|---|---|
| `id` | `UUID` | `PK`, `DEFAULT gen_random_uuid()` | Khóa chính token |
| `user_id` | `UUID` | `NOT NULL`, `FK → users(id) ON DELETE CASCADE` | Tài khoản sở hữu token |
| `token_hash` | `CHAR(64)` | `UNIQUE`, `NOT NULL` | Mã băm SHA-256 của chuỗi token gửi qua email |
| `token_type` | `email_token_type_enum` | `NOT NULL`, IN (`activation`, `password_reset`) | Phân loại token kích hoạt (24h) hay đặt lại mật khẩu (30p) |
| `expires_at` | `TIMESTAMPTZ` | `NOT NULL`, `CHECK (expires_at > created_at)` | Thời điểm hết hiệu lực |
| `used_at` | `TIMESTAMPTZ` | `NULL` | Thời điểm đã sử dụng (khác NULL → chặn dùng lại) |
| `created_at` | `TIMESTAMPTZ` | `NOT NULL`, `DEFAULT NOW()` | Thời điểm phát sinh token |

#### Bảng 3: `user_sessions`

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

#### Bảng 4: `role_quotas`

| Cột | Kiểu dữ liệu | Ràng buộc | Mô tả |
|---|---|---|---|
| `role` | `user_role_enum` | `PK` | Vai trò áp dụng (`student`, `lecturer`, `moderator`, `admin`) |
| `daily_check_limit` | `INT` | `NOT NULL`, `CHECK (> 0)` | Số lượt kiểm tra tối đa mỗi ngày (SV: 10; GV/Mod/Admin: 20 theo `GĐ-06`) |
| `max_citations_per_check` | `INT` | `NOT NULL`, `DEFAULT 50`, `CHECK (1..50)` | Số trích dẫn tối đa mỗi lượt (`QĐ2`) |
| `max_words_per_check` | `INT` | `NOT NULL`, `DEFAULT 10000`, `CHECK (1..10000)` | Số từ tối đa mỗi lượt (`QĐ2`) |
| `max_file_size_mb` | `SMALLINT` | `NOT NULL`, `DEFAULT 10`, `CHECK (1..10)` | Dung lượng tối đa mỗi tệp tải lên (MB, `QĐ2`) |
| `max_batch_files` | `SMALLINT` | `NOT NULL`, `DEFAULT 0`, `CHECK (0..30)` | Số tệp tối đa mỗi đợt hàng loạt (Giảng viên = 30 theo `QĐ3`) |
| `updated_by` | `UUID` | `NULL`, `FK → users(id) ON DELETE SET NULL` | Quản trị viên cập nhật gần nhất |
| `updated_at` | `TIMESTAMPTZ` | `NOT NULL`, `DEFAULT NOW()` | Thời điểm cập nhật cấu hình |

#### Bảng 5: `user_quota_overrides`

| Cột | Kiểu dữ liệu | Ràng buộc | Mô tả |
|---|---|---|---|
| `user_id` | `UUID` | `PK`, `FK → users(id) ON DELETE CASCADE` | Tài khoản được áp dụng hạn mức riêng |
| `daily_check_limit` | `INT` | `NOT NULL`, `CHECK (> 0)` | Số lượt tối đa/ngày riêng (ưu tiên đè `role_quotas`) |
| `max_citations_per_check` | `INT` | `NOT NULL`, `DEFAULT 50`, `CHECK (1..50)` | Số trích dẫn tối đa/lượt riêng (không vượt trần `QĐ2`) |
| `reason` | `VARCHAR(300)` | `NOT NULL` | Lý do cấp ngoại lệ hạn mức (ví dụ: Giảng viên chấm bài cuối kỳ) |
| `updated_by` | `UUID` | `NULL`, `FK → users(id) ON DELETE SET NULL` | Quản trị viên thiết lập |
| `updated_at` | `TIMESTAMPTZ` | `NOT NULL`, `DEFAULT NOW()` | Thời điểm cập nhật |

#### Bảng 6: `batches`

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

#### Bảng 7: `checks`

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

#### Bảng 8: `uploaded_files`

| Cột | Kiểu dữ liệu | Ràng buộc | Mô tả |
|---|---|---|---|
| `id` | `UUID` | `PK`, `DEFAULT gen_random_uuid()` | Khóa chính tệp tải lên |
| `check_id` | `UUID` | `NOT NULL`, `FK → checks(id) ON DELETE CASCADE` | Lượt kiểm tra gắn với tệp |
| `user_id` | `UUID` | `NOT NULL`, `FK → users(id) ON DELETE CASCADE` | Chủ sở hữu tệp (`NFR-05`) |
| `file_kind` | `uploaded_file_kind_enum` | `NOT NULL`, IN (`submission`, `source_document`) | Phân biệt tệp bài kiểm tra hay tài liệu nguồn Lớp 2 (`U005`) |
| `original_filename` | `VARCHAR(255)` | `NOT NULL` | Tên tệp gốc hiển thị trên giao diện |
| `storage_path` | `VARCHAR(500)` | `UNIQUE`, `NOT NULL` | Đường dẫn lưu trữ ngoài webroot (`/var/vericite/uploads/...`) |
| `mime_type` | `VARCHAR(100)` | `NOT NULL`, CHECK IN (`application/pdf`, `...wordprocessingml.document`, `text/plain`) | Loại MIME được phép (`QĐ2`) |
| `file_size_bytes` | `INT` | `NOT NULL`, `CHECK (1..10485760)` | Dung lượng tệp ($\le 10$ MB theo `QĐ2`) |
| `sha256_checksum` | `CHAR(64)` | `NOT NULL` | Mã băm tệp phục vụ kiểm tra toàn vẹn |
| `has_text_layer` | `BOOLEAN` | `NOT NULL`, `DEFAULT TRUE` | Cờ xác định PDF có lớp văn bản (false nếu PDF scan) |
| `expires_at` | `TIMESTAMPTZ` | `NOT NULL` | Mốc hết hạn lưu trữ (`created_at + 30 ngày` theo `QĐ8`, `GĐ-03`) |
| `deleted_at` | `TIMESTAMPTZ` | `NULL` | Thời điểm tệp vật lý đã bị xóa trên đĩa (`GĐ-03`) |
| `created_at` | `TIMESTAMPTZ` | `NOT NULL`, `DEFAULT NOW()` | Thời điểm tải tệp lên |

#### Bảng 9: `reason_codes`

| Cột | Kiểu dữ liệu | Ràng buộc | Mô tả |
|---|---|---|---|
| `code` | `VARCHAR(40)` | `PK` | Mã lý do chuẩn dạng `L1-SAI-TRUONG` (`GĐ-05`) |
| `layer` | `SMALLINT` | `NOT NULL`, `CHECK IN (1, 2, 3)` | Lớp kiểm chứng sinh ra mã lý do |
| `default_label` | `verification_label_enum` | `NOT NULL` | Nhãn mặc định tương ứng trong 3 nhãn chuẩn (`QĐ4`) |
| `severity_rank` | `SMALLINT` | `NOT NULL`, `CHECK (1..5)` | Thứ tự ưu tiên cảnh báo để sắp xếp danh sách mục trên `S06`/`S18` |
| `title_vi` | `VARCHAR(150)` | `NOT NULL` | Tên lý do ngắn gọn bằng tiếng Việt |
| `description_vi` | `VARCHAR(500)` | `NOT NULL` | Giải thích đầy đủ cho người dùng (`NFR-06`) |
| `legacy_bm2_code` | `VARCHAR(20)` | `NULL` | Mã ví dụ cũ trong `BM2` PA02 (`C01`, `C04`, `Q02`, `N01`) để truy vết |

#### Bảng 10: `known_citations`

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

#### Bảng 11: `check_items`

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

#### Bảng 12: `feedbacks`

| Cột | Kiểu dữ liệu | Ràng buộc | Mô tả |
|---|---|---|---|
| `id` | `UUID` | `PK`, `DEFAULT gen_random_uuid()` | Khóa chính phiếu báo lỗi |
| `feedback_code` | `VARCHAR(30)` | `UNIQUE`, `NOT NULL` | Mã theo dõi hiển thị (ví dụ: `FB-2026-00018`) |
| `check_item_id` | `UUID` | `NOT NULL`, `FK → check_items(id) ON DELETE CASCADE` | Mục kết quả bị báo lỗi |
| `user_id` | `UUID` | `NULL`, `FK → users(id) ON DELETE SET NULL` | Người báo lỗi (`SET NULL` khi xóa tài khoản theo `GĐ-09`), `UNIQUE(check_item_id, user_id)` chống báo trùng (`FR-14`) |
| `error_type` | `feedback_error_type_enum` | `NOT NULL`, IN (`wrong_label`, `wrong_source`, `other`) | Phân loại lỗi (`S07`) |
| `suggestion` | `VARCHAR(500)` | `NULL` | Trường **Đề xuất** mới bổ sung theo `GĐ-08` |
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

#### Bảng 13: `audit_logs`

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

#### Bảng 14: `api_usage_logs`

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

#### Bảng 15: `security_access_logs`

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

#### Bảng 16: `notifications`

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

### 4.2.2 Đối chiếu kiểu liệt kê trạng thái (ENUM) với 4 Sơ đồ trạng thái PA02

Bảng dưới đây đối chiếu 1-1 toàn bộ giá trị `ENUM` trong thiết kế CSDL với 4 Sơ đồ trạng thái ở Mục 4.4 PA02 (Bảng 4.21–4.24):

| Đối tượng & Sơ đồ PA02 | Cột & ENUM trong PA03 | Ánh xạ từng trạng thái (PA02 $\leftrightarrow$ PA03) | Ghi chú xử lý trạng thái kết thúc & đồng bộ |
|---|---|---|---|
| **1. Lượt kiểm tra** *(Bảng 4.21 PA02)* | `checks.status` (`check_status_enum`) | • `Khởi tạo` $\leftrightarrow$ `initialized`<br>• `Đang chờ xử lý` $\leftrightarrow$ `queued`<br>• `Đang bóc tách thông tin` $\leftrightarrow$ `extracting`<br>• `Đang kiểm chứng` $\leftrightarrow$ `verifying`<br>• `Hoàn tất` $\leftrightarrow$ `completed`<br>• `Đã lưu trữ` $\leftrightarrow$ `archived`<br>• `Lỗi xử lý` $\leftrightarrow$ `failed` | • `Đã xóa` thực hiện bằng **xóa hẳn (HARD DELETE)** khi người dùng bấm xóa (`U008`).<br>• Theo **GĐ-03**, sau 30 ngày chỉ xóa tệp (`uploaded_files.deleted_at` + `checks.files_purged_at`), lượt vẫn ở `archived`. |
| **2. Phiếu báo lỗi kết quả** *(Bảng 4.22 PA02)* | `feedbacks.status` (`feedback_status_enum`) | • `Chờ duyệt` $\leftrightarrow$ `pending`<br>• `Đang thẩm định` $\leftrightarrow$ `reviewing`<br>• `Đã chấp nhận` $\leftrightarrow$ `accepted`<br>• `Đã từ chối` $\leftrightarrow$ `rejected`<br>• `Đã đóng` $\leftrightarrow$ `closed` | • Trạng thái `Khởi tạo` là trạng thái trên modal client `S07` trước khi bấm Gửi (không lưu CSDL nếu Hủy).<br>• Ở trạng thái `reviewing`, `locked_at` có hiệu lực 30 phút (`GĐ-11`), hết hạn cron tự trả về `pending`. |
| **3. Tài khoản người dùng** *(Bảng 4.23 PA02)* | `users.status` (`user_status_enum`) | • `Chưa kích hoạt` $\leftrightarrow$ `unverified`<br>• `Đang hoạt động` $\leftrightarrow$ `active`<br>• `Bị khóa tạm thời` $\leftrightarrow$ `locked_temporary`<br>• `Bị khóa vĩnh viễn` $\leftrightarrow$ `locked_permanent` | • `Đã xóa` thực hiện bằng **xóa hẳn (HARD DELETE)** theo **GĐ-09** (`ON DELETE CASCADE` cho dữ liệu cá nhân, `ON DELETE SET NULL` cho `feedbacks`/`audit_logs`).<br>• Quá 24h ở `unverified` bị cron dọn xóa bản ghi rác (`U016`). |
| **4. Bản ghi trích dẫn trong kho** *(Bảng 4.24 PA02)* | `known_citations.status` (`known_citation_status_enum`) | • `Đã xác nhận ma` $\leftrightarrow$ `confirmed_ghost`<br>• `Đã xác minh thật` $\leftrightarrow$ `verified_real`<br>• `Nghi ngờ sai lệch` $\leftrightarrow$ `disputed`<br>• `Đã gỡ bỏ` $\leftrightarrow$ `removed` | • Hai trạng thái tạm `Mới phát hiện` và `Chưa xác minh được` là trạng thái xử lý trong phiên ở bảng `check_items`, chưa ghi vào bảng kho `known_citations` cho đến khi có quyết định Moderator (`QĐ10`). |

---

### 4.2.3 Thiết kế cấu trúc các cột JSONB

#### 1. `checks.summary_json` (Tóm tắt chỉ số `BM2` Phần 2)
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

#### 2. `check_items.extracted_fields` (Đầu ra JSON Schema bước `FR-04` đã qua kiểm tra bám văn bản)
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

#### 3. `check_items.verification_detail` (Chi tiết đối chiếu theo từng lớp nghiệp vụ)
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

### 4.2.4 Thiết kế Kho tệp (File Storage) và Chính sách tự xóa 30 ngày (`GĐ-03`, `QĐ8`, `NFR-05`)

1. **Cấu trúc lưu trữ cô lập ngoài webroot:**
   - Gắn volume Docker riêng tại `/var/vericite/uploads/` (không nằm trong thư mục tĩnh của Nginx, ngăn truy cập trực tiếp qua URL tĩnh theo `NFR-05`).
   - Phân cấp đường dẫn: `/var/vericite/uploads/{yyyy}/{mm}/{check_id}/{file_uuid}.{ext}` (không dùng tên tệp gốc từ người dùng để chống lỗ hổng Path Traversal và ghi đè).
   - Xác thực kép khi tải lên: kiểm tra magic bytes (header PDF `%PDF-`, ZIP signature của DOCX, UTF-8 của TXT), dung lượng $\le 10$ MB (`QĐ2`), và chạy `PyMuPDF` kiểm tra lớp văn bản (nếu PDF scan có số ký tự trích xuất $< 30$ ký tự/trang thì đánh dấu `has_text_layer = FALSE` và báo lỗi theo `FR-03`).
2. **Cơ chế dọn dẹp tự động sau 30 ngày (`GĐ-03`):**
   - Tác vụ định kỳ **Celery Beat** chạy hằng ngày lúc `02:30` (sau lịch `pg_dump` lúc `02:00` của `NFR-11`):
     1. Truy vấn các bản ghi `uploaded_files` có `expires_at <= NOW() AND deleted_at IS NULL`.
     2. Xóa tệp vật lý trên ổ đĩa; cập nhật `uploaded_files.deleted_at = NOW()`.
     3. Với các `checks` có toàn bộ tệp đã xóa và quá 30 ngày: xóa `checks.raw_text_snapshot = NULL` (không giữ văn bản bài viết nhạy cảm), ghi `checks.files_purged_at = NOW()`, **giữ nguyên** `summary_json`, `check_items` (trừ nội dung dài nếu cần) và `pdf_sha256` để người dùng vẫn xem lại lịch sử và xác thực QR (`GĐ-03`).
   - Khi người dùng chủ động bấm **"Xóa lượt"** (`DELETE /api/v1/checks/{id}`): xóa đồng thời tệp vật lý trên đĩa và `DELETE FROM checks` (cascade toàn bộ `uploaded_files`, `check_items`).

---

### 4.2.5 Thiết kế Bộ nhớ đệm & Hàng đợi Redis 7 (`GĐ-04`, `NFR-07`, `NFR-10`)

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

### 4.2.6 Dữ liệu khởi tạo (Seed Data)

#### 1. Danh mục 13 Mã lý do chuẩn (`reason_codes` theo `GĐ-05`)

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

#### 2. Hạn mức mặc định theo vai trò (`role_quotas` theo `QĐ1`–`QĐ3`, `GĐ-06`)

| Vai trò | Lượt/ngày | Trích dẫn/lượt | Từ/lượt | Dung lượng tệp | Hàng loạt (tệp/đợt) | Lưu trữ cấu hình |
|---|---|---|---|---|---|---|
| *(Khách vãng lai)* | `3` | `5` | — | Không hỗ trợ | `0` | Biến môi trường + Redis (`QĐ1`) |
| `student` (Sinh viên) | `10` | `50` | `10.000` | `10 MB` | `0` | Bảng `role_quotas` |
| `lecturer` (Giảng viên) | `20` *(GĐ-06)* | `50` | `10.000` | `10 MB` | `30` (`QĐ3`) | Bảng `role_quotas` |
| `moderator` (Kiểm duyệt viên) | `20` *(GĐ-06)* | `50` | `10.000` | `10 MB` | `0` | Bảng `role_quotas` |
| `admin` (Quản trị viên) | `20` *(GĐ-06)* | `50` | `10.000` | `10 MB` | `0` | Bảng `role_quotas` |

#### 3. Cấu hình vận hành mặc định khác (biến môi trường / bảng tham số)
- Ngân sách trần chi phí LLM cho giai đoạn đồ án: `LLM_BUDGET_CAP_USD = 10.00` (`NFR-10`), ngưỡng cảnh báo Dashboard `S16`: `LLM_BUDGET_ALERT_RATIO = 0.80` (`80%` = `8.00 USD`).
- Tài khoản Quản trị viên khởi tạo khi cài đặt lần đầu (`ADMIN_INIT_EMAIL`), trạng thái `active`, yêu cầu đổi mật khẩu ngay lần đăng nhập đầu tiên.

---

## Phần 4. Checklist rà chéo phần của Lâm Duy Minh (Chuẩn bị trước khi ghép)

Theo bảng rà chéo tại Mục 1 của `phan-cong-nhom-PA03-PA04.md`, Vương Hữu Khang rà chéo phần của Lâm Duy Minh (**Mục 2 Mô hình quan niệm** và các màn hình **S04, S05, S09, S10**) đối chiếu với **Sơ đồ trạng thái Lượt kiểm tra** (Bảng 4.21 PA02) và **Thiết kế dữ liệu Mục 4**:

- [ ] **Khớp thực thể Mục 2 với 16 bảng Mục 4:** Kiểm tra đủ 18 thực thể ngữ nghĩa (gồm Tài khoản, Token email, Phiên đăng nhập, Hạn mức vai/cá biệt, Đợt hàng loạt, Lượt kiểm tra, Tệp tải lên, Mục kiểm chứng, Mã lý do, Kho trích dẫn ma, Danh sách trích dẫn thật, Phiếu báo lỗi, Nhật ký kiểm toán, Nhật ký API, Nhật ký bảo mật, Thông báo) và quan hệ `1-N` giữa Đợt hàng loạt (`batches`) với Lượt kiểm tra (`checks`) theo `GĐ-10`.
- [ ] **Màn hình `S04` (Kiểm tra mới):** Kiểm tra đầy đủ 7 trường của `BM1`, chặn đầu vào vượt `QĐ2` (10.000 từ, 50 trích dẫn, 10 MB, PDF scan), bắt buộc tích ô đồng ý gửi LLM trước khi chuyển `Khởi tạo` $\to$ `Đang chờ xử lý`.
- [ ] **Màn hình `S05` (Đang xử lý):** Hiển thị đủ 4 công đoạn khớp đúng chuyển trạng thái `Đang chờ xử lý` $\to$ `Đang bóc tách thông tin` $\to$ `Đang kiểm chứng` $\to$ `Hoàn tất` (hoặc `Lỗi xử lý`), cơ chế polling `1,5` giây (`GĐ-01`) gọi `GET /api/v1/checks/{id}/status`, và trạng thái lỗi hoàn hạn mức (`NFR-08`).
- [ ] **Màn hình `S09` (Lịch sử kiểm tra):** Thể hiện rõ phân biệt giữa *"Tệp tự xóa sau 30 ngày, vẫn giữ báo cáo"* (`GĐ-03`, `files_purged_at`) và *"Xóa lượt kiểm tra"* (xóa vĩnh viễn cả báo cáo lẫn tệp theo `U008`).
- [ ] **Màn hình `S10` (Kiểm tra hàng loạt):** Chỉ nhận tệp PDF/DOCX (`GĐ-10`), tối đa 30 tệp (`QĐ3`), thể hiện trạng thái lỗi cục bộ từng tệp không dừng 29 tệp còn lại và hoàn hạn mức cho tệp lỗi (`NFR-08`).
