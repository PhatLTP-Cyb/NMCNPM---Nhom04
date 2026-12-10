# Phần đóng góp PA04 – Tài liệu Kiểm thử Hệ thống VeriCite

- **Thành viên phụ trách:** Tạ Quang Mạnh (TV3 – MSSV: `24120089`)
- **Mảng nghiệp vụ:** Báo cáo, xuất PDF, kiểm tra hàng loạt, báo lỗi kết quả, kiểm duyệt, hạn mức & thống kê (`U006`, `U007`, `U009`–`U015`)
- **Tài liệu căn cứ:** `Template#3-KiemThu-Compact.pdf`, `PA02_Nhom04_PhanTichYeuCau.md`, `VeriCite.md`, `phan-cong-nhom-PA03-PA04.md`

---

## Phần 1. Kế hoạch kiểm thử (Mục 2.7 và Mục 2.9)

### 2.7 Mức độ nghiêm trọng lỗi (Defect Severity)

Mọi lỗi phát hiện trong quá trình kiểm thử VeriCite được phân loại theo 4 mức độ nghiêm trọng để ưu tiên xử lý trước khi nghiệm thu:

| Mức độ | Tên mức | Định nghĩa chung | Ví dụ cụ thể trong hệ thống VeriCite | Yêu cầu xử lý |
|---|---|---|---|---|
| **S1** | **Nghiêm trọng (Critical / Blocker)** | Lỗi gây sập hệ thống, mất/rò rỉ dữ liệu người dùng, sai lệch tính toàn vẹn bảo mật hoặc phá vỡ quy tắc nghiệp vụ cốt lõi khiến chức năng chính không sử dụng được. | • Người dùng A xem hoặc xuất PDF được báo cáo của người dùng B (`NFR-05`).<br>• Gửi thông tin định danh cá nhân (email, họ tên) sang API LLM (`QĐ8`).<br>• Gán nhầm nhãn *Đã xác minh* cho nhận định Lớp 3 (`QĐ5`) hoặc ẩn mục *Mâu thuẫn với nguồn*/*Chưa xác minh được* trên báo cáo/PDF (`QĐ7`).<br>• Lỗi hệ thống LLM vẫn trừ hạn mức ngày của người dùng (`NFR-08`). | Bắt buộc sửa ngay lập tức; chặn phát hành/nghiệm thu. |
| **S2** | **Cao (Major / High)** | Chức năng chính hoạt động sai logic hoặc không đạt tiêu chí nghiệm thu, nhưng hệ thống vẫn chạy và có thể có cách khắc phục tạm thời. | • Xuất PDF bị lỗi font dấu tiếng Việt hoặc link nguồn trong PDF không bấm mở được (`FR-11`).<br>• Một tệp hỏng trong lô 30 tệp làm dừng toàn bộ 29 tệp còn lại (`FR-13`, `QĐ3`).<br>• Sinh viên gửi báo lỗi xong thì nhãn báo cáo gốc bị đổi ngay trước khi Moderator duyệt (`QĐ10`).<br>• Sai hạn mức mặc định 20 lượt/ngày hoặc tài khoản bị khóa vẫn đăng nhập được (`FR-16`, `GĐ-06`). | Phải sửa trong sprint hiện tại trước khi đóng kiểm thử. |
| **S3** | **Trung bình (Minor / Medium)** | Lỗi giao diện hoặc thông báo chưa chuẩn xác ở các tình huống phụ, không làm sai lệch kết quả kiểm chứng cốt lõi. | • Báo cáo trên màn hình `360 px` (`S11`) bị tràn ngang nhẹ hoặc nút bấm hơi sát nhau (`NFR-09`).<br>• Thông báo lỗi nhập liệu chưa chỉ rõ trường vi phạm hoặc thiếu mã lý do phụ.<br>• Cảnh báo đạt 80% ngân sách trên `S16` hiển thị màu chưa đủ nổi bật. | Lập lịch sửa ở lượt vá lỗi trước khi nộp sản phẩm cuối. |
| **S4** | **Thấp (Trivial / Low)** | Lỗi thẩm mỹ nhỏ, chính tả tiếng Việt hoặc cải tiến trải nghiệm không ảnh hưởng chức năng. | • Sai lỗi chính tả nhỏ ở nhãn gợi ý.<br>• Căn lề biểu tượng trên bảng thống kê lệch 1–2 px. | Ghi nhận và sửa nếu còn thời gian. |

---

### 2.9 Rủi ro kiểm thử và hướng xử lý (Testing Risks)

Dựa trên đặc thù kỹ thuật của VeriCite (tích hợp LLM, 3 CSDL học thuật ngoài, xử lý nền Celery) và bảng rủi ro `A.13` trong `VeriCite.md`:

| Mã rủi ro | Rủi ro kiểm thử | Tác động | Biện pháp giảm thiểu |
|---|---|---|---|
| **RT-01** | **Phụ thuộc dịch vụ bên thứ ba (LLM, CrossRef, Semantic Scholar, OpenAlex):** API ngoài có thể bị giới hạn tốc độ (`429`), quá thời gian chờ (`Timeout`) hoặc thay đổi dữ liệu trực tiếp khiến test lặp lại cho kết quả khác. | Không chạy được test tự động ổn định; khó tái lập `TC24`, `TC27`, `TC30`. | Dùng môi trường giả lập (mock/stub HTTP responses) cho các test chịu lỗi và test hồi quy nhanh; chỉ gọi API thật ở các lượt kiểm tra tích hợp cuối với bộ nhớ đệm Redis bật sẵn (`NFR-07`, `NFR-10`). |
| **RT-02** | **Vượt ngân sách token LLM khi chạy test hàng loạt (`TC27`, `TC28`):** Kiểm thử lô 30 tệp nhiều lần có thể tiêu tốn lượng lớn token LLM, vượt trần 10 USD (`NFR-10`). | Cạn ngân sách API trước khi hoàn tất kiểm thử. | Dùng tệp bài nộp mẫu dung lượng vừa phải cho kiểm thử chức năng; chỉ chạy đúng 1–2 lượt đầy đủ 30 tệp; bật cảnh báo 80% trên `S16` và đặt hard limit trên tài khoản LLM. |
| **RT-03** | **Dữ liệu trích dẫn bịa có thể vô tình trùng với bài báo mới công bố:** Một trích dẫn giả định là "bịa" dùng trong `TC30` nếu không được tra cứu kỹ có thể trùng tên một bài báo thật trên mạng. | Làm sai kết quả mong đợi khi kiểm tra Lớp 1 và quy trình duyệt vào *Kho trích dẫn ma*. | Tra cứu xác minh trước trích dẫn mẫu dùng cho `TC30` trên cả 3 nguồn CrossRef, Semantic Scholar và OpenAlex trước khi đưa vào dữ liệu test. |
| **RT-04** | **Chưa có bản dựng (build) hoàn chỉnh để thực thi kiểm thử:** Tài liệu kiểm thử được chuẩn bị song song hoặc trước khi hoàn tất cài đặt một số mô-đun. | Chưa thể điền `Actual Output` và `Result` thực tế; nguy cơ phải chạy dồn vào cuối kỳ. | Chuẩn bị sẵn toàn bộ dữ liệu test (tệp PDF/DOCX hợp lệ, tệp PDF hỏng cho `TC27`, mẫu trích dẫn bịa cho `TC30`), thiết lập trạng thái trung thực *"Chưa thực hiện"* kèm lý do theo quy tắc nhóm, và chạy nghiệm thu ngay khi có bản dựng. |

---

## Phần 2. Danh sách 10 Test Case phụ trách (Mục 2.1)

Dưới đây là 10 test case thuộc mảng phụ trách của Tạ Quang Mạnh (đã rà soát khớp với `U006`, `U007`, `U009`–`U015`, `FR-09`–`FR-17` và các giả định chốt `GĐ-02`, `GĐ-06`, `GĐ-08`, `GĐ-10`, `GĐ-11` của PA03):

| STT | Mã TC | Tên test case | Đối tượng test | Use Case / Yêu cầu liên quan | Ý nghĩa | Trạng thái thực thi |
|---|---|---|---|---|---|---|
| 1 | **TC22** | Hiển thị báo cáo kết quả đầy đủ 3 nhãn và đối chiếu nguồn | Màn hình `S06`, API lấy chi tiết báo cáo | `U006`, `FR-09`, `QĐ4`, `QĐ7`, `NFR-06`, `BM2` | Đảm bảo mỗi mục có đúng 1 nhãn, 1 mã lý do tiếng Việt, lớp kiểm chứng, tổng số đếm khớp chi tiết và không ẩn mục nào. | *Chưa thực hiện* (chưa có build) |
| 2 | **TC23** | Hiển thị báo cáo ở chế độ Học thuật nghiêm ngặt và giao diện 360 px | Màn hình `S18`, `S11` | `U006 (4a)`, `FR-10`, `QĐ6`, `QĐ7`, `NFR-09` | Đảm bảo ngưỡng câu trích nâng lên 95%, nhóm *Cần xử lý* đưa lên đầu, không ẩn mục nào và không vỡ khung ở chiều rộng `360 px`. | *Chưa thực hiện* (chưa có build) |
| 3 | **TC24** *(Đặc tả chi tiết)* | **Xuất báo cáo PDF và kiểm tra xác thực toàn vẹn PDF** | Màn hình `S08`, bộ sinh PDF (WeasyPrint `GĐ-12`) | `U007`, `FR-11`, `QĐ7`, `BM2`, `GĐ-02` | Đảm bảo tệp PDF xuất ra đủ 100% mục khớp màn hình ở cả 2 chế độ, đúng font tiếng Việt, mở được link nguồn và có mã lượt, mã băm, QR xác thực (`GĐ-02`). | *Chưa thực hiện* (chưa có build) |
| 4 | **TC27** *(Đặc tả chi tiết)* | **Kiểm tra hàng loạt tối đa 30 tệp và cô lập lỗi từng tệp** | Màn hình `S10`, hàng đợi Celery, kiểm tra hạn mức `GĐ-10` | `U009`, `FR-13`, `QĐ3`, `NFR-08`, `GĐ-10` | Đảm bảo chỉ Giảng viên dùng được; chặn > 30 tệp; 1 tệp hỏng không làm dừng 29 tệp còn lại; đóng/mở trình duyệt vẫn giữ tiến độ; mỗi tệp tính 1 lượt. | *Chưa thực hiện* (chưa có build) |
| 5 | **TC28** | Từ chối kiểm tra hàng loạt khi vượt 30 tệp hoặc không đủ hạn mức | Màn hình `S10`, API kiểm tra hàng loạt | `U009 (4a)`, `FR-13`, `QĐ3`, `GĐ-10` | Đảm bảo hệ thống từ chối khi chọn 31 tệp hoặc số lượt còn lại < số tệp trong lô, không gọi LLM và không trừ hạn mức. | *Chưa thực hiện* (chưa có build) |
| 6 | **TC29** | Gửi phiếu báo lỗi kết quả (kèm trường Đề xuất) và chặn báo lại lần hai | Màn hình `S07`, bảng `feedbacks` | `U010`, `FR-14`, `QĐ10`, `GĐ-08` | Đảm bảo lưu phiếu ở trạng thái *Chờ duyệt* kèm trường *Đề xuất* (`GĐ-08`), kết quả gốc không đổi, và không cho gửi trùng trên cùng mục. | *Chưa thực hiện* (chưa có build) |
| 7 | **TC30** *(Đặc tả chi tiết)* | **Duyệt báo lỗi xác nhận trích dẫn bịa và cập nhật Kho trích dẫn ma** | Màn hình `S12`, `S13`, `Kho trích dẫn ma` | `U010`, `U011`, `FR-14`, `FR-15`, `QĐ10`, `GĐ-11` | Đảm bảo khóa phiếu 30 phút khi Moderator mở (`GĐ-11`), chấp nhận thêm vào Kho ma có Audit log, và lượt kiểm tra sau nhận diện ngay từ Kho ma không gọi API ngoài. | *Chưa thực hiện* (chưa có build) |
| 8 | **TC31** | Từ chối báo lỗi và quản lý Kho trích dẫn ma / Danh sách trích dẫn thật | Màn hình `S12`, `S13` | `U011 (5a, 5b, 5c)`, `U012`, `FR-15`, `QĐ10` | Đảm bảo từ chối bắt buộc có lý do, xác nhận trích dẫn thật bắt buộc có bằng chứng, và mọi thao tác sửa/gỡ đều ghi Audit log. | *Chưa thực hiện* (chưa có build) |
| 9 | **TC32** | Quản lý người dùng, phân vai và cấu hình hạn mức mặc định theo vai | Màn hình `S14`, `S15` | `U013`, `U014`, `FR-16`, `GĐ-06` | Đảm bảo khóa tài khoản hủy ngay phiên JWT, hạn mức mặc định 20 lượt/ngày (GV, Moderator, Admin) và 10 lượt/ngày (SV), thay đổi hạn mức có hiệu lực ngay. | *Chưa thực hiện* (chưa có build) |
| 10 | **TC33** | Thống kê lượt kiểm tra, token LLM và cảnh báo vượt 80% ngân sách | Màn hình `S16` | `U015`, `FR-17`, `NFR-10` | Đảm bảo số lượt, token, chi phí trên Dashboard khớp nhật ký gọi API và hiển thị cảnh báo đỏ nổi bật khi chi phí đạt ≥ 80% ngân sách trần. | *Chưa thực hiện* (chưa có build) |

> **Lưu ý đồng bộ API PA03 – PA04:** Trong bản đầu PA04, một số test case cũ dùng `/api/reports/{id}`. Khi ghép vào PA04 bản chốt, cần đối chiếu thống nhất theo tên endpoint mà Khang chốt ở Mục 3.4 của PA03 (ví dụ `GET /checks/{id}` hoặc `/api/reports/{id}/pdf`).

---

## Phần 3. Đặc tả chi tiết 3 Test Case bắt buộc (Mục 2.2)

### 2.2.x Test case TC24 – Xuất báo cáo PDF và kiểm tra xác thực toàn vẹn PDF

| Mục | Nội dung |
|---|---|
| **Test case** | **TC24 – Xuất báo cáo PDF và kiểm tra xác thực toàn vẹn PDF** |
| **Related Use case** | `U007` (Xuất báo cáo PDF), `U006` (Xem báo cáo kết quả); `FR-10`, `FR-11`, `QĐ7`, `GĐ-02`, `GĐ-12` |
| **Context** | Người dùng đã đăng nhập với vai trò Sinh viên; có sẵn một lượt kiểm tra hoàn tất (ví dụ lượt `VC-2026-00042` gồm 8 mục: 3 *Đã xác minh*, 2 *Chưa xác minh được*, 3 *Mâu thuẫn với nguồn*, trong đó có 1 câu trích đạt độ tương đồng 92% với tài liệu nguồn). Kiểm thử trên cả hai chế độ *Thông thường* và *Học thuật nghiêm ngặt*. |
| **Input Data** | • Tài khoản Sinh viên hợp lệ.<br>• Lượt kiểm tra ở chế độ *Thông thường* (ngưỡng 90%) và bản kiểm tra lại cùng văn bản ở chế độ *Học thuật nghiêm ngặt* (ngưỡng 95%).<br>• Thao tác bấm nút **"Xuất PDF"** trên màn hình `S06` và `S18`. |
| **Expected Output** | • **PDF 1 (*Thông thường*):** Tải được tệp `.pdf` hợp lệ; hiển thị đúng dấu tiếng Việt (font `Be Vietnam Pro`); có đủ phần Header (`Check ID`, thời điểm, tên tài khoản, chế độ `Thông thường`), khối xác thực `GĐ-02` (mã lượt, mã băm SHA-256 rút gọn, mã QR xác thực), khối tóm tắt (tổng = 8) và đủ **8 mục** (không ẩn mục *Chưa xác minh được* hay *Mâu thuẫn với nguồn*); câu trích 92% mang nhãn *Đã xác minh*; các liên kết URL/DOI trong PDF bấm mở được.<br>• **PDF 2 (*Học thuật nghiêm ngặt*):** Ghi rõ chế độ `Học thuật nghiêm ngặt`; tổng số mục vẫn là **8** (không ẩn mục nào theo `QĐ7`); câu trích 92% chuyển sang nhãn *Mâu thuẫn với nguồn*; toàn bộ mục khác *Đã xác minh* được đưa lên đầu mục *"Danh sách cần xử lý khẩn cấp"*. |
| **Test steps** | 1. Đăng nhập bằng tài khoản Sinh viên, mở báo cáo lượt kiểm tra ở chế độ *Thông thường* (`S06`).<br>2. Nhấp nút **"Xuất PDF"** để mở màn hình xem trước `S08`, kiểm tra hiển thị thông tin chung và khối xác thực (`Check ID`, mã băm, mã QR).<br>3. Nhấp **"Tải tệp PDF"** và mở tệp tải về bằng trình đọc PDF.<br>4. Kiểm tra font chữ tiếng Việt, tổng số mục, từng nhãn, mã lý do và nhấp thử 1 liên kết URL/DOI trong PDF.<br>5. Quét/kiểm tra đường dẫn trong mã QR xác thực.<br>6. Thực hiện lại bước 1–4 với lượt kiểm tra cùng văn bản ở chế độ *Học thuật nghiêm ngặt* (`S18`). |
| **Actual Output** | *Chưa thực hiện — Chưa có bản dựng (build) ứng dụng VeriCite chạy được trong môi trường kiểm thử.* |
| **Result** | **Chưa thực hiện** |

---

### 2.2.y Test case TC27 – Kiểm tra hàng loạt tối đa 30 tệp và cô lập lỗi từng tệp

| Mục | Nội dung |
|---|---|
| **Test case** | **TC27 – Kiểm tra hàng loạt tối đa 30 tệp và cô lập lỗi từng tệp** |
| **Related Use case** | `U009` (Kiểm tra hàng loạt); `FR-13`, `QĐ3`, `NFR-03`, `NFR-08`, `GĐ-10` |
| **Context** | Người dùng đã đăng nhập với vai trò **Giảng viên** (hạn mức ngày còn đủ ≥ 30 lượt theo `GĐ-06` và `GĐ-10` — mỗi tệp hàng loạt tính là một lượt). Hàng đợi Celery và các worker xử lý nền đang hoạt động. |
| **Input Data** | • Tài khoản Giảng viên hợp lệ (còn ≥ 30 lượt trong ngày).<br>• Gói 30 tệp bài nộp: gồm **29 tệp hợp lệ** (`.pdf` có lớp văn bản hoặc `.docx`, mỗi tệp ≤ 10 MB, ≤ 10.000 từ) và **1 tệp bị hỏng** (`corrupted_submission.pdf` hoặc PDF scan không có lớp văn bản). |
| **Expected Output** | • Hệ thống tiếp nhận đủ 30 tệp, khởi tạo 1 đợt kiểm tra hàng loạt (`batches`) và đẩy 30 tác vụ vào hàng đợi Celery.<br>• Giao diện `S10` hiển thị tiến độ theo thời gian thực (`x / 30 tệp`).<br>• Khi Giảng viên đóng trình duyệt trong lúc đang xử lý rồi đăng nhập lại và mở lại trang `S10`, tiến độ hoặc bảng tổng hợp vẫn được bảo toàn.<br>• Khi hoàn tất: bảng tổng hợp hiển thị **29 báo cáo hoàn chỉnh** (có đủ số mục *Đã xác minh*, *Chưa xác minh được*, *Mâu thuẫn với nguồn*, mở được `S06` và xuất PDF `S08` từng bài) và **1 dòng đánh dấu trạng thái *"Lỗi"* kèm lý do cụ thể** cho tệp hỏng.<br>• Hạn mức chỉ bị trừ **29 lượt** (tệp lỗi không bị khấu trừ hạn mức theo `U009` 6a và `NFR-08`). |
| **Test steps** | 1. Đăng nhập bằng tài khoản Giảng viên, ghi nhận số lượt hạn mức còn lại trong ngày.<br>2. Mở màn hình **Kiểm tra hàng loạt (`S10`)**.<br>3. Chọn đồng thời 30 tệp (29 tệp hợp lệ + 1 tệp PDF hỏng), chọn chế độ *Thông thường*, đánh dấu xác nhận gửi dữ liệu tới LLM và bấm **"Bắt đầu kiểm tra hàng loạt"**.<br>4. Quan sát thanh tiến độ cập nhật trên `S10`.<br>5. Đóng tab/trình duyệt khi tiến độ chưa đạt 100%, chờ 15–30 giây, mở lại trình duyệt, đăng nhập lại và vào lại màn hình `S10`.<br>6. Chờ hoàn tất 100%, kiểm tra bảng tổng hợp kết quả: xác nhận 29 tệp có số liệu 3 nhãn, mở thử 1 báo cáo chi tiết (`S06`) và kiểm tra dòng trạng thái *"Lỗi"* của tệp hỏng.<br>7. Kiểm tra lại số lượt hạn mức còn lại của tài khoản Giảng viên. |
| **Actual Output** | *Chưa thực hiện — Chưa có bản dựng (build) ứng dụng VeriCite chạy được trong môi trường kiểm thử.* |
| **Result** | **Chưa thực hiện** |

---

### 2.2.z Test case TC30 – Báo lỗi kết quả và duyệt báo lỗi thêm vào Kho trích dẫn ma

| Mục | Nội dung |
|---|---|
| **Test case** | **TC30 – Báo lỗi kết quả và duyệt báo lỗi thêm vào Kho trích dẫn ma** |
| **Related Use case** | `U010` (Báo lỗi kết quả), `U011` (Duyệt báo lỗi); `FR-14`, `FR-15`, `QĐ10`, `GĐ-08`, `GĐ-11` |
| **Context** | Có 2 tài khoản: Sinh viên A (có 1 lượt kiểm tra chứa trích dẫn bịa `T` giả định đang bị gán nhầm nhãn hoặc cần đưa vào Kho trích dẫn ma) và Moderator M. Trong `Kho trích dẫn ma` ban đầu **chưa có** trích dẫn `T`. |
| **Input Data** | • Trích dẫn bịa `T` (đã kiểm chứng không tồn tại trên CrossRef, Semantic Scholar, OpenAlex — xem Phần 4 bên dưới):<br>  `Nguyen, V. T., & Tran, H. M. (2024). Deep-Quantum Citation Synthesis for Vietnamese Academic Corpora. Journal of Artificial Intelligence & Computational Linguistics, 18(4), 112–129. DOI: 10.9999/jaicl.2024.01804`<br>• Phân loại lỗi: `Nhãn sai`.<br>• Trường *Đề xuất* (`GĐ-08`): `Đưa vào Kho trích dẫn ma`.<br>• Ghi chú giải trình: *"Đã tra cứu trên CrossRef, Semantic Scholar và OpenAlex đều không tồn tại bài báo và DOI này; đây là trích dẫn do AI bịa đặt."* |
| **Expected Output** | • Sau khi Sinh viên A gửi báo lỗi ở `S07`: phiếu lưu ở trạng thái *Chờ duyệt*; nút trên mục ở `S06` chuyển sang *"Đã gửi, chờ duyệt"*; nhãn của mục `T` trên báo cáo của Sinh viên A **không thay đổi**; `Kho trích dẫn ma` chưa thay đổi (`QĐ10`).<br>• Khi Moderator M mở phiếu tại `S12`: trạng thái chuyển sang *Đang thẩm định* và phiếu bị khóa 30 phút (`feedbacks.locked_at` theo `GĐ-11`) đối với Moderator khác.<br>• Khi Moderator M bấm **"Chấp nhận – Xác nhận là trích dẫn bịa"**: phiếu chuyển sang *Đã đóng* (`Đã chấp nhận`), trích dẫn `T` được thêm vào `Kho trích dẫn ma` (`S13`), có bản ghi Audit log (ID Moderator M, thời điểm, lý do), và Sinh viên A nhận thông báo.<br>• Khi Sinh viên B kiểm tra văn bản mới có chứa trích dẫn `T`: hệ thống gán ngay nhãn ***Mâu thuẫn với nguồn*** kèm cảnh báo *"Đã xác nhận là trích dẫn bịa"* và **không phát sinh lệnh gọi API ra CSDL học thuật ngoài** cho `T`. |
| **Test steps** | 1. Đăng nhập tài khoản Sinh viên A, mở báo cáo chứa trích dẫn `T` tại `S06`.<br>2. Nhấp **"Báo kết quả sai"** tại mục `T` để mở hộp thoại `S07`.<br>3. Chọn loại lỗi `Nhãn sai`, chọn/nhập trường *Đề xuất* (`GĐ-08`), nhập ghi chú giải trình và bấm **"Gửi báo lỗi"**.<br>4. Kiểm tra lại báo cáo `S06` của Sinh viên A để xác nhận nhãn gốc chưa đổi và nút chuyển thành *"Đã gửi, chờ duyệt"*.<br>5. Đăng nhập tài khoản Moderator M, mở `S12`, chọn phiếu vừa gửi (xác nhận bộ đếm khóa 30 phút kích hoạt theo `GĐ-11`).<br>6. Đối chiếu thông tin và bấm **"Chấp nhận – Xác nhận là trích dẫn bịa"**.<br>7. Mở `S13` (Tab *Kho trích dẫn ma* và *Audit log*) để xác nhận `T` đã có trong kho kèm nhật ký.<br>8. Đăng nhập tài khoản Sinh viên B, chạy kiểm tra văn bản mới chứa trích dẫn `T` (kể cả khi đổi nhẹ chữ hoa/thường hoặc dấu câu) và kiểm tra kết quả + nhật ký gọi API ngoài. |
| **Actual Output** | *Chưa thực hiện — Chưa có bản dựng (build) ứng dụng VeriCite chạy được trong môi trường kiểm thử.* |
| **Result** | **Chưa thực hiện** |

---

## Phần 4. Chuẩn bị kiểm chứng trích dẫn bịa cho TC30 (Việc đi kèm khi chạy test)

Theo mục 3.2 của `phan-cong-nhom-PA03-PA04.md`, Tạ Quang Mạnh cần tra lại trích dẫn bịa dùng trong `TC30` trên 3 nguồn **CrossRef**, **Semantic Scholar** và **OpenAlex** để chắc chắn không tồn tại trước khi chạy test.

- **Trích dẫn bịa đề xuất cho `TC30`:**
  > `Nguyen, V. T., & Tran, H. M. (2024). Deep-Quantum Citation Synthesis for Vietnamese Academic Corpora. Journal of Artificial Intelligence & Computational Linguistics, 18(4), 112–129. DOI: 10.9999/jaicl.2024.01804`
  *(Lưu ý: Prefix DOI `10.9999/...` là prefix giả định không được cấp phát cho tạp chí học thuật thật).*

- **Bảng ghi chú kết quả tra cứu 3 nguồn (điền xác nhận trước buổi chạy test):**

| Nguồn tra cứu | Truy vấn kiểm tra | Kết quả tra cứu | Ngày tra | Ghi chú |
|---|---|---|---|---|
| **CrossRef** (`api.crossref.org`) | Tra theo DOI `10.9999/jaicl.2024.01804` và tiêu đề *"Deep-Quantum Citation Synthesis for Vietnamese Academic Corpora"* | *Chưa tra trực tiếp (cần xác nhận khi có kết nối mạng)* | __/__/2026 | Kỳ vọng: `0` kết quả / `404 Resource not found` |
| **Semantic Scholar** (`semanticscholar.org`) | Tra theo tiêu đề *"Deep-Quantum Citation Synthesis for Vietnamese Academic Corpora"* | *Chưa tra trực tiếp (cần xác nhận khi có kết nối mạng)* | __/__/2026 | Kỳ vọng: `0` bài báo khớp |
| **OpenAlex** (`openalex.org`) | Tra theo tiêu đề và DOI giả định | *Chưa tra trực tiếp (cần xác nhận khi có kết nối mạng)* | __/__/2026 | Kỳ vọng: `0` công trình khớp |
