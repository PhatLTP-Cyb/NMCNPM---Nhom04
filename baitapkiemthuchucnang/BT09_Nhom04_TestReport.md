# BT09 · Test report – Đặt lịch và Hủy lịch khám, Phòng khám An Tâm

Nhóm 04 · Lớp 24_3 · Ngày lập: 11/11/2026

Mọi số liệu trong báo cáo khớp bảng "Kết quả từng lần chạy" trong `BT09_Nhom04_TestCase.md`.

## 1. Phạm vi

| Mục | Nội dung |
|---|---|
| Chức năng kiểm thử | CN-1 Đặt lịch khám, CN-2 Hủy lịch khám (chỉ hình thức tại phòng khám) |
| Đặc tả căn cứ | `BT09_Nhom04_DacTa_DatHuyLich.md` phiên bản 1.0 (trích Mini-SRS BT04 v1.2) |
| Yêu cầu | FR-01, FR-02, FR-03, FR-04, FR-06, FR-07, FR-09, FR-14 (phần bệnh nhân); SC-01, SC-02, SC-03 (luồng hủy); BR-01…BR-10 |
| Điểm đã làm rõ so với Mini-SRS | Q-01 (20 phút, 1 bệnh nhân/khung), Q-03 (hủy trước ≥ 24 giờ), Q-05 (trường bắt buộc, nhận bệnh nhân cũ theo SĐT), Q-07 (chỉ ghi nhận thông báo), thêm BR-02, BR-04 – xem mục 6 đặc tả |
| Ngoài phạm vi | Khám trực tuyến, thanh toán, hoàn tiền (CR-01); đổi lịch; nhân viên đặt/hủy thay; đăng nhập, phân quyền; yêu cầu phi chức năng |

## 2. Phiên bản và môi trường

| Lần chạy | Phiên bản app | Commit | Môi trường (HĐH, trình duyệt, Node) | Ngày | Người thực hiện |
|---|---|---|---|---|---|
| 1 | 1.1.0 | *(chưa commit bản 1.1.0)* | Windows 11 Home 10.0.26200, Chrome 157.0.8103.39, Node v24.15.0 | 10–11/11/2026 | Kịch bản tự động (Playwright): TC-D01, TC-H01, TC-H03, TC-LQ01 có quay clip; 20 ca còn lại chạy ngày 11/11/2026, có ảnh chụp |
| 2 (sau sửa lỗi, nếu có) | | | | | |

## 3. Tổng hợp kết quả

| Phiên bản | Tổng số ca | Đạt | Không đạt | Bị chặn | Chưa chạy |
|---|---|---|---|---|---|
| 1.1.0 | 24 | 24 | 0 | 0 | 0 |
| | 24 | | | | |

Theo nhóm:

| Nhóm test case | Số ca | Đạt | Không đạt | Bị chặn | Chưa chạy |
|---|---|---|---|---|---|
| CN-1 Đặt lịch (TC-D01…D14) | 14 | 14 | 0 | 0 | 0 |
| CN-2 Hủy lịch (TC-H01…H07) | 7 | 7 | 0 | 0 | 0 |
| Liên quan cả hai (TC-LQ01…LQ03) | 3 | 3 | 0 | 0 | 0 |

## 4. Danh sách lỗi

| Mã lỗi | Tiêu đề | Test case | Phân loại (triển khai / đặc tả) | Mức độ | Tình trạng | Sửa ở phiên bản | Kết quả kiểm tra lại |
|---|---|---|---|---|---|---|---|
| — | — | — | — | — | — | — | — |

**Không phát hiện lỗi trong phạm vi đã kiểm tra** (24/24 ca Đạt trên phiên bản 1.1.0). Phần chưa đủ bằng chứng: xem mục 6.

## 5. Kiểm tra lại sau sửa lỗi

| Mã lỗi | Ca chạy lại | Ca có thể bị ảnh hưởng được chạy lại | Phiên bản mới | Kết quả |
|---|---|---|---|---|
| — | — | — | — | — |

Không có lỗi cần sửa nên chưa có lần chạy 2.

## 6. Giới hạn của kết luận

- **TC-D09 (đồng thời):** chỉ kiểm tra 2 yêu cầu song song bằng script; không kiểm tra tải cao hơn (NFR-02 ngoài phạm vi).
- **Thông báo (FR-04):** chỉ kiểm tra bản ghi thông báo, không kiểm tra việc gửi thật qua SMS/email.
- **OTP:** giả lập mã cố định; chưa kiểm tra OTP thật, hết hạn OTP, gửi lại OTP.
- **Bảo mật:** chưa kiểm tra gọi API trực tiếp bằng công cụ ngoài giao diện (ví dụ hủy lịch người khác khi biết mã lịch và SĐT).
- **Dữ liệu biên chưa có ca riêng:** họ tên dài hơn 100 ký tự, lý do khám dài hơn 500 ký tự, bác sĩ nghỉ một ca.
- Các ca đạt chỉ cho thấy app đáp ứng **đặc tả v1.0**; không tự chứng minh app đáp ứng đầy đủ nhu cầu thực tế của phòng khám (các giả định ASM-18…ASM-23 chưa được stakeholder xác nhận).
- **Cách thực thi:** cả 24 ca do kịch bản tự động (Playwright điều khiển Chrome) thực hiện theo các bước trong test case; kịch bản đọc chữ hiển thị trên app để đối chiếu với kết quả mong đợi và chụp ảnh từng điểm đối chiếu. Chưa có lần chạy tay độc lập bởi thành viên không viết app.
- Không có ca bị chặn hoặc chưa chạy.

