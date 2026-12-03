# Phần đóng góp PA03 – Tài liệu Thiết kế Hệ thống VeriCite

- **Thành viên phụ trách:** Tạ Quang Mạnh (TV3 – MSSV: `24120089`)
- **Mảng nghiệp vụ:** Báo cáo, xuất PDF, báo lỗi kết quả, kiểm duyệt, quản trị hệ thống (`U006`, `U007`, `U010`–`U015`)
- **Tài liệu căn cứ:** `PA02_Nhom04_PhanTichYeuCau.md`, `VeriCite.md`, `Template#2-ThietKe-Compact-2019.pdf`, `phan-cong-nhom-PA03-PA04.md`

---

## Phần 1. Đề xuất phương án 3 giả định thiết kế (Mục 6)

Theo phân công tại Mục 2.1 của `phan-cong-nhom-PA03-PA04.md`, dưới đây là đề xuất phương án cho 3 giả định thiết kế phụ trách để nhóm thống nhất chốt:

| Mã | Nội dung giả định | Phương án đề xuất | Lý do & Căn cứ từ PA02 | Mục bị ảnh hưởng nếu đổi |
|---|---|---|---|---|
| **GĐ-02** | Xác thực PDF bằng mã lượt, mã băm, QR | **Giữ nguyên phương án đề xuất:** Trên tệp PDF xuất ra (theo BM2), hiển thị ở đầu/cuối trang: (1) Mã lượt kiểm tra (`Check ID`, ví dụ `VC-2026-00042`), (2) Dấu thời gian xuất (`dd/mm/yyyy hh:mm:ss`), (3) Mã băm toàn vẹn (SHA-256 rút gọn của dữ liệu báo cáo) và (4) Mã QR trỏ tới đường dẫn xác thực công khai/nội bộ trên VeriCite để giảng viên đối chiếu bản PDF nộp kèm bài. | Đáp ứng `FR-11` (BM2 Phần 5 đã quy định có Check ID và mã QR xác thực), đồng thời giải quyết điểm mở ở `U007` và Mục 5.5 PA02 (*"cơ chế xác thực báo cáo PDF (mã kiểm tra, dấu thời gian, mã QR) sẽ được chốt ở giai đoạn thiết kế"*). Nếu không có mã băm + QR, sinh viên có thể chỉnh sửa thủ công tệp PDF sau khi xuất. | Mục 3.3, Màn hình **S08** |
| **GĐ-08** | Phiếu báo lỗi có thêm trường *Đề xuất* | **Chấp nhận bổ sung trường *Đề xuất* (tùy chọn):** Trong hộp thoại báo lỗi (`S07`) và bảng `feedbacks`, ngoài *Loại lỗi* (`Nhãn sai`, `Nguồn đối chiếu sai`, `Khác`), *Ghi chú giải trình* và *Liên kết/tệp bằng chứng*, bổ sung trường **Đề xuất** (ví dụ: chọn nhãn đề xuất *Đã xác minh* / *Mâu thuẫn với nguồn* hoặc ghi đề xuất chỉnh sửa trường trích dẫn). | Giúp Moderator tại `S12` (`U011`) nắm ngay ý định của người báo lỗi (ví dụ người dùng khẳng định đây là *Trích dẫn thật bị gán sai* hay *Trích dẫn bịa*), rút ngắn thời gian thẩm định theo `QĐ10`. Cần đồng bộ thêm trường này vào đặc tả `S07` và bảng `U010` của PA02. | Màn hình **S07**, bảng `feedbacks`, đồng bộ **S07** của PA02 |
| **GĐ-11** | Moderator mở phiếu thì khóa 30 phút | **Chấp nhận cơ chế khóa 30 phút:** Khi một Moderator mở chi tiết phiếu ở trạng thái *Chờ duyệt* (`S12`), hệ thống chuyển trạng thái sang *Đang thẩm định* và ghi `locked_at` (thời hạn khóa 30 phút) + `locked_by` (ID Moderator). Trong 30 phút này, Moderator khác thấy trạng thái đang được xử lý và không thể bấm duyệt cùng lúc. Hết 30 phút hoặc khi Moderator bấm *"Hoãn lại để kiểm tra thêm"*, khóa tự giải phóng về *Chờ duyệt*. | Khớp hoàn toàn với **Sơ đồ trạng thái Phiếu báo lỗi kết quả** (Mục 4.4.2 PA02, dòng 4–5 Bảng 4.22: *"Khóa tạm thời phiếu để tránh xung đột giữa nhiều Moderator"*). Thời gian 30 phút đủ để kiểm tra chéo nguồn thư tịch mà không làm treo phiếu vĩnh viễn nếu Moderator đóng trình duyệt đột ngột. | Màn hình **S12**, cột `feedbacks.locked_at` |

---

## Phần 2. Mục 5.1 – Nguyên tắc chung thiết kế giao diện người dùng (UI Design)

Giao diện người dùng của VeriCite được thiết kế nhất quán theo hệ thống thiết kế (Design System) đã kiểm chứng ở giai đoạn Prototype (Mục 5.1 PA02) và các ràng buộc phi chức năng (`NFR-05`, `NFR-06`, `NFR-09`):

