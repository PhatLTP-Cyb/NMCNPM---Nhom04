# PA03 – TÀI LIỆU THIẾT KẾ HỆ THỐNG VERICITE (PHẦN PHỤ TRÁCH CỦA TV2)

- **Môn học:** Nhập môn Công nghệ phần mềm (Lớp 24_3)
- **Nhóm thực hiện:** Nhóm 04
- **Người phụ trách phần này:** TV2 – Lâm Duy Minh (MSSV: 24120091)
- **Mảng nghiệp vụ:** Kiểm tra nội dung, kiểm chứng 3 lớp (`U003–U005`, `U008`, `U009`)
- **Phạm vi bàn giao theo [phan-cong-nhom-PA03-PA04.md](../../phan-cong-nhom-PA03-PA04.md):**
  1. **Mục 2 – Mô hình quan niệm (Conceptual Model):** 18 thực thể ngữ nghĩa và các mối quan hệ đối chiếu chặt với 18 use case (`U001–U018`) và 10 quy định nghiệp vụ (`QĐ1–QĐ10`), kèm sơ đồ EER/Conceptual Model.
  2. **Mục 5 – Đặc tả chi tiết 5 màn hình:** `S01` (Trang chủ & Dùng thử), `S04` (Kiểm tra mới kèm tải tài liệu nguồn), `S05` (Đang xử lý), `S09` (Lịch sử kiểm tra), `S10` (Kiểm tra hàng loạt).
  3. **Mục 6 – Đề xuất phương án chốt 2 giả định thiết kế:** `GĐ-01` (Polling tiến độ 1,5 giây) và `GĐ-10` (Mỗi tệp hàng loạt là một lượt; đợt chỉ nhận PDF, DOCX).
  4. **Khung rà chéo cho TV3 (Tạ Quang Mạnh):** Đối chiếu `S06`, `S07`, `S18` với kết quả 3 lớp, 3 nhãn chuẩn và mã lý do.
- **Tài liệu căn cứ:** `PA/PA02/PA02_Nhom04/Final/PA02_Nhom04_PhanTichYeuCau.md`, bộ ảnh prototype PA02 (`S01`–`S21`) và biểu mẫu `Template#2-ThietKe-Compact-2019.pdf`.
- **Ngày hoàn thành:** 02/12/2026

> **Quy ước sử dụng trong toàn tài liệu:**
> - Mã thống nhất: `U001–U018`, `FR-01–FR-18`, `NFR-01–NFR-11`, `QĐ1–QĐ10`, `BM1–BM2`, `S01–S21`, `GĐ-01–GĐ-12`.
> - Ba nhãn kết quả viết nghiêng, đúng chữ: *Đã xác minh* (xanh lá `#15803D`), *Chưa xác minh được* (vàng cam `#B45309`), *Mâu thuẫn với nguồn* (đỏ `#B91C1C`).

---

# MỤC 2. MÔ HÌNH QUAN NIỆM (CONCEPTUAL MODEL)

## 2.1. Mục đích và nguyên tắc mô hình hóa

Mô hình quan niệm biểu diễn **các thực thể ngữ nghĩa cốt lõi** trong miền bài toán VeriCite và mối liên hệ nghiệp vụ giữa chúng, độc lập với chi tiết tối ưu hóa vật lý của hệ quản trị CSDL (PostgreSQL / Redis). Từ phân tích yêu cầu ở PA02 (`18 use case`, `18 FR`, `11 NFR`, `QĐ1–QĐ10` và `4 sơ đồ trạng thái`), hệ thống được mô hình hóa gồm **18 thực thể ngữ nghĩa**, chia thành **5 phân nhóm nghiệp vụ**:

1. **Nhóm 1 – Tài khoản, Phân quyền & Bảo mật (5 thực thể):** `Người dùng`, `Vai trò`, `Mã xác thực tài khoản`, `Phiên đăng nhập`, `Phiên dùng thử khách`.
2. **Nhóm 2 – Kiểm tra nội dung & Tài liệu (5 thực thể):** `Đợt kiểm tra hàng loạt`, `Lượt kiểm tra`, `Tệp tài liệu`, `Mục kiểm chứng`, `Gợi ý tài liệu`.
3. **Nhóm 3 – Chuẩn hóa kết quả & Nguồn học thuật ngoài (2 thực thể):** `Mã lý do chuẩn`, `Bản ghi CSDL học thuật`.
4. **Nhóm 4 – Phản hồi, Kiểm duyệt & Kho tri thức (3 thực thể):** `Phiếu báo lỗi`, `Bản ghi kho trích dẫn`, `Thông báo`.
5. **Nhóm 5 – Quản trị, Hạn mức & Giám sát vận hành (3 thực thể):** `Chính sách hạn mức`, `Nhật ký sử dụng API`, `Nhật ký kiểm toán`.

> **Liên hệ với Mục 4 (Thiết kế dữ liệu vật lý – 16 bảng PostgreSQL + Redis + JSONB):** Hai thực thể có tính tạm thời và cần truy xuất tốc độ cao là `Phiên dùng thử khách` (đếm lượt theo IP/ngày – `QĐ1`) và bộ đệm của `Bản ghi CSDL học thuật` (TTL 7 ngày – `GĐ-04`, `NFR-10`) được triển khai trực tiếp trên **Redis 7**, còn các chi tiết cấu trúc linh hoạt (như danh sách sai lệch trường, mảng vị trí từ tô sáng) có thể lưu dưới dạng cột `JSONB` trong PostgreSQL 16. Do đó, 18 thực thể quan niệm ánh xạ tự nhiên và nhất quán sang 16 bảng quan hệ ở Mục 4.

## 2.2. Sơ đồ Mô hình quan niệm (18 thực thể)

![Hình 2.1. Sơ đồ Mô hình quan niệm hệ thống VeriCite (18 thực thể)](PA03_Nhom04_MoHinhQuanNiem.png)

*Hình 2.1. Sơ đồ Mô hình quan niệm (Conceptual Model / EER) của hệ thống VeriCite gồm 18 thực thể ngữ nghĩa phân theo 5 nhóm nghiệp vụ (tệp nguồn chỉnh sửa: `PA03_Nhom04_MoHinhQuanNiem.drawio`).*

## 2.3. Đặc tả chi tiết 18 thực thể ngữ nghĩa

**Bảng 2.1.** *Danh mục và đặc tả 18 thực thể ngữ nghĩa trong Mô hình quan niệm*

