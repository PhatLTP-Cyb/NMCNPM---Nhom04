# VeriCite – Kế hoạch và ghi chú khi code

Lập ngày 19/12/2026. Căn cứ: PA01, PA02 (bản Final), PA03 (bản gộp và schema SQL), PA04.

## 0. Trạng thái (19/12/2026)

Hạn: hết Chủ nhật 20/12. Mã đặt trong repo này.

Khung đã dựng xong: luồng ở mục 1 chạy được trên trình duyệt, 8 test backend đạt, frontend build được. Chạy theo [README.md](README.md).

CI đạt cả 3 job (backend, frontend, Docker Compose) ngày 19/12/2026 và 22/12/2026. Ngày 22/12/2026 đã chạy `docker compose up --build` trên máy Windows (Docker Desktop 4.103): đủ 6 container, luồng đầy đủ qua Nginx, Celery, Redis chạy đúng trên trình duyệt, và tra CrossRef thật cho kết quả đúng TC15, TC16.

Khác PA03 ở bản khung (sửa khi làm chức năng tương ứng):

- Tiến độ và hạn mức đọc thẳng từ PostgreSQL, chưa dùng khóa Redis.
- Nginx và frontend gộp một container.
- Migration bỏ `CREATE EXTENSION pgcrypto` (PostgreSQL 13 trở lên không cần).

Việc còn lại, người làm và thứ tự ưu tiên: [PHAN_CONG.md](PHAN_CONG.md).

### Trạng thái sau khi gộp (22/12/2026)

Đã gộp PR #19 (Minh), #20 (Khang), #18 (Mạnh) và nhánh `feat/minh-academic-cache` (Semantic Scholar, OpenAlex, đệm Redis) vào `feat/khung-vericite`; làm xong phần ưu tiên 1, 2 của Phát (đăng ký, kích hoạt, lịch sử, dùng thử) và ưu tiên 2 của Khang (tải tệp PDF/DOCX/TXT, dọn tệp sau 30 ngày). 52 test backend đạt, frontend build được; luồng đầy đủ (gồm tải tệp) đã chạy trên trình duyệt ở 1280 px và 360 px qua Docker Compose. Hướng dẫn chạy demo: [DEMO.md](DEMO.md).

| Test case | Kết quả khi chạy thử | Ghi chú |
|---|---|---|
| TC01, TC02 | Đạt | Email kích hoạt thay bằng log |
| TC03 | Đạt (test tự động) | Lần sai thứ 5 trả `423` ngay |
| TC04 | Đạt phần kích hoạt | Quên/đặt lại mật khẩu chưa làm |
| TC08, TC09 | Đạt | Không có Redis thì đếm lượt khách trong bộ nhớ |
| TC10 | Đạt 10A–10E | 10A, 10B chặn cả ở giao diện và API |
| TC11 | Đạt | Một tệp kiểm tra và tối đa 10 tệp nguồn; Lớp 2 báo đúng tên tệp và trang |
| TC12 | Đạt | PDF scan làm tệp kiểm tra bị chặn; làm tệp nguồn thì cảnh báo, câu trích ra `L2-NGUON-KHONG-DOC-DUOC` |
| TC13, TC14–TC17 | Đạt; TC15, TC16 đã chạy với CrossRef thật | Tra lần lượt CrossRef, Semantic Scholar, OpenAlex; đệm `acad:*` 7 ngày (TC37) |
| TC18, TC19 | Đạt cả 3 lượt của TC19 | |
| TC22, TC23 | Đạt | |
| TC25, TC26 | Đạt | celery-beat 02:30 xóa tệp và văn bản gốc quá 30 ngày, giữ báo cáo |
| TC35 | Đạt: phát hiện bịa 60/60, báo nhầm thật thành *Mâu thuẫn* 0/60 | FakeLLM + CSDL thật. Có OpenAlex: 38 bài thật ra *Đã xác minh*; OpenAlex hết lượt miễn phí (chỉ còn CrossRef): 29. Cần `OPENALEX_API_KEY` khi chạy TC35 chính thức |
| TC38 | Đạt (test tự động) | |

Quyết định khi gộp (đã sửa mã, cần nhóm xác nhận):

