# Hướng dẫn giải PHẦN THỰC HÀNH – Thi cuối kỳ Nhập môn CNPM (CSC13002)

> Thầy viết tài liệu này sau khi đọc **4 đề thi** trong thư mục `CuoiKi/` (HK1 2020-21, 2022-23, 2024-25, 2025-26), các slide **LT02, LT04, LT07, LT08**, bốn **Template #0–#3** của bộ môn, và các bài nhóm em đã làm (BT04 MiniSRS, PA02 đặc tả UC, BT08 thiết kế dữ liệu & UI, BTTL tuần 7 kiến trúc, BT09 kiểm thử).
> Mục tiêu: em nắm **quy trình**, chứ không học thuộc đáp án của một đề. Đề 2024-25 (*Ứng dụng tổ chức & khám phá tri thức*) được giải mẫu xuyên suốt tài liệu.

---

## 0. Đề thi thực hành thật ra hỏi gì?

### 0.1 Thống kê 4 đề

| Dạng câu hỏi | 2020-21 (COVID) | 2022-23 (Họp trực tuyến) | 2024-25 (Tri thức/LLM) | 2025-26 (Tín nhiệm MRS) |
|---|:-:|:-:|:-:|:-:|
| A. Liệt kê mong muốn (user story) / YC chức năng – phi chức năng | ✔ (20 mong muốn; 3 CN + 2 PCN) | ✔ (10 mong muốn, ≥3 PCN) | | |
| B. Vẽ sơ đồ Use case | | ✔ | ✔ | ✔ |
| C. **Đặc tả Use case** | ✔ | ✔ | ✔ | ✔ |
| D. Kiến trúc phần mềm (đề xuất, vẽ, giải thích) / Component diagram | ✔ | | ✔ | ✔ |
| E. Kế hoạch dự án (nhân sự, thời gian, chi phí) | ✔ | | ✔ | |
| F. Mô hình dữ liệu (ERD / Class diagram) | | ✔ | | |
| G. Test case | | ✔ (≥5 TC, 2 chức năng) | | ✔ (≥2 TC) |
| H. Thiết kế giao diện (di động) | | | | ✔ |

**Ba kết luận em phải nhớ:**

1. **Đặc tả Use case có trong cả 4/4 đề.** Đây là phần chắc chắn phải luyện đến mức viết trơn tru trong 15 phút.
2. Đề luôn là **một mô tả nghiệp vụ dài 1 trang** rồi hỏi 3–5 "lát cắt" của vòng đời phần mềm. Các lát cắt này **trùng khớp với 4 template đồ án** của bộ môn:

   | Template | Nội dung | Dạng câu thi tương ứng | Em đã luyện ở |
   |---|---|---|---|
   | #0 Project Proposal | Bài toán, giải pháp, kế hoạch phát triển, nhân sự & chi phí | E, D | Đồ án VeriCite (PA01) |
   | #1 Phân tích | Stakeholder, YC chức năng/phi chức năng, sơ đồ UC, đặc tả UC, prototype | A, B, C, H | BT04, PA02 |
   | #2 Thiết kế | Mô hình quan niệm, kiến trúc, dữ liệu, giao diện | D, F, H | BT08, BTTL tuần 7 |
   | #3 Kiểm thử | Danh sách và đặc tả test case | G | BT09 |

3. Đề mới có xu hướng **gắn yếu tố thời sự**: AI/LLM, tích hợp đối tác qua API, mạng xã hội, đa nền tảng (web + di động). Đây chính là các **actor hệ thống ngoài** và là gốc của **yêu cầu phi chức năng**. Đọc đề mà bỏ qua chúng là mất điểm ở cả sơ đồ UC lẫn kiến trúc.

### 0.2 Phân bổ thời gian (90 phút, thực hành chiếm 5–6 điểm)

| Việc | Thời gian |
|---|---|
| Lý thuyết (Phần I) | 20 phút |
| **Đọc và bóc tách đề thực hành** (mục 1) | **8–10 phút** (đừng bỏ bước này) |
| Mỗi câu thực hành | khoảng **10 phút cho mỗi điểm** |
| Tự đánh giá (Phần III) | 5 phút |
| Soát lại | 5 phút |

Nên làm theo thứ tự: **bóc tách → sơ đồ UC → đặc tả UC → kiến trúc → kế hoạch / test case**. Các câu sau dùng lại kết quả của câu trước (actor, use case, quy tắc), nên em không phải nghĩ lại từ đầu.

---

## 1. Bước nền: đọc đề như một BA (Business Analyst)

Mọi câu thực hành đều dựng trên **một phiếu bóc tách** em làm ở nháp. Dùng **5 màu bút (hoặc 5 ký hiệu)** khi đọc đề:

| Gạch dưới cái gì | Thành phần thu được | Dùng cho câu |
|---|---|---|
| **Danh từ chỉ người / vai trò / hệ thống bên ngoài** | **Actor** | Sơ đồ UC, kiến trúc |
| **Động từ + đối tượng thể hiện mục tiêu** ("tạo sổ tay", "mời bạn bè") | **Use case** | Sơ đồ UC, kế hoạch (WBS), test |
| **Danh từ chỉ vật được lưu trữ** ("sổ tay", "nguồn", "phản hồi") | **Thực thể dữ liệu** | ERD, kiến trúc (data layer) |
| **Con số, thời hạn, điều kiện, quyền hạn** ("3 ngày", "chỉ chủ nhân…") | **Quy tắc nghiệp vụ (BR)** | **Luồng thay thế**, **test case biên** |
| **Nền tảng, chất lượng, quy mô** ("Web", "di động", "toàn thành phố", "LLM của Google") | **Yêu cầu phi chức năng (NFR)** | **Lý do chọn kiến trúc**, ràng buộc trong đặc tả |

### 1.1 Áp dụng vào đề 2024-25

**Actor**

