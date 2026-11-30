# Kịch bản quay clip

Công cụ đã dùng để quay 4 clip trong thư mục cha. Kịch bản điều khiển Chrome bằng Playwright, vẽ con trỏ chuột
(quầng vàng, vòng đỏ khi bấm) và phụ đề từng bước, ghi màn hình liên tục bằng CDP screencast rồi mã hóa MP4 bằng ffmpeg.
Mỗi kết quả "Khớp / Không khớp" trong clip được đọc từ màn hình app lúc chạy, đối chiếu với kết quả mong đợi trong test case.

```bash
npm install
# app phải đang chạy ở http://localhost:3000 (cd ../../2_MaNguon/app && npm start)
OUT_DIR=./out node quay.js all        # hoặc: node quay.js TC-H03
```

`chay20.js`: chạy tự động 20 test case còn lại (không quay), chụp ảnh từng điểm đối chiếu vào `3_TestCase/minh-chung/`.

```bash
node chay20.js ./anh
```
