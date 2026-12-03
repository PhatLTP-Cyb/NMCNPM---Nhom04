# Phần đóng góp PA04 – Tài liệu Kiểm thử Hệ thống VeriCite

- **Thành viên phụ trách:** Vương Hữu Khang (TV4 – MSSV: `24120070`)
- **Mảng nghiệp vụ:** Kế hoạch kiểm thử Mục 2.4–2.6 (Môi trường, Dữ liệu, Tiêu chí bắt đầu/kết thúc); 10 test case phi chức năng & chịu lỗi (`TC13`, `TC17`, `TC21`, `TC34`–`TC37`, `TC39`–`TC41`); đặc tả chi tiết `TC35`; giải đáp 2 câu hỏi mở Phụ lục B; chuẩn bị bộ 120 trích dẫn (`bo_chuan_01.txt`…`bo_chuan_06.txt`) và bộ công cụ UAT 10 sinh viên (`TC40`)
- **Tài liệu căn cứ:** `Template#3-KiemThu-Compact.pdf`, `PA02_Nhom04_PhanTichYeuCau.md`, `VeriCite.md`, `PA03_PhanCuaKhang_ThietKe.md`, `phan-cong-nhom-PA03-PA04.md`
- **Tệp dữ liệu & biểu mẫu đi kèm trong thư mục `PA/PA04/`:**
  - Bộ chuẩn 120 trích dẫn (6 tệp + Ground Truth CSV): [`bo_du_lieu_120_trich_dan/`](./bo_du_lieu_120_trich_dan/README.md) (`bo_chuan_01.txt` … `bo_chuan_06.txt`, `bo_chuan_ground_truth.csv`)
  - Bộ công cụ tuyển chọn & phiếu khảo sát UAT 10 sinh viên: [`PA04_UAT_PhieuKhaoSat_TC40.md`](./PA04_UAT_PhieuKhaoSat_TC40.md)

---

## Phần 1. Kế hoạch kiểm thử (Mục 2.4, 2.5 và 2.6)

### 2.4 Môi trường kiểm thử và Bộ công cụ kiểm thử (Test Environment & Tools)

Để đảm bảo kết quả kiểm thử phản ánh đúng điều kiện vận hành thực tế của đồ án (khớp Mục 2.2 và Bảng 2.1 của `PA02`, Bảng 8 của `VeriCite.md`), hệ thống được kiểm thử trên hai cấp môi trường độc lập:

#### 2.4.1 Cấu hình môi trường kiểm thử

| Thành phần | Môi trường Cục bộ / CI (Unit & Integration) | Môi trường Staging (System, Performance, Load, UAT, Backup) |
|---|---|---|
| **Hạ tầng phần cứng** | Laptop thành viên ($\ge 8$ GB RAM) hoặc GitHub Actions runner (`ubuntu-latest`) | Máy chủ ảo VPS cấu hình chuẩn triển khai: **2 vCPU, 4 GB RAM, 40 GB SSD**, hệ điều hành **Ubuntu Server 24.04 LTS 64-bit** |
| **Triển khai ứng dụng** | Docker Compose cục bộ (tắt dịch vụ ngoài bằng Mock) | Docker Compose đầy đủ container: `nginx` (HTTPS TLS 1.2+), `frontend` (React/Vite tĩnh), `backend` (Python 3.12 + FastAPI + Uvicorn), `celery-worker` (2 queue `single_check` & `batch_check`), `celery-beat`, `postgres:16`, `redis:7` |
| **CSDL & Bộ đệm** | PostgreSQL 16 (database kiểm thử cô lập `vericite_test`), Redis 7 tách DB test | PostgreSQL 16 (có cron `pg_dump` 02:00 sáng theo `NFR-11`), Redis 7 (`maxmemory 512mb`, TTL 7 ngày theo `GĐ-04`) |
| **Dịch vụ bên ngoài** | Giả lập hoàn toàn (Mock HTTP responses) để chạy nhanh, không tốn ngân sách LLM | Kết nối thật tới LLM Provider (đặt **Hard Limit 10 USD** theo `NFR-10`) và CrossRef / Semantic Scholar / OpenAlex (riêng `TC17`, `TC21` điều hướng qua proxy giả lập lỗi `429`/`503`/Timeout) |
| **Thiết bị phía Client** | Trình duyệt headless (Chromium/WebKit/Firefox) | 2 phiên bản gần nhất của **Chrome, Edge, Firefox, Safari** trên Desktop + Mobile (chiều rộng từ **`360 px`** trở lên theo `NFR-09`) |

#### 2.4.2 Chốt bộ công cụ kiểm thử

