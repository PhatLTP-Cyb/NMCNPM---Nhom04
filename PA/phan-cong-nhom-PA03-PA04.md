# Phân chia công việc nhóm 04: PA03 Thiết kế và PA04 Kiểm thử VeriCite

**Bài liên quan:**
- PA03: Tài liệu thiết kế (theo *Template#2-ThietKe-Compact-2019*), tệp `PA03/PA03_Nhom04_ThietKe.docx`
- PA04: Tài liệu kiểm thử (theo *Template#3-KiemThu-Compact*), tệp `PA04/PA04_Nhom04_TaiLieuKiemThu.docx`

**Hạn nộp PA03:** ghi theo thông báo của giảng viên (điền: __/__/2026)
**Hạn nộp PA04:** ghi theo thông báo của giảng viên (điền: __/__/2026)

**Bản gốc:** bản đầu của hai tài liệu (soạn ngày 30/11/2026) đã được cất nguyên vẹn ở `PA03/ban_dau/` và `PA04/ban_dau/`. Không sửa trong hai thư mục này; mọi chỉnh sửa làm trên bản ở thư mục PA03, PA04 bên ngoài để sau này còn so được với bản gốc.

| Mã thành viên | MSSV | Họ tên |
|---|---|---|
| TV1 | 24120115 | Lê Tấn Phát (trưởng nhóm) |
| TV2 | 24120091 | Lâm Duy Minh |
| TV3 | 24120089 | Tạ Quang Mạnh |
| TV4 | 24120070 | Vương Hữu Khang |

---

## 1. Tổng quan phân công

Hai tài liệu đã có bản đầu đầy đủ, nên việc còn lại là **rà soát, sửa, chốt giả định, chạy kiểm thử và hoàn thiện hình thức**, không phải soạn mới. Mỗi người nhận phần của PA03 và PA04 **cùng mảng nghiệp vụ** mình đã làm ở PA02, để người hiểu use case nào thì rà thiết kế và test case của use case đó.

| Thành viên | Mảng (giữ từ PA02) | PA03: phần rà soát, hoàn thiện | PA04: phần rà soát, hoàn thiện, chạy test |
|---|---|---|---|
| **Lê Tấn Phát** | Tài khoản, bảo mật (U001, U002, U016–U018); tổng hợp | Mục 1; Mục 3.1–3.3 kiến trúc; màn S02, S03, S17, S19–S21; Phụ lục A; chủ trì chốt Mục 6; 3 giả định GĐ-07, GĐ-09, GĐ-12; ghép, mục lục, xuất PDF | Mục 1; Mục 2.1–2.3, 2.8, 2.10; Phụ lục A, B; 10 test case TC01–TC07, TC25, TC26, TC38; đặc tả TC03, TC25; ghép, mục lục, xuất PDF |
| **Lâm Duy Minh** | Kiểm tra nội dung, kiểm chứng 3 lớp (U003–U005, U008, U009) | Mục 2 mô hình quan niệm; màn S01, S04, S05, S09, S10; 2 giả định GĐ-01, GĐ-10 | 11 test case TC08–TC12, TC14–TC16, TC18–TC20; đặc tả TC10, TC15, TC16, TC19 |
| **Tạ Quang Mạnh** | Báo cáo, PDF, báo lỗi, kiểm duyệt, quản trị (U006, U007, U010–U015) | Mục 5.1–5.3; màn S06–S08, S11–S16, S18; 3 giả định GĐ-02, GĐ-08, GĐ-11 | Mục 2.7, 2.9; 10 test case TC22–TC24, TC27–TC33; đặc tả TC24, TC27, TC30 |
| **Vương Hữu Khang** | Yêu cầu, sơ đồ trạng thái, phi chức năng (NFR) | Mục 3.4 danh sách API; Mục 4 thiết kế dữ liệu (16 bảng, ERD, JSONB, Redis, dữ liệu khởi tạo); 4 giả định GĐ-03–GĐ-06 | Mục 2.4–2.6; 10 test case TC13, TC17, TC21, TC34–TC37, TC39–TC41; đặc tả TC35 (bộ 120 trích dẫn) |

**Cách cân khối lượng:** ở PA04 mỗi người khoảng 10 test case. Ở PA03, phần mỗi người cân theo độ dài: Mạnh rà nhiều màn hình nhất (10 màn và Mục 5.1–5.3); Khang không rà màn hình nhưng nhận Mục 4, phần dài nhất PA03, cùng các test case phi chức năng nặng (chịu tải, UAT 10 sinh viên, bộ 120 trích dẫn); Minh có Mục 2, 5 màn và 11 test case với 4 đặc tả; Phát có Mục 3.1–3.3, 6 màn, cộng việc ghép, kiểm tra nhất quán và nộp cả hai bài.

**Rà chéo:** không ai tự duyệt phần mình. Mỗi người rà phần của một người khác trước khi giao Phát ghép:

| Người rà | Rà phần của | Nội dung đối chiếu |
|---|---|---|
| Phát | Khang | Mục 4 khớp Mục 2 (thực thể) và API Mục 3.4 |
| Khang | Minh | Mục 2 và màn S04, S05, S09, S10 khớp sơ đồ trạng thái Lượt kiểm tra |
| Minh | Mạnh | Màn S06, S07, S18 khớp kết quả 3 lớp và nhãn |
| Mạnh | Phát | Màn tài khoản và Mục 3.1–3.3 khớp yêu cầu bảo mật NFR-04, NFR-05 |

---

## 2. PA03: bảng phân công chi tiết

### 2.1. Mục 6: chốt 12 giả định thiết kế

Mỗi giả định có một người **đề xuất phương án** (đọc lại PA02, so phương án khác, ghi ý kiến). Cả nhóm chốt trong một buổi họp; Phát ghi kết quả. Giả định nào đổi phương án thì người phụ trách sửa luôn các mục bị ảnh hưởng.

| Mã | Nội dung | Người đề xuất | Mục bị ảnh hưởng nếu đổi | Kết quả chốt |
|---|---|---|---|---|
| GĐ-01 | Polling tiến độ 1,5 giây | Minh | 3.2, S05, S10 | ____ |
| GĐ-02 | Xác thực PDF bằng mã lượt, mã băm, QR | Mạnh | 3.3, S08 | ____ |
| GĐ-03 | Sau 30 ngày chỉ xóa tệp, giữ báo cáo | Khang | 4.1, 4.2.4; đồng bộ FR-12 và sơ đồ trạng thái Lượt kiểm tra của PA02 | ____ |
| GĐ-04 | Bộ đệm CSDL học thuật giữ 7 ngày | Khang | 4.2.5 | ____ |
| GĐ-05 | Mã lý do dạng `L1-SAI-TRUONG` | Khang | 4.2.6; đồng bộ BM2 của PA02 | ____ |
| GĐ-06 | Hạn mức Giảng viên, Moderator, Quản trị viên 20 lượt/ngày | Khang | 4.2.6, S15; TC32 của PA04 | ____ |
| GĐ-07 | Đăng ký bằng email đã có vẫn báo thành công | Phát | S02 | ____ |
| GĐ-08 | Phiếu báo lỗi có thêm trường *Đề xuất* | Mạnh | S07, bảng `feedbacks`; đồng bộ S07 của PA02 | ____ |
| GĐ-09 | Xóa tài khoản là xóa hẳn, `SET NULL` | Phát | 4.1, bảng `users`, S21; TC05 của PA04 | ____ |
| GĐ-10 | Mỗi tệp hàng loạt là một lượt; đợt chỉ nhận PDF, DOCX | Minh | 2, bảng `batches`, S10 | ____ |
| GĐ-11 | Moderator mở phiếu thì khóa 30 phút | Mạnh | S12, `feedbacks.locked_at` | ____ |
| GĐ-12 | WeasyPrint sinh PDF, SMTP gửi email | Phát | 3.1, 3.2 | ____ |

### 2.2. Lê Tấn Phát

| Hạng mục | Người chính | Người hỗ trợ | Đầu ra | Hạn / Đã xong |
|---|---|---|---|---|
| Mục 1: Bảng 1.1 (% đóng góp, chữ ký) và Bảng 1.2 (chép phần phụ trách từ bảng tổng quan ở mục 1 tài liệu này) | Lê Tấn Phát | Cả nhóm (ký) | Mục 1 đã điền | ____ |
| Mục 3.1–3.3: rà cây phân rã, kiến trúc triển khai Docker Compose, các điểm đặc biệt | Lê Tấn Phát | Tạ Quang Mạnh (rà chéo) | Danh sách sửa đã áp dụng | ____ |
| Màn S02 Đăng ký, S03 Đăng nhập, S17 Từ chối quyền, S19 Kích hoạt, S20 Đặt lại mật khẩu, S21 Xóa tài khoản | Lê Tấn Phát | — | Đặc tả màn hình khớp U001, U002, U016–U018 | ____ |
| Chủ trì buổi chốt 12 giả định; ghi kết quả vào bảng 2.1 và Mục 6 | Lê Tấn Phát | Cả nhóm | Mục 6 bản chốt | ____ |
| Phụ lục A: cập nhật ma trận truy vết sau khi mọi người sửa | Lê Tấn Phát | — | Phụ lục A khớp các mục | ____ |
| Ghép bản sửa, cập nhật mục lục (Update Field trong Word), đánh số bảng, hình | Lê Tấn Phát | Cả nhóm | `PA03_Nhom04_ThietKe.docx` hoàn chỉnh | ____ |
| Kiểm tra theo Mục 5 tài liệu này, xuất PDF, nộp | Lê Tấn Phát | — | `PA03_Nhom04_ThietKe.pdf` | ____ |

### 2.3. Lâm Duy Minh

| Hạng mục | Người chính | Người hỗ trợ | Đầu ra | Hạn / Đã xong |
|---|---|---|---|---|
| Mục 2: rà 18 thực thể và quan hệ của mô hình quan niệm với 18 use case và quy định QĐ1–QĐ10 | Lâm Duy Minh | Vương Hữu Khang (rà chéo) | Danh sách sửa; hình mô hình vẽ lại nếu đổi | ____ |
| Màn S01 Trang chủ và Dùng thử, S04 Kiểm tra mới, S05 Đang xử lý, S09 Lịch sử, S10 Kiểm tra hàng loạt | Lâm Duy Minh | — | Đặc tả màn hình khớp U003–U005, U008, U009 | ____ |
| Đề xuất phương án GĐ-01, GĐ-10 | Lâm Duy Minh | — | Ý kiến gửi Phát trước buổi chốt | ____ |

### 2.4. Tạ Quang Mạnh

| Hạng mục | Người chính | Người hỗ trợ | Đầu ra | Hạn / Đã xong |
|---|---|---|---|---|
| Mục 5.1–5.3: nguyên tắc chung, sơ đồ màn hình, danh sách 21 màn hình | Tạ Quang Mạnh | — | Danh sách sửa | ____ |
| Màn S06 Báo cáo kết quả, S07 Báo kết quả sai, S08 Xem trước PDF, S11 Báo cáo trên điện thoại, S18 Chế độ nghiêm ngặt | Tạ Quang Mạnh | Lâm Duy Minh (rà chéo) | Đặc tả khớp U006, U007, U010 và QĐ7 (không ẩn mục) | ____ |
| Màn S12 Hàng chờ duyệt, S13 Kho trích dẫn, S14 Người dùng, S15 Hạn mức, S16 Thống kê | Tạ Quang Mạnh | — | Đặc tả khớp U011–U015 | ____ |
| Đề xuất phương án GĐ-02, GĐ-08, GĐ-11 | Tạ Quang Mạnh | — | Ý kiến gửi Phát | ____ |

### 2.5. Vương Hữu Khang

| Hạng mục | Người chính | Người hỗ trợ | Đầu ra | Hạn / Đã xong |
|---|---|---|---|---|
| Mục 3.4: rà danh sách API (tên, phương thức, quyền) | Vương Hữu Khang | Lê Tấn Phát | Danh sách sửa (`PA03/PA03_PhanCuaKhang_ThietKe.md`) | Đã xong (03/12/2026) |
| Mục 4.1–4.2.2: ERD và đặc tả 16 bảng; đối chiếu kiểu liệt kê trạng thái với 4 sơ đồ trạng thái PA02 | Vương Hữu Khang | Lê Tấn Phát (rà chéo) | Danh sách sửa, `PA03_Nhom04_ERD_16Bang.drawio/.png`, `PA03_Nhom04_Schema_PostgreSQL16.sql` | Đã xong (03/12/2026) |
| Mục 4.2.3–4.2.6: JSONB, kho tệp, Redis, dữ liệu khởi tạo (mã lý do, hạn mức mặc định) | Vương Hữu Khang | — | Danh sách sửa (`PA03/PA03_PhanCuaKhang_ThietKe.md`) | Đã xong (03/12/2026) |
| Đề xuất phương án GĐ-03, GĐ-04, GĐ-05, GĐ-06 | Vương Hữu Khang | — | Ý kiến gửi Phát (`PA03/PA03_PhanCuaKhang_ThietKe.md`) | Đã xong (03/12/2026) |

---

## 3. PA04: bảng phân công chi tiết

### 3.1. Kế hoạch kiểm thử (Mục 2) và phụ lục

| Hạng mục | Người chính | Người hỗ trợ | Đầu ra | Hạn / Đã xong |
|---|---|---|---|---|
| 2.1–2.3 mục tiêu, phạm vi, chiến lược; 2.10 sản phẩm bàn giao | Lê Tấn Phát | — | Danh sách sửa | Đã xong (10/12/2026, `PA04/PA04_Nhom04_TaiLieuKiemThu.md`) |
| 2.8 phân công và lịch: thay bảng hiện có bằng phân công ở mục 3.2 dưới đây, đổi "Tuần 1–4" sang ngày thật | Lê Tấn Phát | — | Mục 2.8 bản chốt | Đã xong (10/12/2026, `PA04/PA04_Nhom04_TaiLieuKiemThu.md`) |
| 2.4 môi trường, 2.5 dữ liệu kiểm thử, 2.6 tiêu chí bắt đầu, kết thúc | Vương Hữu Khang | — | Danh sách sửa; chốt công cụ (`PA04/PA04_PhanCuaKhang_KiemThu.md`) | Đã xong (03/12/2026) |
| 2.7 mức độ nghiêm trọng lỗi, 2.9 rủi ro | Tạ Quang Mạnh | — | Danh sách sửa | ____ |
| Phụ lục A ma trận phủ: cập nhật nếu test case đổi | Lê Tấn Phát | — | Mỗi FR, NFR có ít nhất một test case | Đã xong (10/12/2026, `PA04/PA04_Nhom04_TaiLieuKiemThu.md`) |
| Phụ lục B: gom câu trả lời của 4 câu hỏi (xem 3.3), xóa giả định đã chốt | Lê Tấn Phát | Cả nhóm | Phụ lục B bản chốt | Đã xong (10/12/2026, `PA04/PA04_Nhom04_TaiLieuKiemThu.md`) |

### 3.2. Rà và chạy 41 test case

Mỗi người rà test case của mình (bước, dữ liệu, kết quả mong đợi còn khớp PA03 bản chốt không), sau đó **chạy và điền cột Actual Output, Result** cho các test case có đặc tả chi tiết, và ghi kết quả chạy của các test case còn lại vào bảng theo dõi.

| Thành viên | Test case phụ trách (rà và chạy) | Số TC | Đặc tả chi tiết phải điền Actual Output, Result |
|---|---|---|---|
| Lê Tấn Phát | TC01–TC07 (tài khoản, HTTPS, Argon2id, RBAC), TC25 (chặn truy cập báo cáo người khác), TC26 (xóa lượt), TC38 (không gửi thông tin cá nhân sang LLM) | 10 | TC03, TC25 |
| Lâm Duy Minh | TC08–TC12 (dùng thử, giới hạn QĐ2, tài liệu nguồn), TC14–TC16 (Lớp 1), TC18–TC19 (Lớp 2), TC20 (Lớp 3) | 11 | TC10, TC15, TC16, TC19 |
| Tạ Quang Mạnh | TC22–TC24 (báo cáo, PDF), TC27–TC28 (hàng loạt), TC29–TC31 (báo lỗi, kiểm duyệt), TC32–TC33 (hạn mức, thống kê) | 10 | TC24, TC27, TC30 |
| Vương Hữu Khang | TC13 (bóc tách lệch), TC17, TC21 (chịu lỗi CrossRef, LLM), TC34 (hiệu năng), TC35 (độ chính xác), TC36–TC37 (tái lập, cache), TC39 (chịu tải), TC40 (UAT), TC41 (sao lưu) | 10 | TC35 |
| **Tổng** | | **41** | **10** |

*Lưu ý:* so với bảng 2.8 trong bản đầu PA04, có hai thay đổi để chia đều: TC27 (hàng loạt) chuyển từ Minh sang Mạnh; các test case không có đặc tả chi tiết nay đều có người phụ trách cụ thể. Phát sửa mục 2.8 cho khớp.

**Việc đi kèm khi chạy test:**

| Hạng mục | Người chính | Đầu ra | Hạn / Đã xong |
|---|---|---|---|
| Tra lại trên CrossRef, Semantic Scholar, OpenAlex để chắc trích dẫn bịa trong TC16 không tồn tại | Lâm Duy Minh | Ghi chú kết quả tra | ____ |
| Tra lại trích dẫn bịa trong TC30 | Tạ Quang Mạnh | Ghi chú kết quả tra | ____ |
| Chuẩn bị bộ 120 trích dẫn (60 thật, 60 bịa) cho TC35 | Vương Hữu Khang | 6 tệp `bo_du_lieu_120_trich_dan/bo_chuan_01…06.txt` + `bo_chuan_ground_truth.csv` | Đã xong (03/12/2026) |
| Tuyển 10 sinh viên chưa dùng VeriCite cho UAT (TC40) | Vương Hữu Khang | Biểu mẫu danh sách, kịch bản & phiếu khảo sát (`PA04/PA04_UAT_PhieuKhaoSat_TC40.md`) | Đã chuẩn bị bộ UAT (03/12/2026); chờ build để chạy |

### 3.3. Câu hỏi còn mở trong Phụ lục B

| Câu hỏi | Người đi hỏi, trả lời |
|---|---|
| Giữ đúng đánh số mục của mẫu (Test case là mục 2) hay để Kế hoạch kiểm thử là mục 2? | Phát hỏi giảng viên |
| Tỷ lệ báo nhầm tính theo FR-05 hay NFR-02? | Khang (người viết FR, NFR ở PA02) |
| Bộ 120 trích dẫn gồm những loại trích dẫn bịa nào? | Khang |
| Văn bản quá 50 trích dẫn có được gọi LLM đếm trước rồi mới từ chối không (TC10)? | Minh |

---

## 4. Đồng bộ giữa PA02, PA03, PA04

Ba tài liệu dùng chung mã và số liệu, nên khi chốt phải sửa đồng loạt:

| Điểm cần khớp | Hiện trạng | Người sửa |
|---|---|---|
| Tên endpoint API | PA04 (TC25, Phụ lục B) dùng `/api/reports/{id}`, `/api/checks/{id}`; PA03 Mục 3.4 dùng `GET /checks/{id}`, `DELETE /checks/{id}` | Khang chốt ở PA03, Phát sửa PA04 |
| Hạn mức mặc định | PA04 lấy Sinh viên 10 lượt/ngày; PA03 GĐ-06 đặt các vai khác 20 lượt/ngày | Khang |
| Xóa tài khoản | PA03 GĐ-09 (xóa hẳn, giữ phiếu báo lỗi bỏ liên kết) phải khớp kết quả mong đợi TC05 | Phát |
| Mỗi tệp hàng loạt là một lượt | PA03 GĐ-10 và PA04 Phụ lục B cùng giả định này | Minh, Mạnh |
| PA02: trường *Đề xuất* ở S07, mã lý do BM2, câu chữ dữ liệu sau 30 ngày | Theo GĐ-08, GĐ-05, GĐ-03 | Mạnh (S07), Khang (BM2, FR-12) |

---

## 5. Thứ tự và phụ thuộc

| Mốc | Việc |
|---|---|
| **Ngày 1** | Mọi người đọc bản đầu phần mình. Người đề xuất giả định gửi ý kiến cho Phát. Khang bắt đầu chuẩn bị bộ 120 trích dẫn (mất thời gian nhất). |
| **Ngày 2** | Họp chốt 12 giả định PA03 và 4 câu hỏi PA04. Phát ghi kết quả. |
| **Ngày 3–4** | Sửa PA03 theo kết quả chốt. Rà chéo theo bảng ở mục 1. Rà test case PA04 cho khớp PA03 bản chốt. |
| **Ngày 5** | Phát ghép và nộp PA03 (nếu hạn PA03 trước). Chạy test case, điền Actual Output, Result. |
| **Ngày 6–7** | Phát ghép PA04, điền % đóng góp, mục lục, xuất PDF và nộp. |

*Ngày 1–7 là ngày tương đối; đổi sang ngày thật khi biết hạn nộp. Nếu PA03 và PA04 cùng hạn thì gộp ngày 5 vào ngày 6–7.*

---

## 6. Quy tắc làm việc chung

- Sửa trên tệp ở `PA03/` và `PA04/`, không sửa trong `ban_dau/`.
- PA03: nếu sửa bảng dữ liệu thì sửa `nguon_so_do/schema.py` rồi chạy lại `erd.py`, `render.js`, `build.py` (để ERD và bảng đặc tả 4.2 không lệch nhau). PA04: sửa `nguon_soan/content.py` rồi chạy `build.py`. Ai không chạy được script thì ghi danh sách sửa và gửi Phát.
- Mỗi thành viên ghi việc đã xong vào cột "Hạn / Đã xong" kèm ngày.
- Mã dùng chung: U001–U018, FR-01–FR-18, NFR-01–NFR-11, QĐ1–QĐ10, S01–S21, GĐ-01–GĐ-12, TC01–TC41. **Không tự thêm hay đổi mã**; cần thêm thì báo Phát.
- Ba nhãn viết nghiêng, đúng chữ: *Đã xác minh*, *Chưa xác minh được*, *Mâu thuẫn với nguồn*.
- Ghi kết quả test thật. Test chưa chạy được thì ghi lý do, không điền Passed cho đủ.

---

## 7. Danh sách kiểm tra trước khi nộp

**PA03**
- [ ] Đủ mục theo Template#2; Mục 1 có % đóng góp, chữ ký và bảng phân công.
- [ ] Mục 6 không còn giả định chưa chốt (hoặc ghi rõ đã chốt phương án nào).
- [ ] ERD, đặc tả bảng 4.2, API 3.4 và Phụ lục A khớp nhau.
- [ ] Mỗi use case có ít nhất một màn hình và một API trong Phụ lục A.
- [ ] Mục lục, số bảng, số hình đúng.

**PA04**
- [ ] Mục 1 có % đóng góp và chữ ký.
- [ ] Mục 2.8 khớp phân công ở mục 3.2 tài liệu này, có ngày thật.
- [ ] 10 đặc tả chi tiết đã có Actual Output và Result.
- [ ] Phụ lục A: mọi FR-01–FR-18, NFR-01–NFR-11 có test case.
- [ ] Phụ lục B không còn câu hỏi chưa trả lời.
- [ ] Tên API, hạn mức, cách xóa tài khoản khớp PA03 bản chốt.

---

## 8. Giả định khi lập bảng này (cần nhóm xác nhận)

- Chưa biết hạn nộp PA03, PA04 nên lịch tính theo ngày tương đối.
- Giả định nhóm sẽ có bản chạy được của VeriCite (hoặc một phần) để chạy test. Nếu chưa có sản phẩm chạy được, các cột Actual Output, Result cần hỏi giảng viên cách ghi (ví dụ ghi "Chưa thực hiện" kèm lý do), và phần "chạy test" ở mục 3.2 chuyển thành rà kỹ bước test.
- % đóng góp không chia trước; điền theo thực tế sau khi xong, như PA02.
- Phân mảng theo phần mỗi người làm ở PA02; nhóm có thể đổi người nhưng nên giữ khoảng 10 test case mỗi người.
