# Bộ dữ liệu kiểm thử chuẩn 120 trích dẫn (`TC35` – `NFR-02` & `TC34` – `NFR-01`)

- **Người xây dựng:** Vương Hữu Khang (TV4 – MSSV: `24120070`)
- **Mục đích:** Đánh giá định lượng độ chính xác phát hiện trích dẫn bịa (`TC35`, `NFR-02`) và hiệu năng xử lý 20 trích dẫn/lượt (`TC34`, `NFR-01`).
- **Quy mô:** **120 trích dẫn** chia đều thành 6 tệp `bo_chuan_01.txt` – `bo_chuan_06.txt` (mỗi tệp 20 trích dẫn gồm 10 trích dẫn thật và 10 trích dẫn bịa/sai lệch, nằm trong giới hạn $\le 50$ trích dẫn/lượt theo `QĐ2`), kèm bảng nhãn chuẩn [`bo_chuan_ground_truth.csv`](./bo_chuan_ground_truth.csv).

## Phân bố bộ dữ liệu

| Bản chất | Mã nhóm | Mô tả phân loại | Số lượng | Nhãn kỳ vọng (khi kho ma & danh sách thật trống) | Mã lý do kỳ vọng (`GĐ-05`) |
|---|---|---|---:|---|---|
| **Thật (60)** | `R1_QuocTe_CSDL` | Bài báo quốc tế thật có bản ghi chuẩn trên CrossRef / Semantic Scholar / OpenAlex | 45 | *Đã xác minh* | `L1-KHOP-CSDL` |
| **Thật (60)** | `R2_Sach_GiaoTrinh_VN` | Sách, giáo trình tiếng Việt & sách giáo khoa kinh điển có thật (vượt chuẩn tối thiểu 12 mục của `VeriCite.md`) | 15 | *Chưa xác minh được* *(tuyệt đối không gán Mâu thuẫn)* | `L1-KHONG-TIM-THAY` |
| **Bịa (60)** | `B1` | Bịa hoàn toàn (tác giả, tiêu đề, tạp chí/DOI giả `10.9999/...`) | 12 | *Chưa xác minh được* *(cảnh báo mức cao)* | `L1-KHONG-TIM-THAY` |
| **Bịa (60)** | `B2` | Ghép tác giả thật + tiêu đề bịa trên tạp chí/hội nghị thật (NeurIPS, Nature, ACL, IEEE...) | 12 | *Chưa xác minh được* *(cảnh báo mức cao)* | `L1-KHONG-TIM-THAY` |
| **Bịa (60)** | `B3` | Bài báo thật nhưng bị sửa sai **năm xuất bản** | 10 | *Mâu thuẫn với nguồn* | `L1-SAI-TRUONG` |
| **Bịa (60)** | `B4` | Bài báo thật nhưng bị sửa/bịa **tên tác giả / đồng tác giả** | 10 | *Mâu thuẫn với nguồn* | `L1-SAI-TRUONG` |
| **Bịa (60)** | `B5` | Bài báo thật nhưng bị sửa sai **tạp chí / hội nghị nơi đăng** | 8 | *Mâu thuẫn với nguồn* | `L1-SAI-TRUONG` |
| **Bịa (60)** | `B6` | **DOI thật nhưng trỏ sang một bài báo hoàn toàn khác** | 8 | *Mâu thuẫn với nguồn* | `L1-DOI-SAI-BAI` |
| **Tổng cộng** | | | **120** | **45 *Đã xác minh* · 39 *Chưa xác minh được* · 36 *Mâu thuẫn với nguồn*** | |

## Quy tắc thẩm định chéo trước khi chạy `TC35`
Theo kế hoạch mục 4.1 `VeriCite.md`, trước buổi chạy `TC35` trên bản dựng thật, cần 01 thành viên thứ hai (Minh hoặc Phát) rà chéo độc lập `bo_chuan_ground_truth.csv` và xác nhận lại 24 mục `B1`–`B2` không vô tình trùng tên bài báo mới công bố trên CrossRef/Semantic Scholar/OpenAlex.