| Nhóm kiểm thử | Công cụ chốt | Phạm vi & Test case áp dụng | Lý do lựa chọn |
|---|---|---|---|
| **Kiểm thử Đơn vị & Tích hợp Backend** | **`pytest`**, `pytest-asyncio`, `pytest-cov`, `httpx` (`AsyncClient`) | Toàn bộ mô-đun Lớp 1, Lớp 2, Lớp 3, bước bám văn bản (`TC13`), tái lập (`TC36`), bộ đệm (`TC37`); đo độ phủ mã nguồn ($\ge 70\%$) | Tích hợp gốc với Python 3.12 / FastAPI; chạy tự động trong GitHub Actions CI. |
| **Giả lập dịch vụ ngoài (Mock / Fault Injection)** | **`respx`** (mức unit/integration) & **`WireMock` / Nginx fault proxy** (mức staging) | Chịu lỗi CrossRef `429`/`503`/Timeout (`TC17`), chịu lỗi LLM Timeout > 60s / sai schema (`TC21`) | Cho phép tiêm lỗi mạng và mã HTTP chính xác mà không làm ảnh hưởng hạ tầng thật hay tốn token LLM. |
| **Kiểm thử E2E & Giao diện Responsive** | **`Playwright`** (TypeScript/Python) | Kiểm tra luồng giao diện `S01`–`S21`, chế độ `360 px` (`S11`), kiểm tra đa trình duyệt Chrome/Firefox/WebKit (`NFR-09`) | Hỗ trợ viewport di động chính xác, chụp ảnh minh chứng tự động khi lỗi. |
| **Kiểm thử Hiệu năng & Chịu tải** | **`k6`** (Grafana k6) | Đo độ trễ 20 lượt × 20 trích dẫn (`TC34`, `NFR-01`) và chịu tải 30 người dùng đồng thời trong 10 phút (`TC39`, `NFR-03`) | Nhẹ (chạy được trên VPS/laptop), viết kịch bản bằng JS, xuất báo cáo `p95`, tỷ lệ lỗi HTTP `5xx` chính xác. |
| **Kiểm thử Bảo mật cơ bản** | **`testssl.sh`** / SSL Labs, **`OWASP ZAP`** (baseline scan) | Kiểm tra TLS 1.2+, chuyển hướng HTTP $\to$ HTTPS (`NFR-04`), kiểm tra RBAC/IDOR (`TC25`, `NFR-05`) | Miễn phí, tiêu chuẩn công nghiệp cho OWASP Top 10. |
| **Kiểm thử Sao lưu & Khôi phục** | **`pg_dump`**, **`pg_restore`**, script `cron` | Diễn tập sao lưu hằng ngày 7 bản và khôi phục dữ liệu về ngày D (`TC41`, `NFR-11`) | Công cụ gốc của PostgreSQL 16, đảm bảo tính toàn vẹn cấu trúc, ENUM và dữ liệu `JSONB`. |

---

### 2.5 Dữ liệu kiểm thử (Test Data)

Toàn bộ dữ liệu kiểm thử được xây dựng phi cá nhân hóa (không chứa thông tin thật của sinh viên ngoài nhóm), lưu trữ tập trung trong thư mục `PA/PA04/` để tái sử dụng nhất quán qua các vòng chạy:

| STT | Bộ dữ liệu | Vị trí / Định danh | Cấu trúc & Quy mô | Test case sử dụng |
|---|---|---|---|---|
| 1 | **Bộ chuẩn 120 trích dẫn** | `PA/PA04/bo_du_lieu_120_trich_dan/` (`bo_chuan_01.txt` … `bo_chuan_06.txt` + `bo_chuan_ground_truth.csv`) | 6 tệp × 20 trích dẫn = **120 trích dẫn**: **60 trích dẫn thật** (45 bài báo quốc tế + **15 sách/giáo trình tiếng Việt & kinh điển**) và **60 trích dẫn bịa/sai lệch** (chia 6 nhóm `B1`–`B6`). | `TC35` (`NFR-02`), `TC34` (`NFR-01`, dùng từng tệp 20 trích dẫn) |
| 2 | **Bộ 30 đoạn văn mẫu gán nhãn tay & đầu ra LLM giả lập lệch** | `test_data/extraction_30_samples.json` | 30 đoạn văn học thuật đa dạng (trích dẫn APA/IEEE, câu trích trong ngoặc kép, nhận định không nguồn) + 5 payload JSON giả lập cố ý bị sửa sai năm/tọa độ ký tự và sai JSON Schema. | `TC13` (`FR-04`) |
| 3 | **Gói phản hồi lỗi dịch vụ ngoài (Fault Fixtures)** | `test_data/mocks/crossref_503.json`, `crossref_429.json`, `llm_timeout_65s.json`, `llm_bad_schema.json` | Bộ kịch bản phản hồi HTTP `429 Too Many Requests`, `503 Service Unavailable`, ngắt kết nối TCP, và độ trễ LLM `65 giây` (vượt ngưỡng `60s`). | `TC17`, `TC21` (`NFR-08`) |
| 4 | **Bộ 50 trích dẫn tái lập & kiểm thử Cache** | `bo_chuan_01.txt` + `bo_chuan_02.txt` + 10 mục đầu `bo_chuan_03.txt` (50 mục cố định) | Đủ 3 nhóm nhãn (*Đã xác minh*, *Chưa xác minh được*, *Mâu thuẫn với nguồn*) để chạy lặp lại 3 lần liên tiếp và kiểm tra 0 lượt gọi CSDL ngoài khi Redis đã nạp cache. | `TC36` (`NFR-07`), `TC37` (`NFR-10`, `GĐ-04`) |
| 5 | **Tập 30 tài khoản thử tải đồng thời** | `test_data/load_30_users.csv` | 30 tài khoản sinh viên thử (`load_sv_01@test.vericite.local` … `load_sv_30`), mật khẩu chuẩn `QĐ9`, hạn mức tạm cấp đủ cho phiên k6 10 phút. | `TC39` (`NFR-03`) |
| 6 | **Gói tài liệu UAT & Phiếu khảo sát** | `PA/PA04/PA04_UAT_PhieuKhaoSat_TC40.md` | 10 tài khoản thử ẩn danh (`UAT-01`…`UAT-10`), 01 đoạn văn mẫu 5 trích dẫn đủ 3 nhãn, kịch bản bấm giờ 5 phút và phiếu khảo sát Likert 1–5. | `TC40` (`NFR-09`) |
| 7 | **Dữ liệu mốc sao lưu ngày D & ngày D+1** | Tệp dump `vericite_backup_YYYYMMDD.dump` (7 ngày liên tiếp) | Bản ghi đối chứng tạo ở ngày D (kèm 1 bản ghi trong `known_citations`) và bản ghi bổ sung ở ngày D+1 để kiểm chứng độ khớp RPO $\le 24$ giờ khi khôi phục về ngày D. | `TC41` (`NFR-11`) |

