# BT09 · Nhóm 04 · Chi tiết lần chạy 1 (20 ca không quay clip)

Phiên bản app 1.1.0 · Windows 11 · Chrome 157 (headless) · Node v24.15.0 · ngày 11/11/2026 · thực thi bằng kịch bản tự động Playwright. Mỗi ca bắt đầu bằng R0 (Reset dữ liệu mẫu trên trang Trạng thái dữ liệu). Mỗi điểm đối chiếu có một ảnh chụp màn hình lúc đối chiếu. 4 ca TC-D01, TC-H01, TC-H03, TC-LQ01 có clip riêng, xem `5_Clip/BT09_Nhom04_MocThoiGian_Clip.md`.

| Test case | Điểm đối chiếu | Đạt |
|---|---|---|
| TC-D02 | 3 | 3/3 |
| TC-D03 | 6 | 6/6 |
| TC-D04 | 6 | 6/6 |
| TC-D05 | 3 | 3/3 |
| TC-D06 | 4 | 4/4 |
| TC-D07 | 3 | 3/3 |
| TC-D08 | 4 | 4/4 |
| TC-D09 | 3 | 3/3 |
| TC-D10 | 4 | 4/4 |
| TC-D11 | 2 | 2/2 |
| TC-D12 | 3 | 3/3 |
| TC-D13 | 2 | 2/2 |
| TC-D14 | 2 | 2/2 |
| TC-H02 | 2 | 2/2 |
| TC-H04 | 1 | 1/1 |
| TC-H05 | 2 | 2/2 |
| TC-H06 | 1 | 1/1 |
| TC-H07 | 2 | 2/2 |
| TC-LQ02 | 4 | 4/4 |
| TC-LQ03 | 3 | 3/3 |

## TC-D02 · Đạt

| Bước | Kết quả mong đợi | Thực tế quan sát | | Ảnh |
|---|---|---|---|---|
| B2 | hiện "Bệnh nhân cũ" Lê Văn Cường, 03/01/1978, Nam; không có ô nhập Họ tên, Ngày sinh, Giới tính | Bệnh nhân cũ: Lê Văn Cường, sinh 03/01/1978, Nam; ô nhập bệnh nhân mới: không | ✔ | `TC-D02_01.jpg` |
| B3 | đặt thành công, mã LH000005 | Đặt lịch thành công. Mã lịch: LH000005, trạng thái Đã xác nhận. Bác sĩ Vũ Ngọc Lan, Răng Hàm Mặt, Tại phòng khám, 21/11/2026 08:00, phòng P302. Bệnh nhân: Lê Văn Cường. | ✔ | `TC-D02_02.jpg` |
| B4 | số bệnh nhân vẫn 3; LH000005 thuộc BN03; BN03 có 2 lịch "Đã xác nhận" (LH000004, LH000005) | Bệnh nhân 3, Lịch hẹn 5, Thông báo 6; lịch của Lê Văn Cường: LH000004 Lê Văn Cường 0901000003 BS02 Phạm Thu Hà 20/11/2026 / LH000005 Lê Văn Cường 0901000003 BS06 Vũ Ngọc Lan 21/11/2026 | ✔ | `TC-D02_03.jpg` |

## TC-D03 · Đạt