| Actor | Loại | Ghi chú |
|---|---|---|
| Khách (chưa đăng nhập) | Người | Chỉ đăng ký, đăng nhập |
| Người dùng (đã đăng nhập) | Người | Tạo sổ tay, nhận và xác nhận lời mời |
| Chủ sổ tay | Người, **kế thừa** từ Người dùng | Người tạo sổ tay; có thêm quyền quản trị |
| Thành viên sổ tay | Người, **kế thừa** từ Người dùng | Đã xác nhận lời mời |
| Hệ thống LLM của Google | **Hệ thống ngoài** | Tóm tắt nguồn, sinh câu trả lời |
| Mạng xã hội | **Hệ thống ngoài** | Chia sẻ phản hồi |
| (Dịch vụ Email/Thông báo) | Hệ thống ngoài, *giả định* | Gửi lời mời; đề chỉ nói "nhận được yêu cầu xác nhận" |

**Use case** (động từ + đối tượng): Đăng ký tài khoản · Đăng nhập · **Tạo sổ tay điện tử** · Thêm nguồn tri thức · Tóm tắt nguồn tri thức · Hỏi đáp trên sổ tay · Đánh giá phản hồi · Lưu phản hồi · Xoá phản hồi đã lưu · Chia sẻ phản hồi lên MXH · Mời bạn bè · Xác nhận lời mời · Rời sổ tay · Loại bỏ nguồn tri thức · Loại bỏ thành viên · Xem thống kê đóng góp.

**Quy tắc nghiệp vụ**

- BR1: Sổ tay phải có tên (bắt buộc nhập đầu tiên).
- BR2: Nguồn hợp lệ gồm URL trang web, URL video YouTube, tệp pdf/doc, đoạn văn bản.
- BR3: Sau khi cung cấp nguồn xong, hệ thống **tự động** gọi LLM Google tóm tắt và lưu tóm tắt.
- BR4: Lời mời có hiệu lực **3 ngày**; quá hạn thì không tham gia được.
- BR5: Chỉ **chủ sổ tay** được loại bỏ nguồn, loại bỏ thành viên, xem thống kê.
- BR6: Thành viên được thêm nguồn, hỏi đáp, đánh giá và lưu phản hồi, và **rời sổ tay bất kỳ lúc nào**.

**Thực thể dữ liệu:** Người dùng, Sổ tay, Thành viên sổ tay (vai trò), Lời mời, Nguồn tri thức (loại, nội dung, tóm tắt), Câu hỏi, Phản hồi (đánh giá, đã lưu), Lượt chia sẻ, Thống kê hoạt động.

**NFR ngầm trong đề:** chạy trên **Web**; **nhiều người cùng cộng tác** trên một sổ tay; **phụ thuộc dịch vụ LLM bên ngoài** (độ trễ, giới hạn lượt gọi, lỗi mạng); **tải tệp lên**; **phân quyền** chủ/thành viên; **riêng tư** (sổ tay không lộ cho người ngoài).

> 💡 **Mẹo của thầy:** chỗ nào đề **không nói rõ** (độ dài tên? dung lượng tệp? tên trùng được không?), em **tự đặt giả định và ghi chữ "Giả định:"** ngay trong bài. Giám khảo chấm điểm cho sự hợp lý và nhất quán, không trừ điểm vì giả định, chỉ trừ khi em bỏ trống hoặc mâu thuẫn.

---

## 2. Dạng A: Liệt kê mong muốn (user story) và YC chức năng / phi chức năng

### 2.1 Công thức

- **Mong muốn (nhu cầu)**: *"Là **‹vai trò›**, tôi mong muốn **‹khả năng›** để **‹lợi ích›**."*
- **Yêu cầu**: viết lại thành khả năng/ràng buộc của phần mềm (LT04: *nhu cầu → mục tiêu*, *yêu cầu → đáp ứng của phần mềm*).
- **Yêu cầu chức năng** = có tương tác người dùng–hệ thống, dùng được. **Yêu cầu phi chức năng** = ràng buộc, ứng xử.

### 2.2 Danh mục NFR để không bao giờ bí (theo LT04)

| Nhóm (LT04) | Thuộc tính | Cách viết cho **đo được** |
|---|---|---|
| Ràng buộc sản phẩm | Hiệu năng | "phản hồi ≤ 3 giây cho 95% yêu cầu" |
| | Khả năng chịu tải | "phục vụ 10.000 người dùng đồng thời" |
| | Độ tin cậy, sẵn sàng | "hoạt động 99,5% thời gian/tháng" |
| | Bảo mật | "mật khẩu băm bằng bcrypt; khoá phiên sau 30 phút không thao tác" |
| | Tiện dụng | "người dùng mới tạo được sổ tay trong ≤ 3 thao tác" |
| Ràng buộc nghiệp vụ | Quy trình, chuẩn | "tuân thủ quy định bảo vệ dữ liệu cá nhân" |
| Ràng buộc môi trường | Thiết bị, nền tảng, hệ thống khác | "chạy trên Chrome/Edge/Safari 2 phiên bản gần nhất"; "kết nối Gemini API qua HTTPS" |

> ❌ **Bị trừ điểm:** "Ứng dụng phải nhanh", "bảo mật tốt". Câu không có con số thì không kiểm thử được (LT04: đặc tả tốt phải *testable*).

### 2.3 Ví dụ cho đề 2024-25

| # | Mong muốn | Loại |
|---|---|---|
| 1 | Là sinh viên, tôi mong muốn dán một đường dẫn YouTube vào sổ tay để hệ thống tóm tắt bài giảng giúp tôi. | CN |
| 2 | Là chủ sổ tay, tôi mong muốn xem ai đã đóng góp bao nhiêu nguồn để đánh giá mức độ tham gia của nhóm. | CN |
| 3 | Là thành viên, tôi mong muốn rời một sổ tay khi không còn cần để danh sách sổ tay của tôi gọn hơn. | CN |
| 4 | Là người dùng, tôi mong muốn câu trả lời ghi rõ trích từ nguồn nào để tôi kiểm chứng lại. | CN |
| 5 | Là người dùng, tôi mong muốn câu trả lời xuất hiện trong ≤ 10 giây sau khi gửi câu hỏi. | **PCN – hiệu năng** |
| 6 | Là chủ sổ tay, tôi mong muốn người không được mời không thể xem nội dung sổ tay của tôi kể cả khi biết đường dẫn. | **PCN – bảo mật** |
| 7 | Là người dùng, tôi mong muốn tải được tệp pdf tới 50 MB mà không bị lỗi. | **PCN – môi trường/dung lượng** |