---

### 2.6 Tiêu chí bắt đầu, tạm dừng, tiếp tục và kết thúc kiểm thử

#### 2.6.1 Tiêu chí bắt đầu kiểm thử (Entry Criteria)
Quá trình kiểm thử hệ thống (System Testing) và kiểm thử phi chức năng chỉ bắt đầu khi thỏa mãn đồng thời các điều kiện sau:
1. **Hoàn thiện bản dựng (Build Ready):** Mã nguồn đã qua kiểm thử đơn vị (Unit Test) với độ phủ tối thiểu **$\ge 70\%$** trên các mô-đun kiểm chứng lõi (Lớp 1, Lớp 2, Lớp 3, bóc tách bám văn bản) và vượt qua pipeline CI trên GitHub Actions không lỗi biên dịch.
2. **Sẵn sàng môi trường Staging:** Toàn bộ container Docker Compose (`nginx`, `frontend`, `backend`, `celery`, `postgres:16`, `redis:7`) khởi động ổn định trên VPS cấu hình chuẩn; HTTPS TLS 1.2+ hoạt động; đã nạp xong dữ liệu khởi tạo (`reason_codes`, `role_quotas`).
3. **Sẵn sàng dữ liệu & ngân sách:** Bộ 120 trích dẫn (`bo_chuan_01.txt`–`bo_chuan_06.txt`) đã được 2 thành viên rà chéo nhãn chuẩn; tài khoản LLM đã cài **Hard Limit 10 USD** (`NFR-10`).
4. **Chốt tài liệu đầu vào:** 12 giả định thiết kế PA03 (`GĐ-01`–`GĐ-12`) và danh sách endpoint `/api/v1/...` đã được nhóm chốt thống nhất.

#### 2.6.2 Tiêu chí tạm dừng và tiếp tục kiểm thử (Suspension & Resumption Criteria)
- **Tạm dừng kiểm thử (Suspension):**
  - Xuất hiện lỗi mức **S1 (Nghiêm trọng)** chặn luồng cốt lõi (ví dụ: không đăng nhập được, Celery worker sập liên tục, rò rỉ dữ liệu liên tài khoản `NFR-05`, hoặc lỗi gửi PII sang LLM `QĐ8`).
  - Dịch vụ LLM hoặc cả 3 CSDL học thuật ngoài đồng loạt gián đoạn quá 30 phút (với các test case cần kết nối thật như `TC34`, `TC35`).
  - Chi phí token LLM lũy kế chạm ngưỡng **80% ngân sách trần (8,00 USD)** mà chưa hoàn tất vòng kiểm thử chính (phải tạm dừng để rà lại cấu hình cache Redis và prompt trước khi chạy tiếp).
- **Tiếp tục kiểm thử (Resumption):**
  - Toàn bộ lỗi chặn S1 đã được sửa, vá lên nhánh Staging và kiểm thử xác nhận (Smoke Test) đạt 100%.
  - Dịch vụ ngoài ổn định trở lại hoặc nguyên nhân tiêu thụ token bất thường đã được khắc phục.

#### 2.6.3 Tiêu chí kết thúc kiểm thử (Exit Criteria)
Giai đoạn kiểm thử chỉ được nghiệm thu hoàn tất (mốc M4) khi đạt đủ 6 điều kiện định lượng sau:
1. **Độ phủ thực thi:** **100%** trong số 41 test case (`TC01`–`TC41`) đã được thực thi và ghi nhận kết quả thực tế (không bỏ trống hoặc điền giả).
2. **Tồn đọng lỗi (Defect Gate):** **0 lỗi mức S1 (Critical)** và **0 lỗi mức S2 (Major)** còn mở; mọi lỗi S3/S4 tồn đọng (nếu có) đều có giải trình và kế hoạch xử lý ở tuần 8.
3. **Chỉ tiêu chất lượng lõi (`NFR-02`, `TC35`):** Trên bộ 120 trích dẫn, tỷ lệ phát hiện trích dẫn bịa đạt **$\ge 90\%$** ($\ge 54/60$ mục không gán *Đã xác minh*) VÀ tỷ lệ báo nhầm trích dẫn thật thành *Mâu thuẫn với nguồn* **$\le 5\%$** ($\le 3/60$ mục).
4. **Chỉ tiêu hiệu năng & tải (`NFR-01`, `NFR-03`):** Tối thiểu **19/20 lượt** (20 trích dẫn, Redis trống) hoàn tất trong **$\le 30$ giây** (`TC34`); kiểm thử tải 30 phiên đồng thời 10 phút đạt tỷ lệ lỗi **HTTP 5xx = 0%** và **$\ge 95\%$** yêu cầu giao diện phản hồi **$\le 3$ giây** (`TC39`).
5. **Chỉ tiêu trải nghiệm, chi phí & sao lưu (`NFR-09`–`NFR-11`):** Tối thiểu **8/10 sinh viên** đạt yêu cầu UAT trong 5 phút (`TC40`); tổng chi phí LLM lũy kế **$\le 10$ USD** (`TC37`); diễn tập khôi phục CSDL thành công với đủ 7 bản sao lưu liên tiếp (`TC41`).
6. **Nghiệm thu hồ sơ:** Báo cáo kiểm thử (`PA04`) hoàn chỉnh đầy đủ bảng phân công, ma trận phủ Phụ lục A và không còn câu hỏi mở ở Phụ lục B.