1. **Hệ thống màu sắc và chữ viết (Design System):**
   - **Phông chữ:** `Be Vietnam Pro` (hỗ trợ đầy đủ dấu tiếng Việt trên cả giao diện web và tệp PDF xuất ra).
   - **Bảng màu chủ đạo (Light Mode):** Màu chính `#4F46E5` (Indigo), nền trang `#F8FAFC`, chữ chính `#0F172A`. Hỗ trợ chuyển đổi chế độ Sáng / Tối (Light / Dark mode).
   - **Quy tắc hiển thị 3 nhãn chuẩn (`QĐ4`, `NFR-09`):** Mọi nhãn trạng thái kiểm chứng **luôn kết hợp cả 3 yếu tố: màu sắc + chữ viết nghiêng/đậm chuẩn xác + biểu tượng (icon)** để đảm bảo khả năng tiếp cận (không phụ thuộc duy nhất vào màu sắc):
     - *Đã xác minh* (`Verified`): Chữ `#15803D`, nền `#DCFCE7`, biểu tượng dấu tick.
     - *Chưa xác minh được* (`Unverified`): Chữ `#B45309`, nền `#FEF3C7`, biểu tượng dấu chấm hỏi / cảnh báo.
     - *Mâu thuẫn với nguồn* (`Conflicted`): Chữ `#B91C1C`, nền `#FEE2E2`, biểu tượng dấu X / cảnh báo đỏ.
2. **Nguyên tắc minh bạch và không ẩn dữ liệu (`QĐ7`, `NFR-06`):**
   - Không có bất kỳ chế độ kiểm tra hoặc bộ lọc mặc định nào được phép ẩn các mục *Chưa xác minh được* hay *Mâu thuẫn với nguồn* khỏi báo cáo trên màn hình hoặc tệp PDF.
   - Tổng số mục ở khối tóm tắt (Summary) phải luôn bằng tổng số mục ở danh sách chi tiết bên dưới.
   - Mọi mục đều hiển thị đủ: nhãn, mã lý do bằng tiếng Việt, lớp nghiệp vụ đã kiểm chứng (`Lớp 1`, `Lớp 2`, `Lớp 3`), và liên kết nguồn hoặc đoạn đối chiếu. Với câu trích khớp một phần (< 100%), bắt buộc tô sáng các từ/số liệu bị sai lệch (`QĐ6`).
3. **Thiết kế thích ứng (Responsive Design – `NFR-09`):**
   - Hỗ trợ hiển thị mượt mà từ độ phân giải chiều rộng `360 px` trở lên (điện thoại di động) đến máy tính bảng và máy tính để bàn (`Chrome`, `Edge`, `Firefox`, `Safari`).
   - Trên màn hình hẹp (`360 px`, như `S11`), bố cục hai cột (văn bản tô màu + danh sách chi tiết) tự động xếp dọc (stack), giữ nguyên đầy đủ khối tóm tắt, 3 nhãn và thao tác mở chi tiết/xuất PDF mà không tràn ngang.
4. **Nguyên tắc an toàn, quyền riêng tư và phản hồi rõ ràng (`QĐ2`, `QĐ8`, `NFR-05`, `NFR-08`):**
   - Trước khi khởi tạo lượt kiểm tra (`S01`, `S04`, `S10`), giao diện hiển thị rõ thông báo dữ liệu sẽ được gửi tới dịch vụ LLM bên ngoài (và yêu cầu đánh dấu xác nhận ở `S04`).
   - Kiểm tra hợp lệ đầu vào ngay phía client kết hợp xác thực phía server (định dạng `.pdf`/`.docx`/`.txt`, dung lượng ≤ 10 MB, độ dài ≤ 10.000 từ, ≤ 50 trích dẫn, PDF có lớp văn bản).
   - Mọi thao tác mang tính hủy dữ liệu hoặc thay đổi quyền/kho tri thức (xóa lượt `S09`, xóa tài khoản `S21`, khóa/mở khóa/đổi vai `S14`, duyệt báo lỗi `S12`, sửa/gỡ kho `S13`) đều có hộp thoại xác nhận hoặc yêu cầu nhập lý do/bằng chứng bắt buộc.

---

## Phần 3. Mục 5.2 – Sơ đồ màn hình (Screen Flow)

Hệ thống gồm **21 màn hình (`S01`–`S21`)** phân chia theo 4 nhóm vai trò: Khách vãng lai, Người dùng đã đăng nhập (Sinh viên / Giảng viên), Moderator và Quản trị viên.