| STT | Mã | Tên thực thể (Tiếng Việt / Gợi ý tên kỹ thuật) | Phân nhóm | Thuộc tính ngữ nghĩa cốt lõi | Vòng đời / Ràng buộc nghiệp vụ | Use Case & QĐ liên quan |
|---|---|---|---|---|---|---|
| 1 | E01 | **Người dùng** (`User`) | Tài khoản & Bảo mật | Mã người dùng, Họ tên, Email (duy nhất), Mật khẩu băm Argon2id, Số lần đăng nhập sai liên tiếp, Mốc mở khóa tạm thời, Trạng thái tài khoản, Ngày tạo | 5 trạng thái theo SC PA02: *Chưa kích hoạt*, *Đang hoạt động*, *Bị khóa tạm thời* (15 phút sau 5 lần sai), *Bị khóa vĩnh viễn*, *Đã xóa*. Xóa tài khoản thực hiện xóa định danh và `SET NULL` trên phiếu báo lỗi (`GĐ-09`). | U001, U002, U013, U016–U018; QĐ8, QĐ9 |
| 2 | E02 | **Vai trò** (`Role`) | Tài khoản & Bảo mật | Mã vai trò, Tên vai trò (`STUDENT`, `LECTURER`, `MODERATOR`, `ADMIN`), Mô tả quyền hạn | Mỗi tài khoản mới mặc định mang vai `STUDENT`; vai `LECTURER`, `MODERATOR` do Quản trị viên cấp/thu hồi. Dùng để thực thi RBAC ở tầng API (`FR-01`). | U001, U002, U013; FR-01, FR-16 |
| 3 | E03 | **Mã xác thực tài khoản** (`AuthToken`) | Tài khoản & Bảo mật | Mã token, Loại (`EMAIL_ACTIVATION` / `PASSWORD_RESET`), Giá trị băm token, Thời điểm hết hạn, Thời điểm đã sử dụng | Token kích hoạt hiệu lực 24 giờ (`U016`); token đặt lại mật khẩu hiệu lực 30 phút, tối đa 3 yêu cầu/giờ (`U017`). Dùng 1 lần duy nhất, lưu dạng băm (`NFR-04`). | U001, U016, U017; FR-18, QĐ9 |
| 4 | E04 | **Phiên đăng nhập** (`UserSession`) | Tài khoản & Bảo mật | Mã phiên, Mã băm Refresh Token, Địa chỉ IP, User-Agent, Thời điểm tạo, Thời điểm hết hạn, Cờ thu hồi (`revoked_at`) | Khi người dùng đăng xuất (`U002`), đặt lại mật khẩu (`U017`), bị khóa (`U013`) hoặc xóa tài khoản (`U018`), toàn bộ phiên đang hoạt động bị vô hiệu hóa ngay lập tức. | U002, U013, U017, U018; NFR-04, NFR-05 |
| 5 | E05 | **Phiên dùng thử khách** (`GuestTrialSession`) | Tài khoản & Bảo mật | Định danh khách (IP băm + Session ID), Ngày áp dụng, Số lượt đã dùng trong ngày (0–3), Thời điểm làm mới (00:00) | Áp dụng riêng cho Khách vãng lai: tối đa **3 lượt/ngày**, **5 trích dẫn/lượt**, không lưu lịch sử, không tải tài liệu nguồn, không xuất PDF (`QĐ1`). Triển khai vật lý trên Redis (TTL theo ngày). | U003; FR-02, QĐ1 |
| 6 | E06 | **Đợt kiểm tra hàng loạt** (`BatchCheck`) | Kiểm tra & Tài liệu | Mã đợt (`BT-yyyy-xxxxx`), Tên đợt, Chế độ rủi ro áp dụng, Tổng số tệp (≤ 30), Số tệp hoàn tất, Số tệp lỗi, Trạng thái đợt, Thời điểm tạo/hoàn tất | Chỉ vai trò `LECTURER` mới tạo được (`U009`). Cô lập lỗi từng tệp; một tệp lỗi không làm dừng các tệp còn lại (`QĐ3`, `NFR-08`). Đề xuất theo `GĐ-10`: mỗi tệp hợp lệ tương ứng 1 `Lượt kiểm tra` con. | U009; FR-13, QĐ3, GĐ-10 |
| 7 | E07 | **Lượt kiểm tra** (`CheckRun`) | Kiểm tra & Tài liệu | Mã lượt hiển thị (`VC-yyyy-xxxxx`), Tiêu đề đợt (`BM1`), Hình thức nhập (`PASTE` / `FILE`), Văn bản gốc, Chế độ rủi ro (`NORMAL` 90% / `STRICT` 95%), Công đoạn hiện tại (1–4) & % tiến độ, Trạng thái lượt, Phiên bản LLM & Prompt, Thời điểm tra cứu, Thời điểm tự xóa tệp (+30 ngày), Cờ xác nhận gửi LLM | Vòng đời đầy đủ theo SC PA02: *Khởi tạo*, *Đang chờ xử lý*, *Đang bóc tách thông tin*, *Đang kiểm chứng*, *Hoàn tất*, *Đã lưu trữ*, *Lỗi xử lý*, *Đã xóa*. Lượt lỗi không tạo báo cáo dở dang và không trừ hạn mức (`NFR-08`). Lưu đủ siêu dữ liệu truy vết (`NFR-06`). | U003–U009; FR-03–FR-13, QĐ2, QĐ4, QĐ7, QĐ8, GĐ-01, GĐ-03 |
| 8 | E08 | **Tệp tài liệu** (`UploadedDocument`) | Kiểm tra & Tài liệu | Mã tệp, Vai trò tệp (`INPUT_DOC` / `SOURCE_DOC` / `BATCH_SHARED_SOURCE`), Tên tệp gốc, Định dạng (`.pdf`, `.docx`, `.txt`), Dung lượng (≤ 10 MB), Số trang, Đường dẫn lưu trữ ngoài thư mục công khai, Văn bản trích xuất theo trang/đoạn, Cờ có lớp văn bản (`has_text_layer`), Mốc tự xóa (`expires_at = +30 ngày`), Trạng thái xóa | Tệp PDF scan không có lớp văn bản bị từ chối nếu là tệp kiểm tra, hoặc cảnh báo nếu là tài liệu nguồn (`U004`, `U005`). Tự động xóa vĩnh viễn sau 30 ngày hoặc khi người dùng xóa lượt/xóa tài khoản (`QĐ8`, `GĐ-03`). | U004, U005, U008, U009; FR-03, FR-07, FR-12, QĐ2, QĐ8 |
| 9 | E09 | **Mục kiểm chứng** (`VerificationItem`) | Kiểm tra & Tài liệu | Mã mục, Số thứ tự trong báo cáo, Phân loại (`CITATION` / `QUOTE` / `CLAIM`), Nội dung trích xuất nguyên văn, Vị trí ký tự (`start_offset`, `end_offset`), Lớp kiểm chứng (`L1` / `L2` / `L3`), Nhãn kết quả chuẩn (*Đã xác minh* / *Chưa xác minh được* / *Mâu thuẫn với nguồn*), Mức cảnh báo (`HIGH` / `MEDIUM` / `LOW`), Dấu vân tay trích dẫn (nếu là Citation), Chi tiết sai lệch trường / Độ tương đồng (%) & vị trí trang-đoạn & danh sách từ tô sáng (JSON), Liên kết nguồn đối chiếu | Mọi mục sau kiểm chứng bắt buộc mang **đúng 1 nhãn** và **đúng 1 mã lý do** (`QĐ4`). Phải vượt qua kiểm tra bám văn bản gốc 100% tại `(start_offset, end_offset)` (`FR-04`). Không bao giờ bị ẩn ở bất kỳ chế độ nào (`QĐ7`). | U003–U007, U010; FR-04–FR-11, QĐ4–QĐ7 |
| 10 | E10 | **Gợi ý tài liệu** (`SuggestedReference`) | Kiểm tra & Tài liệu | Mã gợi ý, Tiêu đề bài báo gợi ý, Tác giả, Năm công bố, Nguồn CSDL (`Semantic Scholar` / `OpenAlex`), Liên kết URL/DOI, Thứ tự xếp hạng (1–5) | Tối đa **5 tài liệu gợi ý** cho mỗi mục loại `CLAIM` đi qua Lớp 3 (`QĐ5`, `FR-08`). Chỉ mang tính tham khảo cho người dùng tự đối chiếu, tuyệt đối không đổi nhãn sang *Đã xác minh*. | U004, U006, U007; FR-08, QĐ5 |
| 11 | E11 | **Mã lý do chuẩn** (`ReasonCode`) | Chuẩn hóa & Nguồn ngoài | Mã lý do (`L1-KHOP`, `L1-SAI-TRUONG`, `L1-SAI-DOI`, `L1-KHONG-THAY`, `L1-KHONG-TRA-CUU`, `KHO-MA`, `DS-THAT`, `L2-KHOP`, `L2-LECH`, `L2-KHONG-NGUON`, `L3-KHONG-NGUON`), Lớp áp dụng, Nhãn tương ứng, Mức cảnh báo mặc định, Mô tả tiếng Việt chuẩn | Đảm bảo tính minh bạch, nhất quán giữa giao diện web (`S06`, `S18`), bản xuất PDF (`S08`) và thống kê (`NFR-06`, `GĐ-05`). | U003, U004, U006, U007; FR-09, NFR-06, GĐ-05 |
| 12 | E12 | **Bản ghi CSDL học thuật** (`ExternalAcademicRecord`) | Chuẩn hóa & Nguồn ngoài | Khóa tra cứu (DOI chuẩn hóa hoặc khóa truy vấn tiêu đề), Nguồn (`CrossRef` / `Semantic Scholar` / `OpenAlex`), Tiêu đề chuẩn, Danh sách tác giả, Năm xuất bản, Tạp chí/Hội nghị, DOI chính thức, URL gốc, Thời điểm tra cứu, Thời hạn bộ đệm (TTL 7 ngày) | Là căn cứ xác minh tất định ở Lớp 1 (`FR-05`, `FR-06`, `NFR-07`). Lưu đệm trên Redis 7 ngày (`GĐ-04`, `NFR-10`) để tránh vượt rate limit và giảm độ trễ xuống < 30 giây (`NFR-01`). | U003, U004, U006, U009; FR-05, FR-06, NFR-07, NFR-10, GĐ-04 |
| 13 | E13 | **Phiếu báo lỗi** (`FeedbackTicket`) | Phản hồi & Kho tri thức | Mã phiếu (`FB-yyyy-xxxxx`), Phân loại lỗi (`WRONG_LABEL` / `WRONG_SOURCE` / `OTHER`), Ghi chú giải trình, Đề xuất chỉnh sửa (`GĐ-08`), Liên kết/Tệp bằng chứng, Trạng thái phiếu, Thời điểm khóa tạm (`locked_at` – 30 phút theo `GĐ-11`), Quyết định & Lý do phản hồi của Moderator, Thời điểm tạo/đóng | Vòng đời 6 trạng thái theo SC PA02: *Khởi tạo*, *Chờ duyệt*, *Đang thẩm định*, *Đã chấp nhận*, *Đã từ chối*, *Đã đóng*. Một người dùng chỉ gửi tối đa 1 phiếu cho cùng một `Mục kiểm chứng` (`U010` 1a). Gửi phiếu không làm đổi kết quả ngay (`QĐ10`). | U010, U011; FR-14, FR-15, QĐ10, GĐ-08, GĐ-11 |
| 14 | E14 | **Bản ghi kho trích dẫn** (`CitationRegistryEntry`) | Phản hồi & Kho tri thức | Mã kho (`GH-xxxx` cho kho ma / `RL-xxxx` cho danh sách thật), Dấu vân tay trích dẫn (Fingerprint Hash – duy nhất), Loại danh sách (`GHOST_LIST` / `VERIFIED_LIST`), Siêu dữ liệu trích dẫn (tiêu đề, tác giả, năm, tạp chí, DOI/ISBN), Bằng chứng xác thực (bắt buộc với `VERIFIED_LIST`), Trạng thái bản ghi, Người thêm/cập nhật, Ngày cập nhật | Vòng đời theo SC PA02: *Mới phát hiện* → *Đã xác nhận ma* / *Đã xác minh thật* ↔ *Nghi ngờ sai lệch* → *Đã gỡ bỏ*. Tra cứu ưu tiên trước CSDL ngoài ở Lớp 1 (`FR-05`). Không lưu văn bản riêng tư của người dùng (`U012`). | U003, U004, U011, U012; FR-05, FR-15, QĐ4, QĐ10 |
| 15 | E15 | **Thông báo** (`Notification`) | Phản hồi & Kho tri thức | Mã thông báo, Loại (`FEEDBACK_RESOLVED` / `ACCOUNT_UNLOCKED` / `BUDGET_ALERT_80`), Tiêu đề, Nội dung, Đối tượng liên kết (Mã phiếu / URL), Trạng thái đã đọc (`is_read`), Thời điểm tạo | Thông báo cho người báo lỗi khi Moderator chốt quyết định (`U010`, `U011`); thông báo cảnh báo ngân sách chạm 80% cho Quản trị viên (`U015`, `FR-17`). | U010, U011, U013, U015; FR-14, FR-17 |
| 16 | E16 | **Chính sách hạn mức** (`QuotaPolicy`) | Quản trị & Giám sát | Mã chính sách, Phạm vi áp dụng (`ROLE_DEFAULT` hoặc `USER_OVERRIDE`), Số lượt kiểm tra tối đa/ngày, Số trích dẫn tối đa/lượt, Số tệp tối đa/đợt hàng loạt, Thời điểm cập nhật | Áp dụng mặc định theo vai trò (Sinh viên: 10 lượt/ngày; Giảng viên/Moderator/Admin: 20 lượt/ngày theo `GĐ-06`, tối đa 50 trích dẫn/lượt theo `QĐ2`, 30 tệp/đợt theo `QĐ3`) và cho phép ghi đè riêng từng tài khoản (`U014`). | U004, U009, U014; FR-16, QĐ1–QĐ3, GĐ-06 |
| 17 | E17 | **Nhật ký sử dụng API** (`ApiUsageLog`) | Quản trị & Giám sát | Mã nhật ký, Nhà cung cấp (`LLM_PROVIDER` / `CROSSREF` / `SEMANTIC_SCHOLAR` / `OPENALEX`), Tên mô hình/Endpoint, Prompt Tokens, Completion Tokens, Chi phí ước tính (USD), Trạng thái HTTP/Lỗi, Thời gian phản hồi (ms), Cờ trúng bộ đệm (`cache_hit`), Thời điểm gọi | Phục vụ thống kê theo ngày/tuần trên Dashboard Quản trị viên (`U015`, `FR-17`) và kích hoạt cảnh báo khi chi phí chạm 80% trần ngân sách $10 (`NFR-10`). | U003, U004, U009, U015; FR-17, NFR-10 |
| 18 | E18 | **Nhật ký kiểm toán** (`AuditLog`) | Quản trị & Giám sát | Mã nhật ký, Người thực hiện (có thể `NULL` nếu hệ thống tự dọn dẹp), Hành động (`APPROVE_FEEDBACK`, `UPDATE_REGISTRY`, `LOCK_USER`, `CHANGE_ROLE`, `UPDATE_QUOTA`, `DELETE_ACCOUNT`, `ACCESS_DENIED_403`), Đối tượng tác động (Loại + ID), Lý do bắt buộc, Dữ liệu trước/sau (JSON), Địa chỉ IP, Thời điểm | Chỉ ghi thêm (append-only), không cho phép sửa/xóa. Đáp ứng yêu cầu lưu vết kiểm duyệt (`QĐ10`, `U011`, `U012`), xóa tài khoản (`U018`) và an ninh chống truy cập trái quyền (`NFR-05`, `S17`). | U008–U014, U018; FR-15, FR-16, QĐ10, NFR-05 |