- S06 xếp mục theo mức cảnh báo ở **cả hai** chế độ (PA03 S06, TC16); PR #18 từng giữ thứ tự gốc ở chế độ thường.
- Lớp 2: câu trích **sửa số liệu** (vd. 18% → 55%) là *Mâu thuẫn* dù độ tương đồng ký tự cao (~97%). TC19 ghi câu này "khoảng 85%", nhưng RapidFuzz đo được 97%.
- Lớp 1: bản ghi tìm theo tiêu đề mà lệch từ 2 trường trở lên (thường là bản đăng lại) cho *Chưa xác minh được*, không cho *Mâu thuẫn*. Nơi đăng chấp nhận tên viết tắt (NeurIPS, NAACL, EMNLP).
- Xóa lượt không hoàn hạn mức trong ngày (ghi `audit_logs` hành động `DELETE_CHECK`).
- Thiếu đồng ý gửi LLM trả `400` (TC10E); trước đây trả `422`.
- Tra nhiều CSDL: bản ghi tìm theo tiêu đề mà lệch năm hoặc tác giả đầu thì tra tiếp nguồn sau rồi chọn bản khớp nhất (CrossRef hay trả bản in lại trước). DOI khớp thì dừng ngay.
- Lớp 1 so cả đồng tác giả (TC35 TD-014 ghi đúng DOI, đúng tác giả đầu nhưng bịa đồng tác giả). So tên bỏ dấu (Nguyễn = Nguyen).
- CrossRef (nguồn chính) lỗi thì `L1-KHONG-TRA-CUU` như cũ. Chỉ nguồn phụ lỗi thì vẫn là *không tìm thấy* (nhãn vẫn *Chưa xác minh được*) và không ghi đệm: OpenAlex không khóa chỉ được khoảng 100 lượt tìm/ngày mỗi IP, Semantic Scholar không khóa gần như luôn trả 429. Semantic Scholar chỉ dùng khi có `SEMANTIC_SCHOLAR_API_KEY`.
- Tối đa 10 tệp nguồn mỗi lượt (PA02 không nêu số tối đa).
- Câu trích không thấy trong các nguồn đọc được, nhưng có tệp nguồn là PDF scan: *Chưa xác minh được* (`L2-NGUON-KHONG-DOC-DUOC`), không phải *Mâu thuẫn*.
- Quá 30 ngày xóa cả văn bản gốc của lượt chỉ dán văn bản (TC26 ghi "xóa tệp và văn bản gốc").

### LLM đề xuất