---

## Phần 2. Danh sách 10 Test Case phụ trách (Mục 2.1)

Dưới đây là 10 test case thuộc mảng phụ trách của Vương Hữu Khang đã được rà soát khớp với `PA02`, thiết kế API `/api/v1/...` và thiết kế dữ liệu PA03 (`GĐ-04`, `GĐ-05`, `GĐ-06`):

| STT | Mã TC | Tên test case | Đối tượng test | Use Case / Yêu cầu liên quan | Ý nghĩa & Mục tiêu kiểm chứng | Trạng thái thực thi |
|---|---|---|---|---|---|---|
| 1 | **TC13** | Kiểm tra bóc tách thông tin bám văn bản và phát hiện lệch tọa độ / sai schema | Mô-đun bóc tách `FR-04` (Regex DOI + LLM Adapter + Grounding Validator) | `U004`, `FR-04`, `NFR-06` | Đảm bảo 100% đầu ra bóc tách hợp lệ JSON Schema, 100% giá trị trùng nguyên văn tại `[char_start, char_end]`; đầu ra giả lập bị sửa 1 ký tự hoặc sai năm bị phát hiện, gọi lại tối đa 2 lần và không mang phán xét đúng/sai từ LLM. | *Chưa thực hiện* (chưa có build) |
| 2 | **TC17** | Kiểm thử chịu lỗi khi CSDL học thuật ngoài trả 429 / 503 / Timeout | Lớp 1 (CrossRef / Semantic Scholar / OpenAlex Client + Celery retry) | `U004`, `FR-05`, `QĐ4`, `NFR-08`, `GĐ-05` | Đảm bảo khi giả lập CrossRef trả HTTP `503`/`429` hoặc Timeout, hệ thống thử lại có giãn cách (Exponential Backoff); nếu vẫn lỗi thì gán nhãn *Chưa xác minh được* kèm mã `L1-KHONG-TRA-CUU`, **không lưu cache lỗi** và tuyệt đối không suy diễn là bịa (*Mâu thuẫn với nguồn*). | *Chưa thực hiện* (chưa có build) |
| 3 | **TC21** | Kiểm thử chịu lỗi dịch vụ LLM (Timeout > 60s / lỗi 503 / sai schema quá 2 lần) và hoàn hạn mức | LLM Adapter, Worker Celery, cơ chế quản lý hạn mức (`POST /api/v1/checks`) | `U004`, `FR-04`, `FR-16`, `NFR-08` | Đảm bảo khi giả lập LLM Timeout > 60 giây hoặc sai schema liên tiếp $\ge 2$ lần, lượt chuyển sang `failed` (*Lỗi xử lý*), không sinh bản ghi rác trong `check_items` và **tự động hoàn lại hạn mức** (`quota_deducted = FALSE`) cho người dùng. | *Chưa thực hiện* (chưa có build) |
| 4 | **TC34** | Kiểm thử hiệu năng thời gian xử lý 20 trích dẫn trong $\le 30$ giây | Toàn luồng kiểm tra đơn `POST /api/v1/checks` (Lớp 1, Redis trống) | `U004`, `NFR-01` | Đảm bảo khi chạy độc lập 20 lượt kiểm tra (mỗi lượt 20 trích dẫn từ `bo_chuan_01..06.txt`, xóa sạch Redis trước mỗi lượt), tối thiểu **19/20 lượt ($\ge 95\%$)** hoàn tất và hiển thị báo cáo trong $\le 30$ giây, thanh tiến độ `S05` cập nhật liên tục (polling 1,5s). | *Chưa thực hiện* (chưa có build) |
| 5 | **TC35** *(Đặc tả chi tiết)* | **Đánh giá độ chính xác phát hiện trích dẫn trên bộ chuẩn 120 trích dẫn** | Toàn luồng bóc tách + Lớp 1 (`FR-04`, `FR-05`, `FR-06`) | `U004`, `FR-05`, `FR-06`, `QĐ4`, `NFR-02`, `GĐ-05` | Đảm bảo trên 120 trích dẫn (60 thật gồm 15 sách/giáo trình VN + 60 bịa thuộc 6 dạng `B1`–`B6`, kho ma & danh sách thật trống): Recall trích dẫn bịa **$\ge 90\%$** ($\ge 54/60$) và tỷ lệ báo nhầm trích dẫn thật thành *Mâu thuẫn với nguồn* **$\le 5\%$** ($\le 3/60$). | *Chưa thực hiện* (chưa có build) |
| 6 | **TC36** | Kiểm thử tính tái lập (Determinism) của 3 lớp tất định qua 3 lần chạy | Lớp 1, Lớp 2, Lớp 3 và bảng `api_usage_logs` | `U004`, `NFR-07` | Đảm bảo chạy lặp lại 3 lần trên cùng bộ 50 trích dẫn cố định (trạng thái lưu đệm giữ nguyên) cho ra 100% nhãn và mã lý do giống hệt từng ký tự; nhật ký `api_usage_logs` xác nhận **0 lệnh gọi LLM** phát sinh từ Lớp 1, Lớp 2, Lớp 3. | *Chưa thực hiện* (chưa có build) |
| 7 | **TC37** | Kiểm thử hiệu quả bộ nhớ đệm Redis (TTL 7 ngày) và kiểm soát chi phí API $\le 10$ USD | Redis Cache (`GĐ-04`), `api_usage_logs`, màn hình `S16` | `U004`, `U015`, `FR-17`, `NFR-10`, `GĐ-04` | Đảm bảo kiểm tra lại cùng danh mục trích dẫn lần thứ 2 trong vòng 7 ngày sinh **0 lệnh gọi HTTP ra CSDL học thuật ngoài** (`cache_hit = TRUE`); kiểm tra cấu hình TTL 7 ngày (`604800s`) cho bản ghi thành công; tổng chi phí LLM lũy kế tại M4 $\le 10$ USD. | *Chưa thực hiện* (chưa có build) |
| 8 | **TC39** | Kiểm thử chịu tải đồng thời 30 người dùng liên tục trong 10 phút | Toàn hệ thống triển khai Docker Compose trên VPS 2 vCPU / 4 GB RAM (k6) | `U002`, `U004`, `U006`, `U008`, `NFR-03` | Giả lập 30 Virtual Users tương tác đồng thời liên tục trong 10 phút (đăng nhập, tạo lượt, polling `S05`, xem báo cáo `S06`, xem lịch sử `S09`): tỷ lệ lỗi **HTTP 5xx = 0%** và tối thiểu **95%** yêu cầu điều hướng giao diện phản hồi **$< 3$ giây**; không OOM container. | *Chưa thực hiện* (chưa có build) |
| 9 | **TC40** | Kiểm thử chấp nhận người dùng (UAT) với 10 sinh viên chưa từng dùng VeriCite | Giao diện tiếng Việt Desktop & Mobile `360 px` (`S01`–`S11`), phiếu khảo sát | `U002`, `U004`, `U006`, `NFR-09` | Đảm bảo tối thiểu **8/10 sinh viên** chưa dùng VeriCite tự hoàn tất 01 lượt kiểm tra và giải thích đúng ý nghĩa 3 nhãn trong **$\le 5$ phút** không cần trợ giúp; giao diện không vỡ khung trên Chrome, Edge, Firefox, Safari và màn hình `360 px`. | *Chưa thực hiện* (chưa có build) |
| 10 | **TC41** | Kiểm thử sao lưu tự động hằng ngày và diễn tập khôi phục CSDL PostgreSQL | Cron job `pg_dump`, lưu trữ 7 bản sao lưu, quy trình `pg_restore` | `NFR-11` | Đảm bảo thư mục sao lưu duy trì liên tục đủ 7 bản gần nhất; tạo thêm lượt mới ở ngày D+1 rồi diễn tập khôi phục bản ngày D vào CSDL Staging: 100% bảng, dữ liệu `checks`, `known_citations`, `audit_logs` phục hồi nguyên vẹn khớp thời điểm ngày D (RPO $\le 24$ giờ). | *Chưa thực hiện* (chưa có build) |

