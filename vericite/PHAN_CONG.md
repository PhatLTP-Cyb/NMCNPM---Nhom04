# VeriCite – Phân công sau khi có khung

Lập ngày 19/12/2026. Hạn: hết Chủ nhật 20/12.

## Bắt đầu

1. Lấy mã về (nhánh `feat/khung-vericite`), chạy theo [README.md](README.md), dán 3 dòng dữ liệu thử và thấy đủ 3 nhãn.
2. Mỗi người làm trên nhánh riêng tách từ nhánh khung: `feat/<tên>-<việc>`.
3. Trước khi mở pull request: `pytest` và `npm run build` đều đạt.

| Mốc (đề xuất) | Việc |
|---|---|
| Tối 19/12 | Ai cũng chạy được khung trên máy mình |
| 12:00 CN | Mỗi người có pull request đầu tiên cho việc ưu tiên 1 |
| 18:00 CN | Ngừng thêm chức năng |
| Sau 18:00 | Gộp nhánh, chạy test case, sửa lỗi, chuẩn bị nộp |

**Ưu tiên 1** là phải có. **Ưu tiên 2** chỉ làm khi ưu tiên 1 đã được gộp.

## Lâm Duy Minh – bóc tách và Lớp 1

| Ưu tiên | Việc | Tệp | Xong khi |
|---|---|---|---|
| 1 | Adapter Gemini `gemini-3.5-flash-lite`, trả JSON theo schema; bỏ họ tên, email, MSSV trước khi gửi (NFR-05). Không có `GEMINI_API_KEY` thì dùng `FakeLLM` | `app/adapters/llm.py`, `app/core/config.py` | Văn bản APA và IEEE bóc đúng; test vẫn chạy không cần key (TC13, TC38) |
| 1 | Adapter CrossRef thật, tra theo DOI rồi theo tiêu đề. Đổi `find(title)` thành `find(citation)`. Giữ bản giả cho test | `app/adapters/academic.py`, `app/pipeline/layer1.py` | Bài thật ra *Đã xác minh*, sai năm ra *Mâu thuẫn*, bài bịa ra *Chưa xác minh được* (TC14–TC16) |
| 1 | Lỗi 429, 503, quá thời gian: thử lại, vẫn lỗi thì `L1-KHONG-TRA-CUU` | như trên | Không trường hợp lỗi mạng nào bị kết luận là bịa (TC17) |
| 2 | Semantic Scholar, OpenAlex, đệm Redis `acad:*` | như trên | TC14, TC37 |

## Vương Hữu Khang – hạ tầng và Lớp 2

| Ưu tiên | Việc | Tệp | Xong khi |
|---|---|---|---|
| 1 | Chạy `docker compose up` trên máy mình (CI đã xanh). Thêm `GEMINI_API_KEY` vào compose và `.env.example` | `docker-compose.yml`, `nginx/`, `.github/workflows/` | Chạy được trên máy, CI vẫn đạt |
| 1 | Lớp 2 với tài liệu nguồn dạng dán: nhận `source_text` trong `POST /checks`, lưu thành tệp `.txt` và một dòng `uploaded_files`; bóc câu trích trong ngoặc kép; so bằng RapidFuzz (ngưỡng 90/95, dưới 70 là không tìm thấy) | `app/pipeline/layer2.py` (mới), `run.py`, `api/v1/checks.py` | Đủ các mã `L2-*`, có test (TC18, TC19) |
| 2 | Đọc tệp PDF/DOCX tải lên | `api/v1/checks.py`, `app/services/` | TC11, TC12 |

## Lê Tấn Phát – tài khoản, lịch sử, ghép mã

| Ưu tiên | Việc | Tệp | Xong khi |
|---|---|---|---|
| 1 | Đăng ký và kích hoạt. Chưa làm SMTP: ghi liên kết kích hoạt ra log | `api/v1/auth.py`, trang S02, S19 | TC01, TC02 (phần email thay bằng log) |
| 1 | Lịch sử: xem danh sách và xóa lượt | tệp mới `api/v1/history.py` (xóa 2 dòng stub trong `checks.py`), trang S09 | Chỉ thấy lượt của mình (TC25, TC26 phần xóa) |
| 1 | Duyệt và gộp pull request, chạy thử toàn luồng sau mỗi lần gộp | | Nhánh chung luôn chạy được |
| 2 | API dùng thử cho khách, tối đa 5 trích dẫn, 3 lượt/ngày theo IP | tệp mới `api/v1/guest.py` | TC08, TC09 |

## Tạ Quang Mạnh – giao diện

| Ưu tiên | Việc | Tệp | Xong khi |
|---|---|---|---|
| 1 | S06: tô màu trích dẫn trên văn bản gốc (dùng `char_start`, `char_end`), lọc theo nhãn, xếp *Mâu thuẫn* lên đầu khi ở chế độ nghiêm ngặt (S18), xem được ở 360 px (S11) | `pages/Report.tsx` | TC22, TC23 |
| 1 | S04: ô dán tài liệu nguồn, gửi trường `source_text`; đếm và báo vượt giới hạn | `pages/NewCheck.tsx` | TC10, phần giao diện |
| 1 | S03, S05 và menu: hoàn thiện theo thiết kế PA03 | `pages/`, `App.tsx` | Đi hết luồng trên điện thoại và máy tính |
| 2 | S01: trang chủ và dùng thử (cần API của Phát) | `pages/Home.tsx` (mới) | TC08 |

## Chưa làm trong đợt này

Lớp 3, PDF, kiểm tra hàng loạt, báo lỗi và kiểm duyệt, quản trị, thống kê, đặt lại mật khẩu, xóa tài khoản, gửi email thật, triển khai VPS. Các API này vẫn trả `501`, màn hình vẫn là trang trống.

## Tránh đụng nhau

| Tệp dùng chung | Quy tắc |
|---|---|
| `api/v1/checks.py`, `pipeline/run.py` | Khang giữ. Người khác cần sửa thì nhắn Khang |
| `frontend/src/App.tsx` | Mạnh giữ. Phát chỉ thêm route cho S02, S09, S19 |
| `app/main.py` | Chỉ thêm một dòng cho router mới |
| `app/api/v1/others.py` | Làm route nào thì xóa đúng dòng đó |
| `app/db/models.py`, `alembic/` | Đổi schema phải báo cả nhóm |

Định dạng mỗi mục trong báo cáo (`GET /checks/{id}`, trường `items`) giữ nguyên tên trường. Cần thêm trường thì thêm, không đổi tên.

## Ghi chú

- Cột *Xong khi* nêu test case dùng để nghiệm thu mã. Người **viết** test case vẫn theo Bảng 2.2 của PA04, có thể khác người làm mã. Chạy được test case nào thì người phụ trách điền kết quả vào PA04.
- Phân việc theo vai trong PA01. Đổi người thì sửa thẳng tệp này.