| Bước | Kết quả mong đợi | Thực tế quan sát | | Ảnh |
|---|---|---|---|---|
| B1 | hệ thống yêu cầu thông tin bệnh nhân mới | hiện ô nhập Họ tên, Ngày sinh, Giới tính | ✔ | `TC-D03_01.jpg` |
| B2 | báo lỗi nêu đủ 3 trường Họ tên, Ngày sinh, Giới tính; không có mã lịch | Vui lòng kiểm tra: Họ tên là bắt buộc; Ngày sinh là bắt buộc; Giới tính là bắt buộc / lỗi trường: hoTen: Họ tên là bắt buộc; ngaySinh: Ngày sinh là bắt buộc; gioiTinh: Giới tính là bắt buộc | ✔ | `TC-D03_02.jpg` |
| B3 | báo lỗi chỉ nêu Giới tính | Vui lòng kiểm tra: Giới tính là bắt buộc / lỗi trường: gioiTinh: Giới tính là bắt buộc | ✔ | `TC-D03_03.jpg` |
| B4 | báo lỗi chỉ nêu Họ tên | Vui lòng kiểm tra: Họ tên là bắt buộc / lỗi trường: hoTen: Họ tên là bắt buộc | ✔ | `TC-D03_04.jpg` |
| B5 | bệnh nhân 3, lịch hẹn 4, thông báo 5 (không đổi) | Bệnh nhân 3, Lịch hẹn 4, Thông báo 5 | ✔ | `TC-D03_05.jpg` |
| B6 | đặt thành công LH000005; bệnh nhân 4 | Đặt lịch thành công. Mã lịch: LH000005, trạng thái Đã xác nhận. Bác sĩ Đỗ Thanh Tâm, Da li; Bệnh nhân 4, Lịch hẹn 5, Thông báo 6 | ✔ | `TC-D03_06.jpg` |

## TC-D04 · Đạt

| Bước | Kết quả mong đợi | Thực tế quan sát | | Ảnh |
|---|---|---|---|---|
| B1 | SĐT 090100000: báo "Số điện thoại phải gồm 10 chữ số và bắt đầu bằng 0"; không hiện mã OTP | Số điện thoại phải gồm 10 chữ số và bắt đầu bằng 0 | ✔ | `TC-D04_01.jpg` |
| B2 | SĐT 09010000ab: báo "Số điện thoại phải gồm 10 chữ số và bắt đầu bằng 0"; không hiện mã OTP | Số điện thoại phải gồm 10 chữ số và bắt đầu bằng 0 | ✔ | `TC-D04_02.jpg` |
| B3 | xác thực thành công, yêu cầu thông tin bệnh nhân mới | Xác thực thành công | ✔ | `TC-D04_03.jpg` |
| B4 | báo ngày sinh không được sau ngày hiện tại; không tạo lịch | Vui lòng kiểm tra: Ngày sinh không được sau ngày hiện tại / lỗi trường: ngaySinh: Ngày sinh không được sau ngày hiện tại | ✔ | `TC-D04_04.jpg` |
| B5 | báo họ tên phải từ 2 đến 100 ký tự; không tạo lịch | Vui lòng kiểm tra: Họ tên phải từ 2 đến 100 ký tự / lỗi trường: hoTen: Họ tên phải từ 2 đến 100 ký tự | ✔ | `TC-D04_05.jpg` |
| B6 | bệnh nhân 3, lịch hẹn 4, thông báo 5 | Bệnh nhân 3, Lịch hẹn 4, Thông báo 5 | ✔ | `TC-D04_06.jpg` |

## TC-D05 · Đạt

| Bước | Kết quả mong đợi | Thực tế quan sát | | Ảnh |
|---|---|---|---|---|
| B1 | báo "Mã OTP không đúng" | Mã OTP không đúng | ✔ | `TC-D05_01.jpg` |
| B2 | không hiện "Bệnh nhân cũ", không đặt được lịch | "Bệnh nhân cũ": không hiện; nút Đặt lịch: không hiện | ✔ | `TC-D05_02.jpg` |
| B3 | lịch hẹn 4 | Bệnh nhân 3, Lịch hẹn 4, Thông báo 5 | ✔ | `TC-D05_03.jpg` |

## TC-D06 · Đạt