```mermaid
flowchart TD
    subgraph Guest["Khách vãng lai"]
        S01["S01: Trang chủ & Dùng thử (U003)"]
        S02["S02: Đăng ký tài khoản (U001)"]
        S19["S19: Kích hoạt email (U016)"]
        S03["S03: Đăng nhập (U002)"]
        S20["S20: Đặt lại mật khẩu (U017)"]
    end

    subgraph User["Sinh viên / Giảng viên"]
        S04["S04: Kiểm tra mới & Nguồn (U004, U005)"]
        S05["S05: Đang xử lý (U004)"]
        S06["S06: Báo cáo kết quả (U006)"]
        S18["S18: Báo cáo Học thuật nghiêm ngặt (U006)"]
        S11["S11: Báo cáo trên điện thoại 360px (U006)"]
        S07["S07: Hộp thoại Báo kết quả sai (U010)"]
        S08["S08: Xem trước bản PDF (U007)"]
        S09["S09: Lịch sử kiểm tra (U008)"]
        S10["S10: Kiểm tra hàng loạt - GV (U009)"]
        S21["S21: Xóa tài khoản (U018)"]
        S17["S17: Từ chối quyền 403 (NFR-05)"]
    end

    subgraph Mod["Moderator"]
        S12["S12: Hàng chờ duyệt báo lỗi (U011)"]
        S13["S13: Quản lý Kho ma & Danh sách thật (U012)"]
    end

    subgraph Admin["Quản trị viên"]
        S14["S14: Quản lý người dùng & phân vai (U013)"]
        S15["S15: Quản lý hạn mức (U014)"]
        S16["S16: Thống kê & chi phí API (U015)"]
    end

    S01 -->|"Hết lượt / Muốn lưu"| S02
    S01 --> S03
    S02 --> S19
    S19 -->|"Kích hoạt xong"| S03
    S03 -->|"Quên mật khẩu"| S20
    S20 --> S03

    S03 -->|"SV / GV"| S04
    S04 -->|"Bắt đầu kiểm tra"| S05
    S05 -->|"Thông thường"| S06
    S05 -->|"Nghiêm ngặt"| S18
    S06 <-->|"360px"| S11
    S06 -->|"Báo kết quả sai"| S07
    S18 -->|"Báo kết quả sai"| S07
    S06 -->|"Xuất PDF"| S08
    S18 -->|"Xuất PDF"| S08
    S03 --> S09
    S09 -->|"Mở lại lượt"| S06
    S03 -->|"Giảng viên"| S10
    S10 -->|"Mở chi tiết bài"| S06
    S10 -->|"Xuất PDF bài"| S08
    S03 -->|"SV vào trang GV/Admin"| S17
    S03 -->|"Tài khoản của tôi"| S21
    S21 -->|"Xóa xong"| S01

    S03 -->|"Moderator"| S12
    S12 <--> S13

    S03 -->|"Quản trị viên"| S14
    S14 <--> S15
    S15 <--> S16
```

**Giải thích luồng điều hướng chính:**
- **Luồng khách & xác thực (`S01` → `S02` → `S19` → `S03`, `S20`):** Khách có thể dùng thử ngay tại `S01` (tối đa 3 lượt/ngày, 5 trích dẫn/lượt). Khi đăng ký (`S02`), người dùng xác thực qua liên kết email (`S19`) rồi đăng nhập (`S03`).
- **Luồng kiểm tra & báo cáo (`S04` → `S05` → `S06`/`S18` → `S07`/`S08`, `S09`, `S10`):** Người dùng tạo lượt kiểm tra ở `S04`, theo dõi tiến trình 4 bước ở `S05`, xem báo cáo tại `S06` (hoặc `S18` nếu chọn chế độ *Học thuật nghiêm ngặt*, tự co giãn thành `S11` trên màn hình `360 px`). Từ báo cáo có thể mở hộp thoại báo lỗi (`S07`) hoặc xem trước và tải PDF (`S08`).
- **Luồng kiểm duyệt (`S12` ↔ `S13`):** Moderator xử lý hàng chờ phiếu báo lỗi ở `S12`; khi chấp nhận, dữ liệu được cập nhật sang *Kho trích dẫn ma* hoặc *Danh sách trích dẫn thật đã xác nhận* quản lý tại `S13`.
- **Luồng quản trị (`S14` ↔ `S15` ↔ `S16`):** Quản trị viên quản lý tài khoản/vai trò (`S14`), cấu hình hạn mức (`S15`) và theo dõi lượt kiểm tra, token, chi phí API (`S16`). Người dùng truy cập trái vai sẽ bị điều hướng tới `S17`.

---

## Phần 4. Mục 5.3 – Danh sách 21 màn hình và Đặc tả chi tiết 10 màn hình phụ trách

### 5.3.1 Danh sách tổng hợp 21 màn hình (`S01`–`S21`)