## 2.4. Bảng các mối quan hệ và bản số (Relationships & Cardinality)

**Bảng 2.2.** *Danh sách các mối quan hệ ngữ nghĩa giữa 18 thực thể*

| STT | Thực thể nguồn | Tên quan hệ | Thực thể đích | Bản số (Cardinality) | Diễn giải nghiệp vụ & Ràng buộc |
|---|---|---|---|---|---|
| 1 | `Vai trò` (E02) | phân quyền cho | `Người dùng` (E01) | `1 — 0..*` | Mỗi người dùng mang đúng 1 vai trò hiện hành; một vai trò áp dụng cho nhiều người dùng (`FR-01`, `U013`). |
| 2 | `Người dùng` (E01) | sở hữu | `Mã xác thực tài khoản` (E03) | `1 — 0..*` | Một người dùng có thể phát sinh nhiều token kích hoạt/đặt lại mật khẩu theo thời gian (`U016`, `U017`). |
| 3 | `Người dùng` (E01) | duy trì | `Phiên đăng nhập` (E04) | `1 — 0..*` | Một người dùng có thể đăng nhập trên nhiều thiết bị; toàn bộ phiên bị thu hồi khi đổi mật khẩu/khóa/xóa (`U002`, `U017`, `U018`). |
| 4 | `Người dùng` (E01) | khởi tạo | `Đợt kiểm tra hàng loạt` (E06) | `1 — 0..*` | Chỉ người dùng có vai trò `Giảng viên` mới tạo được đợt kiểm tra hàng loạt (`U009`, `QĐ3`). |
| 5 | `Người dùng` (E01) | thực hiện | `Lượt kiểm tra` (E07) | `0..1 — 0..*` | Lượt kiểm tra của thành viên gắn với đúng 1 `Người dùng`; lượt dùng thử của Khách (`U003`) có `Người dùng = NULL` và gắn với `Phiên dùng thử khách`. |
| 6 | `Phiên dùng thử khách` (E05) | tạo tạm thời | `Lượt kiểm tra` (E07) | `0..1 — 0..3` | Mỗi phiên dùng thử theo IP/ngày chỉ tạo tối đa 3 lượt dùng thử không lưu lịch sử (`QĐ1`). |
| 7 | `Đợt kiểm tra hàng loạt` (E06) | bao gồm | `Lượt kiểm tra` (E07) | `0..1 — 1..30` | Theo `GĐ-10` và `QĐ3`, một đợt hàng loạt chứa từ 1 đến tối đa 30 lượt kiểm tra con độc lập. |
| 8 | `Lượt kiểm tra` (E07) | đính kèm | `Tệp tài liệu` (E08) | `1 — 0..*` | Gồm 0–1 tệp kiểm tra (`INPUT_DOC`, vì có thể dán văn bản) và 0..n tệp tài liệu nguồn đối chiếu (`SOURCE_DOC`, `U005`). |
| 9 | `Đợt kiểm tra hàng loạt` (E06) | dùng chung | `Tệp tài liệu` (E08) | `0..1 — 0..*` | Cho phép Giảng viên gắn 0..n tài liệu nguồn dùng chung cho cả lớp trong cùng đợt (như `Giao-trinh-CNPM-2019.pdf` trên `S10`). |
| 10 | `Lượt kiểm tra` (E07) | bóc tách thành | `Mục kiểm chứng` (E09) | `1 — 0..*` | Một lượt hoàn tất chứa các trích dẫn (≤ 50 theo `QĐ2`, ≤ 5 theo `QĐ1`), câu trích và nhận định; lượt lỗi có 0 mục (`NFR-08`). |
| 11 | `Mục kiểm chứng` (E09) | nhận | `Gợi ý tài liệu` (E10) | `1 — 0..5` | Chỉ áp dụng cho mục loại `CLAIM` ở Lớp 3; tối đa 5 tài liệu gợi ý tham khảo (`QĐ5`, `FR-08`). |
| 12 | `Mã lý do chuẩn` (E11) | giải thích cho | `Mục kiểm chứng` (E09) | `1 — 0..*` | Mọi mục kiểm chứng đều gắn đúng 1 mã lý do chuẩn tiếng Việt (`QĐ4`, `NFR-06`). |
| 13 | `Bản ghi CSDL học thuật` (E12) | đối chiếu với | `Mục kiểm chứng` (E09) | `0..1 — 0..*` | Một bản ghi từ CrossRef/Semantic Scholar/OpenAlex có thể dùng làm nguồn đối chiếu cho nhiều mục trích dẫn giống nhau (nhờ bộ đệm Redis `GĐ-04`). |
| 14 | `Bản ghi kho trích dẫn` (E14) | khớp dấu vân tay với | `Mục kiểm chứng` (E09) | `0..1 — 0..*` | Nếu khớp `GHOST_LIST` → gán ngay *Mâu thuẫn với nguồn* (`KHO-MA`); nếu khớp `VERIFIED_LIST` → gán ngay *Đã xác minh* (`DS-THAT`) (`FR-05`). |
| 15 | `Mục kiểm chứng` (E09) | bị phản hồi qua | `Phiếu báo lỗi` (E13) | `1 — 0..1` | Mỗi mục trong một lượt kiểm tra chỉ cho phép chủ sở hữu báo lỗi tối đa 1 lần (`U010` 1a, `S07`). |
| 16 | `Người dùng` (E01) | gửi / thẩm định | `Phiếu báo lỗi` (E13) | `0..1 — 0..*` | Quan hệ hai vai trò: (a) Người báo lỗi (có thể `SET NULL` nếu người dùng tự xóa tài khoản theo `GĐ-09`), (b) Moderator nhận khóa và thẩm định phiếu (`U011`, `GĐ-11`). |
| 17 | `Phiếu báo lỗi` (E13) | dẫn tới cập nhật | `Bản ghi kho trích dẫn` (E14) | `0..* — 0..1` | Khi Moderator chấp nhận phiếu báo lỗi (`U011`), hệ thống thêm/cập nhật bản ghi tương ứng trong kho trích dẫn ma hoặc danh sách thật (`QĐ10`). |
| 18 | `Người dùng` (E01) | nhận | `Thông báo` (E15) | `1 — 0..*` | Người báo lỗi nhận kết quả duyệt; Quản trị viên nhận cảnh báo chi phí API vượt 80% ngân sách (`U010`, `U015`). |
| 19 | `Vai trò` (E02) / `Người dùng` (E01) | được áp dụng | `Chính sách hạn mức` (E16) | `1 — 0..1` | Mỗi vai trò có 1 chính sách mặc định; mỗi người dùng có thể có 0 hoặc 1 chính sách ghi đè cá biệt (`U014`, `FR-16`). |
| 20 | `Lượt kiểm tra` (E07) | phát sinh | `Nhật ký sử dụng API` (E17) | `0..1 — 0..*` | Một lượt kiểm tra phát sinh 1..n lời gọi LLM (bóc tách, retry nếu lệch bám văn bản) và 0..n lời gọi CSDL học thuật (`FR-17`, `NFR-10`). |
| 21 | `Người dùng` (E01) | phát sinh vết | `Nhật ký kiểm toán` (E18) | `0..1 — 0..*` | Lưu toàn bộ tác động của Moderator (`U011`, `U012`), Quản trị viên (`U013`, `U014`), người dùng tự xóa (`U018`) và truy cập trái quyền (`NFR-05`). |