| Bước | Kết quả mong đợi | Thực tế quan sát | | Ảnh |
|---|---|---|---|---|
| B1 | BS01 18/11: 12 khung; 08:00 "Hết chỗ"; 11 khung còn lại "Còn chỗ" | 12 khung (1 "Hết chỗ", 11 "Còn chỗ"); 08:00 Hết chỗ | ✔ | `TC-D06_01.jpg` |
| B2 | BS01 17/11: 08:00 "Hết chỗ"; 11 khung còn lại "Còn chỗ" | 12 khung (1 "Hết chỗ", 11 "Còn chỗ"); 08:00 Hết chỗ | ✔ | `TC-D06_02.jpg` |
| B3 | BS01 16/11: cả 12 khung "Ngoài thời hạn đặt", không bấm chọn được | 12 khung (12 "Ngoài thời hạn đặt"); bị vô hiệu: 12/12 | ✔ | `TC-D06_03.jpg` |
| B4 | BS03 19/11: 09:00 "Còn chỗ" (LH000003 đã hủy không chiếm chỗ); cả 12 khung "Còn chỗ" | 12 khung (12 "Còn chỗ"); 09:00 Còn chỗ | ✔ | `TC-D06_04.jpg` |

## TC-D07 · Đạt

| Bước | Kết quả mong đợi | Thực tế quan sát | | Ảnh |
|---|---|---|---|---|
| B1 | BS05 18/11: báo "Bác sĩ không làm việc vào ngày này"; không có khung nào chọn được | Bác sĩ không làm việc vào ngày này Chọn ngày khác hoặc bác sĩ khác cùng chuyên khoa. | ✔ | `TC-D07_01.jpg` |
| B2 | BS05 19/11 (đối chứng): 12 khung "Còn chỗ" | 12 khung (12 "Còn chỗ") | ✔ | `TC-D07_02.jpg` |
| B3 | BS01 22/11 (Chủ nhật): báo "Bác sĩ không làm việc vào ngày này" | Bác sĩ không làm việc vào ngày này Chọn ngày khác hoặc bác sĩ khác cùng chuyên khoa. | ✔ | `TC-D07_03.jpg` |

## TC-D08 · Đạt

| Bước | Kết quả mong đợi | Thực tế quan sát | | Ảnh |
|---|---|---|---|---|
| B3 | tab 1 đặt thành công LH000005 | Đặt lịch thành công. Mã lịch: LH000005, trạng thái Đã xác nhận. Bác sĩ Phạm Thu Hà, Nội tổng quát, Tại phòng khám, 19/11/2026 08:00, phòng P102. Bệnh nhân: Nguyễn Văn An. | ✔ | `TC-D08_01.jpg` |
| B4 | tab 2 báo "Khung giờ đã hết chỗ"; danh sách khung tải lại, 08:00 "Hết chỗ"; không có mã lịch | Khung giờ đã hết chỗ, vui lòng chọn khung khác; khung 08:00: Hết chỗ | ✔ | `TC-D08_02.jpg` |
| B5 | đúng 1 lịch: 08:00 · LH000005 · Nguyễn Văn An | BS Phạm Thu Hà (Nội tổng quát) – ngày 19/11/2026 – Số lịch: 1 / 08:00 LH000005 Nguyễn Văn An 0901000001 Tại phòng khám | ✔ | `TC-D08_03.jpg` |
| B6 | lịch hẹn 5, thông báo 6 | Bệnh nhân 3, Lịch hẹn 5, Thông báo 6 | ✔ | `TC-D08_04.jpg` |

## TC-D09 · Đạt