| Mã | Tên màn hình | Vai trò truy cập | Use case | Yêu cầu & Quy định | Người rà soát |
|---|---|---|---|---|---|
| **S01** | Trang chủ và Dùng thử | Khách | U003 | FR-02, QĐ1 | Lâm Duy Minh |
| **S02** | Đăng ký tài khoản | Khách | U001 | FR-01, QĐ9 | Lê Tấn Phát |
| **S03** | Đăng nhập | Mọi vai | U002 | FR-01, FR-16, QĐ9 | Lê Tấn Phát |
| **S04** | Kiểm tra mới (kèm tải tài liệu nguồn) | SV, GV | U004, U005 | FR-03, FR-10, QĐ2, BM1 | Lâm Duy Minh |
| **S05** | Đang xử lý | SV, GV | U004 | FR-04, NFR-01 | Lâm Duy Minh |
| **S06** | **Báo cáo kết quả** | SV, GV | U006 | FR-05–FR-09, QĐ4–QĐ7, BM2 | **Tạ Quang Mạnh** |
| **S07** | **Hộp thoại Báo kết quả sai** | SV, GV | U010 | FR-14, QĐ10, GĐ-08 | **Tạ Quang Mạnh** |
| **S08** | **Xem trước bản PDF** | SV, GV | U007 | FR-11, QĐ7, BM2, GĐ-02 | **Tạ Quang Mạnh** |
| **S09** | Lịch sử kiểm tra | SV, GV | U008 | FR-12, QĐ8 | Lâm Duy Minh |
| **S10** | Kiểm tra hàng loạt | GV | U009 | FR-13, QĐ3, GĐ-10 | Lâm Duy Minh |
| **S11** | **Báo cáo trên điện thoại (360 px)** | SV, GV | U006 | FR-09, NFR-09 | **Tạ Quang Mạnh** |
| **S12** | **Hàng chờ duyệt báo lỗi** | Moderator | U011 | FR-15, QĐ10, GĐ-11 | **Tạ Quang Mạnh** |
| **S13** | **Quản lý kho trích dẫn ma và danh sách trích dẫn thật** | Moderator | U012 | FR-15, QĐ10 | **Tạ Quang Mạnh** |
| **S14** | **Quản lý người dùng và phân vai** | Quản trị viên | U013 | FR-01, FR-16 | **Tạ Quang Mạnh** |
| **S15** | **Quản lý hạn mức** | Quản trị viên | U014 | FR-16, QĐ1–QĐ3, GĐ-06 | **Tạ Quang Mạnh** |
| **S16** | **Thống kê lượt kiểm tra và chi phí API** | Quản trị viên | U015 | FR-17, NFR-10 | **Tạ Quang Mạnh** |
| **S17** | Từ chối quyền | SV (truy cập trái vai) | U009 (1a), U013 | FR-01, NFR-05 | Lê Tấn Phát |
| **S18** | **Báo cáo chế độ Học thuật nghiêm ngặt** | SV, GV | U006 (4a), U007 | FR-10, QĐ7 | **Tạ Quang Mạnh** |
| **S19** | Kích hoạt tài khoản qua email | Khách | U016 | FR-18, QĐ9 | Lê Tấn Phát |
| **S20** | Đặt lại mật khẩu | Người dùng đã đăng ký | U017 | FR-18, QĐ9 | Lê Tấn Phát |
| **S21** | Xóa tài khoản | Người dùng đã đăng ký | U018 | FR-18, QĐ8, GĐ-09 | Lê Tấn Phát |

---

### 5.3.2 Đặc tả chi tiết 10 màn hình phụ trách (Tạ Quang Mạnh)

#### 1. Màn hình S06 – Báo cáo kết quả
- **Vai trò:** Sinh viên, Giảng viên (chủ sở hữu lượt kiểm tra; kiểm tra quyền phía server theo `NFR-05`).
- **Use case & Yêu cầu:** `U006`; `FR-05`–`FR-09`, `QĐ4`–`QĐ7`, `BM2`, `NFR-06`.
- **Bố cục tổng thể (theo `BM2`):**
  1. **Thanh tiêu đề & Thông tin chung (Header):** Hiển thị Mã lượt kiểm tra (`Check ID`, ví dụ `VC-2026-00042`), tên tài liệu/tiêu đề lượt, thời điểm hoàn tất (`dd/mm/yyyy hh:mm:ss`), chế độ rủi ro (`Thông thường`), tên tài liệu nguồn đối chiếu (hoặc *"Không cung cấp"*), cùng nút **"Xuất PDF"** (mở `S08`).
  2. **Khối tóm tắt chỉ số (Summary Bar):** 4 thẻ thống kê: Tổng số mục (`N`), số lượng & % *Đã xác minh* (xanh lá), *Chưa xác minh được* (vàng/cam), *Mâu thuẫn với nguồn* (đỏ). Đảm bảo `Tổng = Đã xác minh + Chưa xác minh được + Mâu thuẫn với nguồn`.
  3. **Bố cục 2 cột đồng bộ:**
     - **Cột trái – Văn bản gốc tô màu:** Hiển thị văn bản gốc với các đoạn trích dẫn/câu trích/nhận định được tô màu nền theo nhãn; nhấp chuột vào đoạn tô màu sẽ cuộn và làm nổi bật đúng thẻ chi tiết ở cột phải.
     - **Cột phải – Danh mục chi tiết từng mục:** Xếp mặc định theo mức độ cảnh báo (nhãn *Mâu thuẫn với nguồn* và *Chưa xác minh được* ưu tiên dễ thấy, **tuyệt đối không ẩn mục nào** theo `QĐ7`).

- **Đặc tả thành phần giao diện:**

