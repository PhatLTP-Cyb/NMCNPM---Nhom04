# BT09 · Nhóm 04 · Mốc thời gian clip minh chứng

Tên clip và mốc thời gian dưới đây dùng để điền cột *Minh chứng* trong bảng **Kết quả từng lần chạy** (`3_TestCase`) và mục **7. Minh chứng** của test report (`4_TestReport`). Mỗi clip quay liên tục một test case, không cắt ghép.

| Clip | Ca theo mục 04 đề bài | Test case | Phiên bản app | Ngày quay | Thời lượng | Kết luận |
|---|---|---|---|---|---|---|
| [`BT09_Nhom04_Clip1_TC-D01_v1.1.0.mp4`](https://drive.google.com/file/d/1JxN_1YRIebXdRlBoCcXeaMTBb1fVF_CA/view?usp=sharing) | Thành công của chức năng 1 (Đặt lịch) | TC-D01 | 1.1.0 | 10/11/2026 | 02:22 | Đạt |
| [`BT09_Nhom04_Clip2_TC-H01_v1.1.0.mp4`](https://drive.google.com/file/d/1aOx4gDpgszigcEsyFs0kmGvE06bXwrT4/view?usp=sharing) | Thành công của chức năng 2 (Hủy lịch) | TC-H01 | 1.1.0 | 10/11/2026 | 02:30 | Đạt |
| [`BT09_Nhom04_Clip3_TC-H03_v1.1.0.mp4`](https://drive.google.com/file/d/1MPx7xVx-wd3YF1Jh3yXdxGTyZlhodAQL/view?usp=sharing) | Ngoại lệ / bị từ chối (BR-03) | TC-H03 | 1.1.0 | 10/11/2026 | 01:44 | Đạt |
| [`BT09_Nhom04_Clip4_TC-LQ01_v1.1.0.mp4`](https://drive.google.com/file/d/1q5_AKyhXh0WdMMaeYwvQV5lrAdn6oKRB/view?usp=sharing) | Liên quan cả hai chức năng | TC-LQ01 | 1.1.0 | 11/11/2026 | 02:59 | Đạt |

**Link Drive:** https://drive.google.com/drive/folders/1DY_-dYMoEj-Cn5Xo4NFyQDs2iGaoeZ-e?usp=sharing (đã kiểm tra 11/11/2026, xem được không cần đăng nhập). **Môi trường quay:** Windows 11 · Chrome 157 · Node v24.15.0 · http://localhost:3000. **Cách thực thi:** thao tác tự động bằng kịch bản Playwright (`5_Clip/kich-ban-quay`), con trỏ chuột được vẽ lên màn hình để thấy thao tác.

## BT09_Nhom04_Clip1_TC-D01_v1.1.0.mp4

| Mốc | Nội dung |
|---|---|
| 00:00 | **Mở đầu** · Mã test case, phiên bản app, kết quả mong đợi |
| 00:14 | **Tiền điều kiện R0** · Trạng thái dữ liệu → Reset dữ liệu mẫu → trình duyệt hỏi xác nhận → OK |
| 00:22 | **Trạng thái ban đầu** · Đối chiếu số liệu và bảng Lịch hẹn sau khi chuẩn bị dữ liệu |
| 00:30 | **Bước 1** · Đặt lịch khám: Da liễu, BS Đỗ Thanh Tâm, 19/11/2026 → Xem khung giờ |
| 00:42 | **Bước 2** · Quan sát khung 09:00 |
| 00:46 | **Bước 3** · Bấm khung 09:00, nhập SĐT 0912345678 → Gửi OTP → 123456 → Xác thực |
| 01:00 | **Bước 4** · Nhập Họ tên, Ngày sinh, Giới tính, Lý do → Đặt lịch |
| 01:22 | **Bước 5** · Danh sách lịch bác sĩ: BS Đỗ Thanh Tâm, 19/11/2026 → Xem danh sách |
| 01:38 | **Bước 6** · Nhật ký thông báo: lọc mã LH000005 |
| 01:50 | **Bước 7** · Trạng thái dữ liệu: xem số bệnh nhân, lịch hẹn, thông báo |
| 01:58 | **Bước 8** · Quay lại Đặt lịch khám, xem khung giờ BS Đỗ Thanh Tâm 19/11/2026 |
| 02:12 | **Kết luận** · Bảng đối chiếu và kết luận |

Đối chiếu kết quả (hiện trong clip và ở thẻ kết luận cuối clip):

| Mốc | Kết quả mong đợi | Thực tế quan sát | |
|---|---|---|---|
| 00:20 | báo đã reset, đồng hồ hệ thống 16/11/2026 08:00 | Đã reset dữ liệu mẫu. Đồng hồ về 16/11/2026 08:00. | ✔ |
| 00:24 | Bệnh nhân 3, Lịch hẹn 4, Thông báo 5 | Bệnh nhân 3, Lịch hẹn 4, Thông báo 5 | ✔ |
| 00:44 | khung 09:00 "Còn chỗ" | 09:00 Còn chỗ | ✔ |
| 00:58 | yêu cầu nhập thông tin bệnh nhân mới (không hiện "Bệnh nhân cũ") | hiện "Số điện thoại này chưa có hồ sơ. Nhập thông tin bệnh nhân", không có "Bệnh nhân cũ" | ✔ |
| 01:15 | đặt thành công LH000005, Đã xác nhận, BS Đỗ Thanh Tâm, Da liễu, Tại phòng khám, 19/11/2026 09:00 | Đặt lịch thành công. Mã lịch: LH000005, trạng thái Đã xác nhận. Bác sĩ Đỗ Thanh Tâm, Da liễu, Tại phòng khám, 19/11/2026 09:00, phòng P202. Bệnh nhân: | ✔ |
| 01:20 | phiếu hẹn ghi mã LH000005 | Đã đặt lịch – mã lịch LH000005 Bệnh nhân Phạm Thị Dung Bác sĩ Đỗ Thanh Tâm Chuyên khoa Da liễu Ngày 19/11/2026 Giờ 09:00–09:20 Phòng P202 Hình thức Tạ | ✔ |
| 01:35 | đúng 1 lịch: 09:00 · LH000005 · Phạm Thị Dung | 1 dòng: 09:00 LH000005 Phạm Thị Dung 0912345678 Tại phòng khám Nổi mẩn đỏ ở tay | ✔ |
| 01:47 | đúng 1 thông báo "Xác nhận đặt lịch" có LH000005, Đỗ Thanh Tâm, Da liễu, Tại phòng khám, 19/11/2026 09:00 | 1 thông báo: 6 16/11/2026 08:00 LH000005 Phạm Thị Dung Xác nhận đặt lịch SMS (giả lập) Đã gửi Phòng khám An Tâm: Lịch hẹn LH000005 đã được xác nhận. Bác sĩ: Đỗ … | ✔ |
| 01:56 | bệnh nhân 4, lịch hẹn 5, thông báo 6 | Bệnh nhân 4, Lịch hẹn 5, Thông báo 6 | ✔ |
| 02:10 | khung 09:00 "Hết chỗ" | 09:00 Hết chỗ | ✔ |

## BT09_Nhom04_Clip2_TC-H01_v1.1.0.mp4

| Mốc | Nội dung |
|---|---|
| 00:00 | **Mở đầu** · Mã test case, phiên bản app, kết quả mong đợi |
| 00:14 | **Tiền điều kiện R0** · Trạng thái dữ liệu → Reset dữ liệu mẫu → trình duyệt hỏi xác nhận → OK |
| 00:22 | **Trạng thái ban đầu** · Đối chiếu số liệu và bảng Lịch hẹn sau khi chuẩn bị dữ liệu |
| 00:30 | **Bước 1** · Danh sách lịch bác sĩ: BS Lê Minh Hoàng, 18/11/2026 |
| 00:45 | **Bước 2** · Lịch hẹn của tôi: SĐT 0901000001 → Gửi OTP → 123456 → Xem lịch hẹn |
| 01:00 | **Bước 3** · Bấm Hủy lịch ở LH000001, đọc hộp xác nhận |
| 01:08 | **Bước 4** · Bấm Đồng ý hủy |
| 01:17 | **Bước 5** · Danh sách lịch bác sĩ: BS Lê Minh Hoàng, 18/11/2026 |
| 01:32 | **Bước 6** · Đặt lịch khám: xem khung BS Lê Minh Hoàng 18/11/2026 |
| 01:47 | **Bước 7** · Nhật ký thông báo: lọc LH000001 |
| 02:00 | **Bước 8** · Trạng thái dữ liệu: khung BS Lê Minh Hoàng 18/11/2026 và số thông báo |
| 02:21 | **Kết luận** · Bảng đối chiếu và kết luận |

Đối chiếu kết quả (hiện trong clip và ở thẻ kết luận cuối clip):

| Mốc | Kết quả mong đợi | Thực tế quan sát | |
|---|---|---|---|
| 00:20 | báo đã reset, đồng hồ hệ thống 16/11/2026 08:00 | Đã reset dữ liệu mẫu. Đồng hồ về 16/11/2026 08:00. | ✔ |
| 00:24 | Bệnh nhân 3, Lịch hẹn 4, Thông báo 5 | Bệnh nhân 3, Lịch hẹn 4, Thông báo 5 | ✔ |
| 00:28 | LH000001 "Đã xác nhận", BS Lê Minh Hoàng, 18/11/2026 08:00 | LH000001 Nguyễn Văn An 0901000001 BS01 Lê Minh Hoàng 18/11/2026 08:00 Đã xác nhận 10/11/2026 09:00 10/11/2026 09:00 | ✔ |
| 00:43 | có LH000001 lúc 08:00 | 08:00 LH000001 Nguyễn Văn An 0901000001 Tại phòng khám | ✔ |
| 00:58 | LH000001 "Đã xác nhận" kèm nút Hủy lịch | LH000001 Lê Minh Hoàng Nội tổng quát 18/11/2026 08:00 Tại phòng khám Đã xác nhận Hủy lịch | ✔ |
| 01:05 | hộp xác nhận ghi LH000001, BS Lê Minh Hoàng, 18/11/2026 08:00 | Xác nhận hủy lịch Bạn có chắc muốn hủy lịch LH000001 – BS Lê Minh Hoàng (Nội tổng quát) – 18/11/2026 08:00? Chỉ được hủy lịch trước giờ khám ít nhất 2 | ✔ |
| 01:12 | báo hủy thành công LH000001 | Đã hủy lịch LH000001 (Lê Minh Hoàng – 18/11/2026 08:00). Trạng thái: Bệnh nhân hủy | ✔ |
| 01:15 | LH000001 "Bệnh nhân hủy", không còn nút Hủy lịch | LH000001 Lê Minh Hoàng Nội tổng quát 18/11/2026 08:00 Tại phòng khám Bệnh nhân hủy; số nút trên dòng: 0 | ✔ |
| 01:30 | không còn LH000001 (0 lịch) | BS Lê Minh Hoàng (Nội tổng quát) – ngày 18/11/2026 – Số lịch: 0 Giờ Mã lịch Bệnh nhân Số điện thoại Hình thức Lý do khám Không có lịch nào | ✔ |
| 01:45 | khung 08:00 "Còn chỗ" | 08:00 Còn chỗ | ✔ |
| 01:57 | 2 thông báo: "Xác nhận đặt lịch" và 1 "Hủy lịch bởi bệnh nhân" có LH000001, Lê Minh Hoàng, Nội tổng quát, 18/11/2026 08:00 | 2 thông báo: 6 16/11/2026 08:00 LH000001 Nguyễn Văn An Hủy lịch bởi bệnh nhân SMS (giả lập) Đã gửi Phòng khám An Tâm: Lịch hẹn LH0000 / 1 10/11/2026 09:00 LH000… | ✔ |
| 02:06 | thông báo 6 | Thông báo 6 | ✔ |
| 02:18 | khung 08:00: số chỗ đã đặt 0, số lịch hiệu lực 0 | đã đặt 0, hiệu lực 0, giới hạn 1, Khớp | ✔ |

## BT09_Nhom04_Clip3_TC-H03_v1.1.0.mp4

| Mốc | Nội dung |
|---|---|
| 00:00 | **Mở đầu** · Mã test case, phiên bản app, kết quả mong đợi |
| 00:14 | **Tiền điều kiện R0** · Trạng thái dữ liệu → Reset dữ liệu mẫu → trình duyệt hỏi xác nhận → OK |
| 00:22 | **Tiền điều kiện** · Đặt đồng hồ hệ thống 16/11/2026 08:01 → Đặt đồng hồ |
| 00:32 | **Trạng thái ban đầu** · Đối chiếu số liệu và bảng Lịch hẹn sau khi chuẩn bị dữ liệu |
| 00:40 | **Bước 1** · Lịch hẹn của tôi: SĐT 0901000002 → Xem lịch hẹn → Hủy lịch LH000002 → Đồng ý hủy |
| 01:03 | **Bước 2** · Xem lại danh sách lịch của bệnh nhân |
| 01:07 | **Bước 3** · Danh sách lịch bác sĩ: BS Lê Minh Hoàng, 17/11/2026 |
| 01:23 | **Bước 4** · Nhật ký thông báo: lọc LH000002 |
| 01:34 | **Kết luận** · Bảng đối chiếu và kết luận |

Đối chiếu kết quả (hiện trong clip và ở thẻ kết luận cuối clip):

| Mốc | Kết quả mong đợi | Thực tế quan sát | |
|---|---|---|---|
| 00:20 | báo đã reset, đồng hồ hệ thống 16/11/2026 08:00 | Đã reset dữ liệu mẫu. Đồng hồ về 16/11/2026 08:00. | ✔ |
| 00:30 | đồng hồ hệ thống 16/11/2026 08:01 | Đã đặt đồng hồ hệ thống: 16/11/2026 08:01 | ✔ |
| 00:34 | Bệnh nhân 3, Lịch hẹn 4, Thông báo 5 | Bệnh nhân 3, Lịch hẹn 4, Thông báo 5 | ✔ |
| 00:38 | LH000002 "Đã xác nhận", Trần Thị Bình, 17/11/2026 08:00 | LH000002 Trần Thị Bình 0901000002 BS01 Lê Minh Hoàng 17/11/2026 08:00 Đã xác nhận 10/11/2026 09:00 10/11/2026 09:00 | ✔ |
| 01:00 | báo "Chỉ được hủy lịch trước giờ khám ít nhất 24 giờ" | Chỉ được hủy lịch trước giờ khám ít nhất 24 giờ | ✔ |
| 01:05 | LH000002 vẫn "Đã xác nhận" | LH000002 Lê Minh Hoàng Nội tổng quát 17/11/2026 08:00 Tại phòng khám Đã xác nhận Hủy lịch | ✔ |
| 01:20 | vẫn có LH000002 lúc 08:00 | BS Lê Minh Hoàng (Nội tổng quát) – ngày 17/11/2026 – Số lịch: 1 Giờ Mã lịch Bệnh nhân Số điện thoại Hình thức Lý do khám 08:00 LH000002 Trần Thị Bình  | ✔ |
| 01:31 | chỉ 1 thông báo "Xác nhận đặt lịch", không có thông báo hủy | 1 thông báo: 2 10/11/2026 09:00 LH000002 Trần Thị Bình Xác nhận đặt lịch SMS (giả lập) Đã gửi Phòng khám An Tâm: Lịch hẹn LH000002 đã | ✔ |

## BT09_Nhom04_Clip4_TC-LQ01_v1.1.0.mp4

| Mốc | Nội dung |
|---|---|
| 00:00 | **Mở đầu** · Mã test case, phiên bản app, kết quả mong đợi |
| 00:14 | **Tiền điều kiện R0** · Trạng thái dữ liệu → Reset dữ liệu mẫu → trình duyệt hỏi xác nhận → OK |
| 00:22 | **Trạng thái ban đầu** · Đối chiếu số liệu và bảng Lịch hẹn sau khi chuẩn bị dữ liệu |
| 00:29 | **Bước 1** · P1 (bệnh nhân mới) đặt khung BS Đỗ Thanh Tâm 20/11/2026 14:00 |
| 01:07 | **Bước 2** · Vai P2: bấm Xem khung giờ BS Đỗ Thanh Tâm 20/11/2026 |
| 01:15 | **Bước 3** · P1 vào Lịch hẹn của tôi: hủy LH000005 → Đồng ý hủy |
| 01:34 | **Bước 4** · Xem lại khung giờ BS Đỗ Thanh Tâm 20/11/2026 |
| 01:50 | **Bước 5** · P2 (Trần Thị Bình, 0901000002) đặt khung 14:00 |
| 02:10 | **Bước 6** · Danh sách lịch bác sĩ: BS Đỗ Thanh Tâm, 20/11/2026 |
| 02:26 | **Bước 7** · Trạng thái dữ liệu: khung BS Đỗ Thanh Tâm 20/11/2026, bảng Lịch hẹn, số thông báo |
| 02:50 | **Kết luận** · Bảng đối chiếu và kết luận |

Đối chiếu kết quả (hiện trong clip và ở thẻ kết luận cuối clip):

| Mốc | Kết quả mong đợi | Thực tế quan sát | |
|---|---|---|---|
| 00:20 | báo đã reset, đồng hồ hệ thống 16/11/2026 08:00 | Đã reset dữ liệu mẫu. Đồng hồ về 16/11/2026 08:00. | ✔ |
| 00:23 | Bệnh nhân 3, Lịch hẹn 4, Thông báo 5 | Bệnh nhân 3, Lịch hẹn 4, Thông báo 5 | ✔ |
| 00:42 | trước khi đặt: khung 14:00 "Còn chỗ" | 14:00 Còn chỗ | ✔ |
| 01:04 | P1 đặt thành công LH000005 | Đặt lịch thành công. Mã lịch: LH000005, trạng thái Đã xác nhận. Bác sĩ Đỗ Thanh Tâm, Da liễu, Tại phòng khám, 20/11/2026 14:00, phòng P202. Bệnh nhân: | ✔ |
| 01:12 | khung 14:00 "Hết chỗ", không chọn được | 14:00 Hết chỗ (nút bị vô hiệu) | ✔ |
| 01:32 | LH000005 "Bệnh nhân hủy" | LH000005 Đỗ Thanh Tâm Da liễu 20/11/2026 14:00 Tại phòng khám Bệnh nhân hủy | ✔ |
| 01:47 | khung 14:00 "Còn chỗ" | 14:00 Còn chỗ | ✔ |
| 02:02 | nhận ra bệnh nhân cũ Trần Thị Bình | Bệnh nhân cũ: Trần Thị Bình, sinh 20/08/1985, Nữ | ✔ |
| 02:07 | P2 đặt thành công LH000006 | Đặt lịch thành công. Mã lịch: LH000006, trạng thái Đã xác nhận. Bác sĩ Đỗ Thanh Tâm, Da liễu, Tại phòng khám, 20/11/2026 14:00, phòng P202. Bệnh nhân: | ✔ |
| 02:23 | đúng 1 lịch: 14:00 · LH000006 · Trần Thị Bình | 1 dòng: 14:00 LH000006 Trần Thị Bình 0901000002 Tại phòng khám  | ✔ |
| 02:31 | lịch hẹn 6, thông báo 8 (5 + đặt P1 + hủy P1 + đặt P2) | Lịch hẹn 6, Thông báo 8 | ✔ |
| 02:43 | khung 14:00: đã đặt 1 = hiệu lực 1, không vượt giới hạn 1 | giới hạn 1, đã đặt 1, hiệu lực 1, Khớp | ✔ |
| 02:46 | LH000005 "Bệnh nhân hủy" | LH000005 Ngô Minh Khoa 0933000001 BS04 Đỗ Thanh Tâm 20/11/2026 14:00 Bệnh nhân hủy 16/11/2026 08:00 16/11/2026 08:00 | ✔ |
| 02:48 | LH000006 "Đã xác nhận" | LH000006 Trần Thị Bình 0901000002 BS04 Đỗ Thanh Tâm 20/11/2026 14:00 Đã xác nhận 16/11/2026 08:00 16/11/2026 08:00 | ✔ |

## Các dòng tương ứng trong bảng "Kết quả từng lần chạy"

| Test case | Lần | Phiên bản app | Môi trường | Người thực hiện | Ngày | Kết quả thực tế | Trạng thái | Mã lỗi | Minh chứng (clip @ mốc / ảnh) |
|---|---|---|---|---|---|---|---|---|---|
| TC-D01 | 1 | 1.1.0 | Windows 11, Chrome 157, Node v24.15.0 | Kịch bản tự động (Playwright) | 10/11/2026 | Khớp 10/10 điểm đối chiếu | Đạt | | [`BT09_Nhom04_Clip1_TC-D01_v1.1.0.mp4`](https://drive.google.com/file/d/1JxN_1YRIebXdRlBoCcXeaMTBb1fVF_CA/view?usp=sharing) @ 00:30–02:22 |
| TC-H01 | 1 | 1.1.0 | Windows 11, Chrome 157, Node v24.15.0 | Kịch bản tự động (Playwright) | 10/11/2026 | Khớp 13/13 điểm đối chiếu | Đạt | | [`BT09_Nhom04_Clip2_TC-H01_v1.1.0.mp4`](https://drive.google.com/file/d/1aOx4gDpgszigcEsyFs0kmGvE06bXwrT4/view?usp=sharing) @ 00:30–02:30 |
| TC-H03 | 1 | 1.1.0 | Windows 11, Chrome 157, Node v24.15.0 | Kịch bản tự động (Playwright) | 10/11/2026 | Khớp 8/8 điểm đối chiếu | Đạt | | [`BT09_Nhom04_Clip3_TC-H03_v1.1.0.mp4`](https://drive.google.com/file/d/1MPx7xVx-wd3YF1Jh3yXdxGTyZlhodAQL/view?usp=sharing) @ 00:40–01:44 |
| TC-LQ01 | 1 | 1.1.0 | Windows 11, Chrome 157, Node v24.15.0 | Kịch bản tự động (Playwright) | 11/11/2026 | Khớp 14/14 điểm đối chiếu | Đạt | | [`BT09_Nhom04_Clip4_TC-LQ01_v1.1.0.mp4`](https://drive.google.com/file/d/1q5_AKyhXh0WdMMaeYwvQV5lrAdn6oKRB/view?usp=sharing) @ 00:29–02:59 |
