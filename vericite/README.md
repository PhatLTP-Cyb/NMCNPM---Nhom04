# VeriCite

Kiểm chứng trích dẫn do AI tạo ra. LLM chỉ bóc tách; việc đúng/sai do nguồn đối chiếu tất định quyết định.
Thiết kế: `../PA/PA03`. Kế hoạch: [PLAN.md](PLAN.md).

## Chạy bằng Docker

    cp .env.example .env      # điền 2 biến
    docker compose up --build
    docker compose exec backend python -m scripts.create_user --email sv@example.com --role student

Mở http://localhost:8080. Swagger: http://localhost:8080/api/v1/docs

## Chạy không cần Docker (Windows)

Cần Python 3.12, `uv` và Node 24. Chạy trong PowerShell:

    cd backend
    uv venv --python 3.12 .venv
    uv pip install --python .venv -r requirements-dev.txt
    $env:DEMO_PASSWORD = "dat-mat-khau-demo"
    .venv\Scripts\python -m scripts.dev

Cửa sổ thứ hai:

    cd frontend
    npm ci
    npm run dev

Mở http://localhost:5173, đăng nhập `student@example.com` (hoặc `lecturer@`, `moderator@`, `admin@`) với mật khẩu demo.

## Dữ liệu thử

LLM và CrossRef hiện là bản giả. Dán 3 dòng sau để thấy đủ 3 nhãn:

    Vaswani, A., Shazeer, N. (2017). Attention is all you need. Advances in Neural Information Processing Systems.
    Devlin, J., Chang, M. (2018). BERT: Pre-training of deep bidirectional transformers for language understanding. Proceedings of NAACL-HLT.
    Nguyen, V. A. (2023). Mot bai bao khong ton tai. Tap chi Gia Dinh.

## Kiểm thử

    cd backend && .venv\Scripts\python -m pytest
    cd frontend && npm run build

## Làm một chức năng mới

- API chưa làm đang trả `501` (`app/api/stub.py`). Thay dòng `stub(...)` hoặc dòng trong `others.py` bằng hàm thật.
- Màn hình chưa làm nằm trong bảng `PAGES` ở `frontend/src/App.tsx`. Tạo tệp trong `pages/`, khai báo route và xóa dòng đó.
- Đổi schema: thêm migration Alembic và sửa `app/db/models.py`. Không sửa `alembic/schema_v1.sql`.