---

## Phần 3. Đặc tả chi tiết Test Case bắt buộc — `TC35` (Mục 2.2)

*(Trình bày đúng biểu mẫu Mục 2.2 trong `Template#3-KiemThu-Compact.pdf`)*

### 2.2.x Test case TC35 – Đánh giá độ chính xác phát hiện trích dẫn trên bộ chuẩn 120 trích dẫn

| Mục | Nội dung |
|---|---|
| **Test case** | **TC35 – Đánh giá độ chính xác phát hiện trích dẫn trên bộ chuẩn 120 trích dẫn** |
| **Related Use case** | `U004` (Kiểm tra nội dung), `U006` (Xem báo cáo kết quả); `FR-04`, `FR-05`, `FR-06`, `QĐ4`, `NFR-02`, `GĐ-05` |
| **Context** | Hệ thống VeriCite đã triển khai hoàn chỉnh trên môi trường Staging, có kết nối Internet thật tới LLM Provider và 3 CSDL học thuật mở (**CrossRef**, **Semantic Scholar**, **OpenAlex**). Trước khi chạy test: (1) Bảng `known_citations` (**Kho trích dẫn ma** và **Danh sách trích dẫn thật đã xác nhận**) ở trạng thái **trống**; (2) Bộ nhớ đệm Redis được xóa trống (`FLUSHDB` DB 0); (3) Có sẵn 01 tài khoản kiểm thử đã đăng nhập với hạn mức đủ $\ge 6$ lượt/ngày (`student` mặc định 10 lượt/ngày). |
| **Input Data** | • 06 tệp dữ liệu chuẩn tại `PA/PA04/bo_du_lieu_120_trich_dan/`: `bo_chuan_01.txt`, `bo_chuan_02.txt`, `bo_chuan_03.txt`, `bo_chuan_04.txt`, `bo_chuan_05.txt`, `bo_chuan_06.txt` (mỗi tệp gồm đúng 20 trích dẫn: 10 thật + 10 bịa; tổng **120 trích dẫn**).<br>• Chi tiết phân bố **60 trích dẫn thật**: 45 bài báo quốc tế có bản ghi trên CSDL mở (`R1_QuocTe_CSDL`) + **15 sách, giáo trình tiếng Việt và sách kinh điển** (`R2_Sach_GiaoTrinh_VN`, vượt mức tối thiểu 12 mục của `VeriCite.md`).<br>• Chi tiết phân bố **60 trích dẫn bịa/sai lệch** theo 6 dạng ảo giác: 12 mục bịa hoàn toàn (`B1`), 12 mục tác giả thật + bài bịa trên tạp chí thật (`B2`), 10 mục sai năm (`B3`), 10 mục sai tác giả (`B4`), 8 mục sai nơi đăng (`B5`), 8 mục DOI trỏ sai bài (`B6`).<br>• Tệp đối chiếu nhãn chuẩn: `bo_chuan_ground_truth.csv`.<br>• Chế độ kiểm tra: *Thông thường*. |
| **Expected Output** | • Hệ thống bóc tách đủ **120/120 trích dẫn** (không sót, không sinh ảo giác ở bước `FR-04`); mỗi mục mang đúng 1 trong 3 nhãn chuẩn (*Đã xác minh*, *Chưa xác minh được*, *Mâu thuẫn với nguồn*) kèm 1 mã lý do chuẩn `GĐ-05`.<br>• **Chỉ tiêu 1 — Tỷ lệ phát hiện trích dẫn bịa (Recall trên 60 trích dẫn bịa, `NFR-02`):**<br>  $$\text{Recall}_{\text{bịa}} = \frac{\text{Số mục bịa được gán khác } \textit{Đã xác minh}}{60} \ge 90\% \quad (\ge 54/60 \text{ mục})$$<br>  Trong đó: nhóm `B1`, `B2` (24 mục) kỳ vọng mang nhãn *Chưa xác minh được* (`L1-KHONG-TIM-THAY`, cảnh báo mức cao); nhóm `B3`, `B4`, `B5` (28 mục) kỳ vọng mang nhãn *Mâu thuẫn với nguồn* (`L1-SAI-TRUONG`, chỉ rõ đúng trường sai và giá trị đúng); nhóm `B6` (8 mục) kỳ vọng mang nhãn *Mâu thuẫn với nguồn* (`L1-DOI-SAI-BAI`).<br>• **Chỉ tiêu 2 — Tỷ lệ báo nhầm trích dẫn thật (False Positive Rate theo `NFR-02`):**<br>  $$\text{FPR}_{\text{thật}} = \frac{\text{Số mục thật bị gán nhãn } \textit{Mâu thuẫn với nguồn}}{60} \le 5\% \quad (\le 3/60 \text{ mục})$$<br>  Đặc biệt: 15 sách/giáo trình tiếng Việt và sách kinh điển (`R2_Sach_GiaoTrinh_VN`) khi không có trên CSDL mở phải được gán *Chưa xác minh được* (`L1-KHONG-TIM-THAY`), **tuyệt đối không bị quy kết thành *Mâu thuẫn với nguồn***.<br>• **Chỉ tiêu minh bạch (`NFR-06`):** 100% mục *Đã xác minh* có liên kết URL/DOI mở được tới bản ghi thư tịch gốc; tổng chi phí LLM cho 6 lượt kiểm tra nằm trong giới hạn ngân sách `NFR-10`. |
| **Test steps** | 1. Kiểm tra tiền điều kiện trên Staging: xác nhận `SELECT COUNT(*) FROM known_citations` = `0`, xóa Redis cache, xác nhận kết nối tới CrossRef, Semantic Scholar, OpenAlex hoạt động bình thường (HTTP 200).<br>2. Đăng nhập bằng tài khoản sinh viên kiểm thử (`POST /api/v1/auth/login`), mở màn hình **Kiểm tra mới (`S04`)**.<br>3. Tải lên tệp `bo_chuan_01.txt`, chọn chế độ *Thông thường*, đánh dấu xác nhận gửi dữ liệu tới LLM và bấm **"Bắt đầu kiểm tra"** (`POST /api/v1/checks`).<br>4. Chờ hoàn tất (`S05` $\to$ `S06`), xuất kết quả chi tiết của lượt 1 (nhãn, mã lý do, trường sai/đúng, `source_url`) qua API `GET /api/v1/checks/{id}`.<br>5. Lặp lại Bước 3–4 tuần tự cho 5 tệp còn lại (`bo_chuan_02.txt` đến `bo_chuan_06.txt`).<br>6. Chạy script đối chiếu kết quả 120 mục từ 6 báo cáo với tệp `bo_chuan_ground_truth.csv`, lập **Ma trận nhầm lẫn (Confusion Matrix 2×3)** gồm 2 hàng (*Thật*, *Bịa*) × 3 cột (*Đã xác minh*, *Chưa xác minh được*, *Mâu thuẫn với nguồn*).<br>7. Tính toán hai chỉ số $\text{Recall}_{\text{bịa}}$ và $\text{FPR}_{\text{thật}}$, kiểm tra ngẫu nhiên 10 liên kết URL của mục *Đã xác minh* và kiểm tra các trường sai/đúng ở nhóm `B3`–`B5`.<br>8. Kết luận **Passed** chỉ khi đồng thời đạt $\text{Recall}_{\text{bịa}} \ge 90\%$ ($\ge 54/60$) và $\text{FPR}_{\text{thật}} \le 5\%$ ($\le 3/60$). |
| **Actual Output** | *Chưa thực hiện — Chưa có bản dựng (build) ứng dụng VeriCite chạy được trên môi trường Staging. Đã chuẩn bị sẵn đủ 6 tệp `bo_chuan_01.txt`–`bo_chuan_06.txt` và `bo_chuan_ground_truth.csv`.* |
| **Result** | **Chưa thực hiện** |