## 2.5. Bảng kiểm tra độ phủ 18 Use Case & 10 Quy định nghiệp vụ

**Bảng 2.3.** *Kiểm tra độ phủ giữa Mô hình quan niệm (18 thực thể) với `U001–U018` và `QĐ1–QĐ10`*

| Hạng mục PA02 | Thực thể đáp ứng trực tiếp trong Mô hình quan niệm | Đánh giá độ phủ |
|---|---|---|
| **U001, U002, U016, U017, U018** (Tài khoản & QĐ9) | E01 (`Người dùng`), E02 (`Vai trò`), E03 (`Mã xác thực`), E04 (`Phiên đăng nhập`), E18 (`Nhật ký kiểm toán`) | Đủ 100%, khớp 5 trạng thái SC Tài khoản |
| **U003** (Dùng thử & QĐ1) | E05 (`Phiên dùng thử khách`), E07 (`Lượt kiểm tra`), E09 (`Mục kiểm chứng`), E11 (`Mã lý do`), E12 (`Bản ghi CSDL`), E14 (`Kho trích dẫn`), E17 (`Nhật ký API`) | Đủ 100% |
| **U004, U005** (Kiểm tra 3 lớp, Tải nguồn & QĐ2, QĐ4–QĐ7) | E01, E07, E08 (`Tệp tài liệu`), E09, E10 (`Gợi ý tài liệu`), E11, E12, E14, E16 (`Chính sách hạn mức`), E17 | Đủ 100%, khớp 8 trạng thái SC Lượt kiểm tra |
| **U006, U007, U008** (Báo cáo, PDF, Lịch sử & QĐ7, QĐ8) | E01, E07, E08, E09, E10, E11, E12, E18 | Đủ 100%, hỗ trợ tự xóa tệp sau 30 ngày (`GĐ-03`) |
| **U009** (Kiểm tra hàng loạt & QĐ3) | E01, E02, E06 (`Đợt kiểm tra hàng loạt`), E07, E08, E16, E17 | Đủ 100%, hỗ trợ tài liệu nguồn dùng chung & cô lập lỗi |
| **U010, U011, U012** (Báo lỗi, Kiểm duyệt, Kho trích dẫn & QĐ10) | E01, E09, E13 (`Phiếu báo lỗi`), E14 (`Bản ghi kho trích dẫn`), E15 (`Thông báo`), E18 (`Nhật ký kiểm toán`) | Đủ 100%, khớp SC Phiếu báo lỗi & SC Trích dẫn trong kho |
| **U013, U014, U015** (Quản trị, Hạn mức, Thống kê & NFR-10) | E01, E02, E04, E15, E16, E17, E18 | Đủ 100%, đáp ứng cảnh báo 80% ngân sách |

---

# MỤC 5. ĐẶC TẢ CHI TIẾT CÁC MÀN HÌNH PHỤ TRÁCH (S01, S04, S05, S09, S10)

Các màn hình tuân thủ thống nhất hệ thống thiết kế (Design System) đã xác lập ở PA02: màu chính `#4F46E5`, nền `#F8FAFC`, chữ `#0F172A`, phông `Be Vietnam Pro`, hỗ trợ chế độ Sáng/Tối, thiết kế responsive từ `360px` (`NFR-09`), mọi nhãn trạng thái đều kết hợp **màu sắc + chữ tiếng Việt + biểu tượng** để đảm bảo khả năng tiếp cận.

---

## 5.1. Màn hình S01 – Trang chủ và Dùng thử

| Thuộc tính | Chi tiết |
|---|---|
| **Mã & Tên màn hình** | `S01` – Trang chủ và Dùng thử |
| **Vai trò truy cập** | Khách vãng lai (`STK-04` – chưa đăng nhập) |
| **Use Case & Yêu cầu** | `U003`; `FR-02`, `QĐ1`, `QĐ4`, `NFR-01`, `NFR-06`, `NFR-09`, `NFR-10` |
| **Điểm vào (Entry)** | Truy cập trực tiếp URL trang chủ `/` hoặc sau khi đăng xuất (`U002`) / xóa tài khoản (`U018`). |
| **Điểm ra (Exit)** | Chuyển sang `S02` (Đăng ký tài khoản) hoặc `S03` (Đăng nhập). |
| **Ảnh tham chiếu PA02** | `PA/PA02/PA02_Nhom04/Final/media/S01.png` (Hình 5.1 PA02) |

### 5.1.1. Bố cục và thành phần giao diện

**Bảng 5.1.** *Đặc tả các thành phần giao diện trên màn hình S01*

| STT | Vùng / Thành phần | Loại control | Ràng buộc dữ liệu & Hành vi hiển thị |
|---|---|---|---|
| 1 | **Thanh điều hướng (Header)** | Navigation Bar | Logo VeriCite, công tắc chế độ `Sáng / Tối`, liên kết `Cách hoạt động`, nút `Đăng nhập` (`S03`), nút nổi bật `Đăng ký` (`S02`). |
| 2 | **Khối giới thiệu (Cột trái)** | Static Info Cards | Tiêu đề giá trị cốt lõi (*"Kiểm chứng trích dẫn trước khi nộp bài"*), giải thích nguyên tắc LLM chỉ bóc tách, 3 thẻ tóm tắt **Lớp 1 – Tra CSDL học thuật**, **Lớp 2 – So khớp tài liệu nguồn**, **Lớp 3 – Gợi ý tài liệu**, và 3 huy hiệu giải thích 3 nhãn chuẩn (*Đã xác minh*, *Chưa xác minh được*, *Mâu thuẫn với nguồn*). |
| 3 | **Thẻ đếm hạn mức dùng thử** | Status Badge | Hiển thị `Còn X/3 lượt hôm nay` (lấy từ `GuestTrialSession` theo IP/phiên). Đổi màu đỏ `Còn 0/3 lượt hôm nay` khi hết lượt. |
| 4 | **Ô nhập danh mục trích dẫn** | Textarea | Cho phép dán danh mục tham khảo (mỗi dòng một trích dẫn). Bộ đếm trực tiếp bên dưới: `N/5 trích dẫn` (ước lượng theo dòng không rỗng) kèm gợi ý *"Đăng ký để kiểm tra văn bản đầy đủ đến 10.000 từ"*. |
| 5 | **Hộp thông báo gửi dữ liệu tới LLM** | Info Banner | Nêu rõ văn bản sẽ được gửi tới dịch vụ LLM bên ngoài chỉ để tách thông tin; nhãn do nguồn tất định quyết định. *(Lưu ý bổ sung checkbox xác nhận nếu nhóm chốt thống nhất với S04).* |
| 6 | **Nút `Kiểm tra (dùng 1 lượt)`** | Primary Button | Kích hoạt `POST /api/guest/checks` (hoặc `/checks/trial`). Hiển thị trạng thái `Đang xử lý...` trong lúc chờ (`≤ 30s`). Bị vô hiệu hóa (disabled) khi ô nhập trống, vượt 5 trích dẫn, hoặc còn `0/3` lượt. |
| 7 | **Bảng Kết quả lượt dùng thử** | Data Table | Hiển thị ngay dưới khung nhập sau khi hoàn tất: góc phải đếm nhanh `✓ X | ? Y | ! Z`; 4 cột: **Nhãn** (3 nhãn chuẩn), **Trích dẫn**, **Mã lý do** (`L1-KHOP`, `L1-SAI-TRUONG`, `L1-KHONG-THAY`, `KHO-MA`, `DS-THAT` kèm giải thích tiếng Việt), **Nguồn** (liên kết DOI/URL mở tab mới). |
| 8 | **Thanh hành động khóa PDF** | Locked Action Bar | Nút `🔒 Xuất PDF` (bấm vào mở hộp thoại mời đăng ký `U003` 7a) kèm dòng giải thích *"Khách không có lịch sử, kết quả mất khi rời trang. Đăng ký miễn phí để lưu lịch sử và xuất PDF"* và nút `Đăng ký`. |

### 5.1.2. Xử lý các trạng thái biên và lỗi (`U003` kịch bản phụ)
- **Trạng thái > 5 trích dẫn (`U003` 5a):** Viền ô nhập chuyển đỏ, hiển thị dòng `6/5 trích dẫn · vượt giới hạn` và khung cảnh báo đỏ *"Lượt dùng thử tối đa 5 trích dẫn. Bạn đang có 6 trích dẫn: hãy rút gọn hoặc đăng ký để kiểm tra đến 50 trích dẫn"* + nút `Đăng ký`. Nút `Kiểm tra` bị khóa; **không gọi LLM, không trừ lượt**.
- **Trạng thái hết 3/3 lượt/ngày (`U003` 4a):** Ô nhập khóa (`Đã hết lượt dùng thử hôm nay`), khung cảnh báo cam *"Bạn đã sử dụng hết 3/3 lượt dùng thử hôm nay. Lượt dùng thử làm mới lúc 00:00. Đăng ký miễn phí để kiểm tra ngay, có lịch sử và xuất PDF"* + nút `Đăng ký miễn phí`.
- **Trạng thái lỗi dịch vụ ngoài (`U003` 4b):** Nếu LLM lỗi/timeout, hiển thị cảnh báo lỗi tạm thời và **giữ nguyên số lượt còn lại**; nếu CSDL học thuật lỗi, gán nhãn *Chưa xác minh được* với mã `L1-KHONG-TRA-CUU`.

