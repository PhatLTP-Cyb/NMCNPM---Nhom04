# VeriCite – Hướng dẫn triển khai và chạy demo

Dành cho thành viên nhóm chạy demo trên máy Windows. Làm phần 1–3 trước buổi demo ít nhất 30 phút (lần đầu tải image mất khoảng 5–10 phút).

## 1. Chuẩn bị máy

| Cần có | Kiểm tra |
|---|---|
| Docker Desktop (đã mở, biểu tượng cá voi báo *Engine running*) | `docker version` |
| Git | `git --version` |
| Trình duyệt Edge hoặc Chrome | |
| Mạng Internet, nếu demo tra CSDL học thuật thật | |

Không cần cài Python hay Node: mọi thứ chạy trong Docker.

## 2. Lấy mã và cấu hình

Chạy trong PowerShell:

    git clone https://github.com/PhatLTP-Cyb/NMCNPM---Nhom04.git
    cd NMCNPM---Nhom04\vericite
    git switch feat/khung-vericite
    copy .env.example .env

Mở `.env`, điền 2 dòng bắt buộc. Có thể sinh chuỗi ngẫu nhiên bằng lệnh sau (chạy 2 lần, mỗi dòng một chuỗi):

    -join ((48..57) + (97..122) | Get-Random -Count 32 | ForEach-Object { [char]$_ })

    POSTGRES_PASSWORD=<chuỗi thứ nhất, chỉ chữ và số>
    JWT_SECRET=<chuỗi thứ hai>

Chọn nguồn đối chiếu ở dòng `ACADEMIC_BACKEND`:

| Giá trị | Dùng khi | Ghi chú |
|---|---|---|
| `multi` (mặc định) | Có mạng ổn định | Tra CrossRef rồi OpenAlex (thêm Semantic Scholar nếu điền `SEMANTIC_SCHOLAR_API_KEY`). Kết quả thật, mỗi trích dẫn mất 1–5 giây. Nên lấy khóa OpenAlex miễn phí và điền `OPENALEX_API_KEY`: không có khóa thì mỗi IP chỉ được khoảng 100 lượt tìm/ngày; hết lượt, hệ thống vẫn chạy nhưng chỉ còn CrossRef |
| `fake` | Không có mạng, hoặc cần kết quả cố định | Chỉ biết 2 bài: *Attention is all you need* và *BERT*. Mọi bài khác ra *Chưa xác minh được* |

Không điền `GEMINI_API_KEY` thì hệ thống bóc tách bằng bộ đọc giả (đọc được APA, IEEE, danh mục đánh số). Đủ cho mọi kịch bản dưới đây.

Không commit tệp `.env`.

## 3. Khởi động

    docker compose up --build -d
    docker compose ps

Đợi đến khi `backend` và `postgres` báo `(healthy)`, rồi tạo tài khoản demo:

    docker compose exec -e NEW_USER_PASSWORD=demo-vericite-2026 backend python -m scripts.create_user --email sv@demo.vn --role student --name "Sinh viên Demo"

Mở http://localhost:8080. Swagger của API: http://localhost:8080/api/v1/docs

## 4. Kịch bản demo (khoảng 12 phút)

Các tệp mẫu nằm trong thư mục [demo/](demo/). Bước 1–12 cho cùng kết quả ở cả `fake` và `multi` (đã chạy thử ngày 22/12/2026).

| # | Màn hình | Thao tác | Kết quả cần thấy | Test case |
|---|---|---|---|---|
| 1 | S01 Trang chủ (chưa đăng nhập) | Bấm *Điền 3 dòng mẫu*, rồi *Kiểm tra dùng thử* | 3 mục, đủ 3 nhãn; *Còn lại: 2/3*. Dán quá 5 trích dẫn thì bị chặn | TC08, TC09 |
| 2 | S02 Đăng ký | Đăng ký với mật khẩu `12345678` → báo mật khẩu phổ biến. Đổi mật khẩu khác, đăng ký lại | Thông báo "Kiểm tra hộp thư" | TC01, TC02 |
| 3 | S03 Đăng nhập | Đăng nhập ngay bằng tài khoản vừa tạo | Báo "Tài khoản chưa kích hoạt", có nút gửi lại liên kết | TC01 |
| 4 | S19 Kích hoạt | Lấy liên kết: `docker compose logs backend \| Select-String "kích hoạt"`, mở liên kết, rồi đăng nhập | "Kích hoạt tài khoản thành công", vào được S04 | TC01, TC04 |
| 5 | S04 Kiểm tra mới, tab *Dán văn bản* | Dán nội dung [1-ba-nhan-ban-gia.txt](demo/1-ba-nhan-ban-gia.txt), đánh dấu đồng ý gửi LLM, *Bắt đầu kiểm tra* | S05 chạy các công đoạn rồi chuyển sang S06: *Attention…* là *Đã xác minh*; *BERT* là *Mâu thuẫn* "Sai năm (ghi 2018, bản gốc 2019)"; bài thứ 3 là *Chưa xác minh được* | TC13, TC14, TC16 |
| 6 | S04, tab *Tải tệp* | Chọn [4-tc10-anh-chup.png](demo/4-tc10-anh-chup.png) | Báo ngay "định dạng không hỗ trợ", nút gửi bị khóa | TC10A |
| 7 | S04, tab *Tải tệp* | Chọn [4-tc10-55-trich-dan.txt](demo/4-tc10-55-trich-dan.txt), đồng ý, gửi | "Phát hiện 55 trích dẫn, vượt giới hạn 50…"; hạn mức không đổi | TC10D |
| 8 | S04, tab *Tải tệp*, chế độ *Thông thường* | Tệp kiểm tra [2-tc19-bai-viet.docx](demo/2-tc19-bai-viet.docx); *Thêm tệp nguồn* [2-tc19-tai-lieu-nguon.txt](demo/2-tc19-tai-lieu-nguon.txt); gửi | 6 mục: 3 *Đã xác minh* (câu trích 1 khớp 100% "trang 2, đoạn 2"; câu trích 3 khớp 93%, đạt ngưỡng 90%; bài *Attention…*), 2 *Mâu thuẫn* (câu trích sửa 18% thành 55%; *BERT* sai năm), 1 *Chưa xác minh được*. Bấm từng mục xem phần khác biệt được tô màu | TC11, TC18, TC19 |
| 9 | S04, giống bước 8, chọn *Học thuật nghiêm ngặt* | Gửi lại cùng 2 tệp | Câu trích 3 (93%) không đạt ngưỡng 95% nên thành *Mâu thuẫn*; các mục cần xử lý xếp lên đầu, khung "Cần xử lý khẩn cấp (4)" | TC19, TC23 |
| 10 | S04, tab *Tải tệp* | Tệp kiểm tra [5-tc12-bai-viet.txt](demo/5-tc12-bai-viet.txt); tệp nguồn [5-tc12-nguon-scan.pdf](demo/5-tc12-nguon-scan.pdf) | Báo cáo có cảnh báo vàng "Không đọc được nội dung văn bản từ 5-tc12-nguon-scan.pdf"; câu trích ra *Chưa xác minh được*, mã `L2-NGUON-KHONG-DOC-DUOC`. Thêm [5-tc12-nguon-co-chu.pdf](demo/5-tc12-nguon-co-chu.pdf) thì ra *Đã xác minh*, trang 2 | TC12 |
| 11 | S09 Lịch sử | Mở *Lịch sử*, xóa một lượt | Chỉ thấy lượt của mình; xóa xong mất khỏi danh sách, hạn mức không được hoàn | TC25, TC26 |
| 12 | S06 trên điện thoại | F12 → chế độ thiết bị 360 px, mở lại một báo cáo | Không tràn ngang, menu thu gọn | TC22 |

