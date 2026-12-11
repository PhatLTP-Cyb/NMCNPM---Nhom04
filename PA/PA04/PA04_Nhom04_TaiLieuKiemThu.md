# TÀI LIỆU KIỂM THỬ – HỆ THỐNG VERICITE

**Môn học:** Nhập môn Công nghệ phần mềm (Lớp 24_3) · **Nhóm:** 04 · **Đồ án:** PA04 (theo *Template#3-KiemThu-Compact*) · **Cập nhật:** 10/12/2026

**Tài liệu căn cứ:** PA01 (`VeriCite.md`), PA02 bản Final (`PA02_Nhom04_PhanTichYeuCau.md`: U001–U018, FR-01–FR-18, NFR-01–NFR-11, QĐ1–QĐ10), PA03 bản nộp (`PA03_Nhom04_ThietKe.md`: 36 API `/api/v1`, 16 bảng, 21 màn hình S01–S21, 12 giả định GĐ-01–GĐ-12 đã chốt).

---

## Mục lục

- 1 Bảng đánh giá thành viên
    - 1.1 Mức độ đóng góp
    - 1.2 Bảng phân công
- 2 Test case
    - 2.1 Danh sách các test case
    - 2.2 Đặc tả các test case
- 3 Kế hoạch kiểm thử
    - 3.1 Mục tiêu kiểm thử
    - 3.2 Phạm vi kiểm thử
    - 3.3 Chiến lược kiểm thử
    - 3.4 Môi trường và công cụ kiểm thử
    - 3.5 Dữ liệu kiểm thử
    - 3.6 Tiêu chí bắt đầu, tạm dừng, tiếp tục và kết thúc
    - 3.7 Mức độ nghiêm trọng lỗi
    - 3.8 Phân công và lịch kiểm thử
    - 3.9 Rủi ro kiểm thử
    - 3.10 Sản phẩm bàn giao
- Phụ lục A. Ma trận phủ yêu cầu
- Phụ lục B. Câu hỏi và giả định đã chốt
- Phụ lục C. Nhật ký tra cứu dữ liệu trích dẫn mẫu

---

## 1 Bảng đánh giá thành viên

### 1.1 Mức độ đóng góp

| MSSV | Họ tên | % đóng góp (tối đa 100%) | Chữ ký |
|---|---|---|---|
| 24120115 | Lê Tấn Phát (nhóm trưởng) | 25% | |
| 24120091 | Lâm Duy Minh | 25% | |
| 24120089 | Tạ Quang Mạnh | 25% | |
| 24120070 | Vương Hữu Khang | 25% | |

### 1.2 Bảng phân công

Mỗi thành viên phụ trách test case thuộc cùng mảng nghiệp vụ đã làm ở PA02 và PA03. Mỗi người khoảng 10 test case.

| MSSV | Họ tên | Test case phụ trách | Đặc tả chi tiết (Mục 2.2) | Phần kế hoạch kiểm thử (Mục 3) và việc khác |
|---|---|---|---|---|
| 24120115 | Lê Tấn Phát | TC01–TC07 (tài khoản, HTTPS, Argon2id, RBAC), TC25 (chặn truy cập báo cáo người khác), TC26 (xóa lượt), TC38 (không gửi thông tin cá nhân sang LLM) | TC03, TC25 | 3.1–3.3, 3.8, 3.10; Phụ lục A, B; ghép tài liệu, mục lục, xuất PDF |
| 24120091 | Lâm Duy Minh | TC08–TC12 (dùng thử, giới hạn QĐ2, tài liệu nguồn), TC14–TC16 (Lớp 1), TC18–TC19 (Lớp 2), TC20 (Lớp 3) | TC10, TC15, TC16, TC19 | Tra cứu trích dẫn bịa của TC15, TC16; trả lời câu hỏi về TC10 (Phụ lục B) |
| 24120089 | Tạ Quang Mạnh | TC22–TC24 (báo cáo, PDF), TC27–TC28 (hàng loạt), TC29–TC31 (báo lỗi, kiểm duyệt), TC32–TC33 (hạn mức, thống kê) | TC24, TC27, TC30 | 3.7, 3.9; chuẩn bị trích dẫn bịa cho TC30 |
| 24120070 | Vương Hữu Khang | TC13 (bóc tách lệch), TC17, TC21 (chịu lỗi CrossRef, LLM), TC34 (hiệu năng), TC35 (độ chính xác), TC36–TC37 (tái lập, bộ đệm), TC39 (chịu tải), TC40 (UAT), TC41 (sao lưu) | TC35 | 3.4–3.6; bộ 120 trích dẫn; bộ công cụ UAT; trả lời 2 câu hỏi (Phụ lục B) |

---

## 2 Test case

### 2.1 Danh sách các test case

Hệ thống có 41 test case (TC01–TC41), phủ toàn bộ 18 yêu cầu chức năng, 11 yêu cầu phi chức năng và 10 quy định nghiệp vụ (xem Phụ lục A). Tên API viết tắt, bỏ tiền tố `/api/v1`.

**Bảng 2.1.** *Danh sách 41 test case*

| STT | Tên test case | Đối tượng test | Ý nghĩa |
|---|---|---|---|
| 1 | **TC01** – Đăng ký, kích hoạt qua email, đăng nhập và đăng xuất | S02, S19, S03; `POST /auth/register`, `/auth/activate`, `/auth/login`, `/auth/logout` | Tài khoản mới ở trạng thái *Chưa kích hoạt*, vai Sinh viên; chỉ đăng nhập được sau khi kích hoạt; đăng xuất thu hồi phiên (U001, U002, U016; FR-01, FR-18) |
| 2 | **TC02** – Từ chối mật khẩu không đạt QĐ9 và không để lộ email đã đăng ký | S02; `POST /auth/register` | Mật khẩu 7 ký tự, `12345678`, `password` bị từ chối kèm lý do; đăng ký bằng email đã có vẫn nhận thông báo đồng nhất, không tạo tài khoản trùng (QĐ9, GĐ-07) |
| 3 | **TC03** – Khóa tạm thời 15 phút sau 5 lần đăng nhập sai liên tiếp | S03; `POST /auth/login`; `users.failed_login_count`, `users.locked_until`; Redis `auth:fail:*` | Chặn dò mật khẩu: sai 4 lần chưa khóa, sai lần thứ 5 thì khóa, trong 15 phút từ chối cả mật khẩu đúng, hết 15 phút tự mở; chỉ khóa tài khoản bị dò (U002; FR-01, QĐ9, NFR-04) |
| 4 | **TC04** – Liên kết kích hoạt và đặt lại mật khẩu: hết hạn, dùng lại, thông báo đồng nhất | S19, S20; `/auth/activate`, `/auth/resend-activation`, `/auth/forgot-password`, `/auth/reset-password`; bảng `email_tokens` | Liên kết 24 giờ, 30 phút chỉ dùng một lần; gửi lại vô hiệu liên kết cũ; quên mật khẩu trả cùng một thông báo cho mọi email; đặt lại thành công thu hồi mọi phiên và gỡ khóa tạm (U016, U017; FR-18) |
| 5 | **TC05** – Tự xóa tài khoản có xác nhận mật khẩu | S21; `DELETE /users/me`; bảng `users`, `checks`, `uploaded_files`, `feedbacks`, `audit_logs` | Xóa hẳn tài khoản, lượt kiểm tra, tệp; phiếu báo lỗi và nhật ký giữ lại nhưng bỏ liên kết (`SET NULL`, GĐ-09); đăng nhập lại bị từ chối (U018; FR-18, QĐ8) |
| 6 | **TC06** – Mã hóa đường truyền HTTPS và lưu mật khẩu bằng Argon2id | Nginx (TLS), bảng `users` | Quét TLS đạt hạng A trở lên, chỉ TLS 1.2+; HTTP chuyển sang HTTPS; 100% `password_hash` là chuỗi `$argon2id$` có salt riêng (NFR-04) |
| 7 | **TC07** – Phân quyền theo vai (RBAC) ở máy chủ và màn hình từ chối quyền | `/admin/*`, `/moderation/*`, `POST /batches`; S17; bảng `security_access_logs` | Sinh viên gọi trực tiếp API quản trị, kiểm duyệt, hàng loạt nhận 403, giao diện hiện S17, mỗi lần truy cập trái quyền được ghi nhật ký (FR-01, NFR-05; U009 1a, U013) |
| 8 | **TC08** – Dùng thử hợp lệ cho khách vãng lai | S01; `POST /guest/checks`; Redis `guest:quota:{ip}:{date}` | Khách dán tối đa 5 trích dẫn, nhận nhãn và mã lý do Lớp 1, bộ đếm tăng 1, không lưu lịch sử, khóa xuất PDF (U003; FR-02, QĐ1) |
| 9 | **TC09** – Chặn dùng thử khi vượt QĐ1 (quá 5 trích dẫn hoặc quá 3 lượt/ngày) | S01; bộ đếm Redis theo IP | Dán 6 trích dẫn bị từ chối ngay, không gọi LLM; lượt thứ 4 trong ngày nhận 429 kèm lời mời đăng ký (U003; FR-02, QĐ1, NFR-10) |
| 10 | **TC10** – Từ chối đầu vào vượt QĐ2 và thiếu xác nhận gửi LLM | S04; `POST /checks`; biểu mẫu BM1 | Từ chối đúng từng vi phạm (định dạng, 10 MB, 10.000 từ, 50 trích dẫn, chưa đồng ý LLM), nêu rõ chỉ số vượt ngưỡng, không trừ hạn mức (U004; FR-03, QĐ2) |
| 11 | **TC11** – Tạo lượt kiểm tra hợp lệ kèm nhiều tài liệu nguồn | S04, S05; `POST /checks`, `GET /checks/{id}/status`; bảng `uploaded_files` | Tải tệp kiểm tra và tài liệu nguồn thành công, tạo tác vụ nền, hiển thị tiến độ 4 công đoạn bằng polling 1,5 giây (U004, U005; FR-03, GĐ-01) |
| 12 | **TC12** – Phát hiện PDF scan không có lớp văn bản | S04; `uploaded_files.has_text_layer` | PDF scan làm tệp kiểm tra bị chặn, không trừ hạn mức; làm tài liệu nguồn thì cảnh báo, câu trích liên quan nhận *Chưa xác minh được* (`L2-NGUON-KHONG-DOC-DUOC`) (U004, U005; FR-03) |
| 13 | **TC13** – Bóc tách bám văn bản, phát hiện lệch tọa độ và sai schema | Mô-đun bóc tách (regex DOI, LLM adapter, bộ kiểm tra bám văn bản) | 100% đầu ra hợp lệ JSON Schema và trùng nguyên văn tại `[char_start, char_end]`; đầu ra giả lập bị sửa 1 ký tự bị phát hiện và gọi lại; không có phán xét đúng sai từ LLM (FR-04, NFR-06) |
| 14 | **TC14** – Lớp 1: trích dẫn thật trên CSDL học thuật và Danh sách trích dẫn thật | Bộ điều phối Lớp 1, adapter CrossRef, Semantic Scholar, OpenAlex; `known_citations` | Bài thật (kể cả tên tác giả viết tắt) nhận *Đã xác minh* (`L1-KHOP-CSDL`) kèm DOI mở được; trích dẫn có trong Danh sách trích dẫn thật nhận `L1-KHOP-DS-THAT` (FR-05, FR-06) |
| 15 | **TC15** – Lớp 1: sai lệch trường, DOI trỏ sai bài, trùng Kho trích dẫn ma | Bộ so khớp trường Lớp 1, bộ đối chiếu dấu vân tay `known_citations` | Sai năm, tác giả, nơi đăng hoặc DOI sai bài nhận *Mâu thuẫn với nguồn* kèm giá trị đúng; trùng Kho ma nhận `L1-TRUNG-KHO-MA` với 0 lệnh gọi CSDL ngoài (FR-05, FR-06, QĐ4) |
| 16 | **TC16** – Lớp 1: trích dẫn bịa không có trên cả 3 CSDL mở | Bộ tra cứu Lớp 1 | Trích dẫn bịa chưa có trong Kho ma nhận *Chưa xác minh được* (`L1-KHONG-TIM-THAY`), cảnh báo cao, liệt kê 3 nguồn đã tra; không bị quy là *Mâu thuẫn với nguồn* (FR-05, QĐ4) |
| 17 | **TC17** – Chịu lỗi khi CSDL học thuật trả 429, 503 hoặc quá thời gian | Client CrossRef, Semantic Scholar, OpenAlex; cơ chế thử lại | Thử lại có giãn cách; vẫn lỗi thì nhãn *Chưa xác minh được* với `L1-KHONG-TRA-CUU`, không lưu đệm lỗi, không suy diễn là bịa (FR-05, NFR-08) |
| 18 | **TC18** – Lớp 2: câu trích khớp 100% và khớp gần đúng từ 90% | Mô-đun so khớp Lớp 2 (khớp chính xác, RapidFuzz) | Khớp 100% nhận `L2-KHOP-NGUYEN-VAN` kèm số trang; khớp 92% ở chế độ *Thông thường* nhận `L2-KHOP-GAN-DUNG` và tô sáng từ khác biệt (FR-07, QĐ6) |
| 19 | **TC19** – Lớp 2: câu trích sai lệch, ngưỡng 95% của chế độ nghiêm ngặt, thiếu tệp nguồn | Mô-đun so khớp Lớp 2, chế độ rủi ro; S06, S18 | Câu trích 85% nhận *Mâu thuẫn với nguồn*; câu 92% đổi nhãn khi sang chế độ nghiêm ngặt; không có tệp nguồn thì *Chưa xác minh được*; không ẩn mục nào (FR-07, FR-10, QĐ6, QĐ7) |
| 20 | **TC20** – Lớp 3: nhận định thiếu nguồn và gợi ý tối đa 5 tài liệu, không gọi LLM | Mô-đun gợi ý Lớp 3; `api_usage_logs` | Nhận định không nguồn luôn *Chưa xác minh được* (`L3-NHAN-DINH-THIEU-NGUON`), tối đa 5 gợi ý; gợi ý không đổi nhãn; 0 lệnh gọi LLM (FR-08, QĐ5, NFR-07) |
| 21 | **TC21** – Chịu lỗi dịch vụ LLM và hoàn hạn mức | LLM adapter, Celery worker, quản lý hạn mức | LLM quá 60 giây hoặc sai schema quá 2 lần: lượt chuyển *Lỗi xử lý* (`failed`), không sinh dữ liệu dở dang, không trừ hạn mức (FR-04, FR-16, NFR-08) |
| 22 | **TC22** – Báo cáo kết quả đủ 3 nhãn và đối chiếu nguồn | S06; `GET /checks/{id}` | Mỗi mục có đúng 1 nhãn, 1 mã lý do tiếng Việt, lớp kiểm chứng; tổng đếm khớp danh sách chi tiết; không ẩn mục (U006; FR-09, QĐ4, QĐ7, NFR-06) |
| 23 | **TC23** – Báo cáo chế độ Học thuật nghiêm ngặt và giao diện 360 px | S18, S11 | Ngưỡng câu trích 95%, nhóm *Cần xử lý khẩn cấp* lên đầu, không ẩn mục, không vỡ khung ở chiều rộng 360 px (U006; FR-10, QĐ7, NFR-09) |
| 24 | **TC24** – Xuất báo cáo PDF và xác thực toàn vẹn PDF | S08; `GET /checks/{id}/pdf`, `GET /reports/{check_code}/verify`; WeasyPrint | PDF đủ 100% mục như màn hình ở cả hai chế độ, đúng dấu tiếng Việt, liên kết mở được, có mã lượt, mã băm, QR (U007; FR-11, QĐ7, GĐ-02) |
| 25 | **TC25** – Chặn truy cập báo cáo, PDF và lượt kiểm tra của người dùng khác | `GET`, `DELETE /checks/{id}`, `/checks/{id}/pdf`, `/checks/{id}/status`; S06; `security_access_logs` | Người dùng A dùng ID lượt của B nhận 403 hoặc 404, không lộ dữ liệu, không xóa được, có ghi nhật ký an ninh (U006–U008; FR-12, NFR-05, QĐ8) |
| 26 | **TC26** – Xóa lượt kiểm tra và tự xóa tệp sau 30 ngày | S09; `DELETE /checks/{id}`; tác vụ celery-beat 02:30; `uploaded_files`, `checks` | Bấm xóa: báo cáo, mục và tệp bị xóa vĩnh viễn; quá 30 ngày: chỉ xóa tệp và văn bản gốc, giữ báo cáo và mã QR (U008; FR-12, QĐ8, GĐ-03) |
| 27 | **TC27** – Kiểm tra hàng loạt 30 tệp và cô lập lỗi từng tệp | S10; `POST /batches`, `GET /batches/{id}`; hàng đợi `batch_check` | Chỉ Giảng viên dùng được; 1 tệp hỏng không làm dừng 29 tệp còn lại; đóng trình duyệt vẫn giữ tiến độ; mỗi tệp tính 1 lượt (U009; FR-13, QĐ3, GĐ-10) |
| 28 | **TC28** – Từ chối hàng loạt khi quá 30 tệp hoặc không đủ hạn mức | S10; `POST /batches` | Chọn 31 tệp hoặc số lượt còn lại ít hơn số tệp thì bị từ chối, không gọi LLM, không trừ hạn mức (U009 4a; FR-13, QĐ3, GĐ-10) |
| 29 | **TC29** – Gửi phiếu báo lỗi kết quả và chặn báo trùng | S07; `POST /check-items/{item_id}/feedbacks`; bảng `feedbacks` | Phiếu lưu ở *Chờ duyệt* với loại lỗi, giải trình 10–1000 ký tự, bằng chứng; nhãn gốc không đổi; gửi lần hai cho cùng mục nhận 409 (U010; FR-14, QĐ10) |
| 30 | **TC30** – Duyệt báo lỗi, xác nhận trích dẫn bịa và cập nhật Kho trích dẫn ma | S12, S13; `/moderation/feedbacks/{id}/claim`, `/decide` | Mở phiếu khóa 30 phút; chấp nhận thì thêm vào Kho ma, ghi audit log, báo người gửi; lượt sau nhận diện ngay từ Kho ma (U010, U011; FR-14, FR-15, QĐ10, GĐ-11) |
| 31 | **TC31** – Từ chối báo lỗi và quản lý Kho trích dẫn ma, Danh sách trích dẫn thật | S12, S13; `/moderation/citations` | Từ chối bắt buộc có lý do; xác nhận trích dẫn thật bắt buộc có bằng chứng; mọi thao tác sửa, chuyển kho, gỡ đều ghi audit log (U011, U012; FR-15, QĐ10) |
| 32 | **TC32** – Quản lý người dùng, phân vai và hạn mức theo vai | S14, S15; `/admin/users`, `/admin/quotas/*` | Khóa tài khoản hủy ngay mọi phiên; hạn mức mặc định SV 10, GV 60, Moderator và Admin 20 lượt/ngày; đổi hạn mức có hiệu lực ngay lượt kế tiếp (U013, U014; FR-16, GĐ-06) |
| 33 | **TC33** – Thống kê lượt kiểm tra, token LLM và cảnh báo 80% ngân sách | S16; `GET /admin/stats` | Số lượt, token, chi phí khớp `api_usage_logs`; chi phí từ 8 USD (80% của 10 USD) hiện cảnh báo viền đỏ (U015; FR-17, NFR-10) |
| 34 | **TC34** – Thời gian xử lý 20 trích dẫn không quá 30 giây | Luồng kiểm tra đơn `POST /checks` (Redis trống) | Chạy 20 lượt độc lập, ít nhất 19/20 lượt hoàn tất trong 30 giây; thanh tiến độ cập nhật liên tục (U004; NFR-01) |
| 35 | **TC35** – Độ chính xác phát hiện trích dẫn trên bộ chuẩn 120 trích dẫn | Luồng bóc tách và Lớp 1 | Phát hiện ít nhất 54/60 trích dẫn bịa; báo nhầm trích dẫn thật thành *Mâu thuẫn với nguồn* không quá 3/60 (U004; FR-05, FR-06, NFR-02) |
| 36 | **TC36** – Tính tái lập của 3 lớp tất định qua 3 lần chạy | Lớp 1, 2, 3; `api_usage_logs` | 3 lần chạy cùng bộ 50 trích dẫn cho nhãn và mã lý do trùng 100%; 0 lệnh gọi LLM từ 3 lớp kiểm chứng (U004; NFR-07) |
| 37 | **TC37** – Hiệu quả bộ đệm Redis 7 ngày và chi phí API không quá 10 USD | Redis `acad:*` (GĐ-04), `api_usage_logs`, S16 | Kiểm tra lại cùng danh mục lần 2 sinh 0 lệnh gọi CSDL ngoài; TTL 604.800 giây; chi phí LLM lũy kế tại M4 không quá 10 USD (FR-17, NFR-10) |
| 38 | **TC38** – Không gửi thông tin định danh cá nhân sang LLM | LLM adapter; gói tin gửi đi (ghi qua proxy kiểm thử); `api_usage_logs` | Văn bản có họ tên, email, MSSV của chủ tài khoản: 100% payload gửi LLM không chứa các chuỗi này và không mang định danh tài khoản (QĐ8, NFR-05) |
| 39 | **TC39** – Chịu tải 30 người dùng đồng thời trong 10 phút | Toàn hệ thống trên VPS 2 vCPU, 4 GB RAM (k6) | 30 người dùng ảo thao tác liên tục: lỗi HTTP 5xx bằng 0%, ít nhất 95% yêu cầu giao diện phản hồi dưới 3 giây, không container nào hết bộ nhớ (NFR-03) |
| 40 | **TC40** – Kiểm thử chấp nhận (UAT) với 10 sinh viên chưa dùng VeriCite | Giao diện tiếng Việt trên máy tính và điện thoại 360 px; phiếu khảo sát | Ít nhất 8/10 sinh viên tự hoàn tất một lượt kiểm tra và giải thích đúng 3 nhãn trong 5 phút; giao diện không vỡ trên Chrome, Edge, Firefox, Safari (NFR-09) |
| 41 | **TC41** – Sao lưu hằng ngày và diễn tập khôi phục CSDL | Cron `pg_dump` 02:00, 7 bản sao lưu, `pg_restore` | Luôn có đủ 7 bản gần nhất; khôi phục bản ngày D vào Staging cho dữ liệu nguyên vẹn đúng thời điểm D (RPO không quá 24 giờ) (NFR-11) |

**Bảng 2.2.** *Theo dõi thực thi 41 test case*

Nhóm chưa có phần mềm VeriCite chạy được, nên cột *Kết quả chạy* ở bảng này và hai dòng Actual Output, Result ở Mục 2.2 để trống. Khi có phần mềm, người phụ trách chạy và điền kết quả.

| Mã TC | Người phụ trách | Ưu tiên | Loại kiểm thử | Kết quả chạy |
|---|---|---|---|---|
| TC01 | Lê Tấn Phát | Rất cao | Chức năng, luồng chính |  |
| TC02 | Lê Tấn Phát | Cao | Giá trị biên, bảo mật |  |
| TC03 | Lê Tấn Phát | Rất cao | Bảo mật, chuyển trạng thái |  |
| TC04 | Lê Tấn Phát | Cao | Chức năng, chuyển trạng thái |  |
| TC05 | Lê Tấn Phát | Cao | Chức năng, quyền riêng tư |  |
| TC06 | Lê Tấn Phát | Rất cao | Bảo mật |  |
| TC07 | Lê Tấn Phát | Rất cao | Phân quyền |  |
| TC08 | Lâm Duy Minh | Cao | Chức năng |  |
| TC09 | Lâm Duy Minh | Cao | Giá trị biên, hạn mức |  |
| TC10 | Lâm Duy Minh | Rất cao | Giá trị biên, hợp lệ đầu vào |  |
| TC11 | Lâm Duy Minh | Rất cao | Chức năng, luồng chính |  |
| TC12 | Lâm Duy Minh | Cao | Ngoại lệ đầu vào |  |
| TC13 | Vương Hữu Khang | Rất cao | Tích hợp, bám văn bản |  |
| TC14 | Lâm Duy Minh | Rất cao | Nghiệp vụ Lớp 1 |  |
| TC15 | Lâm Duy Minh | Rất cao | Nghiệp vụ Lớp 1 |  |
| TC16 | Lâm Duy Minh | Rất cao | Nghiệp vụ Lớp 1 |  |
| TC17 | Vương Hữu Khang | Rất cao | Chịu lỗi |  |
| TC18 | Lâm Duy Minh | Cao | Nghiệp vụ Lớp 2 |  |
| TC19 | Lâm Duy Minh | Rất cao | Nghiệp vụ Lớp 2, giá trị biên |  |
| TC20 | Lâm Duy Minh | Cao | Nghiệp vụ Lớp 3 |  |
| TC21 | Vương Hữu Khang | Rất cao | Chịu lỗi |  |
| TC22 | Tạ Quang Mạnh | Rất cao | Chức năng, giao diện |  |
| TC23 | Tạ Quang Mạnh | Cao | Chức năng, giao diện |  |
| TC24 | Tạ Quang Mạnh | Rất cao | Chức năng |  |
| TC25 | Lê Tấn Phát | Rất cao | Phân quyền, bảo mật |  |
| TC26 | Lê Tấn Phát | Cao | Chức năng, quyền riêng tư |  |
| TC27 | Tạ Quang Mạnh | Cao | Chức năng, chịu lỗi |  |
| TC28 | Tạ Quang Mạnh | Cao | Giá trị biên, hạn mức |  |
| TC29 | Tạ Quang Mạnh | Cao | Chức năng |  |
| TC30 | Tạ Quang Mạnh | Rất cao | Chức năng, chuyển trạng thái |  |
| TC31 | Tạ Quang Mạnh | Cao | Chức năng |  |
| TC32 | Tạ Quang Mạnh | Cao | Chức năng, phân quyền |  |
| TC33 | Tạ Quang Mạnh | Trung bình | Chức năng |  |
| TC34 | Vương Hữu Khang | Rất cao | Hiệu năng |  |
| TC35 | Vương Hữu Khang | Rất cao | Độ chính xác |  |
| TC36 | Vương Hữu Khang | Cao | Tái lập |  |
| TC37 | Vương Hữu Khang | Cao | Chi phí, bộ đệm |  |
| TC38 | Lê Tấn Phát | Rất cao | Quyền riêng tư |  |
| TC39 | Vương Hữu Khang | Cao | Chịu tải |  |
| TC40 | Vương Hữu Khang | Cao | Chấp nhận người dùng |  |
| TC41 | Vương Hữu Khang | Trung bình | Sao lưu, khôi phục |  |

### 2.2 Đặc tả các test case

Mười test case dưới đây là quan trọng nhất: chúng kiểm tra trực tiếp các quy tắc mà nếu sai sẽ gây lỗi mức S1 hoặc S2 (Mục 3.7): gán nhãn ba lớp, không quy chụp trích dẫn là bịa, bảo vệ dữ liệu giữa các tài khoản, chống dò mật khẩu và độ chính xác của toàn hệ thống.

#### 2.2.1 Test case TC03

| Test case | TC03 – Khóa tạm thời 15 phút sau 5 lần đăng nhập sai liên tiếp |
|---|---|
| Related Use case | U002 (Đăng nhập / đăng xuất), kịch bản phụ 4a, 4b; FR-01 (tiêu chí 3), QĐ9, NFR-04 (tiêu chí 3); sơ đồ trạng thái Tài khoản (PA02 Mục 4.4.3, dòng 4, 6, 7): *Đang hoạt động* → *Bị khóa tạm thời* → *Đang hoạt động* |
| Context | • Môi trường Staging, HTTPS hoạt động, đồng hồ máy chủ đã đồng bộ NTP.<br>• Tài khoản A `tc03_a@test.vericite.local`, vai Sinh viên, đã kích hoạt: `status = active`, `failed_login_count = 0`, `locked_until = NULL`; khóa Redis `auth:fail:{sha256(email A)}` chưa tồn tại.<br>• Tài khoản đối chứng B `tc03_b@test.vericite.local`, `status = active`.<br>• Người kiểm thử có quyền đọc bảng `users`, `user_sessions`, `security_access_logs` và Redis trên Staging. |
| Input Data | • Email: `tc03_a@test.vericite.local`.<br>• Mật khẩu đúng: `mua-thu-ha-noi-2026` (16 ký tự, không nằm trong danh sách mật khẩu phổ biến, đạt QĐ9).<br>• 5 mật khẩu sai khác nhau: `sai-mat-khau-01` … `sai-mat-khau-05`.<br>• Gọi là T5 thời điểm gửi lần sai thứ 5. |
| Expected Output | • **Lần sai 1–4:** HTTP `401`; S03 hiện thông báo chung *"Email hoặc mật khẩu không chính xác"*, không nói trường nào sai; `failed_login_count` lần lượt là 1, 2, 3, 4; `status` vẫn `active` (chưa khóa ở lần 4).<br>• **Lần sai 5:** HTTP `423`; `status = locked_temporary`, `failed_login_count = 5`, `locked_until` = T5 + 15 phút (lệch không quá 5 giây); S03 hiện *"Tài khoản tạm thời bị khóa đăng nhập trong 15 phút do nhập sai mật khẩu 5 lần liên tiếp. Vui lòng thử lại sau"* kèm thời gian còn lại.<br>• **Mật khẩu đúng trong lúc khóa** (qua S03 và gọi thẳng API bằng `curl`): cả hai nhận HTTP `423`, không có access token hay refresh token, không thêm bản ghi `user_sessions`; `locked_until` giữ nguyên, không bị đẩy lùi.<br>• **Tài khoản B:** đăng nhập được (HTTP `200`) trong lúc A đang khóa, tức là chỉ khóa tài khoản bị dò, không khóa theo máy hay theo IP.<br>• **Mật khẩu đúng sau T5 + 15 phút:** HTTP `200`, cấp JWT access và refresh; `status = active`, `failed_login_count = 0`, `locked_until = NULL`; khóa Redis của A không còn.<br>• **Nhật ký:** `security_access_logs` có 5 bản ghi `LOGIN_FAILED` và 1 bản ghi `ACCOUNT_LOCKED` của A, có IP và thời điểm; không bản ghi nào chứa mật khẩu đã nhập. |
| Test steps | 1. Truy vấn `users` và Redis, xác nhận trạng thái ban đầu của A như phần Context.<br>2. Mở S03, nhập email A và `sai-mat-khau-01`, bấm **Đăng nhập**. Ghi mã HTTP (DevTools, thẻ Network) và thông báo; đọc `failed_login_count`.<br>3. Lặp bước 2 với `sai-mat-khau-02` đến `sai-mat-khau-04`. Sau lần 4 kiểm tra `status` vẫn là `active`.<br>4. Nhập `sai-mat-khau-05`, ghi lại T5, thông báo và các cột `status`, `failed_login_count`, `locked_until`.<br>5. Khoảng 1 phút sau T5, nhập mật khẩu đúng trên S03; tiếp đó gọi `POST /api/v1/auth/login` bằng `curl` với mật khẩu đúng. Đếm bản ghi `user_sessions` của A và đọc lại `locked_until`.<br>6. Trên một trình duyệt khác (cùng máy, cùng IP), đăng nhập tài khoản B.<br>7. Chờ đến T5 + 15 phút 30 giây, không sửa tay CSDL hay xóa khóa Redis, rồi đăng nhập A bằng mật khẩu đúng.<br>8. Truy vấn `users`, Redis và `security_access_logs` để đối chiếu với kết quả mong muốn. |
| Actual Output | |
| Result | |

#### 2.2.2 Test case TC10

| Test case | TC10 – Từ chối đầu vào vượt giới hạn QĐ2 (định dạng, 10 MB, 10.000 từ, 50 trích dẫn) và thiếu xác nhận gửi LLM |
|---|---|
| Related Use case | U004 (luồng phụ 4a), U005 (luồng phụ 3a); FR-03, QĐ2, BM1, NFR-08 |
| Context | • Người dùng đã đăng nhập bằng tài khoản Sinh viên `sv_test@student.hcmus.edu.vn`, trạng thái *Đang hoạt động*.<br>• Hạn mức còn lại trong ngày trước khi kiểm thử là `7 / 10` lượt.<br>• Người dùng đang ở màn hình S04 – Kiểm tra mới; backend, PostgreSQL và Redis hoạt động bình thường. |
| Input Data | Năm bộ dữ liệu vi phạm độc lập:<br>1. **10A – sai định dạng:** tệp `anh-chup.png` (350 KB).<br>2. **10B – vượt 10 MB:** tệp `Luan-van-ban-day-du.pdf` (14,2 MB, có lớp văn bản).<br>3. **10C – vượt 10.000 từ:** tệp `Ban-thao.docx` (1,2 MB, đúng 10.001 từ).<br>4. **10D – vượt 50 trích dẫn:** tệp `Danh-muc-55-trich-dan.txt` (18 KB, 1.450 từ, 55 mục đánh số `[1]`–`[55]`).<br>5. **10E – thiếu xác nhận LLM:** văn bản hợp lệ 300 từ, 3 trích dẫn, không đánh dấu ô "Tôi đồng ý gửi văn bản tới dịch vụ LLM bên ngoài để bóc tách thông tin". |
| Expected Output | • **10A:** bị từ chối ở giao diện và API (`400`/`422`): "anh-chup.png: định dạng không hỗ trợ. Chỉ nhận PDF, DOCX, TXT."<br>• **10B:** bị từ chối: "Luan-van-ban-day-du.pdf: 14,2 MB vượt giới hạn 10 MB."<br>• **10C:** không tạo lượt: "Ban-thao.docx: 10.001 từ, vượt giới hạn 10.000 từ."<br>• **10D:** không tạo lượt, nêu rõ số trích dẫn vượt ngưỡng, ví dụ "Phát hiện 55 trích dẫn, vượt giới hạn 50 trích dẫn mỗi lượt"; không chạy Lớp 1–3. Danh mục đánh số được đếm bằng bộ đếm tất định nên không gọi LLM (Phụ lục B, câu 4).<br>• **10E:** nút **Bắt đầu kiểm tra** bị vô hiệu hóa; gọi thẳng `POST /api/v1/checks` với `llm_consent_given=false` nhận `400`.<br>• **Sau cả 5 trường hợp:** không có lượt nào trong `checks` hay trên S09; hạn mức còn lại giữ nguyên `7 / 10`; `api_usage_logs` có 0 lời gọi CSDL học thuật và 0 lời gọi LLM. |
| Test steps | 1. Đăng nhập, mở S04, ghi nhận thẻ hạn mức `7 / 10`.<br>2. Ở tab **Tải tệp**, chọn `anh-chup.png` (10A); quan sát thông báo và trạng thái nút **Bắt đầu kiểm tra**.<br>3. Chọn `Luan-van-ban-day-du.pdf` (10B); quan sát thông báo.<br>4. Chọn `Ban-thao.docx` (10C), đánh dấu ô đồng ý LLM, bấm **Bắt đầu kiểm tra**; quan sát phản hồi.<br>5. Chọn `Danh-muc-55-trich-dan.txt` (10D), đánh dấu ô đồng ý LLM, bấm **Bắt đầu kiểm tra**; quan sát phản hồi.<br>6. Ở tab **Dán văn bản**, dán đoạn 300 từ, để trống ô đồng ý (10E); kiểm tra nút; gọi thẳng `POST /api/v1/checks` với `llm_consent_given=false`.<br>7. Tải lại S04, mở S09 và truy vấn `api_usage_logs` để đối chiếu hạn mức và số lời gọi API. |
| Actual Output | |
| Result | |

#### 2.2.3 Test case TC15

| Test case | TC15 – Lớp 1 phát hiện trích dẫn có thật bị sai trường, DOI trỏ sang bài khác và trích dẫn trùng Kho trích dẫn ma |
|---|---|
| Related Use case | U004 (luồng phụ 6a, 6c), U006; FR-05, FR-06, QĐ4, NFR-06, NFR-07, NFR-10 |
| Context | • Người dùng đã đăng nhập vai Sinh viên, còn hạn mức, đang ở S04.<br>• Bảng `known_citations` có sẵn bản ghi `GH-0117` (`list_type = 'ghost'`, `status = 'confirmed_ghost'`): `Phạm, Q. A. (2021). Neural citation graphs can replace peer review. AI Review Letters, 7, 101–109.`<br>• Có kết nối tới CrossRef, Semantic Scholar, OpenAlex; bộ đệm Redis đã xóa trước khi chạy. |
| Input Data | Văn bản dán trực tiếp, chế độ *Thông thường*, đã đánh dấu đồng ý gửi LLM, gồm 3 trích dẫn:<br>1. **Sai năm (bài thật năm 2023 bị ghi 2021):** `Walters, W. H., & Wilder, E. I. (2021). Fabrication and errors in the bibliographic citations generated by ChatGPT. Scientific Reports, 13, 14045. https://doi.org/10.1038/s41598-023-41032-5`<br>2. **DOI trỏ sang bài khác:** `Vaswani, A., Shazeer, N., Parmar, N., et al. (2017). Attention Is All You Need. Advances in Neural Information Processing Systems, 30. https://doi.org/10.1038/s41598-023-41032-5`<br>3. **Trùng Kho ma `GH-0117`, cố ý đổi chữ hoa thường và dấu câu:** `pham, q. a. (2021) NEURAL CITATION GRAPHS CAN REPLACE PEER REVIEW. AI Review Letters, 7: 101-109` |
| Expected Output | Màn S06 có 3 mục, cả 3 mang nhãn *Mâu thuẫn với nguồn*:<br>1. **Trích dẫn 1:** Lớp 1 (CSDL học thuật), mã `L1-SAI-TRUONG`; chỉ rõ "Năm xuất bản: ghi 2021, giá trị đúng là 2023"; liên kết DOI mở được.<br>2. **Trích dẫn 2:** Lớp 1, mã `L1-DOI-SAI-BAI`; giải thích DOI `10.1038/s41598-023-41032-5` trỏ tới bài "Fabrication and errors in the bibliographic citations generated by ChatGPT" (Walters & Wilder, 2023), không khớp tiêu đề và tác giả đã trích.<br>3. **Trích dẫn 3:** Lớp 1 (Kho trích dẫn ma), mã `L1-TRUNG-KHO-MA`; biểu ngữ "Đã được xác nhận là trích dẫn bịa", dẫn chiếu `GH-0117`; `api_usage_logs` ghi 0 lệnh gọi CrossRef, Semantic Scholar, OpenAlex cho trích dẫn này (FR-05 tiêu chí 2). |
| Test steps | 1. Xác nhận `GH-0117` đang ở `confirmed_ghost` (màn S13 hoặc bảng `known_citations`).<br>2. Đăng nhập Sinh viên, mở S04, tab **Dán văn bản**, dán 3 trích dẫn.<br>3. Chọn *Thông thường*, đánh dấu đồng ý gửi LLM, bấm **Bắt đầu kiểm tra** (`POST /api/v1/checks`).<br>4. Theo dõi S05 đến khi chuyển sang S06.<br>5. Kiểm tra từng thẻ kết quả: nhãn, mã lý do, trường sai và giá trị đúng, cảnh báo `GH-0117`, liên kết DOI.<br>6. Truy vấn `api_usage_logs` theo `check_id` vừa tạo để xác nhận trích dẫn 3 không phát sinh yêu cầu ra 3 CSDL ngoài. |
| Actual Output | |
| Result | |

#### 2.2.4 Test case TC16

| Test case | TC16 – Lớp 1 với trích dẫn bịa hoàn toàn, chưa có trong Kho trích dẫn ma, không tìm thấy trên CrossRef, Semantic Scholar, OpenAlex |
|---|---|
| Related Use case | U004 (luồng phụ 6d), U006 (luồng phụ 6b); FR-05 (tiêu chí 3), QĐ4, NFR-06, NFR-07 |
| Context | • Người dùng đã đăng nhập vai Sinh viên, còn hạn mức, đang ở S04.<br>• Trích dẫn mục tiêu không có trong Kho trích dẫn ma và Danh sách trích dẫn thật; đã được tra thủ công là không tồn tại trên 3 CSDL (Phụ lục C).<br>• Cả 3 CSDL hoạt động bình thường (trả `200` với danh sách rỗng hoặc không khớp). |
| Input Data | Văn bản dán trực tiếp, chế độ *Thông thường*, đã đánh dấu đồng ý gửi LLM, gồm 2 trích dẫn:<br>1. **Trích dẫn bịa mục tiêu:** `Trần, T. H., & Lee, J. (2022). A two-step verification workflow for AI research assistants. Journal of Applied Scholarly AI, 4(2), 55–71.`<br>2. **Trích dẫn thật đối chứng** (chứng minh kết nối CSDL bình thường): `Walters, W. H., & Wilder, E. I. (2023). Fabrication and errors in the bibliographic citations generated by ChatGPT. Scientific Reports, 13, 14045. https://doi.org/10.1038/s41598-023-41032-5` |
| Expected Output | Màn S06 có 2 mục (đếm: 1 *Đã xác minh*, 1 *Chưa xác minh được*, 0 *Mâu thuẫn với nguồn*):<br>1. **Trích dẫn đối chứng:** *Đã xác minh* (`L1-KHOP-CSDL`).<br>2. **Trích dẫn bịa mục tiêu:**<br>• Nhãn *Chưa xác minh được*; **không** bị gán *Mâu thuẫn với nguồn* hay kết luận là bịa (QĐ4).<br>• Mức cảnh báo cao, xếp trước mục *Đã xác minh*.<br>• Lớp 1 (CSDL học thuật), mã `L1-KHONG-TIM-THAY`.<br>• Giải thích: "Không tìm thấy bản ghi phù hợp ở CSDL nào. Chưa đủ căn cứ để kết luận đây là trích dẫn bịa."<br>• Liệt kê nguồn đã tra: CrossRef (0 kết quả), Semantic Scholar (0), OpenAlex (0).<br>• Có nút **Báo kết quả sai**.<br>3. **Tái lập (NFR-07):** chạy lần 2 với cùng đầu vào cho cùng nhãn và mã lý do; Lớp 1 không gọi LLM. |
| Test steps | 1. Ở S13 hoặc bảng `known_citations`, xác nhận dấu vân tay của trích dẫn mục tiêu chưa có trong cả hai kho.<br>2. Đăng nhập Sinh viên, mở S04, dán 2 trích dẫn, đánh dấu đồng ý gửi LLM, bấm **Bắt đầu kiểm tra**.<br>3. Chờ S05 hoàn tất và chuyển sang S06.<br>4. Kiểm tra trích dẫn đối chứng đạt *Đã xác minh*.<br>5. Kiểm tra thẻ của trích dẫn mục tiêu theo từng ý ở Expected Output.<br>6. Mở `api_usage_logs`: hệ thống đã gửi truy vấn tới cả 3 CSDL và nhận `200` (không phải lỗi mạng `L1-KHONG-TRA-CUU`).<br>7. Chạy lại lần 2 và so sánh nhãn, mã lý do. |
| Actual Output | |
| Result | |

#### 2.2.5 Test case TC19

| Test case | TC19 – Lớp 2 phát hiện câu trích bị sửa, đổi nhãn theo ngưỡng 90% và 95% của hai chế độ và xử lý khi thiếu tài liệu nguồn |
|---|---|
| Related Use case | U004 (bước 7, luồng phụ 7a), U005 (luồng phụ 5a, 5b), U006 (4a, 6a); FR-07, FR-10, QĐ6, QĐ7, NFR-06, NFR-07 |
| Context | • Người dùng đã đăng nhập vai Sinh viên, còn ít nhất 3 lượt.<br>• Tệp nguồn `Bao-cao-khao-sat-trich-dan-2025.pdf` (2,4 MB, 48 trang, có lớp văn bản) chứa:<br>• Trang 12, đoạn 2: "Mô hình ngôn ngữ lớn có thể tạo ra trích dẫn trông hợp lệ nhưng không tồn tại trên thực tế."<br>• Trang 27, đoạn 1: "Có tới 18% trích dẫn do mô hình tạo ra không thể truy vết tới nguồn gốc."<br>• Trang 31, đoạn 3: "Quá trình xác minh trích dẫn cần dựa trên các cơ sở dữ liệu thư tịch mở để bảo đảm tính tái lập." |
| Input Data | Cùng một đoạn văn gồm 3 câu trích nguyên văn (đã đánh dấu đồng ý gửi LLM):<br>• **Câu A (khớp 100% trang 12):** "Mô hình ngôn ngữ lớn có thể tạo ra trích dẫn trông hợp lệ nhưng không tồn tại trên thực tế."<br>• **Câu B (số liệu bị sửa 18% → 55%, tương đồng khoảng 85% với trang 27):** "Có tới 55% trích dẫn do mô hình tạo ra không thể truy vết tới nguồn gốc."<br>• **Câu C ("bảo đảm" → "nâng cao", tương đồng 92% với trang 31):** "Quá trình xác minh trích dẫn cần dựa trên các cơ sở dữ liệu thư tịch mở để nâng cao tính tái lập."<br>Ba lượt chạy:<br>1. **Lượt 1:** có tệp nguồn, chế độ *Thông thường* (ngưỡng 90%).<br>2. **Lượt 2:** có tệp nguồn, chế độ *Học thuật nghiêm ngặt* (ngưỡng 95%).<br>3. **Lượt 3:** không tải tệp nguồn, chế độ *Thông thường*. |
| Expected Output | • **Lượt 1 (S06), 3 mục: 2 *Đã xác minh*, 1 *Mâu thuẫn với nguồn*:**<br>• Câu A: *Đã xác minh* (`L2-KHOP-NGUYEN-VAN`), "100% · trang 12".<br>• Câu B: *Mâu thuẫn với nguồn* (`L2-SAI-LECH-CAU-TRICH`), "85% · trang 27", hiện trích đoạn gốc, tô sáng `55%` đối chiếu `18%`.<br>• Câu C: *Đã xác minh* (`L2-KHOP-GAN-DUNG`), "92% · trang 31", vẫn tô sáng "nâng cao" đối chiếu "bảo đảm" vì dưới 100% (QĐ6).<br>• **Lượt 2 (S18), vẫn 3 mục, không ẩn mục nào (QĐ7): 1 *Đã xác minh*, 2 *Mâu thuẫn với nguồn*:**<br>• Câu A giữ *Đã xác minh*; câu B giữ *Mâu thuẫn với nguồn*.<br>• Câu C (92% < 95%) chuyển sang *Mâu thuẫn với nguồn* (`L2-SAI-LECH-CAU-TRICH`).<br>• Câu B và C được gom lên đầu trong nhóm "Cần xử lý khẩn cấp (2)"; tiêu đề ghi "Học thuật nghiêm ngặt (ngưỡng câu trích 95%)".<br>• **Lượt 3:** cả 3 câu nhận *Chưa xác minh được* (`L2-NGUON-KHONG-DOC-DUOC`), ghi chú chưa có tài liệu nguồn; không mục nào bị gán *Mâu thuẫn với nguồn*. |
| Test steps | 1. Đăng nhập Sinh viên, mở S04, dán văn bản chứa câu A, B, C.<br>2. Tải tệp nguồn, chọn *Thông thường*, đánh dấu đồng ý gửi LLM, bấm **Bắt đầu kiểm tra** (lượt 1).<br>3. Ở S06, kiểm tra nhãn, phần trăm, số trang và vùng tô sáng của 3 câu.<br>4. Mở lại S04 với cùng văn bản và tệp nguồn, chọn *Học thuật nghiêm ngặt*, chạy lượt 2.<br>5. Ở S18, xác nhận vẫn đủ 3 mục, câu C đã đổi nhãn và nhóm "Cần xử lý khẩn cấp (2)" nằm trên cùng.<br>6. Mở lại S04, dán cùng văn bản nhưng không tải tệp nguồn, chạy lượt 3; kiểm tra cả 3 mục.<br>7. Kiểm tra `api_usage_logs`: bước so khớp Lớp 2 ở cả 3 lượt có 0 lệnh gọi LLM. |
| Actual Output | |
| Result | |

#### 2.2.6 Test case TC24

| Test case | TC24 – Xuất báo cáo PDF và kiểm tra xác thực toàn vẹn PDF |
|---|---|
| Related Use case | U007 (Xuất báo cáo PDF), U006 (Xem báo cáo kết quả); FR-10, FR-11, QĐ7, GĐ-02, GĐ-12 |
| Context | Người dùng đã đăng nhập vai Sinh viên; có sẵn lượt kiểm tra hoàn tất `VC-2026-00042` gồm 8 mục (3 *Đã xác minh*, 2 *Chưa xác minh được*, 3 *Mâu thuẫn với nguồn*), trong đó có 1 câu trích tương đồng 92% với tài liệu nguồn. Kiểm thử trên cả hai chế độ *Thông thường* và *Học thuật nghiêm ngặt*. |
| Input Data | • Tài khoản Sinh viên hợp lệ.<br>• Lượt kiểm tra ở chế độ *Thông thường* (ngưỡng 90%) và lượt kiểm tra lại cùng văn bản ở chế độ *Học thuật nghiêm ngặt* (ngưỡng 95%).<br>• Thao tác bấm **Xuất PDF** trên S06 và S18 (`GET /api/v1/checks/{id}/pdf`). |
| Expected Output | • **PDF 1 (*Thông thường*):** tải được tệp `.pdf` hợp lệ; dấu tiếng Việt hiển thị đúng (phông Be Vietnam Pro); phần đầu có Check ID, thời điểm, tên tài khoản, chế độ *Thông thường*; khối xác thực GĐ-02 có mã lượt, mã băm SHA-256 rút gọn, mã QR; khối tóm tắt tổng 8 mục; đủ 8 mục, không ẩn mục *Chưa xác minh được* hay *Mâu thuẫn với nguồn*; câu trích 92% mang nhãn *Đã xác minh*; liên kết URL, DOI bấm mở được.<br>• **PDF 2 (*Học thuật nghiêm ngặt*):** ghi rõ chế độ; vẫn đủ 8 mục (QĐ7); câu trích 92% chuyển sang *Mâu thuẫn với nguồn*; mọi mục *Mâu thuẫn với nguồn* và *Chưa xác minh được* được gom lên đầu trong nhóm "Cần xử lý khẩn cấp".<br>• **Mã QR:** mở trang `GET /api/v1/reports/VC-2026-00042/verify`, hiện đúng mã lượt, thời điểm, chế độ, số lượng 3 nhãn và mã băm rút gọn trùng với mã in trên PDF. |
| Test steps | 1. Đăng nhập Sinh viên, mở báo cáo chế độ *Thông thường* (S06).<br>2. Bấm **Xuất PDF** để mở màn xem trước S08; kiểm tra thông tin chung và khối xác thực.<br>3. Bấm **Tải tệp PDF**, mở tệp bằng trình đọc PDF.<br>4. Kiểm tra phông tiếng Việt, tổng số mục, từng nhãn, mã lý do; bấm thử 1 liên kết URL hoặc DOI.<br>5. Quét mã QR, đối chiếu trang xác thực với PDF.<br>6. Lặp bước 1–4 với lượt chế độ *Học thuật nghiêm ngặt* (S18). |
| Actual Output | |
| Result | |

#### 2.2.7 Test case TC25

| Test case | TC25 – Chặn truy cập báo cáo, PDF và lượt kiểm tra của người dùng khác (kiểm tra quyền sở hữu tài nguyên) |
|---|---|
| Related Use case | U006 (Xem báo cáo), U007 (Xuất PDF), U008 (Xem / xóa lịch sử); FR-12 (tiêu chí 1), NFR-05 (tiêu chí 1), QĐ8 |
| Context | • Môi trường Staging. Hai tài khoản Sinh viên đang hoạt động: A `tc25_a@test.vericite.local`, B `tc25_b@test.vericite.local`.<br>• B có lượt hoàn tất `VC-2026-00077` (UUID ký hiệu `{id_B}`), gồm 4 mục (mục đầu tiên ký hiệu `{item_B}`) và 1 tệp tài liệu nguồn đã tải lên.<br>• A có lượt hoàn tất của riêng mình (`{id_A}`) để đối chứng.<br>• Người kiểm thử biết `{id_B}` và `{item_B}` (lấy từ phiên của B), A thì không được cấp quyền gì với lượt này. |
| Input Data | Access token của A và các yêu cầu sau, mỗi yêu cầu dùng `{id_B}`:<br>1. `GET /api/v1/checks/{id_B}`<br>2. `GET /api/v1/checks/{id_B}/status`<br>3. `GET /api/v1/checks/{id_B}/pdf`<br>4. `DELETE /api/v1/checks/{id_B}`<br>5. `POST /api/v1/check-items/{item_B}/feedbacks` (loại lỗi `wrong_label`, giải trình hợp lệ 20 ký tự)<br>6. Mở URL màn S06 của lượt B trên trình duyệt đã đăng nhập A.<br>7. `GET /api/v1/checks` bằng token của A.<br>8. Yêu cầu 1 nhưng không gửi token.<br>9. Đối chứng: `GET /api/v1/checks/{id_A}` bằng token của A. |
| Expected Output | • **Yêu cầu 1–5:** máy chủ trả `403` hoặc `404` (cùng một kiểu cho mọi trường hợp); nội dung phản hồi không chứa tiêu đề, nhãn, nội dung mục, tên tệp hay email của B.<br>• **Yêu cầu 4:** lượt của B vẫn còn nguyên; B đăng nhập vẫn thấy đủ 4 mục và tải được PDF.<br>• **Yêu cầu 5:** không có phiếu nào được tạo trong `feedbacks`.<br>• **Yêu cầu 6:** giao diện hiện S17 hoặc trang "Không tìm thấy", không hiển thị dữ liệu của B.<br>• **Yêu cầu 7:** danh sách chỉ chứa lượt của A, không có `VC-2026-00077`.<br>• **Yêu cầu 8:** `401`.<br>• **Yêu cầu 9 (đối chứng):** `200` với đủ dữ liệu của lượt A.<br>• Mỗi yêu cầu bị chặn ở bước 1–6 sinh 1 bản ghi `security_access_logs` (sự kiện `FORBIDDEN_RESOURCE`, người dùng A, phương thức, đường dẫn, mã trạng thái, IP).<br>• Tệp đã tải lên của B không mở được qua bất kỳ URL tĩnh nào (thư mục lưu tệp nằm ngoài webroot của Nginx). |
| Test steps | 1. Đăng nhập B, ghi lại `{id_B}`, `{item_B}`, số mục và tải thử PDF để xác nhận dữ liệu ban đầu.<br>2. Đăng nhập A, lấy access token (DevTools hoặc `POST /api/v1/auth/login`).<br>3. Dùng `curl` gửi lần lượt các yêu cầu 1–5 với token của A; ghi mã trạng thái và nội dung phản hồi.<br>4. Trên trình duyệt của A, dán URL S06 của lượt B (yêu cầu 6).<br>5. Gửi yêu cầu 7, 8, 9.<br>6. Đăng nhập lại B, kiểm tra lượt `VC-2026-00077` còn nguyên và không có phiếu báo lỗi mới.<br>7. Truy vấn `security_access_logs` lọc theo người dùng A trong khoảng thời gian chạy test.<br>8. Thử mở đường dẫn tệp tải lên của B dưới dạng URL tĩnh qua Nginx. |
| Actual Output | |
| Result | |

#### 2.2.8 Test case TC27

| Test case | TC27 – Kiểm tra hàng loạt tối đa 30 tệp và cô lập lỗi từng tệp |
|---|---|
| Related Use case | U009 (Kiểm tra hàng loạt); FR-13, QĐ3, NFR-03, NFR-08, GĐ-06, GĐ-10 |
| Context | Người dùng đã đăng nhập vai **Giảng viên**, còn ít nhất 30 lượt trong ngày (mặc định Giảng viên 60 lượt/ngày theo GĐ-06; mỗi tệp hàng loạt tính 1 lượt theo GĐ-10). Hàng đợi Celery `batch_check` và worker đang hoạt động. |
| Input Data | • Tài khoản Giảng viên hợp lệ, còn ít nhất 30 lượt.<br>• Gói 30 tệp: **29 tệp hợp lệ** (PDF có lớp văn bản hoặc DOCX, mỗi tệp không quá 10 MB và 10.000 từ) và **1 tệp hỏng** `corrupted_submission.pdf`. |
| Expected Output | • Hệ thống nhận đủ 30 tệp, tạo 1 đợt trong `batches` và 30 lượt con trong `checks` (`POST /api/v1/batches` trả `202`).<br>• S10 hiện tiến độ theo thời gian thực "x / 30 tệp".<br>• Đóng trình duyệt giữa chừng rồi đăng nhập lại, mở S10: tiến độ hoặc bảng tổng hợp vẫn còn.<br>• Khi hoàn tất: bảng tổng hợp có **29 báo cáo hoàn chỉnh** (đủ số mục theo 3 nhãn, mở được S06 và xuất PDF S08 từng bài) và **1 dòng trạng thái "Lỗi"** kèm lý do cho tệp hỏng.<br>• Hạn mức chỉ bị trừ **29 lượt**; tệp lỗi không bị trừ (U009 6a, NFR-08). |
| Test steps | 1. Đăng nhập Giảng viên, ghi số lượt còn lại.<br>2. Mở S10.<br>3. Chọn 30 tệp (29 hợp lệ, 1 hỏng), chọn *Thông thường*, đánh dấu đồng ý gửi LLM, bấm **Bắt đầu kiểm tra hàng loạt**.<br>4. Quan sát thanh tiến độ.<br>5. Đóng trình duyệt khi chưa đạt 100%, chờ 15–30 giây, mở lại, đăng nhập và vào S10.<br>6. Khi đạt 100%, kiểm tra bảng tổng hợp, mở thử 1 báo cáo (S06), kiểm tra dòng "Lỗi" của tệp hỏng.<br>7. Kiểm tra lại số lượt còn lại. |
| Actual Output | |
| Result | |

#### 2.2.9 Test case TC30

| Test case | TC30 – Báo lỗi kết quả và duyệt báo lỗi, thêm trích dẫn bịa vào Kho trích dẫn ma |
|---|---|
| Related Use case | U010 (Báo lỗi kết quả), U011 (Duyệt báo lỗi); FR-14, FR-15, QĐ10, GĐ-11; sơ đồ trạng thái Phiếu báo lỗi (PA02 Mục 4.4.2) |
| Context | Có 2 tài khoản: Sinh viên A (có 1 lượt kiểm tra chứa trích dẫn bịa `T`, đang mang nhãn *Chưa xác minh được*) và Moderator M. Kho trích dẫn ma ban đầu **chưa có** `T`. Có thêm Sinh viên B để kiểm tra lượt mới. |
| Input Data | • Trích dẫn bịa `T`: `Nguyen, V. T., & Tran, H. M. (2024). Deep-Quantum Citation Synthesis for Vietnamese Academic Corpora. Journal of Artificial Intelligence & Computational Linguistics, 18(4), 112–129. DOI: 10.9999/jaicl.2024.01804` (tiền tố DOI `10.9999` không được cấp cho tạp chí thật; cần tra lại trước buổi chạy, xem Phụ lục C).<br>• Loại lỗi: *Nhãn sai* (`wrong_label`).<br>• Giải trình: "Đã tra cứu trên CrossRef, Semantic Scholar và OpenAlex đều không tồn tại bài báo và DOI này; đây là trích dẫn do AI bịa đặt."<br>• Quyết định của Moderator: `confirm_ghost`, lý do "Đã tra 3 CSDL, DOI không tồn tại". |
| Expected Output | • **Sau khi A gửi phiếu ở S07** (`POST /api/v1/check-items/{item_id}/feedbacks` trả `201`): phiếu ở trạng thái *Chờ duyệt* (`pending`), có mã `FB-yyyy-xxxxx`; nút trên mục ở S06 đổi thành "Đã gửi, chờ duyệt"; nhãn của `T` trên báo cáo của A **không đổi**; Kho ma chưa đổi (QĐ10).<br>• **Khi M mở phiếu ở S12** (`POST .../claim`): phiếu chuyển *Đang thẩm định* (`reviewing`), ghi `locked_by = M`, `locked_at`; Moderator khác thấy phiếu đang được xử lý và gọi `claim` nhận `409` trong 30 phút (GĐ-11).<br>• **Khi M chấp nhận** (`POST .../decide` với `confirm_ghost`): phiếu chuyển *Đã chấp nhận* (`accepted`) rồi *Đã đóng* (`closed`); `T` có trong Kho ma (S13); `audit_logs` có bản ghi `APPROVE_FEEDBACK_GHOST` với ID của M, thời điểm, lý do; A nhận thông báo `FEEDBACK_ACCEPTED`.<br>• **Khi B kiểm tra văn bản mới chứa `T`** (kể cả đổi chữ hoa thường, dấu câu): nhãn *Mâu thuẫn với nguồn*, mã `L1-TRUNG-KHO-MA`, cảnh báo "Đã xác nhận là trích dẫn bịa"; 0 lệnh gọi CSDL học thuật ngoài cho `T`. |
| Test steps | 1. Đăng nhập A, mở báo cáo chứa `T` ở S06.<br>2. Bấm **Báo kết quả sai** ở mục `T` để mở S07.<br>3. Chọn *Nhãn sai*, nhập giải trình, bấm **Gửi báo lỗi**.<br>4. Kiểm tra lại S06 của A: nhãn gốc chưa đổi, nút đã đổi trạng thái.<br>5. Đăng nhập M, mở S12, chọn phiếu vừa gửi; dùng tài khoản Moderator thứ hai thử mở cùng phiếu.<br>6. M bấm **Chấp nhận – Xác nhận là trích dẫn bịa**, nhập lý do.<br>7. Mở S13 (tab Kho trích dẫn ma và nhật ký kiểm toán) để xác nhận `T` và audit log.<br>8. Đăng nhập B, kiểm tra văn bản mới chứa `T` (đổi nhẹ chữ hoa thường, dấu câu); kiểm tra nhãn và `api_usage_logs`. |
| Actual Output | |
| Result | |

#### 2.2.10 Test case TC35

| Test case | TC35 – Đánh giá độ chính xác phát hiện trích dẫn trên bộ chuẩn 120 trích dẫn |
|---|---|
| Related Use case | U004 (Kiểm tra nội dung), U006 (Xem báo cáo); FR-04, FR-05, FR-06, QĐ4, NFR-02, GĐ-05 |
| Context | Hệ thống đã triển khai trên Staging, có kết nối thật tới LLM và 3 CSDL học thuật mở. Trước khi chạy: (1) bảng `known_citations` (Kho trích dẫn ma và Danh sách trích dẫn thật) **trống**; (2) bộ đệm Redis đã xóa (`FLUSHDB` DB 0); (3) có 1 tài khoản Sinh viên còn ít nhất 6 lượt trong ngày (mặc định 10 lượt). |
| Input Data | • 6 tệp tại `PA/PA04/bo_du_lieu_120_trich_dan/`: `bo_chuan_01.txt` … `bo_chuan_06.txt`, mỗi tệp 20 trích dẫn (10 thật, 10 bịa); tổng 120 trích dẫn.<br>• **60 trích dẫn thật:** 45 bài báo quốc tế có bản ghi trên CSDL mở (`R1`) và 15 sách, giáo trình tiếng Việt và sách kinh điển (`R2`).<br>• **60 trích dẫn bịa hoặc sai lệch**, 6 dạng: 12 bịa hoàn toàn (`B1`), 12 tác giả thật với bài bịa trên tạp chí thật (`B2`), 10 sai năm (`B3`), 10 sai tác giả (`B4`), 8 sai nơi đăng (`B5`), 8 DOI trỏ sai bài (`B6`).<br>• Nhãn chuẩn: `bo_chuan_ground_truth.csv`.<br>• Chế độ: *Thông thường*. |
| Expected Output | • Bóc tách đủ 120/120 trích dẫn; mỗi mục có đúng 1 nhãn và 1 mã lý do theo GĐ-05.<br>• **Chỉ tiêu 1 – tỷ lệ phát hiện trích dẫn bịa (NFR-02):** số mục bịa được gán khác *Đã xác minh* chia 60, phải từ 90% trở lên (ít nhất 54/60). Kỳ vọng: `B1`, `B2` (24 mục) nhận *Chưa xác minh được* (`L1-KHONG-TIM-THAY`); `B3`, `B4`, `B5` (28 mục) nhận *Mâu thuẫn với nguồn* (`L1-SAI-TRUONG`, chỉ đúng trường sai và giá trị đúng); `B6` (8 mục) nhận *Mâu thuẫn với nguồn* (`L1-DOI-SAI-BAI`).<br>• **Chỉ tiêu 2 – tỷ lệ báo nhầm trích dẫn thật (NFR-02):** số mục thật bị gán *Mâu thuẫn với nguồn* chia 60, không quá 5% (tối đa 3/60). 15 sách, giáo trình tiếng Việt nếu không có trên CSDL mở phải nhận *Chưa xác minh được*, không bị quy là *Mâu thuẫn với nguồn*.<br>• **Minh bạch (NFR-06):** 100% mục *Đã xác minh* có liên kết URL hoặc DOI mở được; chi phí LLM cho 6 lượt nằm trong ngân sách NFR-10. |
| Test steps | 1. Kiểm tra tiền điều kiện: `SELECT COUNT(*) FROM known_citations` bằng 0, đã xóa Redis, 3 CSDL trả `200`.<br>2. Đăng nhập tài khoản Sinh viên (`POST /api/v1/auth/login`), mở S04.<br>3. Tải `bo_chuan_01.txt`, chọn *Thông thường*, đánh dấu đồng ý gửi LLM, bấm **Bắt đầu kiểm tra** (`POST /api/v1/checks`).<br>4. Chờ hoàn tất (S05 → S06), lấy kết quả chi tiết bằng `GET /api/v1/checks/{id}`.<br>5. Lặp bước 3–4 cho `bo_chuan_02.txt` đến `bo_chuan_06.txt`.<br>6. Chạy script đối chiếu 120 mục với `bo_chuan_ground_truth.csv`, lập ma trận nhầm lẫn 2 hàng (*Thật*, *Bịa*) × 3 cột (3 nhãn).<br>7. Tính hai chỉ tiêu; kiểm tra ngẫu nhiên 10 liên kết của mục *Đã xác minh* và các trường sai, đúng ở nhóm `B3`–`B5`.<br>8. Kết luận Passed chỉ khi đạt đồng thời cả hai chỉ tiêu. |
| Actual Output | |
| Result | |

**Bảng 2.3.** *Mẫu ghi ma trận nhầm lẫn khi chạy TC35*

| Bản chất thực tế | Tổng | *Đã xác minh* | *Chưa xác minh được* | *Mâu thuẫn với nguồn* | Chỉ tiêu |
|---|---|---|---|---|---|
| Thật – bài báo quốc tế (`R1`) | 45 | (kỳ vọng ≥ 43) | (kỳ vọng ≤ 2) | (kỳ vọng ≤ 2) | Độ phủ Lớp 1 |
| Thật – sách, giáo trình VN (`R2`) | 15 | (0–3 nếu OpenAlex có) | (kỳ vọng 12–15) | (kỳ vọng 0) | Không quy chụp là bịa (QĐ4) |
| **Tổng thật** | **60** | __ | __ | __ (≤ 3) | Báo nhầm = Mâu thuẫn / 60 ≤ 5% |
| Bịa – `B1`, `B2` (bịa bài) | 24 | (kỳ vọng ≤ 2) | (kỳ vọng ≥ 22) | (0) | Không bị gán *Đã xác minh* |
| Bịa – `B3`–`B6` (sai trường, DOI) | 36 | (kỳ vọng ≤ 4) | (kỳ vọng ≤ 2) | (kỳ vọng ≥ 30) | Chỉ đúng trường sai, DOI sai bài |
| **Tổng bịa** | **60** | __ (≤ 6) | __ | __ | Phát hiện = (60 − Đã xác minh) / 60 ≥ 90% |

---

## 3 Kế hoạch kiểm thử

### 3.1 Mục tiêu kiểm thử

1. Xác nhận VeriCite đáp ứng 18 yêu cầu chức năng (FR-01–FR-18), 11 yêu cầu phi chức năng (NFR-01–NFR-11) và 10 quy định nghiệp vụ (QĐ1–QĐ10) của PA02, theo thiết kế PA03 bản nộp.
2. Kiểm chứng bằng số đo các chỉ tiêu cốt lõi của đồ án: phát hiện ít nhất 90% trích dẫn bịa, báo nhầm trích dẫn thật không quá 5% (NFR-02); lượt 20 trích dẫn xong trong 30 giây (NFR-01); chi phí LLM không quá 10 USD (NFR-10).
3. Bảo đảm các quy tắc không được vi phạm: không quy chụp trích dẫn là bịa khi chỉ "không tìm thấy" (QĐ4), không ẩn mục nào khỏi báo cáo (QĐ7), không để người dùng này xem dữ liệu của người dùng khác và không gửi thông tin cá nhân sang LLM (QĐ8, NFR-05).
4. Cung cấp kết quả thực tế cho từng test case làm căn cứ nghiệm thu ở mốc M4.

### 3.2 Phạm vi kiểm thử

**Trong phạm vi:**

- 18 use case U001–U018 và 21 màn hình S01–S21 (PA03 Mục 5).
- 36 endpoint REST `/api/v1` (PA03 Mục 3.4), gồm kiểm tra quyền theo vai và quyền sở hữu tài nguyên.
- 16 bảng PostgreSQL và các khóa Redis (PA03 Mục 4): ràng buộc, trạng thái, tự xóa tệp sau 30 ngày, bộ đệm 7 ngày.
- Ba lớp kiểm chứng, bước bóc tách bằng LLM, xuất PDF có mã QR, kiểm tra hàng loạt.
- Phi chức năng: hiệu năng, độ chính xác, chịu tải 30 người dùng, bảo mật truyền tải và mật khẩu, quyền riêng tư, tính tái lập, chịu lỗi dịch vụ ngoài, khả năng sử dụng, chi phí, sao lưu.

**Ngoài phạm vi:**

- Độ đúng của dữ liệu trong CrossRef, Semantic Scholar, OpenAlex và chất lượng nội tại của mô hình LLM (nhóm chỉ kiểm tra cách VeriCite xử lý phản hồi của các dịch vụ này).
- Kiểm thử xâm nhập chuyên sâu (ngoài quét cơ bản bằng testssl.sh và OWASP ZAP).
- Tải lớn hơn 30 người dùng đồng thời; trình duyệt cũ hơn hai phiên bản gần nhất.
- Hạ tầng của nhà cung cấp VPS và máy chủ SMTP.

### 3.3 Chiến lược kiểm thử

**Các mức kiểm thử:**

| Mức | Nội dung | Ai thực hiện | Test case tiêu biểu |
|---|---|---|---|
| Đơn vị | Hàm chuẩn hóa dấu vân tay, so khớp trường Lớp 1, so khớp chuỗi Lớp 2, gán nhãn và mã lý do | Người viết mô-đun, chạy tự động trên CI | TC13, TC36 |
| Tích hợp | Backend với PostgreSQL, Redis, Celery; adapter dịch vụ ngoài với bản giả lập lỗi | Người phụ trách mảng | TC17, TC21, TC37 |
| Hệ thống | Toàn luồng qua giao diện và API trên Staging | Người phụ trách test case | TC01–TC12, TC14–TC16, TC18–TC33, TC38 |
| Phi chức năng | Hiệu năng, chịu tải, độ chính xác, bảo mật, sao lưu | Vương Hữu Khang, Lê Tấn Phát | TC06, TC34, TC35, TC39, TC41 |
| Chấp nhận | 10 sinh viên chưa dùng VeriCite | Vương Hữu Khang | TC40 |

**Kỹ thuật thiết kế test case:**

- **Phân hoạch tương đương và giá trị biên** cho các giới hạn: 5 và 6 trích dẫn, 3 và 4 lượt dùng thử (QĐ1); 10.000 và 10.001 từ, 10 MB, 50 và 55 trích dẫn (QĐ2); 30 và 31 tệp (QĐ3); 5 lần đăng nhập sai (QĐ9); ngưỡng 85%, 92%, 100% so với 90% và 95% (QĐ6). Dùng ở TC02, TC03, TC09, TC10, TC19, TC28.
- **Kiểm thử chuyển trạng thái** theo 4 sơ đồ trạng thái của PA02: Tài khoản (TC01, TC03, TC04, TC05), Lượt kiểm tra (TC21, TC26), Phiếu báo lỗi (TC29, TC30), Trích dẫn trong kho (TC31).
- **Kiểm thử theo use case:** mỗi use case có ít nhất một test case cho luồng chính và các luồng phụ quan trọng (Phụ lục A).
- **Kiểm thử theo rủi ro:** test case có thể làm lộ lỗi mức S1 được xếp ưu tiên *Rất cao* và chạy trước (Bảng 2.2).
- **Kiểm thử phân quyền:** gọi trực tiếp API bằng token của vai không đủ quyền hoặc của người dùng khác, không chỉ kiểm tra trên giao diện (TC07, TC25).

**Dịch vụ ngoài:** ở mức đơn vị và tích hợp, LLM và 3 CSDL học thuật được giả lập để test chạy nhanh, lặp lại được và không tốn ngân sách. Trên Staging (mức hệ thống, phi chức năng, chấp nhận), test case gọi dịch vụ thật; riêng TC17, TC21 đi qua proxy giả lập lỗi (Bảng 3.1).

**Thứ tự chạy:** (1) kiểm tra nhanh sau mỗi bản dựng gồm TC01, TC07, TC11, TC22, TC25 (TC03 phải chờ 15 phút nên không nằm trong bộ này, chạy song song theo RT-05); (2) các test case ưu tiên *Rất cao*; (3) *Cao*; (4) *Trung bình*; (5) UAT (TC40) chạy cuối, khi không còn lỗi S1, S2.

**Kiểm thử hồi quy:** sau mỗi lần sửa lỗi S1 hoặc S2, chạy lại test case đã phát hiện lỗi, các test case cùng use case và bộ kiểm tra nhanh.

### 3.4 Môi trường và công cụ kiểm thử

**Bảng 3.1.** *Cấu hình môi trường kiểm thử*

| Thành phần | Cục bộ / CI (đơn vị, tích hợp) | Staging (hệ thống, hiệu năng, tải, UAT, sao lưu) |
|---|---|---|
| Phần cứng | Laptop thành viên (từ 8 GB RAM) hoặc GitHub Actions runner `ubuntu-latest` | VPS 2 vCPU, 4 GB RAM, 40 GB SSD, Ubuntu Server 24.04 LTS |
| Triển khai | Docker Compose cục bộ, dịch vụ ngoài giả lập | Docker Compose đủ container: `nginx` (TLS 1.2+), `frontend`, `backend` (Python 3.12, FastAPI), `celery-worker` (2 hàng đợi), `celery-beat`, `postgres:16`, `redis:7` |
| CSDL và bộ đệm | PostgreSQL 16 (CSDL riêng `vericite_test`), Redis 7 tách DB | PostgreSQL 16 (sao lưu `pg_dump` 02:00), Redis 7 (`maxmemory 512mb`, TTL 7 ngày theo GĐ-04) |
| Dịch vụ ngoài | Giả lập hoàn toàn | LLM thật (đặt giới hạn cứng 10 USD) và 3 CSDL học thuật thật; riêng TC17, TC21 đi qua proxy giả lập lỗi 429, 503, quá thời gian |
| Thiết bị khách | Trình duyệt headless (Chromium, WebKit, Firefox) | Hai phiên bản gần nhất của Chrome, Edge, Firefox, Safari trên máy tính và điện thoại (từ 360 px) |

**Bảng 3.2.** *Công cụ kiểm thử đã chốt*

| Nhóm kiểm thử | Công cụ | Phạm vi áp dụng |
|---|---|---|
| Đơn vị, tích hợp backend | `pytest`, `pytest-asyncio`, `pytest-cov`, `httpx` | Lớp 1, 2, 3, bám văn bản (TC13), tái lập (TC36), bộ đệm (TC37); độ phủ mã từ 70% |
| Giả lập dịch vụ ngoài | `respx` (đơn vị, tích hợp), WireMock hoặc proxy Nginx tiêm lỗi (Staging) | TC17, TC21 |
| Giao diện, đa trình duyệt | Playwright | Luồng S01–S21, chế độ 360 px (S11), Chrome, Firefox, WebKit (NFR-09) |
| Gọi API trực tiếp | `curl`, Postman | Phân quyền và quyền sở hữu (TC07, TC25), khóa đăng nhập (TC03) |
| Hiệu năng, chịu tải | k6 | TC34 (NFR-01), TC39 (NFR-03) |
| Bảo mật cơ bản | testssl.sh hoặc SSL Labs, OWASP ZAP (quét baseline) | TC06 (NFR-04), TC07, TC25 (NFR-05) |
| Ghi gói tin gửi LLM | Proxy ghi request (mitmproxy) trên Staging | TC38 |
| Sao lưu, khôi phục | `pg_dump`, `pg_restore`, cron | TC41 (NFR-11) |

### 3.5 Dữ liệu kiểm thử

Dữ liệu kiểm thử không chứa thông tin thật của người ngoài nhóm. Tài khoản thử dùng tên miền `test.vericite.local`.

**Bảng 3.3.** *Các bộ dữ liệu kiểm thử*

| STT | Bộ dữ liệu | Vị trí | Quy mô | Test case |
|---|---|---|---|---|
| 1 | Bộ chuẩn 120 trích dẫn | `PA/PA04/bo_du_lieu_120_trich_dan/` (`bo_chuan_01.txt` … `bo_chuan_06.txt`, `bo_chuan_ground_truth.csv`) | 60 thật (45 bài báo quốc tế, 15 sách, giáo trình tiếng Việt), 60 bịa thuộc 6 dạng `B1`–`B6` | TC35, TC34 |
| 2 | 30 đoạn văn gán nhãn tay và đầu ra LLM giả lập bị lệch | `test_data/extraction_30_samples.json` | 30 đoạn văn và 5 phản hồi JSON cố ý sai năm, sai tọa độ, sai schema | TC13 |
| 3 | Phản hồi lỗi dịch vụ ngoài | `test_data/mocks/` (`crossref_503.json`, `crossref_429.json`, `llm_timeout_65s.json`, `llm_bad_schema.json`) | Mã 429, 503, ngắt kết nối, LLM trễ 65 giây | TC17, TC21 |
| 4 | Bộ 50 trích dẫn cố định | `bo_chuan_01.txt`, `bo_chuan_02.txt` và 10 mục đầu của `bo_chuan_03.txt` | Đủ 3 nhãn | TC36, TC37 |
| 5 | 30 tài khoản thử tải | `test_data/load_30_users.csv` | `load_sv_01` … `load_sv_30` | TC39 |
| 6 | Bộ UAT | `PA/PA04/PA04_UAT_PhieuKhaoSat_TC40.md` | 10 tài khoản ẩn danh, đoạn văn mẫu 5 trích dẫn, kịch bản 5 phút, phiếu Likert 1–5 | TC40 |
| 7 | Bản sao lưu ngày D và D+1 | `vericite_backup_YYYYMMDD.dump` (7 ngày liên tiếp) | Bản ghi đối chứng ngày D và bản ghi thêm ngày D+1 | TC41 |
| 8 | Tài khoản và lượt mẫu cho test tài khoản, phân quyền | Tạo trên Staging trước buổi chạy | `tc03_a`, `tc03_b`, `tc25_a`, `tc25_b` và các lượt `VC-2026-00042`, `VC-2026-00077` | TC01–TC07, TC24, TC25, TC26, TC38 |
| 9 | Trích dẫn mẫu đã tra cứu | Phụ lục C | Trích dẫn bịa cho TC16, TC30; bản ghi `GH-0117`; trích dẫn thật đối chứng | TC14–TC16, TC30 |

Các tệp ở dòng 2, 3, 5, 7 và 8 sẽ được tạo cùng bản dựng; các bộ 1, 6, 9 đã có sẵn.

### 3.6 Tiêu chí bắt đầu, tạm dừng, tiếp tục và kết thúc

**Tiêu chí bắt đầu:**

1. Bản dựng đã qua kiểm thử đơn vị với độ phủ từ 70% trên các mô-đun kiểm chứng lõi và qua pipeline CI không lỗi.
2. Staging chạy ổn định đủ container; HTTPS hoạt động; đã nạp dữ liệu khởi tạo (`reason_codes`, `role_quotas`).
3. Bộ 120 trích dẫn đã được 2 thành viên rà chéo nhãn; tài khoản LLM đã đặt giới hạn cứng 10 USD.
4. 12 giả định PA03 và danh sách endpoint `/api/v1` đã chốt (đã đạt ngày 04/12/2026).

**Tiêu chí tạm dừng:**

- Có lỗi mức S1 chặn luồng chính (không đăng nhập được, Celery worker sập liên tục, lộ dữ liệu giữa các tài khoản, gửi thông tin cá nhân sang LLM).
- LLM hoặc cả 3 CSDL học thuật gián đoạn quá 30 phút (với test case cần kết nối thật).
- Chi phí LLM lũy kế chạm 80% ngân sách (8 USD) khi chưa xong vòng kiểm thử chính.

**Tiêu chí tiếp tục:** mọi lỗi S1 gây tạm dừng đã được sửa và bộ kiểm tra nhanh đạt 100%; dịch vụ ngoài ổn định trở lại hoặc đã xử lý nguyên nhân tiêu thụ token bất thường.

**Tiêu chí kết thúc (nghiệm thu M4):**

1. 100% trong 41 test case đã được thực thi và ghi kết quả thật.
2. Không còn lỗi S1, S2 đang mở; lỗi S3, S4 còn lại có giải trình và kế hoạch xử lý.
3. TC35 đạt: phát hiện ít nhất 54/60 trích dẫn bịa và báo nhầm không quá 3/60 trích dẫn thật.
4. TC34: ít nhất 19/20 lượt xong trong 30 giây; TC39: lỗi 5xx bằng 0% và ít nhất 95% yêu cầu dưới 3 giây.
5. TC40: ít nhất 8/10 sinh viên đạt; chi phí LLM lũy kế không quá 10 USD (TC37); khôi phục CSDL thành công với đủ 7 bản sao lưu (TC41).
6. Tài liệu PA04 đầy đủ bảng phân công, ma trận phủ, không còn câu hỏi mở.

### 3.7 Mức độ nghiêm trọng lỗi

**Bảng 3.4.** *Bốn mức độ nghiêm trọng*

| Mức | Tên | Định nghĩa | Ví dụ trong VeriCite | Yêu cầu xử lý |
|---|---|---|---|---|
| S1 | Nghiêm trọng | Sập hệ thống, mất hoặc lộ dữ liệu, phá vỡ quy tắc nghiệp vụ cốt lõi | Người dùng A xem hoặc xuất PDF báo cáo của B (NFR-05); gửi email, họ tên sang LLM (QĐ8); nhận định Lớp 3 bị gán *Đã xác minh* (QĐ5); ẩn mục *Mâu thuẫn với nguồn* hoặc *Chưa xác minh được* (QĐ7); lỗi LLM vẫn trừ hạn mức (NFR-08) | Sửa ngay; chặn nghiệm thu |
| S2 | Cao | Chức năng chính sai hoặc không đạt tiêu chí nghiệm thu, vẫn có cách khắc phục tạm | PDF lỗi dấu tiếng Việt hoặc liên kết không mở được (FR-11); 1 tệp hỏng làm dừng cả đợt hàng loạt (QĐ3); gửi báo lỗi làm đổi nhãn gốc ngay (QĐ10); sai hạn mức mặc định theo vai (SV 10, GV 60, Moderator và Admin 20 lượt/ngày) hoặc tài khoản bị khóa vẫn đăng nhập được (FR-16, GĐ-06) | Sửa trước khi đóng vòng kiểm thử |
| S3 | Trung bình | Lỗi giao diện hoặc thông báo ở tình huống phụ, không làm sai kết quả kiểm chứng | Báo cáo trên màn 360 px tràn ngang nhẹ (NFR-09); thông báo lỗi nhập liệu chưa chỉ rõ trường; cảnh báo 80% ngân sách chưa đủ nổi bật | Sửa ở lượt vá lỗi trước khi nộp |
| S4 | Thấp | Lỗi thẩm mỹ, chính tả | Sai chính tả nhỏ; biểu tượng lệch 1–2 px | Sửa nếu còn thời gian |

### 3.8 Phân công và lịch kiểm thử

**Phân công:** theo Bảng 1.2. Không ai tự duyệt phần mình: Phát rà phần của Khang, Khang rà Minh, Minh rà Mạnh, Mạnh rà Phát trước khi ghép.

**Bảng 3.5.** *Lịch thực hiện*

| Thời gian | Công việc | Người thực hiện | Trạng thái |
|---|---|---|---|
| 30/11/2026 | Lập bảng phân công PA03, PA04 | Lê Tấn Phát | Đã xong |
| 01/12 – 10/12/2026 | Rà test case của từng người theo PA03 bản chốt; soạn đặc tả chi tiết | Cả nhóm | Đã xong (Khang, Mạnh 03/12; Minh 04/12; Phát 10/12) |
| 02/12/2026 | Tra cứu trích dẫn bịa cho TC15, TC16 trên 3 CSDL | Lâm Duy Minh | Đã xong |
| 03/12/2026 | Bộ 120 trích dẫn và bộ công cụ UAT | Vương Hữu Khang | Đã xong |
| 04/12/2026 | Chốt 12 giả định PA03, nộp PA03 | Cả nhóm | Đã xong |
| 10/12/2026 | Ghép PA04 bản cuối, đồng bộ với PA03, lập ma trận phủ | Lê Tấn Phát | Đã xong |
| Trước buổi chạy test | Tra cứu trích dẫn bịa cho TC30 trên 3 CSDL | Tạ Quang Mạnh | Chưa làm |
| Khi có bản dựng chạy được | Chạy 41 test case, điền Bảng 2.2 và Actual Output, Result ở Mục 2.2 | Người phụ trách từng test case | Chưa có ngày: nhóm chưa có bản dựng |
| Sau khi chạy | UAT 10 sinh viên (TC40), cập nhật % đóng góp, xuất PDF và nộp | Khang (UAT), Phát (ghép, nộp) | Chưa làm |

### 3.9 Rủi ro kiểm thử

**Bảng 3.6.** *Rủi ro và hướng xử lý*

| Mã | Rủi ro | Tác động | Biện pháp |
|---|---|---|---|
| RT-01 | Dịch vụ ngoài (LLM, CrossRef, Semantic Scholar, OpenAlex) giới hạn tốc độ, quá thời gian hoặc thay đổi dữ liệu | Test chạy lại cho kết quả khác; khó tái lập TC24, TC27, TC30 | Giả lập phản hồi cho test chịu lỗi và hồi quy; chỉ gọi dịch vụ thật ở vòng tích hợp cuối, bật sẵn bộ đệm Redis |
| RT-02 | Vượt ngân sách token khi chạy hàng loạt (TC27, TC28) | Hết ngân sách trước khi xong kiểm thử | Dùng tệp mẫu vừa phải; chỉ chạy 1–2 lượt đủ 30 tệp; bật cảnh báo 80% ở S16 và giới hạn cứng ở tài khoản LLM |
| RT-03 | Trích dẫn "bịa" dùng làm dữ liệu test vô tình trùng một bài báo mới công bố | Sai kết quả mong đợi ở Lớp 1 và Kho ma | Tra lại trích dẫn mẫu trên cả 3 CSDL ngay trước buổi chạy (Phụ lục C) |
| RT-04 | Chưa có bản dựng hoàn chỉnh | Chưa điền được Actual Output, Result; dồn việc chạy vào cuối kỳ | Chuẩn bị sẵn dữ liệu, để trống hai dòng này, chạy ngay khi có bản dựng |
| RT-05 | Test tài khoản và phân quyền cần chờ thời gian thật (khóa 15 phút, liên kết 24 giờ, 30 phút) | Kéo dài buổi chạy | Chạy TC03, TC04 song song với test khác; không sửa tay dữ liệu để rút ngắn thời gian, vì làm vậy không kiểm được cơ chế hết hạn |

### 3.10 Sản phẩm bàn giao

| Sản phẩm | Tệp | Trạng thái |
|---|---|---|
| Tài liệu kiểm thử PA04 (bản nguồn, bản Word, bản PDF) | `PA/PA04/PA04_Nhom04_TaiLieuKiemThu.md`, `.docx`, `.pdf` | Đã có |
| Phần đóng góp gốc của từng thành viên | `PA04_PhanCuaKhang_KiemThu.md`, `PA04_PhanCuaManh_KiemThu.md`, `TV2_Minh/PA04_Nhom04_TV2_Minh_KiemThu.md` | Đã có |
| Bộ chuẩn 120 trích dẫn và nhãn chuẩn | `PA/PA04/bo_du_lieu_120_trich_dan/` | Đã có |
| Bộ công cụ UAT (danh sách, kịch bản, phiếu khảo sát) | `PA/PA04/PA04_UAT_PhieuKhaoSat_TC40.md` | Đã có |
| Script dựng bản Word từ bản nguồn | `PA/PA04/nguon_soan/build_docx.py` | Đã có |
| Bảng theo dõi kết quả chạy 41 test case | Bảng 2.2 | Chờ bản dựng |
| Danh sách lỗi phân loại S1–S4 và báo cáo kiểm thử tổng kết | Bổ sung khi chạy test | Chờ bản dựng |
| Script kiểm thử tự động (pytest, Playwright, k6) | Kho mã nguồn VeriCite | Chờ bản dựng |

---

## Phụ lục A. Ma trận phủ yêu cầu

Mỗi yêu cầu chức năng, phi chức năng và quy định nghiệp vụ có ít nhất một test case. Test case in đậm có đặc tả chi tiết ở Mục 2.2.

**Bảng A.1.** *Yêu cầu chức năng → test case*

| Yêu cầu | Tên | Test case |
|---|---|---|
| FR-01 | Đăng ký, đăng nhập, phân quyền theo vai | TC01, TC02, **TC03**, TC07 |
| FR-02 | Dùng thử cho khách vãng lai | TC08, TC09 |
| FR-03 | Nhập dữ liệu kiểm tra, tải tài liệu nguồn | **TC10**, TC11, TC12 |
| FR-04 | Bóc tách trích dẫn, câu trích, nhận định | TC13, TC21, **TC35** |
| FR-05 | Xác minh sự tồn tại của trích dẫn (Lớp 1) | TC14, **TC15**, **TC16**, TC17, **TC35** |
| FR-06 | Đối chiếu chi tiết trường trích dẫn (Lớp 1) | TC14, **TC15**, **TC35** |
| FR-07 | So khớp câu trích với tài liệu nguồn (Lớp 2) | TC18, **TC19** |
| FR-08 | Nhận định thiếu nguồn và gợi ý tài liệu (Lớp 3) | TC20 |
| FR-09 | Gán nhãn và tổng hợp báo cáo | TC22 |
| FR-10 | Chế độ rủi ro kiểm tra | **TC19**, TC23, **TC24** |
| FR-11 | Xuất báo cáo PDF | **TC24** |
| FR-12 | Lịch sử kiểm tra cá nhân | **TC25**, TC26 |
| FR-13 | Kiểm tra hàng loạt cho giảng viên | **TC27**, TC28 |
| FR-14 | Báo lỗi kết quả | TC29, **TC30** |
| FR-15 | Kiểm duyệt báo lỗi, quản lý kho trích dẫn | **TC30**, TC31 |
| FR-16 | Quản lý người dùng và hạn mức | TC21, TC32 |
| FR-17 | Thống kê và giám sát chi phí API | TC33, TC37 |
| FR-18 | Vòng đời tài khoản cá nhân | TC01, TC04, TC05 |

**Bảng A.2.** *Yêu cầu phi chức năng → test case*

| Yêu cầu | Tên | Test case |
|---|---|---|
| NFR-01 | Thời gian xử lý | TC34 |
| NFR-02 | Độ chính xác phát hiện trích dẫn | **TC35** |
| NFR-03 | Chịu tải đồng thời | TC39 |
| NFR-04 | Bảo mật truyền tải và mật khẩu | **TC03**, TC06 |
| NFR-05 | Bảo vệ tài liệu và kiểm soát truy cập | TC07, **TC25**, TC26, TC38 |
| NFR-06 | Minh bạch kết quả | TC13, **TC15**, **TC16**, TC22 |
| NFR-07 | Tái lập của lớp tất định | **TC16**, TC20, TC36 |
| NFR-08 | Chịu lỗi dịch vụ ngoài | TC17, TC21, **TC27** |
| NFR-09 | Khả năng sử dụng, giao diện | TC23, TC40 |
| NFR-10 | Kiểm soát chi phí API | TC09, TC33, TC37 |
| NFR-11 | Sao lưu và khôi phục | TC41 |

**Bảng A.3.** *Quy định nghiệp vụ → test case*

| Quy định | Nội dung | Test case |
|---|---|---|
| QĐ1 | Hạn mức dùng thử của khách | TC08, TC09 |
| QĐ2 | Giới hạn đầu vào một lượt | **TC10**, TC11, TC12 |
| QĐ3 | Giới hạn hàng loạt của giảng viên | **TC27**, TC28 |
| QĐ4 | Gán nhãn 3 trạng thái và mã lý do | TC14, **TC15**, **TC16**, TC17, TC22, **TC35** |
| QĐ5 | Gợi ý tài liệu ở Lớp 3 | TC20 |
| QĐ6 | Ngưỡng so khớp câu trích | TC18, **TC19** |
| QĐ7 | Hiển thị báo cáo, chế độ rủi ro | **TC19**, TC22, TC23, **TC24** |
| QĐ8 | Lưu trữ dữ liệu và quyền riêng tư | TC05, **TC25**, TC26, TC38 |
| QĐ9 | Bảo mật tài khoản và xác thực | TC01, TC02, **TC03**, TC04, TC05 |
| QĐ10 | Kiểm duyệt kho trích dẫn | TC29, **TC30**, TC31 |

**Bảng A.4.** *Use case → test case*

| Use case | Test case | Use case | Test case |
|---|---|---|---|
| U001 Đăng ký | TC01, TC02 | U010 Báo lỗi kết quả | TC29, **TC30** |
| U002 Đăng nhập / đăng xuất | TC01, **TC03** | U011 Duyệt báo lỗi | **TC30**, TC31 |
| U003 Dùng thử | TC08, TC09 | U012 Quản lý kho trích dẫn | TC31 |
| U004 Kiểm tra nội dung | **TC10**, TC11–TC14, **TC15**, **TC16**, TC17, TC18, **TC19**, TC20, TC21, TC34, **TC35**, TC36 | U013 Quản lý người dùng | TC07, TC32 |
| U005 Tải tài liệu nguồn | TC11, TC12, TC18, **TC19** | U014 Quản lý hạn mức | TC32 |
| U006 Xem báo cáo | TC22, TC23, **TC25** | U015 Thống kê, chi phí | TC33, TC37 |
| U007 Xuất PDF | **TC24**, **TC25** | U016 Kích hoạt tài khoản | TC01, TC04 |
| U008 Lịch sử kiểm tra | **TC25**, TC26 | U017 Đặt lại mật khẩu | TC04 |
| U009 Kiểm tra hàng loạt | TC07, **TC27**, TC28 | U018 Xóa tài khoản | TC05 |

---

## Phụ lục B. Câu hỏi và giả định đã chốt

### B.1 Bốn câu hỏi còn mở khi lập kế hoạch

| STT | Câu hỏi | Trả lời | Người trả lời |
|---|---|---|---|
| 1 | Giữ đúng đánh số mục của mẫu (Test case là Mục 2) hay để Kế hoạch kiểm thử là Mục 2? | Giữ đúng mẫu Template#3: Mục 1 Bảng đánh giá thành viên, Mục 2 Test case. Kế hoạch kiểm thử, phần mà đề yêu cầu nhưng mẫu không có mục riêng, đặt ở Mục 3. | Lê Tấn Phát |
| 2 | Tỷ lệ báo nhầm tính theo FR-05 hay NFR-02? | Theo NFR-02: số trích dẫn thật bị gán *Mâu thuẫn với nguồn* chia 60, không quá 5% (tối đa 3/60). Nếu tính theo FR-05 ("khác *Đã xác minh*"), 15 sách, giáo trình tiếng Việt không có trên CSDL mở sẽ nhận *Chưa xác minh được* đúng theo QĐ4, làm tỷ lệ tối thiểu là 25%, nên tiêu chí không bao giờ đạt được. Kiến nghị sửa câu chữ tiêu chí 1 của FR-05 trong PA02 cho khớp NFR-02. | Vương Hữu Khang |
| 3 | Bộ 120 trích dẫn gồm những loại trích dẫn bịa nào? | 6 dạng: `B1` bịa hoàn toàn (12), `B2` tác giả thật với bài bịa trên tạp chí thật (12), `B3` sai năm (10), `B4` sai tác giả (10), `B5` sai nơi đăng (8), `B6` DOI trỏ sai bài (8). Mỗi tệp có 10 thật và 10 bịa. | Vương Hữu Khang |
| 4 | Văn bản quá 50 trích dẫn có được gọi LLM đếm trước rồi mới từ chối không (TC10)? | Kiểm tra hai tầng. Tầng 1 không gọi LLM: kiểm tra định dạng, dung lượng, lớp văn bản, số từ, ô đồng ý và đếm nhanh tất định (mục đánh số, danh mục tham khảo, DOI); chắc chắn quá 50 thì từ chối ngay, không trừ hạn mức. Tầng 2: văn bản tự do không đếm chắc được thì gọi LLM bóc tách, giới hạn tối đa 51 mục; nếu quá 50 thì dừng trước Lớp 1–3, từ chối theo QĐ2, không trừ hạn mức và vẫn ghi token vào `api_usage_logs`. | Lâm Duy Minh |

### B.2 Giả định thiết kế PA03 áp dụng vào PA04

| Giả định | Kết quả chốt ở PA03 | Ảnh hưởng tới PA04 |
|---|---|---|
| GĐ-01 | Polling tiến độ 1,5 giây, 5 giây khi tab ẩn | TC11 |
| Tên endpoint | Mọi API dùng tiền tố `/api/v1`; báo cáo là `GET /api/v1/checks/{id}` | TC25 và mọi test case dùng tên endpoint mới thay cho `/api/reports/{id}` của PA02 |
| GĐ-02 | PDF có mã lượt, thời điểm, mã băm rút gọn và QR tới trang xác thực | TC24 kiểm tra mã QR và trang `GET /reports/{check_code}/verify` |
| GĐ-03 | Sau 30 ngày chỉ xóa tệp và văn bản gốc, giữ báo cáo | TC26 |
| GĐ-04 | Bộ đệm 7 ngày cho kết quả thành công, 24 giờ cho "không tìm thấy", không lưu lỗi | TC17, TC37 |
| GĐ-05 | 13 mã lý do dạng `L{1,2,3}-TEN-LY-DO` | Mọi kết quả mong muốn dùng mã mới |
| GĐ-06 | SV 10, GV 60, Moderator và Admin 20 lượt/ngày | TC27, TC28, TC32 và ví dụ mức S2 dùng giá trị này |
| GĐ-07 | Đăng ký bằng email đã có vẫn báo thông báo đồng nhất | TC02 |
| GĐ-08 | Bỏ trường *Đề xuất* khỏi phiếu báo lỗi | TC29, TC30 không dùng trường này |
| GĐ-09 | Xóa tài khoản là xóa hẳn, phiếu và nhật ký bỏ liên kết | TC05 |
| GĐ-10 | Mỗi tệp hàng loạt là một lượt; đợt chỉ nhận PDF, DOCX | TC27, TC28 |
| GĐ-11 | Moderator mở phiếu thì khóa 30 phút | TC30 |
| GĐ-12 | WeasyPrint sinh PDF, SMTP gửi email | TC01, TC04, TC24 |

### B.3 Việc còn mở

1. Trích dẫn bịa của TC30 chưa được tra trên 3 CSDL (Phụ lục C).
2. Đánh số mục (câu hỏi 1 ở B.1) theo đúng mẫu; cần giảng viên xác nhận nếu muốn Kế hoạch kiểm thử đứng trước Test case.

---

## Phụ lục C. Nhật ký tra cứu dữ liệu trích dẫn mẫu

| STT | Trích dẫn | Dùng cho | CrossRef | Semantic Scholar | OpenAlex | Kết luận | Người tra, ngày |
|---|---|---|---|---|---|---|---|
| 1 | Trần, T. H., & Lee, J. (2022). A two-step verification workflow for AI research assistants. Journal of Applied Scholarly AI, 4(2), 55–71. | Trích dẫn bịa của TC16 | 0 kết quả | 0 kết quả | 0 kết quả | Dùng được làm trích dẫn bịa | Lâm Duy Minh, 02/12/2026 |
| 2 | Phạm, Q. A. (2021). Neural citation graphs can replace peer review. AI Review Letters, 7, 101–109. | Bản ghi Kho ma `GH-0117` của TC15 | 0 kết quả | 0 kết quả | 0 kết quả | Dùng được làm trích dẫn bịa | Lâm Duy Minh, 02/12/2026 |
| 3 | Walters, W. H., & Wilder, E. I. (2023). Fabrication and errors in the bibliographic citations generated by ChatGPT. Scientific Reports, 13, 14045. DOI 10.1038/s41598-023-41032-5 | Trích dẫn thật đối chứng của TC14–TC16 | Khớp | Khớp | Khớp | Trích dẫn thật | Lâm Duy Minh, 02/12/2026 |
| 4 | Nguyen, V. T., & Tran, H. M. (2024). Deep-Quantum Citation Synthesis for Vietnamese Academic Corpora. Journal of Artificial Intelligence & Computational Linguistics, 18(4), 112–129. DOI 10.9999/jaicl.2024.01804 | Trích dẫn bịa của TC30 | Chưa tra | Chưa tra | Chưa tra | Cần tra trước buổi chạy | Tạ Quang Mạnh, chưa làm |