| Thành phần | Loại điều khiển | Dữ liệu & Hành vi | Ràng buộc |
|---|---|---|---|
| Thông tin lượt & Siêu dữ liệu truy vết | Text / Badge | Hiển thị Check ID, thời điểm, chế độ, phiên bản mô hình LLM, phiên bản prompt (`NFR-06`). | Chỉ chủ sở hữu lượt hoặc Moderator khi thẩm định mới xem được (`NFR-05`). |
| Bộ lọc nhanh theo nhãn | Filter Pills | Lọc tạm thời trên giao diện (*Tất cả*, *Mâu thuẫn với nguồn*, *Chưa xác minh được*, *Đã xác minh*); mặc định chọn *Tất cả*. | Không được lưu trạng thái ẩn mục khi xuất PDF (`QĐ7`). |
| Thẻ chi tiết mục (`ResultItem`) | Card | Gồm: STT & vị trí ký tự, phân loại (`Trích dẫn` / `Câu trích` / `Nhận định`), nội dung trích xuất, nhãn 3 trạng thái, lớp kiểm chứng (`Lớp 1`/`2`/`3`), mã lý do + giải thích tiếng Việt. | Nếu là Lớp 1 sai trường: hiện giá trị sai & giá trị đúng. Nếu là Lớp 2 khớp < 100%: tô sáng từ bị sửa (`QĐ6`). Nếu là Lớp 3: tối đa 5 gợi ý kèm ghi chú *"chỉ để tự tham khảo, không phải bằng chứng"* (`QĐ5`). |
| Liên kết nguồn | Hyperlink (`target="_blank"`) | Mở trực tiếp URL/DOI trên CrossRef, Semantic Scholar hoặc OpenAlex; hoặc vị trí trang/đoạn trong tài liệu nguồn. | 100% mục *Đã xác minh* ở Lớp 1 phải có link mở được (`NFR-06`). |
| Nút **"Báo kết quả sai"** | Button | Mở hộp thoại modal `S07` cho mục tương ứng. | Nếu mục này người dùng đã gửi báo lỗi trước đó, nút đổi thành trạng thái vô hiệu hóa **"Đã gửi, chờ duyệt"** (`U010` 1a). |
| Nút **"Xuất PDF"** | Primary Button | Gọi API tạo/xem trước PDF (`S08`). | Ghi nhận đủ 100% mục khớp màn hình. |

- **Các trạng thái màn hình:**
  - *Bình thường:* Hiển thị đầy đủ 3 nhóm nhãn.
  - *Lỗi truy cập / Không tồn tại (`U006` 2a):* Trả về HTTP 403/404, ghi nhật ký truy cập bị từ chối (`NFR-05`), không hiển thị dữ liệu.

---

#### 2. Màn hình S07 – Hộp thoại Báo kết quả sai
- **Vai trò:** Sinh viên, Giảng viên (chủ sở hữu báo cáo).
- **Use case & Yêu cầu:** `U010`; `FR-14`, `QĐ10`, **GĐ-08** (bổ sung trường *Đề xuất*).
- **Bố cục:** Hộp thoại Modal hiển thị đè lên `S06` hoặc `S18`.

| Thành phần | Loại điều khiển | Dữ liệu & Hành vi | Ràng buộc |
|---|---|---|---|
| Thông tin mục đang báo lỗi | Read-only Box | Hiển thị trích đoạn nội dung, nhãn hiện tại và mã lý do hệ thống đã gán. | Không cho chỉnh sửa. |
| **Phân loại lỗi** | Radio / Select (Bắt buộc) | 3 giá trị: `Nhãn sai`, `Nguồn đối chiếu sai`, `Khác`. | Bắt buộc chọn 1 giá trị (`U010` 4a). |
| **Đề xuất** *(Mới theo GĐ-08)* | Select / Text (Tùy chọn) | Cho phép người dùng chọn hướng đề xuất (ví dụ: *Đề xuất chuyển sang Đã xác minh*, *Đề xuất đưa vào Kho trích dẫn ma*, hoặc ghi rõ giá trị trường đúng đề xuất). | Đồng bộ với cột mới trong bảng `feedbacks` và cập nhật lại tài liệu `S07` của PA02. |
| **Ghi chú giải trình** | Textarea (Bắt buộc) | Mô tả lý do vì sao kết quả hệ thống bị sai. | Tối thiểu 10 ký tự, tối đa 1.000 ký tự. |
| **Bằng chứng xác thực** | URL Input / File Upload | Dán liên kết DOI/thư viện/NXB hoặc tải ảnh chụp trang bản quyền. | Nếu nhập URL phải đúng định dạng `http(s)://...` (`U010` 4a). |
| Nút **"Gửi báo lỗi"** | Primary Button | Lưu phiếu ở trạng thái *Chờ duyệt* (`QĐ10`), đóng modal, cập nhật nút trên mục thành *"Đã gửi, chờ duyệt"*. | **Không làm thay đổi nhãn kết quả gốc** ngay lập tức (`QĐ10`). |
| Nút **"Hủy"** | Secondary Button | Đóng modal, không lưu dữ liệu (`U010` 3a). | — |

---