Chỉ chạy được ở chế độ `multi` (cần mạng):

| # | Thao tác | Kết quả cần thấy | Test case |
|---|---|---|---|
| 13 | Dán [3-tc15-tc16-csdl-that.txt](demo/3-tc15-tc16-csdl-that.txt) | Dòng 1 *Mâu thuẫn* "Sai năm (ghi 2021, bản gốc 2023)"; dòng 2 *Mâu thuẫn* "DOI trỏ sang bài báo khác"; dòng 3 *Chưa xác minh được* (không tìm thấy); dòng 4 *Đã xác minh*, có liên kết DOI | TC15, TC16 |

Nên chạy bước 13 một lần trước buổi demo: kết quả được lưu đệm 7 ngày nên lúc demo hiện ngay, kể cả khi mạng chập chờn.

## 5. Đặt lại giữa các lần demo

| Muốn | Lệnh |
|---|---|
| Dùng thử lại ở trang chủ (hết 3 lượt/ngày) | `docker compose exec redis sh -c "redis-cli -n 1 --scan --pattern 'guest:*' \| xargs -r redis-cli -n 1 del"` |
| Đổi `ACADEMIC_BACKEND` | Sửa `.env`, rồi `docker compose up -d` |
| Tắt hệ thống, giữ dữ liệu | `docker compose down` |
| Xóa sạch dữ liệu (tài khoản, lượt, tệp) | `docker compose down -v` |

Tài khoản tạo ở bước 2 có hạn mức 10 lượt/ngày. Hết lượt thì tạo tài khoản khác bằng lệnh `create_user` ở phần 3 với email khác.

## 6. Sự cố thường gặp

| Hiện tượng | Cách xử lý |
|---|---|
| `docker` không nhận lệnh | Mở Docker Desktop, đợi *Engine running*, mở lại PowerShell |
| Cổng 8080 bị chiếm | Tắt chương trình đang dùng cổng, hoặc sửa `127.0.0.1:8080:80` trong `docker-compose.yml` thành cổng khác |
| `POSTGRES_PASSWORD` báo thiếu | Chưa tạo `.env` hoặc để trống dòng đó |
| Đã đổi `POSTGRES_PASSWORD` sau lần chạy đầu, backend không kết nối được CSDL | `docker compose down -v` rồi chạy lại (mất dữ liệu cũ) |
| Bài thật mà ra *Chưa xác minh được* nhiều hơn bình thường | OpenAlex hết lượt miễn phí trong ngày (không có `OPENALEX_API_KEY`); điền khóa vào `.env` rồi `docker compose up -d` |
| Báo cáo toàn *Chưa xác minh được*, mã `L1-KHONG-TRA-CUU` | Mất mạng hoặc CrossRef không trả lời. Đây là hành vi đúng (không kết luận bịa khi lỗi mạng); chuyển `ACADEMIC_BACKEND=fake` để demo tiếp |
| Lượt đứng ở S05 | `docker compose logs celery-worker --tail 50` xem lỗi; `docker compose restart celery-worker` |
| Không thấy liên kết kích hoạt | `docker compose logs backend --tail 200`, tìm dòng `Liên kết kích hoạt (thay email)` |

## 7. Những gì chưa làm (để trả lời khi được hỏi)

Theo [PHAN_CONG.md](PHAN_CONG.md), đợt này chưa làm: Lớp 3, xuất PDF, kiểm tra hàng loạt (giảng viên), báo kết quả sai và kiểm duyệt, quản trị, thống kê, quên/đặt lại mật khẩu, gửi email thật (liên kết kích hoạt ghi ra log), triển khai VPS có HTTPS. Các nút tương ứng hiện bị khóa hoặc trang báo "đang phát triển"; API trả `501`.