| Bước | Kết quả mong đợi | Thực tế quan sát | | Ảnh |
|---|---|---|---|---|
| B2 | đúng 1 yêu cầu thành công (có mã lịch), 1 yêu cầu báo hết chỗ | 0977000001: THÀNH CÔNG – mã lịch LH000005 / 0977000002: TỪ CHỐI – Khung giờ đã hết chỗ, vui lòng chọn khung khác (đầu ra lưu ở TC-D09_npm-run-dong-thoi.txt) | ✔ | `TC-D09_01.jpg` |
| B3 | khung 09:00: số chỗ đã đặt 1, số lịch hiệu lực 1, giới hạn 1 | 09:00: giới hạn 1, đã đặt 1, hiệu lực 1, Khớp | ✔ | `TC-D09_02.jpg` |
| B4 | đúng 1 lịch lúc 09:00 | BS Vũ Ngọc Lan (Răng Hàm Mặt) – ngày 20/11/2026 – Số lịch: 1 / 09:00 LH000005 Khách Đồng Thời Một 0977000001 Tại phòng khám | ✔ | `TC-D09_03.jpg` |

Đầu ra `npm run dong-thoi`: `TC-D09_npm-run-dong-thoi.txt`.

## TC-D10 · Đạt

| Bước | Kết quả mong đợi | Thực tế quan sát | | Ảnh |
|---|---|---|---|---|
| B1-2 | tab A: khung 08:00 "Còn chỗ" trước khi đổi giờ; tab B: đồng hồ 16/11/2026 08:01 | khung 08:00 ban đầu: Còn chỗ; Đã đặt đồng hồ hệ thống: 16/11/2026 08:01 | ✔ | `TC-D10_01.jpg` |
| B3 | báo "Chỉ nhận đặt lịch trước ít nhất 24 giờ và không quá 14 ngày"; không có mã lịch | Chỉ nhận đặt lịch trước ít nhất 24 giờ và không quá 14 ngày | ✔ | `TC-D10_02.jpg` |
| B4 | 08:00 "Ngoài thời hạn đặt"; 08:20 "Còn chỗ" | 08:00 Ngoài thời hạn đặt; 08:20 Còn chỗ | ✔ | `TC-D10_03.jpg` |
| Sau B4 | số lịch hẹn vẫn 4 | Bệnh nhân 3, Lịch hẹn 4, Thông báo 5 | ✔ | `TC-D10_04.jpg` |

## TC-D11 · Đạt

| Bước | Kết quả mong đợi | Thực tế quan sát | | Ảnh |
|---|---|---|---|---|
| B1 | BS02 17/11: 08:00 "Còn chỗ" | 08:00 Còn chỗ | ✔ | `TC-D11_01.jpg` |
| B2 | đặt thành công LH000005, 17/11/2026 08:00 | Đặt lịch thành công. Mã lịch: LH000005, trạng thái Đã xác nhận. Bác sĩ Phạm Thu Hà, Nội tổng quát, Tại phòng khám, 17/11/2026 08:00, phòng P102. Bệnh nhân: Nguyễn Văn An. | ✔ | `TC-D11_02.jpg` |

## TC-D12 · Đạt

| Bước | Kết quả mong đợi | Thực tế quan sát | | Ảnh |
|---|---|---|---|---|
| B1 | BS02 30/11: 08:00 "Còn chỗ"; 08:20 đến 15:40 (11 khung) "Ngoài thời hạn đặt" | 12 khung (1 "Còn chỗ", 11 "Ngoài thời hạn đặt"); 08:00 Còn chỗ | ✔ | `TC-D12_01.jpg` |
| B2 | BS02 01/12: cả 12 khung "Ngoài thời hạn đặt" | 12 khung (12 "Ngoài thời hạn đặt") | ✔ | `TC-D12_02.jpg` |
| B3 | đặt thành công LH000005, 30/11/2026 08:00 | Đặt lịch thành công. Mã lịch: LH000005, trạng thái Đã xác nhận. Bác sĩ Phạm Thu Hà, Nội tổng quát, Tại phòng khám, 30/11/2026 08:00, phòng P102. Bệnh nhân: Nguyễn Văn An. | ✔ | `TC-D12_03.jpg` |

## TC-D13 · Đạt

