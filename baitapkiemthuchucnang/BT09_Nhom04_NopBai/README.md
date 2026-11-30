# BT09 · Nhóm 04 · Kiểm thử chức năng Đặt lịch và Hủy lịch khám – Phòng khám An Tâm

Bài tập tuần 8 (Software Testing). Đặc tả v1.0 · App phiên bản 1.1.0.

| # | Sản phẩm (mục 06 đề bài) | Vị trí |
|---|---|---|
| 1 | Đặc tả hai chức năng | `1_DacTa/BT09_Nhom04_DacTa_DatHuyLich.md` (v1.0, trích Mini-SRS BT04 v1.2; bản Mini-SRS kèm để tham khảo) |
| 2 | Mã nguồn, hướng dẫn chạy, dữ liệu mẫu, cách reset, cách xác định phiên bản | `2_MaNguon/app/` – xem `2_MaNguon/app/README.md` |
| 3 | Manual test case, bảng liên kết yêu cầu, kết quả từng lần chạy và minh chứng | `3_TestCase/BT09_Nhom04_TestCase.md`; ảnh chụp 20 ca không quay clip trong `3_TestCase/minh-chung/` |
| 4 | Test report | `4_TestReport/BT09_Nhom04_TestReport.md` |
| 5 | Clip minh chứng và mốc thời gian | `5_Clip/` – 4 clip MP4 và `BT09_Nhom04_MocThoiGian_Clip.md` |

**Kết quả lần chạy 1 (phiên bản 1.1.0):** 24/24 test case Đạt, không phát hiện lỗi. Chi tiết trong test report.

## Chạy app

Cần Node.js 22.13 trở lên, không cần `npm install`.

```bash
cd 2_MaNguon/app
npm start
```

Mở http://localhost:3000. Reset dữ liệu mẫu: trang *Trạng thái dữ liệu* → **Reset dữ liệu mẫu**, hoặc `npm run reset`.

## Clip

Thư mục Drive chứa 4 clip (xem được không cần đăng nhập): https://drive.google.com/drive/folders/1DY_-dYMoEj-Cn5Xo4NFyQDs2iGaoeZ-e?usp=sharing

| Clip | Test case | Ca theo mục 04 |
|---|---|---|
| [`BT09_Nhom04_Clip1_TC-D01_v1.1.0.mp4`](https://drive.google.com/file/d/1JxN_1YRIebXdRlBoCcXeaMTBb1fVF_CA/view?usp=sharing) | TC-D01 | Thành công của chức năng 1 (Đặt lịch) |
| [`BT09_Nhom04_Clip2_TC-H01_v1.1.0.mp4`](https://drive.google.com/file/d/1aOx4gDpgszigcEsyFs0kmGvE06bXwrT4/view?usp=sharing) | TC-H01 | Thành công của chức năng 2 (Hủy lịch) |
| [`BT09_Nhom04_Clip3_TC-H03_v1.1.0.mp4`](https://drive.google.com/file/d/1MPx7xVx-wd3YF1Jh3yXdxGTyZlhodAQL/view?usp=sharing) | TC-H03 | Ngoại lệ / bị từ chối (BR-03) |
| [`BT09_Nhom04_Clip4_TC-LQ01_v1.1.0.mp4`](https://drive.google.com/file/d/1q5_AKyhXh0WdMMaeYwvQV5lrAdn6oKRB/view?usp=sharing) | TC-LQ01 | Liên quan cả hai chức năng |