#### 3. Màn hình S08 – Xem trước bản PDF
- **Vai trò:** Sinh viên, Giảng viên (chủ sở hữu lượt kiểm tra).
- **Use case & Yêu cầu:** `U007`; `FR-11`, `QĐ7`, `BM2`, **GĐ-02** (xác thực PDF bằng mã lượt, mã băm, QR).
- **Bố cục:** Khung xem trước tài liệu PDF (A4) kèm thanh công cụ phía trên (nút **"Tải tệp PDF"**, nút **"Đóng"**).
- **Nội dung trang PDF (theo `BM2` + `GĐ-02`):**
  1. **Phần đầu trang (Header & Xác thực):** Logo VeriCite, tiêu đề *"Báo cáo kết quả kiểm tra trích dẫn"*, Mã lượt (`Check ID`), thời điểm kiểm tra, người thực hiện, tên tài liệu, chế độ rủi ro (*Thông thường* hoặc *Học thuật nghiêm ngặt*).
  2. **Khối xác thực toàn vẹn (`GĐ-02`):** Mã QR Code dẫn tới URL xác thực báo cáo trên VeriCite + Mã băm SHA-256 rút gọn + Dấu thời gian xuất bản.
  3. **Khối tóm tắt:** Tổng số mục và phân bố số lượng/% theo 3 nhãn (khớp 100% với `S06`/`S18`).
  4. **Danh mục chi tiết toàn bộ các mục:** Hiển thị **100% các mục** (không ẩn mục nào theo `QĐ7`). Nếu xuất từ chế độ *Học thuật nghiêm ngặt* (`S18`), các mục khác *Đã xác minh* được đưa lên đầu mục *"Danh sách cần xử lý khẩn cấp"*.
  5. **Định dạng & Liên kết:** Phông `Be Vietnam Pro` hiển thị chuẩn tiếng Việt có dấu; các liên kết URL/DOI trong PDF bấm mở được trực tiếp (`FR-11`).
- **Trạng thái lỗi (`U007` 3b):** Nếu quá trình sinh PDF phía server (WeasyPrint theo `GĐ-12`) thất bại, hiển thị thông báo lỗi và nút *"Thử lại"*; dữ liệu báo cáo trên màn hình `S06` không bị ảnh hưởng.

---

#### 4. Màn hình S11 – Báo cáo trên điện thoại (360 px)
- **Vai trò:** Sinh viên, Giảng viên.
- **Use case & Yêu cầu:** `U006`; `FR-09`, `NFR-09` (hiển thị tốt từ chiều rộng `360 px`).
- **Đặc điểm thiết kế thích ứng (Responsive):**
  - Thanh điều hướng thu gọn thành menu hamburger; tiêu đề lượt kiểm tra và nút **"Xuất PDF"** xếp gọn không bị cắt chữ.
  - Khối tóm tắt 4 thẻ số liệu chuyển thành lưới `2×2`.
  - Hai cột của `S06` chuyển thành dạng **tab chuyển đổi hoặc xếp dọc**: Tab *"Văn bản tô màu"* và Tab *"Danh sách mục (N)"* để người dùng cuộn dọc thoải mái trên chiều rộng `360 px` mà không bị thanh cuộn ngang.
  - Mọi nhãn vẫn giữ đủ 3 yếu tố: màu + chữ + biểu tượng; nút *"Báo kết quả sai"* và liên kết nguồn có kích thước vùng chạm tối thiểu `44×44 px`.

---

#### 5. Màn hình S18 – Báo cáo chế độ Học thuật nghiêm ngặt
- **Vai trò:** Sinh viên, Giảng viên.
- **Use case & Yêu cầu:** `U006 (4a)`, `U007`; `FR-10`, `QĐ6`, `QĐ7`.
- **Điểm khác biệt so với `S06`:**
  - Huy hiệu chế độ ở Header hiển thị nổi bật: **`Học thuật nghiêm ngặt (Ngưỡng khớp 95%)`**.
  - Những câu trích có độ tương đồng từ `90%` đến `< 95%` (ví dụ `92%`) bị chuyển từ *Đã xác minh* sang nhãn ***Mâu thuẫn với nguồn*** kèm tô sáng từ khác biệt (`QĐ6`, `QĐ7`).
  - Danh sách chi tiết ở cột phải chia làm 2 nhóm rõ rệt:
    1. **Nhóm ưu tiên trên đầu:** *"Cần xử lý khẩn cấp (K)"* — gom toàn bộ mục *Mâu thuẫn với nguồn* và *Chưa xác minh được* lên đầu.
    2. **Nhóm bên dưới:** *"Đã xác minh (M)"* — vẫn hiển thị đầy đủ (`K + M = N`, **không ẩn mục nào** theo `QĐ7`).

---

#### 6. Màn hình S12 – Hàng chờ duyệt báo lỗi
- **Vai trò:** Moderator (chỉ `Moderator` truy cập được; kiểm tra RBAC phía server theo `NFR-05`).
- **Use case & Yêu cầu:** `U011`; `FR-15`, `QĐ10`, **GĐ-11** (`feedbacks.locked_at` khóa 30 phút).
- **Bố cục 2 phần (Danh sách hàng chờ + Khung thẩm định chi tiết):**
  - **Danh sách hàng chờ (bên trái / phía trên):** Lọc theo trạng thái (`Chờ duyệt`, `Đang thẩm định`, `Đã đóng`), hiển thị mã phiếu, trích đoạn ngắn, loại lỗi, trường *Đề xuất* (`GĐ-08`), thời gian gửi, và nhãn trạng thái khóa (nếu Moderator khác đang mở trong vòng 30 phút theo `GĐ-11`).
  - **Khung thẩm định chi tiết (bên phải / phía dưới):**
    - Hiển thị trích dẫn/mục bị báo, loại lỗi, giải trình của người dùng, trường *Đề xuất* (`GĐ-08`), bằng chứng đính kèm, bản ghi nguồn mà hệ thống đã khớp, cùng siêu dữ liệu tái hiện (`phiên bản LLM`, `phiên bản prompt`, `thời điểm tra cứu` theo `NFR-06`).
    - Khi Moderator bấm mở một phiếu *Chờ duyệt*, hệ thống tự chuyển trạng thái sang *Đang thẩm định* và bắt đầu đếm ngược thời gian khóa **30 phút** (`GĐ-11`, hiển thị bộ đếm thời gian giữ phiếu).
    - **3 nút quyết định (khớp Bảng 4.22 PA02):**
      1. **"Chấp nhận – Xác nhận là trích dẫn bịa":** Thêm vào *Kho trích dẫn ma*, ghi Audit log, đóng phiếu, thông báo người báo.
      2. **"Chấp nhận – Xác nhận là trích dẫn thật":** Gỡ khỏi *Kho trích dẫn ma* (nếu có), thêm vào *Danh sách trích dẫn thật đã xác nhận* (bắt buộc có trường liên kết/bằng chứng xác thực theo `U011` 5c), ghi Audit log, đóng phiếu.
      3. **"Từ chối báo lỗi":** Bắt buộc nhập lý do từ chối bằng tiếng Việt (`U011` 5a), không đổi kho tri thức, ghi Audit log, thông báo người báo.
    - Nút phụ **"Hoãn lại để kiểm tra thêm"**: Giải phóng khóa (`locked_at = NULL`), trả phiếu về trạng thái *Chờ duyệt*.