| Bước | Kết quả mong đợi | Thực tế quan sát | | Ảnh |
|---|---|---|---|---|
| B1 | báo "Bạn đã có lịch khác vào cùng thời điểm"; không có mã lịch | Bạn đã có lịch khác vào cùng thời điểm | ✔ | `TC-D13_01.jpg` |
| B2 | lịch hẹn 4, thông báo 5; khung BS02 18/11 08:00 vẫn "Còn chỗ" | Bệnh nhân 3, Lịch hẹn 4, Thông báo 5; 08:00 Còn chỗ | ✔ | `TC-D13_02.jpg` |

## TC-D14 · Đạt

| Bước | Kết quả mong đợi | Thực tế quan sát | | Ảnh |
|---|---|---|---|---|
| B1 | báo "Bạn đã có lịch với bác sĩ này trong ngày"; không tạo lịch | Bạn đã có lịch với bác sĩ này trong ngày; Bệnh nhân 3, Lịch hẹn 4, Thông báo 5 | ✔ | `TC-D14_01.jpg` |
| B2 | BS01 19/11 09:00 (đối chứng): đặt thành công LH000005 | Đặt lịch thành công. Mã lịch: LH000005, trạng thái Đã xác nhận. Bác sĩ Lê Minh Hoàng, Nội tổng quát, Tại phòng khám, 19/11/2026 09:00, phòng P101. Bệnh nhân: Nguyễn Văn An. | ✔ | `TC-D14_02.jpg` |

## TC-H02 · Đạt

| Bước | Kết quả mong đợi | Thực tế quan sát | | Ảnh |
|---|---|---|---|---|
| B1 | hộp xác nhận đóng, không có thông báo hủy thành công | hộp xác nhận: đã đóng; thông báo: không có | ✔ | `TC-H02_01.jpg` |
| B2 | LH000001 vẫn "Đã xác nhận" và còn nút Hủy lịch; thông báo 5 | LH000001 Lê Minh Hoàng Nội tổng quát 18/11/2026 08:00 Tại phòng khám Đã xác nhận Hủy lịch; Bệnh nhân 3, Lịch hẹn 4, Thông báo 5 | ✔ | `TC-H02_02.jpg` |

## TC-H04 · Đạt

| Bước | Kết quả mong đợi | Thực tế quan sát | | Ảnh |
|---|---|---|---|---|
| B1 | hủy thành công; LH000002 "Bệnh nhân hủy"; tổng thông báo 6 | Đã hủy lịch LH000002 (Lê Minh Hoàng – 17/11/2026 08:00). Trạng thái: Bệnh nhân hủy; Bệnh nhân 3, Lịch hẹn 4, Thông báo 6 | ✔ | `TC-H04_01.jpg` |

## TC-H05 · Đạt

| Bước | Kết quả mong đợi | Thực tế quan sát | | Ảnh |
|---|---|---|---|---|
| B1 | (Đã đặt đồng hồ hệ thống: 18/11/2026 09:00) báo "Chỉ được hủy lịch trước giờ khám ít nhất 24 giờ" | Chỉ được hủy lịch trước giờ khám ít nhất 24 giờ | ✔ | `TC-H05_01.jpg` |
| B2 | LH000001 vẫn "Đã xác nhận"; số thông báo vẫn 5 | LH000001 Lê Minh Hoàng Nội tổng quát 18/11/2026 08:00 Tại phòng khám Đã xác nhận Hủy lịch; Bệnh nhân 3, Lịch hẹn 4, Thông báo 5 | ✔ | `TC-H05_02.jpg` |

## TC-H06 · Đạt

| Bước | Kết quả mong đợi | Thực tế quan sát | | Ảnh |
|---|---|---|---|---|
| B1 | đúng 2 lịch: LH000002 "Đã xác nhận" có nút Hủy lịch; LH000003 "Bệnh nhân hủy" không có nút; không có LH000001, LH000004 | 2 lịch: LH000002 Lê Minh Hoàng Nội tổng quát 17/11/2026 08:00 Tại phòng khám Đã xác nhận Hủy lịch / LH000003 Nguyễn Quốc Bảo Nhi 19/11/2026 09:00 Tại phòng khám Bệnh nhân hủy; nút: LH000002 1, LH000003 0 | ✔ | `TC-H06_01.jpg` |