---

## 5.2. Màn hình S04 – Kiểm tra mới (kèm tải tài liệu nguồn)

| Thuộc tính | Chi tiết |
|---|---|
| **Mã & Tên màn hình** | `S04` – Kiểm tra mới (kèm tải tài liệu nguồn) |
| **Vai trò truy cập** | Sinh viên (`STK-02`), Giảng viên (`STK-03`) *(đã đăng nhập)* |
| **Use Case & Yêu cầu** | `U004`, `U005` (`<<extend>>`); `FR-03`, `FR-10`, `FR-16`, `QĐ2`, `QĐ6`, `QĐ7`, `QĐ8`, `BM1` |
| **Điểm vào (Entry)** | Mặc định sau khi Sinh viên/Giảng viên đăng nhập (`S03`), hoặc chọn `Kiểm tra mới` trên thanh điều hướng trái, hoặc bấm `Kiểm tra lại` từ `S06`. |
| **Điểm ra (Exit)** | Chuyển sang `S05` (Đang xử lý) sau khi khởi tạo lượt thành công (`HTTP 202 Accepted`). |
| **Ảnh tham chiếu PA02** | `PA/PA02/PA02_Nhom04/Final/media/S04.png` (Hình 5.4 PA02) |

### 5.2.1. Bố cục và thành phần giao diện (khớp biểu mẫu `BM1`)

**Bảng 5.2.** *Đặc tả các thành phần giao diện trên màn hình S04*

| STT | Vùng / Thành phần | Loại control | Ràng buộc dữ liệu & Hành vi hiển thị |
|---|---|---|---|
| 1 | **Thanh bên trái (Sidebar)** | Navigation Menu | Mục `Kiểm tra mới` (đang chọn), `Lịch sử kiểm tra` (`S09`), và riêng với vai Giảng viên có thêm mục `Kiểm tra hàng loạt` (`S10`). Cuối sidebar hiển thị tên người dùng + vai trò (`Lê Hoàng Vy · Sinh viên`). |
| 2 | **Ô Tiêu đề đợt kiểm tra** *(đồng bộ BM1)* | Text Input (Optional) | Độ dài 1–150 ký tự; nếu để trống hệ thống tự lấy theo tên tệp tải lên hoặc mặc định `"Kiểm tra ngày dd/mm/yyyy"` để dễ tra cứu ở `S09`. |
| 3 | **Thẻ chọn hình thức nhập (`Dán văn bản` / `Tải tệp`)** | Tab Switcher | Mặc định tab `Dán văn bản`.<br>• **Tab Dán văn bản:** Textarea kèm thanh tiến độ đếm từ `X / 10.000 từ` và ước tính số mục `Ước tính Y / 50 mục`.<br>• **Tab Tải tệp:** Vùng kéo-thả/chọn 1 tệp `.pdf`, `.docx`, `.txt`, tối đa **10 MB** (`QĐ2`). |
| 4 | **Khu vực `Tài liệu nguồn để đối chiếu câu trích` (U005)** | Multi-File Uploader | Tùy chọn (có thể để trống). Nút `+ Thêm tài liệu nguồn` cho phép chọn nhiều tệp `.pdf` (có lớp văn bản), `.docx`, `.txt` (mỗi tệp ≤ 10 MB). Mỗi tệp hiển thị tên, dung lượng, số trang (ví dụ `2,4 MB · 48 trang`) và nút `×` gỡ bỏ. |
| 5 | **Khu vực `Chế độ rủi ro`** | Radio Card Group | 2 thẻ lựa chọn (`QĐ7`, `FR-10`):<br>• **`Thông thường` (mặc định):** Ngưỡng khớp câu trích ≥ 90%, mục xếp theo mức cảnh báo.<br>• **`Học thuật nghiêm ngặt`:** Ngưỡng khớp câu trích ≥ 95%, gom mọi mục khác *Đã xác minh* lên đầu; ghi rõ *"Không mục nào bị ẩn"*. |
| 6 | **Thẻ `Hạn mức hôm nay` (Cột phải)** | Quota Widget | Hiển thị `Còn X / Y lượt còn lại · làm mới lúc 00:00` (SV mặc định 10, GV mặc định 20 theo `GĐ-06`), thanh tiến độ và ghi chú `Tối đa 50 trích dẫn mỗi lượt. Lượt này dùng 1 lượt`. |
| 7 | **Khối xác nhận gửi dữ liệu tới LLM** | Info Box + Checkbox | Thông báo rõ văn bản (đã tách bỏ thông tin định danh tài khoản theo `NFR-05`) sẽ được gửi tới dịch vụ LLM để bóc tách; kèm **ô Checkbox xác nhận đồng ý** bắt buộc tích chọn trước khi bấm `Bắt đầu kiểm tra` (theo `FR-03` tiêu chí 4 và `BM1` trường 7). |
| 8 | **Nút `Bắt đầu kiểm tra` & Ghi chú lưu trữ** | Primary Button + Caption | Gửi yêu cầu `POST /api/checks`. Chỉ kích hoạt khi dữ liệu đầu vào hợp lệ, còn hạn mức (`> 0`) và đã tích checkbox xác nhận LLM. Dưới nút ghi chú chính sách `QĐ8`: *"Tệp tải lên tự động xoá sau 30 ngày; báo cáo được lưu trong Lịch sử cho tới khi bạn xoá"*. |

### 5.2.2. Kiểm tra hợp lệ đầu vào & trạng thái từ chối (`U004` 4a, `U005` 3a–4a)
- **Sai định dạng tệp** (ví dụ `anh-chup.png`): Thẻ lỗi đỏ *"anh-chup.png: định dạng không hỗ trợ. Chỉ nhận PDF, DOCX, TXT."*
- **Vượt 10.000 từ** (ví dụ `Ban-thao.docx`): Thẻ lỗi đỏ *"Ban-thao.docx: 10.001 từ, vượt giới hạn 10.000 từ."*
- **Vượt 10 MB** (ví dụ `Luan-van-ban-day-du.pdf`): Thẻ lỗi đỏ *"Luan-van-ban-day-du.pdf: 14,2 MB vượt giới hạn 10 MB."*
- **PDF scan không có lớp văn bản:**
  - Nếu là **tệp văn bản kiểm tra**: chặn tạo lượt, báo lỗi đỏ yêu cầu cung cấp tệp có lớp văn bản.
  - Nếu là **tệp tài liệu nguồn** (ví dụ `Giao-trinh-scan.pdf`): viền đỏ/cảnh báo cam *"Không đọc được nội dung (PDF scan, không có lớp văn bản). Câu trích đối chiếu với tệp này sẽ mang nhãn Chưa xác minh được."* Người dùng có thể xóa tệp scan này hoặc vẫn tiếp tục chạy kiểm tra (`U005` 4a).
- **Hết hạn mức trong ngày (`0 / 10`):** Thanh hạn mức đỏ, cảnh báo *"Hết hạn mức hôm nay (0/10). Không có lượt nào được tạo. Hạn mức làm mới lúc 00:00"*, nút `🔒 Bắt đầu kiểm tra` bị khóa.

> **Điểm phát hiện khi rà soát đối chiếu PA02 (cần đồng bộ trong bản thiết kế cuối):**
> 1. Trên ảnh prototype `S04.png`, khối thông báo gửi dữ liệu tới LLM đang là hộp thông tin tĩnh, **chưa có ô Checkbox tích chọn** như bắt buộc ở `FR-03` (tiêu chí 4) và `BM1` (trường 7). Thiết kế S04 bổ sung rõ checkbox này để khớp 100% đặc tả yêu cầu.
> 2. Trường `Tiêu đề đợt kiểm tra` (`BM1` trường 1) nên được bổ sung dưới dạng ô nhập tùy chọn gọn gàng ở đầu form để đồng bộ với cột tên hiển thị ở `S09`.

---

## 5.3. Màn hình S05 – Đang xử lý

| Thuộc tính | Chi tiết |
|---|---|
| **Mã & Tên màn hình** | `S05` – Đang xử lý |
| **Vai trò truy cập** | Sinh viên (`STK-02`), Giảng viên (`STK-03`) *(chủ sở hữu lượt kiểm tra)* |
| **Use Case & Yêu cầu** | `U004`; `FR-04`, `NFR-01`, `NFR-07`, `NFR-08`, `GĐ-01` |
| **Điểm vào (Entry)** | Chuyển tự động từ `S04` sau khi tạo lượt thành công, hoặc bấm vào một lượt có trạng thái `Đang xử lý` từ `S09`. |
| **Điểm ra (Exit)** | Tự động chuyển sang `S06` (hoặc `S18` nếu chế độ Nghiêm ngặt) ngay khi trạng thái chuyển sang `Hoàn tất`; hoặc quay về `S04` khi người dùng bấm `Huỷ lượt kiểm tra` / `Thử lại`. |
| **Ảnh tham chiếu PA02** | `PA/PA02/PA02_Nhom04/Final/media/S05.png` (Hình 5.5 PA02) |

### 5.3.1. Bố cục và thành phần giao diện

**Bảng 5.3.** *Đặc tả các thành phần giao diện trên màn hình S05*