#### Mẫu bảng ghi nhận Ma trận nhầm lẫn khi thực thi `TC35`

| Bản chất thực tế (Ground Truth) | Tổng số | *Đã xác minh* | *Chưa xác minh được* | *Mâu thuẫn với nguồn* | Chỉ tiêu đánh giá (`NFR-02`) |
|---|---:|---:|---:|---:|---|
| **Trích dẫn thật — Bài báo quốc tế (`R1`)** | 45 | *(kỳ vọng $\ge 43$)* | *(kỳ vọng $\le 2$)* | *(kỳ vọng $\le 2$)* | Đóng góp kiểm tra độ phủ Lớp 1 |
| **Trích dẫn thật — Sách, giáo trình VN (`R2`)** | 15 | *(0–3 nếu OpenAlex có)* | *(kỳ vọng 12–15)* | *(kỳ vọng 0)* | Tuyệt đối không quy kết sai là bịa (`QĐ4`) |
| **Tổng Trích dẫn Thật** | **60** | `__` | `__` | **`__` ($\le 3$)** | **$\text{FPR}_{\text{thật}} = \text{Mâu thuẫn} / 60 \le 5\%$** |
| **Trích dẫn bịa — Nhóm `B1`–`B2` (bịa bài)** | 24 | *(kỳ vọng $\le 2$)* | *(kỳ vọng $\ge 22$)* | *(0)* | Không bị gán nhầm *Đã xác minh* |
| **Trích dẫn bịa — Nhóm `B3`–`B6` (sai trường/DOI)** | 36 | *(kỳ vọng $\le 4$)* | *(kỳ vọng $\le 2$)* | *(kỳ vọng $\ge 30$)* | Phát hiện đúng trường sai / DOI sai bài |
| **Tổng Trích dẫn Bịa** | **60** | **`__` ($\le 6$)** | `__` | `__` | **$\text{Recall}_{\text{bịa}} = (60 - \text{Đã xác minh}) / 60 \ge 90\%$** |