---

## 3. Dạng B: Vẽ sơ đồ Use case

### 3.1 Quy trình 6 bước

1. Vẽ **khung hệ thống** (hình chữ nhật), ghi tên hệ thống ở cạnh trên.
2. **Actor người** đặt bên **trái**, **actor hệ thống ngoài** đặt bên **phải** (vẽ hình người hoặc hộp có ghi «system»).
3. Nối mỗi actor với các use case nó **khởi động** bằng **đường thẳng không mũi tên** (association).
4. Rút phần dùng chung ra thành **«include»**: mũi tên đứt nét **từ UC gốc → UC được bao gồm**, phần này **luôn** chạy khi UC gốc chạy.
5. Rút phần tuỳ chọn ra thành **«extend»**: mũi tên đứt nét **từ UC mở rộng → UC gốc**, chỉ chạy **khi có điều kiện** (ghi điều kiện cạnh mũi tên).
6. Vai trò có chung quyền thì dùng **kế thừa** (mũi tên tam giác rỗng từ actor con lên actor cha), giúp bớt rất nhiều đường nối.

### 3.2 Lỗi hay gặp (từ bài giảng tuần 4)

- Vẽ UC theo thao tác kỹ thuật "Thêm/Sửa/Xoá" thay vì **mục tiêu của actor**.
- Nhầm **stakeholder** với **actor**: người không thao tác trực tiếp thì không phải actor.
- **Vẽ ngược chiều** mũi tên include/extend.
- Dùng include/extend để **chia bước**, trong khi các bước thuộc về **đặc tả**, không thuộc sơ đồ.
- Quên **hệ thống ngoài** (LLM, cổng thanh toán, API đối tác, mạng xã hội).
- Tự kiểm tra cuối: **mỗi UC có ≥ 1 actor, mỗi actor có ≥ 1 UC**.

### 3.3 Sơ đồ mẫu cho đề 2024-25

Trên giấy em vẽ hình người và elip. Bản ASCII dưới đây giữ đúng **vị trí và quan hệ**:

```
                 ┌──────────── Ứng dụng hỗ trợ tổ chức & khám phá tri thức ────────────┐
                 │                                                                      │
   Khách ────────┼── (Đăng ký tài khoản)                                                 │
                 │── (Đăng nhập)                                                         │
                 │                                                                      │
   Người dùng ───┼── (Tạo sổ tay điện tử) ┄«include»┄▶ (Thêm nguồn tri thức)             │
      △  △       │── (Xác nhận lời mời)                                                  │
      │  │       │                                                                      │
      │  │       │   (Thêm nguồn tri thức) ┄«include»┄▶ (Tóm tắt nguồn tri thức) ────────┼── «system»
      │  │       │                                                                      │   Google LLM
   Người tham ───┼── (Thêm nguồn tri thức)                                               │      │
   gia sổ tay    │── (Hỏi đáp trên sổ tay) ┄«include»┄▶ (Sinh phản hồi từ nguồn) ────────┼──────┘
    △      △     │      ▲            ▲                                                   │
    │      │     │  «extend»     «extend»                                                │
    │      │     │ (Đánh giá     (Lưu phản hồi)                                          │
    │      │     │  phản hồi)                                                            │
    │      │     │── (Xem phản hồi đã lưu) ◀┄«extend»┄ (Chia sẻ lên MXH) ────────────────┼── «system»
    │      │     │                        ◀┄«extend»┄ (Xoá phản hồi đã lưu)             │   Mạng xã hội
    │      │     │                                                                      │
 Thành viên ─────┼── (Rời sổ tay)                                                        │
    │            │                                                                      │
 Chủ sổ tay ─────┼── (Mời bạn bè) ────────────────────────────────────────────────────────┼── «system»
                 │── (Loại bỏ nguồn tri thức)                                            │   Email/Thông báo
                 │── (Loại bỏ thành viên)                                                │
                 │── (Xem thống kê đóng góp & khai thác)                                 │
                 └──────────────────────────────────────────────────────────────────────┘
   Kế thừa: Chủ sổ tay, Thành viên ──▷ Người tham gia sổ tay ──▷ Người dùng
```

**Giải thích để ghi kèm (được điểm trình bày):**

- *Tạo sổ tay* **include** *Thêm nguồn*, vì đề yêu cầu người dùng phải cung cấp nguồn khi tạo. *Thêm nguồn* **include** *Tóm tắt*, vì đề ghi "tự động" tóm tắt.
- *Đánh giá* và *Lưu phản hồi* là **extend** của *Hỏi đáp*, vì người dùng **có thể** làm hoặc không.
- Actor **Người tham gia sổ tay** (cha của Chủ và Thành viên) giúp không phải nối lặp các UC dùng chung.

---

## 4. Dạng C: Đặc tả Use case ⭐ (có trong 4/4 đề)

### 4.1 Mẫu bảng (Template #1, bổ sung theo bài giảng tuần 4)