| STT | Vùng / Thành phần | Loại control | Ràng buộc dữ liệu & Hành vi hiển thị |
|---|---|---|---|
| 1 | **Tiêu đề phiên xử lý & Nút hủy** | Header Bar | Breadcrumb `Kiểm tra mới / Đang xử lý`; tên tệp/tiêu đề (`Đang kiểm tra Tieu-luan-AI-trich-dan.docx`); dòng siêu dữ liệu `Mã lượt VC-2026-00042 · Chế độ Thông thường · 8 mục đã tách`; nút `Huỷ lượt kiểm tra` ở góc phải. |
| 2 | **Thanh tiến độ tổng (`Tiến độ tổng`)** | Progress Bar | Hiển thị công đoạn hiện hành và phần trăm (ví dụ `Công đoạn 3/4 · 62%`), cập nhật tự động theo chu kỳ **Polling 1,5 giây** (`GĐ-01`) qua `GET /api/checks/{id}/status`. |
| 3 | **Danh sách 4 công đoạn (Stepper)** | Vertical Stepper | Thể hiện trực quan 4 bước khớp `NFR-01` và sơ đồ trạng thái `Lượt kiểm tra`:<br>1. **Tách thông tin:** trạng thái (`Xong · 6 giây` / `Đang chạy` / `× Lỗi`), tóm tắt số lượng mục tách được.<br>2. **Tra cứu CSDL học thuật:** tiến độ `k/n` trích dẫn trên CrossRef, Semantic Scholar, OpenAlex (ghi rõ nếu có thử lại giãn cách khi API chậm).<br>3. **So khớp tài liệu nguồn:** hiển thị tên tệp nguồn và số câu trích đang so khớp (`Đang so khớp câu trích 2/2 với ...pdf`), hoặc `Bỏ qua (không có tài liệu nguồn)`.<br>4. **Tổng hợp báo cáo:** gán nhãn, xếp mức cảnh báo, tìm gợi ý Lớp 3 cho nhận định. |
| 4 | **Thẻ thống kê `Đã tách được` (Cột phải)** | Summary Card | Hiển thị ngay sau khi công đoạn 1 hoàn tất: số `Trích dẫn`, `Câu trích`, `Nhận định`, `Tổng` (ví dụ `5 + 2 + 1 = 8 mục`). |
| 5 | **Hai thẻ ghi chú vận hành** | Info Cards | • *"Bạn có thể rời trang. Báo cáo được lưu vào Lịch sử kiểm tra khi hoàn tất."*<br>• *"LLM chỉ dùng ở công đoạn 1. Công đoạn 2–4 dùng nguồn tất định."* (`NFR-07`). |

### 5.3.2. Xử lý các trạng thái đặc biệt & lỗi (`U004` 5a, `NFR-08`)
- **Trạng thái `Lỗi xử lý` (LLM lỗi / Timeout / Vượt quá 50 trích dẫn sau bước bóc tách / Không qua kiểm tra bám văn bản):**
  - Dừng ngay lập tức tại công đoạn 1 (`× Lỗi`), đánh dấu công đoạn 2, 3, 4 là `Dừng` (*"Không chạy vì công đoạn 1 lỗi"*, *"Không tạo báo cáo dở dang"*).
  - Hiển thị khung cảnh báo đỏ: *"Lượt kiểm tra lỗi. Không mục nào được gán nhãn. Lượt này không bị trừ hạn mức."* kèm nút `Thử lại`.
  - Cột phải hiển thị thẻ `HẠN MỨC HÔM NAY: 7 / 10 (không đổi sau lượt lỗi)` để minh chứng trực quan việc hoàn hạn mức (`NFR-08`).
- **Trạng thái người dùng bấm `Huỷ lượt kiểm tra`:** Gửi tín hiệu hủy tác vụ nền Celery (`DELETE /api/checks/{id}/cancel`), giải phóng tài nguyên tạm.
- **Mất kết nối mạng tạm thời ở trình duyệt:** Cơ chế polling tự động giữ nguyên thanh tiến độ cuối cùng, hiển thị biểu ngữ nhỏ *"Đang kết nối lại..."* và tự tiếp tục polling khi có mạng trở lại mà không ảnh hưởng tiến trình nền trên máy chủ.

> **Điểm cần đồng bộ với PA02 (Sơ đồ trạng thái Lượt kiểm tra):** Bảng 4.21 PA02 ghi *"Số lần thử lại < 2"* (tức 1 lần gọi gốc + 2 lần thử lại = tổng cộng **3 lần thử**), khớp hoàn toàn với dòng chữ trên ảnh `S05.png` (*"Dịch vụ LLM hết thời gian chờ sau 3 lần thử"*). Cần ghi rõ quy ước `max_retries = 2` (tổng 3 lần thử) trong tài liệu thiết kế để cả đội lập trình và kiểm thử hiểu thống nhất.

---

## 5.4. Màn hình S09 – Lịch sử kiểm tra

| Thuộc tính | Chi tiết |
|---|---|
| **Mã & Tên màn hình** | `S09` – Lịch sử kiểm tra |
| **Vai trò truy cập** | Sinh viên (`STK-02`), Giảng viên (`STK-03`) *(chỉ thấy dữ liệu của chính mình)* |
| **Use Case & Yêu cầu** | `U008`; `FR-12`, `QĐ8`, `NFR-03`, `NFR-05`, `GĐ-03` |
| **Điểm vào (Entry)** | Chọn mục `Lịch sử kiểm tra` trên thanh điều hướng trái hoặc bấm breadcrumb `Lịch sử kiểm tra` từ màn `S06` / `S18`. |
| **Điểm ra (Exit)** | Chuyển sang `S06` / `S18` (Mở lại báo cáo), hoặc `S04` (nếu danh sách trống bấm nút kiểm tra mới). |
| **Ảnh tham chiếu PA02** | `PA/PA02/PA02_Nhom04/Final/media/S10.png` (Hình 5.10 PA02) |

### 5.4.1. Bố cục và thành phần giao diện

**Bảng 5.4.** *Đặc tả các thành phần giao diện trên màn hình S09*

| STT | Vùng / Thành phần | Loại control | Ràng buộc dữ liệu & Hành vi hiển thị |
|---|---|---|---|
| 1 | **Thanh công cụ tìm kiếm & lọc** | Search Input + Dropdown | • Ô tìm kiếm: `Tìm theo tên tệp hoặc mã lượt` (ví dụ `VC-2026-00042`, lọc realtime hoặc nhấn Enter).<br>• Dropdown lọc chế độ: `Mọi chế độ`, `Thông thường`, `Học thuật nghiêm ngặt`. |
| 2 | **Biểu ngữ chính sách lưu trữ (`QĐ8`, `GĐ-03`)** | Info Banner | *"Tệp tải lên tự động xoá sau 30 ngày; bạn có thể xoá ngay. Báo cáo vẫn xem được sau khi tệp bị xoá."* |
| 3 | **Bảng danh sách lịch sử** | Data Table (Phân trang) | Sắp xếp mặc định mới nhất lên đầu (`created_at DESC`), phân trang (ví dụ 6 hoặc 10 dòng/trang, phản hồi `≤ 3s` theo `NFR-03`). Gồm 6 cột:<br>1. **Thời điểm:** Ngày giờ `dd/mm/yyyy hh:mm` + Mã lượt (`VC-2026-00043`).<br>2. **Tệp hoặc đoạn đầu văn bản:** Liên kết bấm mở thẳng báo cáo (`S06`/`S18`).<br>3. **Chế độ rủi ro:** `Thông thường` hoặc `Học thuật nghiêm ngặt`.<br>4. **Số mục theo nhãn:** 3 badge màu `✓ X`, `? Y`, `! Z` (khớp 100% số đếm trong báo cáo).<br>5. **Tệp tải lên:** Đếm ngược thời gian tự xóa (ví dụ `2 tệp · tự xoá sau 30 ngày`, `1 tệp · tự xoá sau 19 ngày`, hoặc `Tệp đã hết hạn 30 ngày – chỉ còn báo cáo`).<br>6. **Thao tác:** Nút `Mở báo cáo` và nút chữ đỏ `Xoá`. |
| 4 | **Hộp thoại xác nhận xóa vĩnh viễn** | Confirmation Modal | Hiển thị khi bấm `Xoá`: tiêu đề `Xoá vĩnh viễn lượt VC-2026-xxxxx?`, cảnh báo nêu rõ số lượng tệp nguồn và báo cáo sẽ bị xóa vĩnh viễn không thể khôi phục, kèm **Checkbox xác nhận** `Tôi hiểu dữ liệu sẽ không thể khôi phục` (bắt buộc tích mới mở khóa nút đỏ `Xoá vĩnh viễn`), và nút `Huỷ`. |

### 5.4.2. Trạng thái biên và kiểm soát bảo mật (`U008` 2a, 4a/8a, 7a)
- **Trạng thái danh sách trống (`U008` 2a):** Hiển thị thông báo thân thiện *"Bạn chưa có lượt kiểm tra nào"* kèm nút `Bắt đầu kiểm tra mới` dẫn về `S04`.
- **Trạng thái không có kết quả tìm kiếm/lọc:** Hiển thị *"Không tìm thấy lượt kiểm tra khớp bộ lọc"* kèm nút `Xoá bộ lọc`.
- **Kiểm soát quyền sở hữu ở máy chủ (`NFR-05`, `U008` 4a/8a):** Mọi yêu cầu `GET /api/checks`, `GET /api/checks/{id}`, `DELETE /api/checks/{id}` đều lọc và kiểm tra điều kiện `check.user_id == current_user.id`. Nếu người dùng A cố gọi trực tiếp ID của người dùng B, máy chủ trả về `HTTP 403 Forbidden` (hoặc `404`), không trả dữ liệu và ghi 1 bản ghi vào `AuditLog`.
- **Sau khi xác nhận xóa:** Xóa vật lý toàn bộ tệp kiểm tra + tệp nguồn của lượt trên lưu trữ và xóa bản ghi lượt kiểm tra khỏi CSDL; nếu bấm `Huỷ`, đóng modal và giữ nguyên dữ liệu.