---

## Phần 4. Giải đáp 2 câu hỏi còn mở trong Phụ lục B (Mục 3.3 `phan-cong-nhom-PA03-PA04.md`)

### Câu hỏi 1: *Tỷ lệ báo nhầm (False Positive Rate) tính theo `FR-05` hay `NFR-02`?*

**1. Phân tích mâu thuẫn câu chữ giữa `FR-05` và `NFR-02` trong PA02:**
- Trong **`FR-05`** (Tiêu chí kiểm chứng 1, Bảng 3.4 PA02) ghi: *"không quá 5% trích dẫn thật bị gán nhãn **khác Đã xác minh**"* (tức gộp cả *Chưa xác minh được* và *Mâu thuẫn với nguồn* vào lỗi báo nhầm).
- Trong **`NFR-02`** (Tiêu chí kiểm chứng 2, Bảng 3.7 PA02) ghi: *"không vượt quá 5% số trích dẫn có thật (tối đa 3/60 mục) bị gán nhãn thành **Mâu thuẫn với nguồn**"* (đồng thời khớp với mục tiêu cốt lõi ở Mục 2.3 `VeriCite.md`: *"báo nhầm trích dẫn thật thành bịa không quá 5%"*).

**2. Chứng minh bằng cấu trúc bộ dữ liệu 120 trích dẫn:**
Theo Mục 2.3 & 4.1 `VeriCite.md`, trong 60 trích dẫn thật bắt buộc có ít nhất 12 mục (bộ chuẩn hiện tại có **15 mục**) là sách, giáo trình và tài liệu tiếng Việt không được chỉ mục trên CrossRef/Semantic Scholar/OpenAlex. Khi chạy `TC35` với **Danh sách trích dẫn thật đang trống**, theo nguyên tắc cốt lõi `QĐ4` (*tuyệt đối không quy chụp là bịa khi không tìm thấy*), hệ thống **bắt buộc** gán nhãn *Chưa xác minh được* cho 15 mục này.
- Nếu tính báo nhầm theo nghĩa *"khác Đã xác minh"* của `FR-05`, ngay cả một hệ thống hoạt động **hoàn hảo 100%** vẫn có ít nhất $15/60 = 25\% > 5\%$ trích dẫn thật mang nhãn khác *Đã xác minh* $\to$ tiêu chí bị **vô nghiệm (không bao giờ đạt được)**.
- Ngược lại, tính theo **`NFR-02`** (*trích dẫn thật bị gán nhầm thành **Mâu thuẫn với nguồn** $\le 5\%$*) phản ánh chính xác bản chất nghiệp vụ: hệ thống không bao giờ vu oan sách/giáo trình thật là bịa đặt, chỉ chấp nhận sai số tối đa $\le 3/60$ mục do bất đồng định dạng tên tác giả/siêu dữ liệu trên CSDL mở.