---

#### 7. Màn hình S13 – Quản lý kho trích dẫn ma và danh sách trích dẫn thật
- **Vai trò:** Moderator (`NFR-05`).
- **Use case & Yêu cầu:** `U012`; `FR-15`, `QĐ10`, `NFR-11`.
- **Bố cục:**
  - **2 Tab chuyển đổi:** Tab 1: *Kho trích dẫn ma* | Tab 2: *Danh sách trích dẫn thật đã xác nhận*.
  - **Thanh công cụ:** Ô tìm kiếm theo tiêu đề, tác giả, DOI hoặc dấu vân tay trích dẫn; nút **"Thêm mục mới"** (tùy chọn bổ sung trực tiếp có Audit log).
  - **Bảng dữ liệu:** Cột Thông tin mô tả trích dẫn (tác giả, năm, tiêu đề, nơi đăng, DOI), Mã vân tay (Fingerprint hash), Người thêm, Ngày thêm, **Bằng chứng xác thực** (bắt buộc ở Tab 2), và cột Thao tác (*Xem*, *Sửa*, *Chuyển kho*, *Gỡ bỏ*).
  - **Quy tắc ràng buộc (`U012`):**
    - Mọi thao tác Sửa, Chuyển kho (ví dụ chuyển từ Kho ma sang Danh sách thật), hoặc Gỡ bỏ đều mở hộp thoại bắt buộc nhập **Lý do** (`U012` 5b) và kiểm tra trùng lặp dấu vân tay (`U012` 5a).
    - Khi thêm/sửa/chuyển sang *Danh sách trích dẫn thật*, bắt buộc có trường **Bằng chứng** (`U012` 4a, 4b).
    - Khối/Tab phụ **"Nhật ký thay đổi (Audit log)"** hiển thị đầy đủ: Người thực hiện, Thời điểm, Hành động, Bản ghi bị tác động, Lý do.

---

#### 8. Màn hình S14 – Quản lý người dùng và phân vai
- **Vai trò:** Quản trị viên (`Admin`; `NFR-04`, `NFR-05`).
- **Use case & Yêu cầu:** `U013`; `FR-01`, `FR-16`.
- **Bố cục:**
  - **Thanh tìm kiếm & Lọc:** Tìm theo email/họ tên; lọc theo vai trò (`Sinh viên`, `Giảng viên`, `Moderator`, `Quản trị viên`) và trạng thái (`Chưa kích hoạt`, `Đang hoạt động`, `Bị khóa tạm thời`, `Bị khóa vĩnh viễn`).
  - **Bảng danh sách tài khoản:** Email, Họ tên, Vai trò hiện tại, Trạng thái, Ngày tạo, và nút thao tác.
  - **Khung/Modal chi tiết & thao tác tài khoản:**
    - Đổi vai trò (cấp/thu hồi vai `Giảng viên`, `Moderator`).
    - **Khóa tài khoản** (chuyển sang `Bị khóa vĩnh viễn`, lập tức hủy mọi phiên JWT đang hoạt động theo `U013` 8b) hoặc **Mở khóa tài khoản**.
    - **Xóa vĩnh viễn** (chỉ khả dụng với tài khoản đang bị khóa do vi phạm theo `U013`).
    - **Ràng buộc an toàn (`U013` 5a):** Vô hiệu hóa / từ chối thao tác tự khóa, tự thu hồi vai hoặc tự xóa chính tài khoản Quản trị viên đang đăng nhập; mọi thay đổi đều có hộp thoại xác nhận.

---