---

## 5.5. Màn hình S10 – Kiểm tra hàng loạt

| Thuộc tính | Chi tiết |
|---|---|
| **Mã & Tên màn hình** | `S10` – Kiểm tra hàng loạt |
| **Vai trò truy cập** | **Chỉ Giảng viên (`STK-03`)** *(Sinh viên truy cập trực tiếp URL sẽ bị chặn chuyển sang `S17` – Từ chối quyền và ghi `AuditLog`)* |
| **Use Case & Yêu cầu** | `U009`; `FR-13`, `FR-16`, `QĐ2`, `QĐ3`, `NFR-03`, `NFR-05`, `NFR-08`, `GĐ-01`, `GĐ-10` |
| **Điểm vào (Entry)** | Giảng viên chọn mục `Kiểm tra hàng loạt` trên thanh điều hướng trái. |
| **Điểm ra (Exit)** | Bấm `Xem báo cáo` từng dòng để mở `S06` / `S18` (trên tab hiện tại hoặc tab mới); bấm `Xuất PDF` từng dòng mở `S08`. |
| **Ảnh tham chiếu PA02** | `PA/PA02/PA02_Nhom04/Final/media/S11.png` (Hình 5.11 PA02) |

### 5.5.1. Bố cục và thành phần giao diện

**Bảng 5.5.** *Đặc tả các thành phần giao diện trên màn hình S10*

| STT | Vùng / Thành phần | Loại control | Ràng buộc dữ liệu & Hành vi hiển thị |
|---|---|---|---|
| 1 | **Tiêu đề & Thẻ hạn mức đợt** | Header + Quota Badge | Dòng mô tả *"Chỉ dành cho giảng viên. Tối đa 30 tệp mỗi lần; mỗi tệp tuân theo giới hạn 10 MB, 10.000 từ, 50 trích dẫn."* Góc phải hiển thị hạn mức dự tính tiêu thụ: `Còn X/Y lượt hôm nay · lượt này dùng N` (theo `GĐ-10`: mỗi tệp hợp lệ tính 1 lượt). |
| 2 | **Cột trái – Khu vực `Thiết lập`** | Form Panel | • **Vùng chọn nhiều tệp:** Hiển thị `N / 30 tệp đã chọn`, nút `Chọn thêm tệp`, chấp nhận tối đa 30 tệp (`QĐ3`).<br>• **Dropdown `Chế độ rủi ro`:** `Thông thường (90%)` hoặc `Học thuật nghiêm ngặt (95%)`.<br>• **Vùng `Tài liệu nguồn dùng chung` (tùy chọn):** Cho phép Giảng viên tải 1..n giáo trình chung (ví dụ `Giao-trinh-CNPM-2019.pdf`) áp dụng so khớp Lớp 2 cho tất cả các bài trong đợt.<br>• **Thông báo gửi LLM + Checkbox xác nhận** (đồng bộ `S04`).<br>• **Nút `Bắt đầu kiểm tra hàng loạt`** (chuyển thành `Đang chạy...` khi đang xử lý). |
| 3 | **Cột phải (Trên) – Thanh tiến độ đợt** | Batch Progress Bar | Hiển thị `Đã xong K / N tệp` và chi tiết `A hoàn tất · B lỗi · C đang xử lý · D chờ`. Tự động cập nhật mỗi **1,5 giây** bằng polling (`GĐ-01`) qua `GET /api/batches/{id}/status`. |
| 4 | **Cột phải (Dưới) – Bảng `Tổng hợp theo tệp`** | Summary Data Table | Góc phải hỗ trợ nút `Xuất bảng tổng hợp (CSV)` (tính năng mở rộng đề xuất `Q-05`). Bảng gồm 4 cột:<br>1. **Tệp:** Tên tệp bài nộp (ví dụ `Nhom01_Nguyen-Van-A.docx`).<br>2. **Trạng thái:** `✓ Hoàn tất` (xanh), `Đang xử lý · Tra CSDL` (xanh dương), `Chờ` (xám), hoặc `× Lỗi` (nền đỏ nhạt kèm lý do cụ thể như *"Tệp PDF có mật khẩu, không đọc được nội dung"*, *"Vượt 10.000 từ (12.406 từ)"*).<br>3. **Số mục theo nhãn:** `✓ X`, `? Y`, `! Z` (hoặc `Không có kết quả` nếu lỗi).<br>4. **Thao tác:** Nút `Xem báo cáo` (`S06`/`S18`), `Xuất PDF` (`S08`), hoặc nút `Thử lại` cho tệp lỗi hệ thống. |
| 5 | **Thẻ ghi chú xử lý nền** | Info Banner | *"Bạn có thể đóng trình duyệt; mở lại vẫn thấy tiến độ và kết quả. Mỗi tệp trừ 1 lượt; tệp lỗi do hệ thống không bị trừ."* |

### 5.5.2. Trạng thái biên, cô lập lỗi & kiểm soát quyền (`U009` 1a, 4a, 5a, 6a)
- **Sinh viên truy cập trái quyền (`U009` 1a):** Máy chủ chặn với `HTTP 403 Forbidden`, giao diện chuyển hướng sang `S17` (Từ chối quyền) và ghi `AuditLog`.
- **Chọn > 30 tệp (`U009` 4a):** Vùng chọn tệp chuyển viền đỏ `31 / 30 tệp đã chọn – Bỏ bớt 1 tệp để tiếp tục`, cảnh báo đỏ *"31 tệp vượt giới hạn 30 tệp mỗi lượt. Lượt hàng loạt chưa được tạo, không trừ hạn mức"*, nút `Bắt đầu kiểm tra hàng loạt` bị khóa.
- **Không đủ hạn mức cho tổng số tệp:** Từ chối tạo đợt ngay từ đầu, thông báo số lượt còn lại so với số tệp đã chọn (ví dụ còn 15 lượt nhưng chọn 20 tệp → yêu cầu giảm số tệp hoặc liên hệ Quản trị viên tăng hạn mức).
- **Cô lập lỗi cục bộ (`U009` 6a, `QĐ3`, `NFR-08`):** Nếu 2/28 tệp bị lỗi (PDF có mật khẩu, tệp hỏng, vượt 10.000 từ hoặc lỗi LLM), hệ thống chỉ đánh dấu `× Lỗi` cho đúng 2 tệp đó và hoàn hạn mức cho tệp lỗi, 26 tệp hợp lệ còn lại vẫn hoàn tất bình thường.
- **Đóng trình duyệt mở lại (`U009` 5a):** Các tác vụ con chạy độc lập trên hàng đợi Celery; khi Giảng viên đăng nhập lại và vào `S10` (hoặc danh sách các đợt đã tạo), tiến độ và bảng tổng hợp được khôi phục nguyên vẹn từ CSDL.

---

# MỤC 6. ĐỀ XUẤT PHƯƠNG ÁN CHỐT GIẢ ĐỊNH THIẾT KẾ (GĐ-01 & GĐ-10)

Theo phân công tại Mục 2.1 của [phan-cong-nhom-PA03-PA04.md](../../phan-cong-nhom-PA03-PA04.md), TV2 (Lâm Duy Minh) đề xuất phân tích và phương án chốt cho hai giả định **GĐ-01** và **GĐ-10** trước buổi họp nhóm:

---

## 6.1. Giả định GĐ-01: Cơ chế cập nhật tiến độ bằng Polling chu kỳ 1,5 giây

- **Bối cảnh:** Khi người dùng khởi tạo lượt kiểm tra đơn lẻ (`S05`, xử lý ≤ 30 giây theo `NFR-01`) hoặc đợt kiểm tra hàng loạt (`S10`, tối đa 30 tệp xử lý nền qua Celery), giao diện React cần cập nhật liên tục trạng thái công đoạn (1–4) và số tệp đã xong.
- **So sánh các phương án kỹ thuật:**

| Tiêu chí | Phương án A: HTTP Polling 1,5 giây *(Đề xuất)* | Phương án B: Server-Sent Events (SSE) | Phương án C: WebSocket |
|---|---|---|---|
| **Độ phức tạp cài đặt & bảo trì** | **Rất thấp.** Chỉ cần 1 REST endpoint `GET /api/checks/{id}/status` và `GET /api/batches/{id}/status` đọc từ Redis/PostgreSQL. | Trung bình. Cần quản lý kết nối giữ mở (`text/event-stream`), cấu hình tắt buffering trên Nginx (`X-Accel-Buffering: no`) và kênh Redis Pub/Sub giữa Celery Worker và FastAPI. | Cao nhất. Cần quản lý kết nối hai chiều, heartbeat, reconnect và xác thực JWT trên handshake — thừa công năng vì client chỉ nhận thông tin một chiều. |
| **Độ ổn định trên VPS 2 vCPU / 4 GB RAM (`NFR-03`)** | **Cao.** Với 30 sinh viên cùng dùng đồng thời (`NFR-03`), mỗi 1,5 giây chỉ phát sinh tối đa `30 / 1.5 = 20 req/s` cực nhẹ (payload JSON < 1 KB đọc từ Redis) — FastAPI + Nginx chịu tải thoải mái với < 5% CPU. | Tốt nếu số kết nối thấp, nhưng kết nối mở dài dễ bị ngắt bởi proxy/firewall mạng trường học hoặc thiết bị di động chuyển mạng. | Tốn RAM giữ socket lâu dài và khó xử lý đồng bộ khi nhiều worker Uvicorn cùng chạy. |
| **Khả năng khôi phục khi rớt mạng / đổi tab** | **Tự nhiên 100%:** Rớt mạng hay đóng tab mở lại chỉ cần gọi lại endpoint là có trạng thái mới nhất (`U009` 5a). | Phải tự viết logic `Last-Event-ID` và fallback. | Phải viết logic reconnect + resync trạng thái. |
| **Trải nghiệm người dùng (Độ trễ hiển thị)** | Chậm tối đa 1,5 giây so với thời điểm worker đổi bước — hoàn toàn mượt mà với tác vụ tổng 15–30 giây. | Gần tức thời (< 0,2 giây). | Gần tức thời (< 0,2 giây). |