Gemini `gemini-3.5-flash-lite`: có bậc miễn phí; bản trả phí 0,30 USD / 1 triệu token vào và 2,50 USD / 1 triệu token ra, nằm trong trần 10 USD của PA03. Nguồn: [bảng giá Gemini](https://ai.google.dev/gemini-api/docs/pricing). Ở bậc miễn phí, Google dùng nội dung gửi lên để cải thiện sản phẩm, nên chỉ gửi dữ liệu thử; có người dùng thật thì bật trả phí.

## 1. Khung xong nghĩa là gì

Một luồng chạy xuyên suốt, dùng dữ liệu giả cho dịch vụ ngoài:

> Đăng nhập → dán trích dẫn (S04) → API tạo lượt → Celery worker xử lý → tiến độ (S05) → báo cáo 3 nhãn (S06)

Kèm theo: đủ 16 bảng, đủ route API (chưa làm thì trả `501`), đủ màn hình (chưa làm thì là trang trống; S11 và S18 là biến thể của S06), CI. Sau đó 4 người làm song song được, không phải đụng vào nền.

Chưa nằm trong khung: gọi LLM và CSDL học thuật thật, Lớp 2, Lớp 3, PDF, SMTP, triển khai VPS.

## 2. Công nghệ

| Phần | Dùng | Ghi chú |
|---|---|---|
| Frontend | React 19, TypeScript 7, Vite 8, Tailwind 4, React Router 7 | Màu 3 nhãn khai báo trong `src/index.css` |
| Backend | Python 3.12, FastAPI, SQLAlchemy 2, Pydantic 2 | Dùng đúng Python 3.12, không dùng 3.13 hay 3.14 |
| CSDL | PostgreSQL 16, Alembic | |
| Hàng đợi | Celery 5, Redis 7 | Không đặt `REDIS_URL` thì task chạy ngay trong API |
| Bảo mật | Argon2id, JWT (access và refresh) | |
| LLM | Gemini (đề xuất), hiện dùng bản giả | |
| Kiểm thử | pytest; Playwright và k6 theo PA04 | |
| Triển khai | Docker Compose, Nginx, GitHub Actions | |

Công cụ cần cài: Git, `uv`, Node 24, Docker Desktop (không bắt buộc khi chạy dev trên Windows).

## 3. Cấu trúc thư mục

```
vericite/
├── docker-compose.yml  .env.example  README.md  PLAN.md  PHAN_CONG.md
├── nginx/                  Dockerfile (build frontend) và cấu hình proxy
├── backend/
│   ├── app/
│   │   ├── main.py         khai báo router
│   │   ├── core/           config, security, deps (đăng nhập, vai, chủ sở hữu)
│   │   ├── db/             session, models (sinh từ schema)
│   │   ├── api/            stub.py; v1/auth, users, checks, others
│   │   ├── services/       quota
│   │   ├── pipeline/       run (điều phối), layer1, fingerprint
│   │   ├── adapters/       llm, academic
│   │   └── worker/         celery_app, tasks
│   ├── alembic/            schema_v1.sql và migration
│   ├── scripts/            dev, create_user
│   └── tests/
└── frontend/src/           App (route), api, auth, pages/
```

CI nằm ở `.github/workflows/vericite-ci.yml` tại gốc repo.

## 4. Git và nhánh

| Việc | Quy ước |
|---|---|
| Nhánh chung của phần mềm | `feat/khung-vericite`, tách từ `main`; gộp vào `main` qua pull request |
| Nhánh cá nhân | `feat/<tên>-<việc>`, tách từ `feat/khung-vericite`, ví dụ `feat/minh-gemini` |
| Commit | `feat(vericite): ...`, `fix(vericite): ...`, `docs(vericite): ...`; một commit một việc |
| Pull request | Trỏ vào `feat/khung-vericite`; CI xanh; Phát duyệt và gộp |
| Không commit | `.env`, API key, `.venv`, `node_modules`, `dist`, tệp người dùng tải lên |

Lấy mã lần đầu:

    git fetch origin
    git switch feat/khung-vericite
    git switch -c feat/<tên>-<việc>

Cập nhật từ nhánh chung (làm trước khi mở pull request):

    git fetch origin
    git merge origin/feat/khung-vericite

Đang có thay đổi chưa commit thì commit hoặc `git stash -u` trước khi chuyển nhánh. Không `push --force` lên nhánh chung.

## 5. Quy tắc khi code

**Nghiệp vụ, không được phá:**

- LLM chỉ bóc tách. Đúng hay sai do 3 lớp tất định quyết định.
- Đúng 3 nhãn: `verified`, `unverified`, `conflicted` (QĐ4). Mã lý do lấy trong bảng `reason_codes`, không tự đặt.
- Lớp 3 không bao giờ gán `verified` (QĐ5; CSDL có ràng buộc chặn).
- Mục bóc ra phải trùng nguyên văn tại `[char_start, char_end]`.
- Dịch vụ ngoài lỗi thì nhãn là *Chưa xác minh được*, không suy ra là bịa (NFR-08).
- Lượt lỗi hệ thống không trừ hạn mức.
- Không gửi họ tên, email, MSSV cho LLM (NFR-05).

**Kỹ thuật:**

- API nằm dưới `/api/v1`. Quyền kiểm tra ở máy chủ: `require_role(...)`, `owned_check`. Chặn route ở giao diện chỉ để tiện dùng.
- Câu báo lỗi trả cho người dùng viết tiếng Việt.
- API chưa làm: thay dòng `stub(...)` hoặc dòng trong `others.py` bằng hàm thật.
- Màn hình chưa làm: tạo tệp trong `pages/`, khai báo route, xóa dòng tương ứng trong `PAGES`.
- Đổi schema: thêm migration mới và sửa `models.py`. Không sửa `schema_v1.sql` hay migration `0001`.
- Dịch vụ ngoài đi qua `adapters/`; luôn giữ bản giả để test không cần mạng và API key.
- Cấu hình và khóa bí mật đọc từ biến môi trường; thêm biến mới thì thêm vào `.env.example` và `docker-compose.yml`.
- Thêm chức năng thì thêm test.

**Dễ vấp:**

- PostgreSQL đóng gói (`pgserver`) thiếu dữ liệu múi giờ: đừng viết `AT TIME ZONE 'Asia/Ho_Chi_Minh'` trong SQL, tính trong Python (`services/quota.py`).
- Chế độ dev lưu dữ liệu ở `.vericite-pgdata` trong thư mục người dùng. Xóa thư mục này khi muốn làm lại CSDL.
- Cổng dev: API 8000, giao diện 5173. Docker: 8080.
- Thư viện mới khai báo mức tối thiểu trong `requirements.txt`; frontend thì commit cả `package-lock.json`.

## 6. Kiểm tra trước khi đẩy

    cd backend
    .venv\Scripts\python -m pytest
    cd ..\frontend
    npm run build

## 7. Chỗ tài liệu cần chỉnh khi code

| Vấn đề | Đề xuất |
|---|---|
| PA03 4.2.5 đặt `allkeys-lru` riêng cho Redis DB 0. Chính sách này áp cho cả instance, nên hàng đợi Celery ở DB 1 cũng có thể bị xóa khi đầy bộ nhớ | Dùng `volatile-lru` (chỉ xóa khóa có TTL) |
| S10 có "tài liệu nguồn dùng chung", nhưng `uploaded_files` bắt buộc gắn một lượt và `storage_path` là duy nhất | Sao tệp nguồn cho từng lượt trong đợt |
| PA03 yêu cầu admin đổi mật khẩu ở lần đăng nhập đầu, nhưng không có cột hay API cho việc đó | Admin khởi tạo đặt mật khẩu qua luồng quên mật khẩu |
| Bảng API ghi 36 dòng, các dòng 34–36 gộp nhiều route (thực tế khoảng 43); chưa có API đánh dấu đã đọc thông báo | Tách route, thêm `PATCH /notifications/{id}` |
| U018 2a cấm quản trị viên duy nhất tự xóa; PA03 chưa nhắc | `DELETE /users/me` trả `409` |
| U001 4b (PA02) báo "email đã đăng ký", trái GĐ-07 | Theo GĐ-07 |
| Bảng trạng thái 4.21 (PA02) gộp mốc 30 ngày vào "Đã xóa" | Theo GĐ-03: chỉ xóa tệp, giữ báo cáo |