| Mục | Viết gì |
|---|---|
| **Mã & Tên** | UC-xx + động từ + đối tượng (khớp đúng tên trên sơ đồ) |
| **Tóm tắt** | 1–2 câu: ai làm gì, đạt kết quả gì |
| **Actor chính / phụ** | Actor khởi động / actor tham gia (thường là hệ thống ngoài) |
| **Kích hoạt (Trigger)** | Sự kiện bắt đầu UC |
| **Tiền điều kiện** | Điều phải đúng **trước** khi bắt đầu |
| **Hậu điều kiện** | Trạng thái hệ thống **sau** khi xong: tách *thành công* và *thất bại* |
| **Luồng chính** | Các bước đánh số, **xen kẽ Actor ↔ Hệ thống**, mỗi bước một hành động |
| **Luồng thay thế / ngoại lệ** | Đánh số theo bước phát sinh (`3a`, `6b`…), ghi rõ **quay về bước nào** hoặc **kết thúc** |
| **Quy tắc nghiệp vụ** | BR lấy từ phiếu bóc tách |
| **Ràng buộc phi chức năng** | NFR liên quan riêng UC này |

### 4.2 Bốn câu hỏi để "đẻ" ra luồng thay thế (chỗ phân loại điểm cao/thấp)

Với **mỗi bước hệ thống kiểm tra/xử lý** trong luồng chính, hỏi:

1. **Dữ liệu sai hoặc thiếu thì sao?** (rỗng, sai định dạng, vượt giới hạn)
2. **Quy tắc nghiệp vụ bị vi phạm thì sao?** Mỗi con số trong đề tạo ra một nhánh (3 ngày, 30 ngày, ≥ 18 tuổi…).
3. **Hệ thống ngoài lỗi thì sao?** (LLM timeout, API đối tác không phản hồi)
4. **Actor huỷ giữa chừng thì sao?**

### 4.3 Bài giải mẫu: Đặc tả UC "Tạo sổ tay điện tử" (đề 2024-25, câu II.2b)

| Mục | Nội dung |
|---|---|
| **Mã & Tên** | UC-03 · Tạo sổ tay điện tử |
| **Tóm tắt** | Người dùng tạo một sổ tay mới, đặt tên và cung cấp các nguồn tri thức. Hệ thống tự động gọi LLM của Google tóm tắt từng nguồn và lưu tóm tắt vào sổ tay. |
| **Actor chính** | Người dùng (đã đăng nhập) |
| **Actor phụ** | Hệ thống LLM của Google |
| **Kích hoạt** | Người dùng chọn chức năng "Tạo sổ tay mới". |
| **Tiền điều kiện** | Người dùng đã đăng nhập thành công. |
| **Hậu điều kiện – thành công** | Sổ tay mới được lưu, người tạo được ghi nhận là **Chủ sổ tay**. Mỗi nguồn hợp lệ được lưu kèm bản tóm tắt (hoặc trạng thái "Chưa tóm tắt" nếu LLM lỗi). |
| **Hậu điều kiện – thất bại** | Không có sổ tay nào được tạo, không có dữ liệu nào thay đổi. |

**Luồng chính**

1. Người dùng chọn "Tạo sổ tay mới".
2. Hệ thống hiển thị ô nhập tên sổ tay.
3. Người dùng nhập tên và xác nhận.
4. Hệ thống kiểm tra tên hợp lệ (BR1), tạo sổ tay ở trạng thái "Nháp", gán người dùng làm Chủ sổ tay, rồi hiển thị màn hình thêm nguồn.
5. Người dùng chọn loại nguồn (URL web / URL YouTube / tải tệp pdf, doc / dán đoạn văn bản) và cung cấp nội dung tương ứng.
6. Hệ thống kiểm tra nguồn hợp lệ (BR2), trích xuất nội dung văn bản và hiển thị nguồn trong danh sách nguồn của sổ tay.
7. Người dùng lặp lại bước 5–6 cho đến khi đủ nguồn, rồi chọn "Hoàn tất".
8. Hệ thống gửi nội dung từng nguồn đến LLM của Google kèm yêu cầu tóm tắt.
9. LLM của Google trả về bản tóm tắt cho từng nguồn.
10. Hệ thống lưu bản tóm tắt vào sổ tay, chuyển sổ tay sang trạng thái "Hoạt động" và hiển thị trang sổ tay cùng các tóm tắt. Use case kết thúc.

**Luồng thay thế / ngoại lệ**

- **3a.** Tên để trống hoặc dài quá 100 ký tự: hệ thống báo lỗi ngay tại ô nhập, quay lại bước 3.
- **3b.** Người dùng chọn "Huỷ": hệ thống không tạo sổ tay, use case kết thúc (hậu điều kiện thất bại).
- **6a.** URL không truy cập được, hoặc không phải video YouTube hợp lệ: hệ thống thông báo "Không đọc được nguồn", quay lại bước 5.
- **6b.** Tệp không phải pdf/doc/docx, hoặc vượt 50 MB: hệ thống thông báo định dạng/dung lượng cho phép, quay lại bước 5.
- **6c.** Đoạn văn bản rỗng: hệ thống yêu cầu nhập nội dung, quay lại bước 5.
- **7a.** Người dùng chọn "Hoàn tất" khi chưa có nguồn nào: hệ thống nhắc "Cần ít nhất 1 nguồn tri thức", quay lại bước 5.
- **7b.** Người dùng rời trang trước khi hoàn tất: sổ tay được giữ ở trạng thái "Nháp", lần sau mở lại sẽ tiếp tục từ bước 5.
- **8a.** LLM không phản hồi sau 60 giây hoặc trả lỗi: hệ thống vẫn lưu nguồn với trạng thái "Chưa tóm tắt", thông báo cho người dùng và cho phép bấm "Tóm tắt lại" sau. Tiếp tục bước 10.

**Quy tắc nghiệp vụ:** BR1 tên bắt buộc, 1–100 ký tự (*giả định*: được phép trùng tên với sổ tay khác). BR2 chỉ nhận 4 loại nguồn đã nêu, tệp ≤ 50 MB (*giả định*).

**Ràng buộc phi chức năng:** tóm tắt mỗi nguồn trả về ≤ 30 giây trong điều kiện bình thường. Tệp tải lên truyền qua HTTPS. Khoá API của LLM chỉ lưu ở máy chủ, không gửi về trình duyệt.