#### 9. Màn hình S15 – Quản lý hạn mức
- **Vai trò:** Quản trị viên (`NFR-05`).
- **Use case & Yêu cầu:** `U014`; `FR-16`, `QĐ1`–`QĐ3`, **GĐ-06** (hạn mức mặc định Giảng viên, Moderator, Quản trị viên là 20 lượt/ngày).
- **Bố cục 2 khối:**
  1. **Hạn mức mặc định theo vai trò:** Bảng cấu hình cho từng vai trò (`Sinh viên`: mặc định `10` lượt/ngày, `50` trích dẫn/lượt; `Giảng viên`, `Moderator`, `Quản trị viên`: mặc định `20` lượt/ngày theo **GĐ-06**, `50` trích dẫn/lượt; riêng Giảng viên có thêm hạn mức hàng loạt `30` tệp/đợt theo `QĐ3`). Cho phép chỉnh sửa và bấm **"Lưu"**.
  2. **Hạn mức riêng theo tài khoản cá biệt:** Ô tìm kiếm email người dùng, nút **"Thiết lập hạn mức riêng"** (nhập số lượt/ngày và số trích dẫn/lượt), danh sách các tài khoản đang có ngoại lệ và nút **"Khôi phục về mặc định theo vai"**.
- **Ràng buộc kiểm tra (`U014` 5a):** Chỉ chấp nhận số nguyên dương và không vượt trần tối đa của một lượt kiểm tra (`QĐ2`); thay đổi có hiệu lực ngay ở lượt kiểm tra kế tiếp; lượt lỗi hệ thống nội bộ không bị trừ hạn mức (`FR-16`).

---

#### 10. Màn hình S16 – Thống kê lượt kiểm tra và chi phí API
- **Vai trò:** Quản trị viên (`NFR-05`).
- **Use case & Yêu cầu:** `U015`; `FR-17`, `NFR-10`.
- **Bố cục Dashboard:**
  - **Bộ lọc thời gian:** Chọn nhanh *Hôm nay* (mặc định khi mở trang theo `U015`), *7 ngày qua*, *30 ngày qua*, hoặc *Khoảng ngày tùy chọn*.
  - **Banner cảnh báo ngân sách (Conditional Alert):** Khi chi phí ước tính tiêu thụ token LLM đạt hoặc vượt **80% ngân sách trần** (ví dụ `≥ $8,00 / $10,00` theo `NFR-10`), tự động hiển thị banner viền đỏ nổi bật ở đầu trang (`U015` 2a).
  - **Các thẻ KPI tổng quan:** Tổng số lượt kiểm tra, Tổng số token LLM đã dùng, Chi phí ước tính (USD / VNĐ) và % so với ngân sách trần, Tỷ lệ trúng bộ nhớ đệm Redis (cache hit rate).
  - **Biểu đồ & Bảng chi tiết:**
    - Biểu đồ phân bố số lượng mục theo 3 nhãn (*Đã xác minh*, *Chưa xác minh được*, *Mâu thuẫn với nguồn*).
    - Bảng tình trạng gọi CSDL học thuật mở (`CrossRef`, `Semantic Scholar`, `OpenAlex`): tổng số lượt gọi, tỷ lệ thành công (%), tỷ lệ lỗi / timeout (%).
  - **Trạng thái rỗng (`U015` 4a):** Nếu khoảng thời gian chọn không có lượt nào, hiển thị các chỉ số bằng `0` kèm thông báo *"Không có lượt kiểm tra trong khoảng thời gian này"*.

---

## Phần 5. Checklist rà chéo phần của Lê Tấn Phát (Chuẩn bị trước khi ghép)

Theo bảng rà chéo tại Mục 1 của `phan-cong-nhom-PA03-PA04.md`, Tạ Quang Mạnh có nhiệm vụ rà chéo phần của Lê Tấn Phát (**Mục 3.1–3.3** và màn hình tài khoản **S02, S03, S17, S19–S21**) đối chiếu với `NFR-04` và `NFR-05`. Khi nhận bản thảo từ Phát, kiểm tra các điểm sau:

- [ ] **TLS/HTTPS (`NFR-04`):** Kiến trúc triển khai Docker Compose (Mục 3.2) có reverse proxy ép HTTPS (TLS 1.2+) và chuyển hướng HTTP → HTTPS.
- [ ] **Mật khẩu & Brute-force (`NFR-04`, `QĐ9`):** `S02` và `S20` áp dụng tối thiểu 8 ký tự, chặn mật khẩu phổ biến/lộ lọt (NIST SP 800-63B), không ép tổ hợp ký tự phức tạp; Mục 3.2/3.3 nêu rõ băm `Argon2id` có salt ngẫu nhiên; `S03` thể hiện khóa tạm thời 15 phút sau 5 lần sai liên tiếp.
- [ ] **Vòng đời tài khoản (`FR-18`, `GĐ-09`):** `S19` (token kích hoạt 24h, gửi lại có giới hạn), `S20` (token đặt lại 30 phút, thông báo giống nhau không lộ email đã đăng ký, hủy phiên cũ), `S21` (nhập mật khẩu hiện tại, sai tính vào bộ đếm 5 lần; xóa hẳn theo `GĐ-09`).
- [ ] **Kiểm soát truy cập & Không gửi PII sang LLM (`NFR-05`, `QĐ8`):** Mục 3.1–3.3 có tầng kiểm tra RBAC phía máy chủ, ghi nhật ký truy cập trái quyền (`S17`), có bước loại bỏ thông tin định danh cá nhân (tên, email) trước khi gửi văn bản sang LLM, và tiến trình dọn dẹp tệp sau 30 ngày (`GĐ-03`).