## 7. Minh chứng

| Clip | Link (đã kiểm tra quyền truy cập) | Test case và mốc thời gian | Phiên bản app |
|---|---|---|---|
| `BT09_Nhom04_Clip1_TC-D01_v1.1.0.mp4` (02:22) | https://drive.google.com/file/d/1JxN_1YRIebXdRlBoCcXeaMTBb1fVF_CA/view?usp=sharing | TC-D01 @ 00:00 mở đầu · R0 @ 00:14 · B1 @ 00:30 · B4 đặt lịch @ 01:00 · B8 @ 01:58 · kết luận @ 02:12 | 1.1.0 |
| `BT09_Nhom04_Clip2_TC-H01_v1.1.0.mp4` (02:30) | https://drive.google.com/file/d/1aOx4gDpgszigcEsyFs0kmGvE06bXwrT4/view?usp=sharing | TC-H01 @ 00:00 mở đầu · R0 @ 00:14 · B1 @ 00:30 · B4 đồng ý hủy @ 01:08 · B8 @ 02:00 · kết luận @ 02:21 | 1.1.0 |
| `BT09_Nhom04_Clip3_TC-H03_v1.1.0.mp4` (01:44) | https://drive.google.com/file/d/1MPx7xVx-wd3YF1Jh3yXdxGTyZlhodAQL/view?usp=sharing | TC-H03 @ 00:00 mở đầu · R0 @ 00:14 · đặt đồng hồ 08:01 @ 00:22 · B1 bị từ chối @ 00:40 · B4 @ 01:23 · kết luận @ 01:34 | 1.1.0 |
| `BT09_Nhom04_Clip4_TC-LQ01_v1.1.0.mp4` (02:59) | https://drive.google.com/file/d/1q5_AKyhXh0WdMMaeYwvQV5lrAdn6oKRB/view?usp=sharing | TC-LQ01 @ 00:00 mở đầu · R0 @ 00:14 · B1 @ 00:29 · B3 hủy @ 01:15 · B5 đặt lại @ 01:50 · B7 @ 02:26 · kết luận @ 02:50 | 1.1.0 |
| Ảnh chụp 20 ca còn lại (60 ảnh + đầu ra `npm run dong-thoi`) | `3_TestCase/minh-chung/` (nộp kèm) | TC-D02…TC-D14, TC-H02, TC-H04…TC-H07, TC-LQ02, TC-LQ03; ảnh theo từng điểm đối chiếu trong `BT09_Nhom04_LanChay1_ChiTiet.md` | 1.1.0 |

Thư mục chứa cả 4 clip: https://drive.google.com/drive/folders/1DY_-dYMoEj-Cn5Xo4NFyQDs2iGaoeZ-e?usp=sharing. Đã kiểm tra ngày 11/11/2026: thư mục và cả 4 link clip mở được, phát được khi **chưa đăng nhập** tài khoản Google.

Mốc thời gian từng bước và từng điểm đối chiếu của clip: `5_Clip/BT09_Nhom04_MocThoiGian_Clip.md`.

## 8. Sử dụng agent

| Phần việc | Agent hỗ trợ | Nhóm kiểm tra đầu ra bằng cách |
|---|---|---|
| Đặc tả | Trích FR/SC từ Mini-SRS, đề xuất giả định cho câu hỏi mở | Nhóm chọn giá trị cho từng câu hỏi mở (24 giờ, 1 bệnh nhân/khung, SĐT + OTP…); đối chiếu từng mục với Mini-SRS v1.2 |
| Test case | Soạn test case từ đặc tả | Mỗi ca ghi Requirement ID, BR/FR làm căn cứ; kết quả mong đợi viết từ đặc tả v1.0 trước khi chạy và giữ nguyên khi chạy (không sửa cho khớp app); bảng liên kết yêu cầu (mục 5 TestCase) ghi phần chưa được kiểm tra |
| Mã nguồn app | Viết app Node.js + SQLite | Chạy toàn bộ 24 test case trên phiên bản 1.1.0 (24/24 Đạt); sau mỗi ca đối chiếu số bệnh nhân, lịch hẹn, thông báo và số chỗ từng khung ở trang Trạng thái dữ liệu |
| Test report | Tạo mẫu báo cáo, điền số liệu | Số liệu lấy từ bảng "Kết quả từng lần chạy" (TestCase mục 6); tổng 24 ca khớp từng dòng |
| Thực thi test case và clip | Viết kịch bản Playwright tự thao tác cả 24 ca: quay màn hình 4 ca TC-D01, TC-H01, TC-H03, TC-LQ01 (có con trỏ chuột, phụ đề từng bước) và chụp ảnh 20 ca còn lại; kịch bản đọc kết quả trên màn hình app và đối chiếu với kết quả mong đợi trong test case | Mỗi điểm đối chiếu có ảnh hoặc đoạn clip để xem lại; thẻ kết luận cuối mỗi clip liệt kê kết quả mong đợi và thực tế từng điểm; link clip đã kiểm tra mở được khi chưa đăng nhập. Chưa có lần chạy tay độc lập (mục 6) |