> 🔍 **Tự chấm:** luồng chính 8–12 bước, **có ít nhất 1 bước** tương tác với actor phụ, **mỗi con số trong đề** đều xuất hiện trong luồng thay thế hoặc BR, **mỗi nhánh có điểm quay về**. Đủ 4 điều này là đạt mức điểm tối đa.

---

## 5. Dạng D: Kiến trúc phần mềm (đề xuất, vẽ, giải thích lý do / Component diagram)

### 5.1 Phương pháp của môn (LT08): "bổ dọc" rồi "bổ ngang"

1. **Bổ dọc**: chia hệ thống thành **phân hệ (sub-system)**, mỗi phân hệ gom một nhóm chức năng liên quan. Tiêu chí: **theo người dùng / bảo mật** (phân hệ cho từng nhóm actor) và **chức năng dùng chung**.
2. **Bổ ngang**: chọn **mô hình kiến trúc** để phân tầng xử lý. Các mô hình đã học:

| Mô hình | Đặc điểm | Ưu | Nhược | **Dấu hiệu trong đề để chọn** |
|---|---|---|---|---|
| Một lớp | Không phân tầng | Dễ làm, nhanh | Khó bảo trì, khó chia sẻ dữ liệu | Ứng dụng cá nhân, một máy (hiếm gặp trong đề) |
| Client–Server (2 tầng) | Client dùng dịch vụ, server giữ dữ liệu; tương tác 1 chiều client→server | Dữ liệu chia sẻ và đồng bộ; dễ bảo trì | Chi phí triển khai; tốc độ phụ thuộc mạng | **Nhiều người dùng chung dữ liệu**, "Web", "di động" |
| **3 tầng / N tầng** | Presentation – Business – Data; quy tắc "thang máy": **không gọi vượt tầng** | Tách biệt trách nhiệm, thay một tầng không ảnh hưởng tầng khác | Nhiều lớp, độ trễ tăng | **Hầu hết đề web/di động**; nghiệp vụ nhiều quy tắc |
| Peer-to-Peer | Mỗi nút vừa là client vừa là server | Không cần server trung tâm | Khó lập trình, khó quản lý dữ liệu | Cộng tác khi **mất server** (BTTL tuần 7, V4) |
| + Web service / Middleware | Gọi dịch vụ ngoài qua Internet | Tái sử dụng (LLM, bản đồ, thanh toán) | Phụ thuộc bên thứ ba | Đề có **LLM, MXH, API đối tác** |

> Như BTTL tuần 7 đã nhấn mạnh: *Client–Server, N-tầng, MVC có thể **cùng tồn tại***. Client–Server nói về **phân bố triển khai**, N-tầng nói về **phân lớp trách nhiệm**. Một bài đạt điểm cao thường ghi: **"Client–Server, phía server tổ chức theo kiến trúc 3 tầng (+ tầng tích hợp dịch vụ ngoài)"**.

### 5.2 Công thức viết "lý do chọn kiến trúc": NFR → quyết định → lợi ích

Mỗi lý do phải **trích một chi tiết của đề**. Lý do chung chung như "dễ bảo trì" không có điểm.

### 5.3 Bài giải mẫu đề 2024-25 (câu II.3)

**Đề xuất:** Client–Server, phía server tổ chức theo **kiến trúc phân tầng** gồm 4 tầng: Giao tiếp (API) – Nghiệp vụ – Tích hợp dịch vụ ngoài – Truy cập dữ liệu.

```
┌──────────────────────────── CLIENT: Trình duyệt Web ─────────────────────────────┐
│  Web App: Màn hình Sổ tay · Nguồn tri thức · Chat hỏi đáp · Cộng tác · Tài khoản   │
└────────────────────────────────────────┬──────────────────────────────────────────┘
                                         │ HTTPS / REST (JSON)
┌────────────────────────────────────────▼──────────────────────────────────────────┐
│ ① TẦNG GIAO TIẾP (API): định tuyến · xác thực phiên (token) · kiểm tra quyền        │
├─────────────────────────────────────────────────────────────────────────────────────┤
│ ② TẦNG NGHIỆP VỤ                                                                    │
│   [Tài khoản] [Sổ tay] [Nguồn tri thức] [Hỏi đáp] [Cộng tác & Lời mời]               │
│   [Phản hồi đã lưu] [Thống kê]                                                      │
├─────────────────────────────────────────────────────────────────────────────────────┤
│ ③ TẦNG TÍCH HỢP: [LLM Adapter] [Trích xuất nội dung web/YouTube/pdf] [MXH] [Email]   │
├─────────────────────────────────────────────────────────────────────────────────────┤
│ ④ TẦNG TRUY CẬP DỮ LIỆU (Repository)                                                │
└──────────┬──────────────────────┬──────────────────────────┬──────────────────────┘
           ▼                      ▼                          ▼
   [CSDL quan hệ]          [Kho lưu tệp]            [Chỉ mục tìm kiếm ngữ nghĩa]
   người dùng, sổ tay,     pdf/doc đã tải lên       đoạn nội dung nguồn, dùng để tra
   lời mời, phản hồi                                cứu đoạn liên quan trước khi hỏi LLM
                                  ⇅ Internet
          Dịch vụ ngoài: Google LLM API · API chia sẻ MXH · Dịch vụ Email
```

**Mô tả thành phần** (đề hỏi "mô tả từng thành phần và sự kết nối" thì làm đúng dạng bảng này):

| Thành phần | Trách nhiệm | Kết nối với |
|---|---|---|
| Web App | Hiển thị, nhận thao tác, gọi API | Tầng ① qua HTTPS |
| Tầng giao tiếp | Nhận yêu cầu, xác thực, kiểm tra quyền chủ/thành viên | Client; tầng ② |
| Sổ tay / Nguồn tri thức | Tạo sổ tay, kiểm tra nguồn, điều phối tóm tắt | ③ (trích xuất, LLM); ④ |
| Hỏi đáp | Tìm đoạn liên quan trong chỉ mục, gửi kèm câu hỏi cho LLM, lưu phản hồi | ③ (LLM); ④ |
| Cộng tác & Lời mời | Gửi lời mời, kiểm hạn 3 ngày, thêm/xoá thành viên | ③ (Email); ④ |
| Thống kê | Tổng hợp đóng góp và khai thác theo thành viên | ④ |
| LLM Adapter | Bọc lời gọi Google LLM: định dạng prompt, timeout, thử lại | Google LLM API |
| Repository | Đọc/ghi dữ liệu, che giấu loại CSDL | CSDL, kho tệp, chỉ mục |