## TC-H07 · Đạt

| Bước | Kết quả mong đợi | Thực tế quan sát | | Ảnh |
|---|---|---|---|---|
| B1 | (a) 0901000001 + OTP 111111: báo "Mã OTP không đúng"; không hiện bảng lịch | Mã OTP không đúng; bảng lịch: không hiện | ✔ | `TC-H07_01.jpg` |
| B2 | (b) 0999999999 + OTP 123456: báo "Không có lịch hẹn nào" | Không có lịch hẹn nào; bảng lịch: không hiện | ✔ | `TC-H07_02.jpg` |

## TC-LQ02 · Đạt

| Bước | Kết quả mong đợi | Thực tế quan sát | | Ảnh |
|---|---|---|---|---|
| B1 | báo "Bạn đã có lịch với bác sĩ này trong ngày" | Bạn đã có lịch với bác sĩ này trong ngày | ✔ | `TC-LQ02_01.jpg` |
| B2 | LH000001 "Bệnh nhân hủy" | LH000001 Lê Minh Hoàng Nội tổng quát 18/11/2026 08:00 Tại phòng khám Bệnh nhân hủy | ✔ | `TC-LQ02_02.jpg` |
| B3 | đặt thành công LH000005 | Đặt lịch thành công. Mã lịch: LH000005, trạng thái Đã xác nhận. Bác sĩ Lê Minh Hoàng, Nội tổng quát, Tại phòng khám, 18/11/2026 09:00, phòng P101. Bệnh nhân: Nguyễn Văn An. | ✔ | `TC-LQ02_03.jpg` |
| B4 | đúng 1 lịch: 09:00 · LH000005 · Nguyễn Văn An; thông báo tổng 7 | BS Lê Minh Hoàng (Nội tổng quát) – ngày 18/11/2026 – Số lịch: 1 / 09:00 LH000005 Nguyễn Văn An 0901000001 Tại phòng khám; Bệnh nhân 3, Lịch hẹn 5, Thông báo 7 | ✔ | `TC-LQ02_04.jpg` |

## TC-LQ03 · Đạt

| Bước | Kết quả mong đợi | Thực tế quan sát | | Ảnh |
|---|---|---|---|---|
| B1 | đặt thành công LH000005 | Đặt lịch thành công. Mã lịch: LH000005, trạng thái Đã xác nhận. Bác sĩ Nguyễn Quốc Bảo, Nhi, Tại phòng khám, 18/11/2026 14:00, phòng P201. Bệnh nhân: Lê Văn Cường. | ✔ | `TC-LQ03_01.jpg` |
| B2-3 | (Đã đặt đồng hồ hệ thống: 17/11/2026 14:01) báo "Chỉ được hủy lịch trước giờ khám ít nhất 24 giờ"; LH000005 vẫn "Đã xác nhận" | Chỉ được hủy lịch trước giờ khám ít nhất 24 giờ; LH000005 Nguyễn Quốc Bảo Nhi 18/11/2026 14:00 Tại phòng khám Đã xác nhận Hủy lịch | ✔ | `TC-LQ03_02.jpg` |
| B4 | (Đã đặt đồng hồ hệ thống: 17/11/2026 14:00) hủy thành công; LH000005 "Bệnh nhân hủy" | Đã hủy lịch LH000005 (Nguyễn Quốc Bảo – 18/11/2026 14:00). Trạng thái: Bệnh nhân hủy; LH000005 Nguyễn Quốc Bảo Nhi 18/11/2026 14:00 Tại phòng khám Bệnh nhân hủy | ✔ | `TC-LQ03_03.jpg` |
