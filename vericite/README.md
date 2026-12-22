# VeriCite

Kiểm chứng trích dẫn do AI tạo ra. LLM chỉ bóc tách; việc đúng/sai do nguồn đối chiếu tất định quyết định.
Thiết kế: `../PA/PA03`. Kế hoạch: [PLAN.md](PLAN.md). Chạy demo: [DEMO.md](DEMO.md).

## Chạy bằng Docker

    cp .env.example .env      # điền POSTGRES_PASSWORD và JWT_SECRET; các biến khác tùy chọn
    docker compose up --build
    docker compose exec backend python -m scripts.create_user --email sv@example.com --role student

Mở http://localhost:8080. Swagger: http://localhost:8080/api/v1/docs

## Chạy không cần Docker (Windows)

Cần Python 3.12, `uv` và Node 24. Chạy trong PowerShell:

    cd backend
    uv venv --python 3.12 .venv
    uv pip install --python .venv -r requirements-dev.txt
    $env:DEMO_PASSWORD = "dat-mat-khau-demo"
    $env:ACADEMIC_BACKEND = "fake"   # bỏ dòng này để tra CSDL thật (cần mạng)
    .venv\Scripts\python -m scripts.dev

Cửa sổ thứ hai:

    cd frontend
    npm ci
    npm run dev

Mở http://localhost:5173, đăng nhập `student@example.com` (hoặc `lecturer@`, `moderator@`, `admin@`) với mật khẩu demo.

Đăng ký tài khoản mới ở trang Đăng ký. Chưa có SMTP nên liên kết kích hoạt được ghi ra cửa sổ chạy API (dòng `Liên kết kích hoạt (thay email): ...`); mở liên kết đó để kích hoạt. Khi chạy Docker: `docker compose logs backend | grep "kích hoạt"`.

## Dữ liệu thử

Không đặt `GEMINI_API_KEY` thì dùng LLM giả. CSDL học thuật mặc định tra lần lượt CrossRef, Semantic Scholar (khi có `SEMANTIC_SCHOLAR_API_KEY`), OpenAlex, có đệm Redis 7 ngày; đặt `ACADEMIC_BACKEND=fake` để dùng bản giả. Với bản giả, dán 3 dòng sau để thấy đủ 3 nhãn (cũng dùng được ở ô Dùng thử trên trang chủ):

    Vaswani, A., Shazeer, N. (2017). Attention is all you need. Advances in Neural Information Processing Systems.
    Devlin, J., Chang, M. (2018). BERT: Pre-training of deep bidirectional transformers for language understanding. Proceedings of NAACL-HLT.
    Nguyen, V. A. (2023). Mot bai bao khong ton tai. Tap chi Gia Dinh.

Để thử Lớp 2, dán thêm vào ô *Tài liệu nguồn* (hoặc tải tệp PDF/DOCX/TXT) một đoạn chứa câu trích, và trong văn bản đặt câu trích trong ngoặc kép. Tệp mẫu cho từng kịch bản nằm trong [demo/](demo/).

## Kiểm thử

    cd backend && .venv\Scripts\python -m pytest
    cd frontend && npm run build

## Làm một chức năng mới

- API chưa làm đang trả `501` (`app/api/stub.py`). Thay dòng `stub(...)` hoặc dòng trong `others.py` bằng hàm thật.
- Màn hình chưa làm nằm trong bảng `PAGES` ở `frontend/src/App.tsx`. Tạo tệp trong `pages/`, khai báo route và xóa dòng đó.
- Đổi schema: thêm migration Alembic và sửa `app/db/models.py`. Không sửa `alembic/schema_v1.sql`.