**Lý do lựa chọn** (đề yêu cầu ≥ 2, nên viết 3–4):

1. **Nhiều người cùng cộng tác trên một sổ tay** (đề: mời bạn bè cùng bổ sung nguồn, hỏi đáp) → dữ liệu phải **tập trung ở server** để mọi thành viên thấy cùng một trạng thái. Đây chính là điểm mạnh của Client–Server.
2. **Phụ thuộc LLM của Google** → tách **tầng tích hợp (Adapter)**. Nếu đổi nhà cung cấp LLM, hoặc Google đổi API, chỉ sửa Adapter, tầng nghiệp vụ giữ nguyên. Đây là tính **dễ sửa đổi** (modifiability), giống bài tuần 7 V3 khi đổi JSON sang SQLite mà nghiệp vụ không đổi.
3. **Bảo mật và phân quyền** (chỉ chủ được xoá nguồn/thành viên; khoá API LLM có chi phí) → kiểm tra quyền tập trung ở tầng ①②, client **không bao giờ** gọi LLM trực tiếp.
4. **Tác vụ tóm tắt chậm và tốn tài nguyên** → các tầng tách rời nên có thể **mở rộng riêng** phần xử lý tóm tắt (thêm máy, hàng đợi) mà không ảnh hưởng phần còn lại.

### 5.4 Nếu đề hỏi "Component diagram" (2025-26)

- Mỗi component là **hình chữ nhật có biểu tượng 2 thanh nhỏ ở góc** (hoặc ghi «component»).
- **Interface cung cấp**: vòng tròn đặc nối vào component (lollipop). **Interface cần dùng**: nửa vòng tròn (socket).
- **Phụ thuộc**: mũi tên đứt nét từ component dùng sang component bị dùng.
- Dùng lại đúng các thành phần ở bảng trên, mỗi component ghi **1 dòng trách nhiệm**.

### 5.5 Bảng "đề nói gì thì thêm gì vào kiến trúc"

| Chi tiết trong đề | Thêm vào kiến trúc |
|---|---|
| "Toàn bộ cư dân thành phố", quy mô lớn | Bộ cân bằng tải, nhiều máy chủ ứng dụng, bộ nhớ đệm (cache), CSDL nhân bản; có thể tách microservice theo phân hệ |
| Web **và** di động | Hai client dùng **chung một API backend** |
| API đối tác, LLM, cổng thanh toán, MXH | Tầng tích hợp / Adapter, có timeout và thử lại |
| Tệp, ảnh, video, chứng từ | Kho lưu tệp riêng, tách khỏi CSDL |
| Thông báo, lời mời, nhắc hạn | Dịch vụ thông báo (email/push) + tác vụ định kỳ (quét lời mời quá hạn, trừ điểm định kỳ…) |
| Trừ điểm tự động, xử lý định kỳ (2025-26) | Thành phần "Bộ lập lịch" ở tầng nghiệp vụ |
| Mất kết nối server vẫn cần đồng bộ | Thêm kênh P2P |

---

## 6. Dạng E: Kế hoạch dự án (nhân sự, thời gian, chi phí, giai đoạn, mốc)

### 6.1 Quy trình 6 bước (theo Template #0, mục 4–5)

1. **Ghi giả định**: quy trình (Scrum, sprint 2 tuần), phạm vi (số UC), đơn giá nhân sự.
2. **Chia giai đoạn** theo Template #0: Phân tích yêu cầu → Thiết kế → Cài đặt → Kiểm thử → Triển khai & bảo trì. **Mỗi giai đoạn có một thành phẩm** (SRS, tài liệu thiết kế, mã nguồn, báo cáo kiểm thử, biên bản nghiệm thu).
3. **Gom UC thành sprint** (dùng lại danh sách UC ở mục 1).
4. **Nhân sự**: liệt kê vai trò, số lượng, thời gian tham gia, rồi tính ra **người-tháng**.
5. **Chi phí = nhân công + hạ tầng + dịch vụ ngoài + công cụ + dự phòng 10–15%**.
6. **Mốc thời gian & chuyển giao**: mỗi mốc gắn với thành phẩm được duyệt.

### 6.2 Bài giải mẫu đề 2024-25 (câu II.1)

**Giả định:** Scrum, sprint 2 tuần; phạm vi khoảng 16 UC như mục 1; thời gian 4 tháng (16 tuần); đơn giá là mức lương tháng bình quân giả định (VNĐ).

**Kế hoạch nhân sự & chi phí nhân công**

| Vai trò | SL | Số tháng tham gia | Người-tháng | Đơn giá (tr/tháng) | Thành tiền (tr) |
|---|:-:|:-:|:-:|:-:|:-:|
| Trưởng dự án (PM) | 1 | 4 | 4 | 35 | 140 |
| Phân tích nghiệp vụ (BA) | 1 | 2,5 | 2,5 | 25 | 62,5 |
| Thiết kế UI/UX | 1 | 2 | 2 | 20 | 40 |
| Lập trình Front-end | 2 | 3 | 6 | 25 | 150 |
| Lập trình Back-end | 2 | 3 | 6 | 25 | 150 |
| Kỹ sư AI/LLM (tích hợp, prompt, tìm kiếm ngữ nghĩa) | 1 | 2,5 | 2,5 | 35 | 87,5 |
| Kiểm thử (Tester/QA) | 1 | 3 | 3 | 18 | 54 |
| DevOps (hạ tầng, triển khai) | 1 | 1 | 1 | 30 | 30 |
| **Cộng** | **10** | | **27** | | **714** |