- **Đề xuất chốt cho `GĐ-01`:** **GIỮ NGUYÊN phương án Polling chu kỳ 1,5 giây** (kèm tối ưu nhỏ: ngừng polling ngay khi trạng thái đạt `COMPLETED` / `FAILED` / `CANCELLED`, tạm giảm nhịp xuống 5 giây nếu người dùng chuyển sang tab trình duyệt khác qua `Page Visibility API`, và lưu tiến độ tạm thời trên Redis để endpoint status không gây tải lên PostgreSQL).
- **Mục bị ảnh hưởng nếu giữ nguyên:** Không cần thay đổi lớn; đồng bộ thông số chu kỳ `1,5 giây` và endpoint trạng thái ở **Mục 3.2, Mục 3.4, Màn `S05`, Màn `S10`**.

---

## 6.2. Giả định GĐ-10: Mỗi tệp hàng loạt là một lượt; đợt chỉ nhận PDF, DOCX

- **Bối cảnh & Phát hiện bất nhất từ PA02:**
  1. **Về cách tính hạn mức & lưu trữ:** Trong `PA02`, `QĐ3` quy định tối đa 30 tệp/đợt, còn `U009` (Điều kiện tiên quyết 2) ghi *"còn đủ hạn mức sử dụng cho tổng số tệp trong lượt kiểm tra hàng loạt"*, và trên ảnh prototype `S10` (`S11.png`) ghi rõ *"Mỗi tệp trừ 1 lượt; tệp lỗi do hệ thống không bị trừ"*. Như vậy việc coi **mỗi tệp hàng loạt tương ứng 1 `Lượt kiểm tra` con** hoàn toàn khớp với PA02 và giúp tái sử dụng nguyên vẹn màn `S06` (Xem báo cáo), `S08` (Xuất PDF) và `S09` (Lịch sử) mà không phải nhân đôi mã nguồn.
  2. **Điểm bất nhất về định dạng tệp trong PA02 cần chốt rõ:**
     - `FR-13` (PA02 dòng 232) ghi: *"tải lên đồng thời tối đa 30 tệp bài nộp của học viên **(định dạng PDF hoặc DOCX)**"*.
     - Tuy nhiên, `U009` bước 2 (PA02 dòng 490) lại ghi *"vùng chọn nhiều tệp bài nộp (`.pdf, .docx, .txt`)"* và ảnh prototype `S10` (`S11.png`) có mẫu tệp `Nhom03_Hoang-Van-E.txt`!
  3. **Điểm liên kết với `GĐ-06` (Hạn mức Giảng viên):** Nếu `GĐ-06` đặt hạn mức Giảng viên mặc định là **20 lượt/ngày** trong khi `GĐ-10` tính **1 tệp = 1 lượt** và `QĐ3` cho phép tải tối đa **30 tệp/đợt**, thì một Giảng viên mặc định **không thể chạy hết một đợt 30 tệp trong cùng 1 ngày** trừ khi được Quản trị viên tăng hạn mức (như trên ảnh `S10` hiện đang để `Còn 30/30 lượt hôm nay`)!

- **Đề xuất chốt cho `GĐ-10`:**
  1. **CHỐT giữ quy tắc "Mỗi tệp hàng loạt = 1 `Lượt kiểm tra` con (`check_runs.batch_id`)"**:
     - Đảm bảo tính công bằng chi phí token LLM (`NFR-10`), cô lập lỗi từng tệp (`QĐ3`, `NFR-08`) và tái sử dụng 100% luồng xem báo cáo (`U006`) + xuất PDF (`U007`).
     - *Lưu ý đồng bộ với `GĐ-06` (phần Khang):* Đề xuất nâng hạn mức mặc định của Giảng viên ở `GĐ-06` lên **30 lượt/ngày** (hoặc ghi rõ trong tài liệu: mặc định 20 lượt/ngày, riêng Giảng viên có nhu cầu chấm lớp 30 bài được Quản trị viên nâng lên 30–50 lượt/ngày qua `U014`) để không mâu thuẫn với `QĐ3` và `TC27/TC32`!
  2. **Về định dạng tệp của đợt hàng loạt:**
     - **Phương án 1 (Khuyến nghị mạnh – Chốt chỉ nhận `PDF, DOCX` theo `FR-13` và `GĐ-10`):** Thực tế bài nộp tiểu luận/khóa luận đại học của sinh viên nộp cho giảng viên luôn ở định dạng `.pdf` hoặc `.docx`; giữ đúng `PDF, DOCX` giúp khớp hoàn toàn `FR-13` và `GĐ-10`. *(Khi chốt phương án này, chỉ cần cập nhật ghi chú nhỏ ở `U009` bước 2 bỏ `.txt` và đổi tên mẫu `Nhom03_Hoang-Van-E.txt` → `.docx` trong đặc tả `S10`).*
     - **Phương án 2 (Dự phòng – Nhận cả `PDF, DOCX, TXT`):** Vì bộ đọc tệp ở `U004` (`QĐ2`) vốn đã hỗ trợ `.txt` nên về mặt code không tốn thêm công sức; nếu nhóm muốn giữ `.txt` thì sửa lại câu chữ `FR-13` và `GĐ-10`.
- **Mục bị ảnh hưởng cần đồng bộ sau khi họp chốt:** **PA03** (Mục 2 thực thể `E06`/`E07`, Mục 4 bảng `batches` & `check_runs`, Màn `S10`, `GĐ-06`), **PA04** (`TC27`, `TC28`, `TC32`, Phụ lục B), và **PA02** (`FR-13` hoặc `U009`).

---

# PHỤ LỤC HỖ TRỢ RÀ CHÉO CHO TV3 (TẠ QUANG MẠNH) – MÀN S06, S07, S18

Theo bảng rà chéo ở Mục 1 của file phân công (*Minh rà phần của Mạnh: Màn S06, S07, S18 khớp kết quả 3 lớp và nhãn*), dưới đây là **Checklist đối chiếu chuẩn** (đã kiểm tra sơ bộ trên prototype PA02 để sẵn sàng rà ngay khi Mạnh bàn giao đặc tả chi tiết):

| STT | Tiêu chí đối chiếu trên `S06`, `S07`, `S18` | Yêu cầu chuẩn cần khớp | Ghi chú rà sơ bộ trên Prototype PA02 |
|---|---|---|---|
| 1 | **Đủ 3 nhãn chuẩn, đúng chính tả & viết nghiêng** | *Đã xác minh* (`#15803D`), *Chưa xác minh được* (`#B45309`), *Mâu thuẫn với nguồn* (`#B91C1C`), có đủ màu + chữ + biểu tượng (`QĐ4`). | Đạt trên `S06`, `S18`. |
| 2 | **Đủ kết quả của cả 3 lớp kiểm chứng trên `S06`** | Lớp 1 (CSDL mở + Kho ma + Danh sách thật), Lớp 2 (so khớp nguồn + % + số trang + tô sáng từ khác biệt), Lớp 3 (nhận định không nguồn + tối đa 5 gợi ý không đổi nhãn). | Đạt trên mẫu `VC-2026-00042` (8 mục: #1 `L1-KHOP`, #2 `L1-SAI-TRUONG`, #3 `L1-KHONG-THAY`, #4 `KHO-MA`, #5 `DS-THAT`, #6 `L2-KHOP`, #7 `L2-LECH`, #8 `L3-KHONG-NGUON`). |
| 3 | **Thống nhất bảng mã lý do (`GĐ-05`)** | Không dùng lẫn mã cũ ở `BM2` (`C01`, `C04`, `Q02`, `N01`) với mã mới trên prototype (`L1-KHOP`, `L1-SAI-TRUONG`, `L2-LECH`, `L3-KHONG-NGUON`, `KHO-MA`, `DS-THAT`). | **Cần Mạnh & Khang rà kỹ:** `S06` phải dùng thống nhất hệ mã mới theo `GĐ-05`. |
| 4 | **Quy định `QĐ7` trên `S18` (Chế độ Học thuật nghiêm ngặt)** | Ghi rõ chế độ và ngưỡng `95%`; gom mọi mục khác *Đã xác minh* lên đầu (`Cần xử lý`); **tuyệt đối không ẩn mục nào** (tổng số mục trên `S18` phải bằng `S06`). | Đạt (vẫn đủ 8 mục, nhóm `Cần xử lý (5)` lên đầu). |
| 5 | **Quy định `QĐ10` và `GĐ-08` trên `S07` (Báo kết quả sai)** | Gửi phiếu chỉ chuyển sang `Chờ duyệt`, **không đổi nhãn tức thì**, không cho báo lần 2; kiểm tra bổ sung trường *Đề xuất* theo `GĐ-08` nếu nhóm chốt. | Cần kiểm tra bản đặc tả của Mạnh có khớp trường *Đề xuất* (`GĐ-08`) hay không. |
| 6 | **Siêu dữ liệu truy vết (`NFR-06`)** | Hiển thị phiên bản mô hình LLM, phiên bản prompt, thời điểm tra cứu CSDL trên đầu báo cáo `S06`/`S18`. | Đạt trên `S06`, `S18`. |