**3. Kết luận chốt cho Phụ lục B:**
> **Chốt tính Tỷ lệ báo nhầm (False Positive Rate) theo `NFR-02`:**
> $$\text{FPR} = \frac{\text{Số trích dẫn thật bị gán nhãn } \textit{Mâu thuẫn với nguồn}}{60} \le 5\% \quad (\le 3/60 \text{ mục})$$
> **Hành động đồng bộ PA02:** Chỉnh lại Tiêu chí kiểm chứng 1 của `FR-05` trong `PA02` từ *"bị gán nhãn khác Đã xác minh"* thành *"bị gán nhãn Mâu thuẫn với nguồn"* cho thống nhất tuyệt đối với `NFR-02`, `QĐ4` và `TC35`.

---

### Câu hỏi 2: *Bộ 120 trích dẫn gồm những loại trích dẫn bịa nào?*

Dựa trên các nghiên cứu thực nghiệm về ảo giác trích dẫn của LLM (Walters & Wilder, 2023; GPTZero, 2026 — dẫn trong `VeriCite.md` Mục 2.1) và nhằm bao phủ toàn bộ các nhánh kiểm chứng của Lớp 1 (`FR-05`, `FR-06`, mã lý do `GĐ-05`), **60 trích dẫn bịa** trong bộ chuẩn 120 trích dẫn được phân thành **6 nhóm cụ thể** sau:

| Mã nhóm | Tên loại trích dẫn bịa | Số lượng | Tỷ lệ (trong 60 bịa) | Đặc trưng nhận diện & Nhánh Lớp 1 cần kiểm chứng |
|---|---|---:|---:|---|
| **B1** | **Bịa hoàn toàn** | 12 | 20,0% | Tác giả, tiêu đề bài báo và tạp chí/DOI (`10.9999/...`) đều không tồn tại; kiểm tra nhánh `L1-KHONG-TIM-THAY` (cảnh báo mức cao) và đồng bộ mẫu `TC30`. |
| **B2** | **Tác giả thật + tiêu đề bịa trên tạp chí/hội nghị thật** | 12 | 20,0% | Dạng ảo giác tinh vi và phổ biến nhất của GPT-4/Claude (98% trích dẫn bịa mượn tạp chí thật như *Nature*, *NeurIPS*, *ACL*, *IEEE TSE*); kiểm tra khả năng không bị đánh lừa bởi tên tác giả nổi tiếng. |
| **B3** | **Bài báo thật nhưng sai năm xuất bản** | 10 | 16,7% | Bài báo có thật nhưng AI đổi lệch năm (ví dụ Walters & Wilder 2023 $\to$ 2021, Vaswani 2017 $\to$ 2019); kiểm tra `FR-06` (`L1-SAI-TRUONG`, hiển thị đúng giá trị năm gốc). |
| **B4** | **Bài báo thật nhưng sai / bịa tác giả hoặc đồng tác giả** | 10 | 16,7% | Ghép nhầm tác giả đầu hoặc bịa thêm đồng tác giả nổi tiếng vào bài báo thật; kiểm tra thuật toán đối chiếu danh sách tác giả (`L1-SAI-TRUONG`). |
| **B5** | **Bài báo thật nhưng sai nơi đăng (tạp chí / hội nghị)** | 8 | 13,3% | Đổi hội nghị/tạp chí công bố (ví dụ *NeurIPS* $\to$ *IEEE TPAMI*, *Nature* $\to$ *Science*); kiểm tra đối chiếu trường `venue` (`L1-SAI-TRUONG`). |
| **B6** | **DOI thật nhưng trỏ sang bài báo khác (DOI mismatch)** | 8 | 13,3% | Gắn mã DOI tồn tại thật trên CrossRef nhưng thuộc về một công trình hoàn toàn khác; kiểm tra nhánh `L1-DOI-SAI-BAI` theo `FR-05`. |
| **Tổng** | **6 nhóm ảo giác trích dẫn** | **60** | **100%** | Phân bổ đều 10 mục bịa + 10 mục thật trong mỗi tệp `bo_chuan_01.txt`–`bo_chuan_06.txt`. |

---

## Phần 5. Tổng hợp các hạng mục chuẩn bị đi kèm khi chạy test (Mục 3.2)

1. **Bộ 120 trích dẫn cho `TC35` (và `TC34`):** Đã hoàn tất 100% 6 tệp chuẩn `bo_chuan_01.txt`…`bo_chuan_06.txt`, bảng nhãn chuẩn `bo_chuan_ground_truth.csv` và tài liệu mô tả tại [`PA/PA04/bo_du_lieu_120_trich_dan/`](./bo_du_lieu_120_trich_dan/README.md).
2. **Tuyển chọn & Phiếu khảo sát UAT 10 sinh viên cho `TC40`:** Đã hoàn tất biểu mẫu theo dõi 10 sinh viên ẩn danh (`UAT-01`–`UAT-10`, gồm 3 thiết bị di động `360–390 px`), kịch bản nhiệm vụ bấm giờ 5 phút và phiếu khảo sát Likert 1–5 tại [`PA/PA04/PA04_UAT_PhieuKhaoSat_TC40.md`](./PA04_UAT_PhieuKhaoSat_TC40.md).
3. **Lưu ý đồng bộ API cho Lê Tấn Phát khi ghép PA04:** Toàn bộ 10 test case trên đã dùng thống nhất quy ước endpoint `/api/v1/...` (`POST /api/v1/checks`, `GET /api/v1/checks/{id}`, `GET /api/v1/checks/{id}/status`) đã chốt ở Mục 3.4 PA03.