**Chi phí khác (4 tháng):** máy chủ cloud dev + prod 40 tr · phí gọi Google LLM API khi phát triển và kiểm thử 20 tr · tên miền, SSL, công cụ (Jira, Figma) 15 tr. **Cộng 75 tr.**

**Tổng:** 714 + 75 = 789 tr; dự phòng rủi ro 10% ≈ 79 tr ⇒ **≈ 868 triệu VNĐ**.

**Giai đoạn, mốc và chuyển giao**

| Giai đoạn | Tuần | Công việc chính | Mốc / Thành phẩm |
|---|:-:|---|---|
| 1. Khởi động & Phân tích yêu cầu | 1–3 | Khảo sát, user story, sơ đồ & đặc tả UC, prototype | **M1** (cuối tuần 3): SRS + prototype được duyệt |
| 2. Thiết kế | 3–5 | Kiến trúc, CSDL, giao diện, thử nghiệm kỹ thuật với LLM | **M2** (tuần 5): Tài liệu thiết kế |
| 3. Cài đặt: Sprint 1 | 6–7 | Tài khoản, tạo sổ tay, thêm nguồn | Demo sprint |
| Sprint 2 | 8–9 | Tóm tắt LLM, hỏi đáp | Demo sprint |
| Sprint 3 | 10–11 | Đánh giá, lưu, chia sẻ phản hồi; mời bạn bè (hạn 3 ngày) | Demo sprint |
| Sprint 4 | 12–13 | Quản trị của chủ sổ tay, thống kê | **M3** (tuần 13): Bản Beta |
| 4. Kiểm thử hệ thống & UAT | 12–15 | Kiểm thử chức năng, hiệu năng, bảo mật; người dùng thử | **M4** (tuần 15): Báo cáo kiểm thử, biên bản UAT |
| 5. Triển khai & chuyển giao | 16 | Đưa lên môi trường thật, đào tạo, bàn giao tài liệu | **M5** (tuần 16): Nghiệm thu, bàn giao mã nguồn + tài liệu; bảo hành 3 tháng |

> ✅ **Kiểm tra chéo trước khi nộp:** tổng người-tháng (27) chia cho số người (10) ≈ 2,7 tháng làm việc toàn thời gian, khớp với lịch 4 tháng vì không phải vai trò nào cũng tham gia suốt dự án. Giám khảo chấm **logic và sự nhất quán**, không chấm con số tuyệt đối.

---

## 7. Dạng F: Mô hình dữ liệu (ERD / Class diagram), đã luyện ở BT08

**Quy trình (LT07):** xác định thành phần dữ liệu → vẽ sơ đồ → đặc tả bảng.

1. Lấy **danh từ** trong phiếu bóc tách làm **thực thể**.
2. Mỗi thực thể ghi **khoá chính** và 3–6 thuộc tính chính.
3. Xác định **bản số** (1–1, 1–n, n–n). Quan hệ **n–n** phải tách **bảng trung gian**.
4. **Trạng thái** (lời mời: Chờ/Đã nhận/Hết hạn/Từ chối) thành cột kiểu liệt kê. **Thời hạn** thành cột ngày (`han_xac_nhan`).
5. **Vai trò theo ngữ cảnh** (chủ/thành viên **của một sổ tay cụ thể**) đặt trên bảng trung gian, **không** đặt trên bảng người dùng.

**Mẫu đề 2024-25 (rút gọn):**

```
NguoiDung(ma_nd PK, email, mat_khau_bam, ho_ten, ngay_tao)
SoTay(ma_st PK, ten, ma_chu FK→NguoiDung, trang_thai, ngay_tao)
ThanhVienSoTay(ma_st FK, ma_nd FK, vai_tro{Chu,ThanhVien}, ngay_tham_gia)   ← n–n NguoiDung–SoTay
LoiMoi(ma_lm PK, ma_st FK, ma_nguoi_moi FK, email_duoc_moi, ngay_gui, han_xac_nhan, trang_thai)
NguonTriThuc(ma_nguon PK, ma_st FK, ma_nguoi_them FK, loai{Web,YouTube,Tep,VanBan}, noi_dung/duong_dan, tom_tat, trang_thai_tom_tat)
CauHoi(ma_ch PK, ma_st FK, ma_nd FK, noi_dung, thoi_diem)
PhanHoi(ma_ph PK, ma_ch FK, noi_dung, diem_danh_gia, da_luu, thoi_diem)
```

---

## 8. Dạng G: Test case, đã luyện ở BT09

### 8.1 Mẫu (Template #3 + cách nhóm làm ở BT09)

| ID | UC liên quan | Mục tiêu | Tiền điều kiện / Ngữ cảnh | Dữ liệu vào | Các bước | Kết quả mong đợi | KQ thực tế | Đạt? |
|---|---|---|---|---|---|---|---|---|

**Nguyên tắc vàng (đúng như ghi chú ở đầu file BT09 của nhóm):** *kết quả mong đợi viết **từ đặc tả**, không viết từ cách app đang chạy.* Trên giấy thi, hai cột "KQ thực tế" và "Đạt?" để trống.

### 8.2 Bốn kỹ thuật chọn test case

1. **Luồng chính thành công**: 1 TC.
2. **Mỗi luồng thay thế**: 1 TC (chép thẳng từ đặc tả UC ở mục 4).
3. **Giá trị biên** cho mỗi con số trong đề: **ngay dưới / đúng ngưỡng / ngay trên** (BT09: biên 24 giờ).
4. **Phân quyền**: người không có quyền thử làm việc của người có quyền.

### 8.3 Ví dụ: chức năng "Xác nhận lời mời" (biên 3 ngày)

| ID | Mục tiêu | Tiền điều kiện | Dữ liệu / Bước | Kết quả mong đợi |
|---|---|---|---|---|
| TC-LM01 | Xác nhận trong hạn | Lời mời gửi lúc 01/01 08:00, trạng thái "Chờ" | Ngày 03/01 08:00, người được mời mở lời mời, bấm "Tham gia" | Trở thành Thành viên; lời mời chuyển "Đã nhận"; sổ tay xuất hiện trong danh sách của người được mời |
| TC-LM02 | Biên: **đúng** 3 ngày | Như trên | Bấm "Tham gia" lúc 04/01 08:00 | Tham gia thành công (*giả định*: hạn tính đủ 72 giờ, tính cả mốc 72 giờ) |
| TC-LM03 | Biên: **quá** 3 ngày | Như trên | Bấm "Tham gia" lúc 04/01 08:01 | Thông báo "Lời mời đã hết hạn"; không trở thành thành viên; lời mời chuyển "Hết hạn" |
| TC-LM04 | Phân quyền | Thành viên B đã tham gia sổ tay của A | B mở màn hình thành viên, thử "Loại bỏ thành viên" | Không có nút, hoặc báo "Chỉ chủ sổ tay được thực hiện"; danh sách không đổi |

> Đề 2025-26 (Khiếu nại, hạn 30 ngày) làm **y hệt**: TC biên ngày 30 / ngày 31, TC thiếu bằng chứng, TC đi đủ 4 trạng thái *Chờ xử lý → Đang xác minh → Đã xác minh → Hoàn tất*.

---

## 9. Dạng H: Thiết kế giao diện, đã luyện ở BT08 (wireframe)

**Các bước (LT07):** lập danh sách màn hình (dựa trên UC) → sơ đồ chuyển màn hình → bố trí thành phần → đặc tả màn hình.

**Trên giấy thi:**

1. Vẽ **khung điện thoại** (di động) hoặc khung trình duyệt (web).
2. Bố cục: **tiêu đề / thông tin ngữ cảnh → vùng nhập liệu → vùng phản hồi thông tin → nút xử lý**.
3. **Đánh số ①②③** lên từng thành phần, kèm bảng mô tả bên dưới (tên, loại điều khiển, ràng buộc, giá trị mặc định).
4. Áp dụng **quy tắc UI của LT07**: giá trị định sẵn (ngày hệ thống), **kiểm tra nhập liệu sớm** ngay tại ô, thông báo lịch sự và có gợi ý, màu sắc nhất quán và ít màu.

```
┌──────────────────────────┐
│ ←  Tạo sổ tay mới         │ ①
├──────────────────────────┤
│ Tên sổ tay *              │
│ [ Ôn thi CNPM          ]  │ ②  (bắt buộc, ≤100 ký tự, báo lỗi ngay dưới ô)
│                           │
│ Thêm nguồn tri thức       │
│ (🌐 Web)(▶ YouTube)(📄 Tệp)(✎ Văn bản) │ ③ (chọn loại nguồn)
│ [ https://...          ]  │ ④
│ [ + Thêm nguồn ]          │
│ ───────────────────────── │
│ Nguồn đã thêm (2)         │ ⑤
│ • LT08-Architecture.pdf ✕ │
│ • youtu.be/abc…         ✕ │
│                           │
│ [   Hoàn tất & tóm tắt  ] │ ⑥ (mờ đi khi chưa có tên hoặc chưa có nguồn)
└──────────────────────────┘
```

---

## 10. Phần III (Tự đánh giá): đừng viết chung chung

Đề luôn hỏi về **chính đồ án của em**. Hãy dùng chất liệu thật:

- Đồ án **VeriCite** (PA01, PA02), bài **Phòng khám An Tâm** (BT04 → BT09), bài **kiến trúc qua 4 phiên bản** (BTTL tuần 7, có dùng coding agent).
- Khung trả lời: **Khó khăn cụ thể → nguyên nhân → cách giải quyết (công cụ / quy trình môn học) → kết quả đo được.**
  Ví dụ: "Yêu cầu bị hiểu khác nhau giữa các thành viên → nhóm thống nhất đặc tả UC theo một mẫu, ghi phiên bản đặc tả, test case viết từ đặc tả (BT09)…"
- Câu về **AI agent** (2025-26): nêu giai đoạn em đã dùng thật (sinh mã ở BTTL tuần 7, prototype AI ở BT06), **cách kiểm chứng** (chạy thử, minh chứng; không lấy câu trả lời của agent làm bằng chứng) và giới hạn của agent.

---

## 11. Checklist 5 phút trước khi nộp

- [ ] Tên UC **giống hệt nhau** ở sơ đồ, đặc tả, test case và kế hoạch sprint.
- [ ] Mỗi actor có UC, mỗi UC có actor; include/extend **đúng chiều**.
- [ ] Đặc tả có **tiền/hậu điều kiện, luồng chính đánh số, luồng thay thế có điểm quay về**.
- [ ] **Mọi con số trong đề** đã xuất hiện ít nhất một lần (BR, luồng thay thế hoặc test biên).
- [ ] Kiến trúc có **hình vẽ + bảng mô tả thành phần + lý do gắn với chi tiết đề**.
- [ ] Kế hoạch có **giả định, vai trò × số lượng, người-tháng, tổng chi phí có dự phòng, mốc gắn thành phẩm**.
- [ ] Các giả định đều ghi rõ chữ **"Giả định:"**.

---

## 12. Lộ trình luyện tiếp

1. **Tự giải đề 2025-26 (Hệ thống tín nhiệm MRS)**, bấm giờ 60 phút cho Phần II: sơ đồ UC, đặc tả "Khai báo hoạt động tích cực", component diagram, 2 test case "Khiếu nại", giao diện di động "Khiếu nại". Gửi bài cho thầy chấm theo checklist mục 11.
2. **Đề 2022-23 (Họp trực tuyến)**: luyện dạng A (10 mong muốn, ≥ 3 phi chức năng), ERD và 5 test case.
3. **Đề 2020-21 (COVID)**: luyện kiến trúc quy mô lớn (mục 5.5) và kế hoạch dự án (mục 6).
4. Với **mỗi đề mới**: làm phiếu bóc tách (mục 1) **trước**, rồi mới trả lời các câu.
