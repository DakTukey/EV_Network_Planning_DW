# SỔ TAY HƯỚNG DẪN SỬ DỤNG DASHBOARD POWER BI
## HỆ THỐNG PHÂN TÍCH ĐỘ BAO PHỦ & QUY HOẠCH MẠNG LƯỚI TRẠM SẠC XE ĐIỆN
> **Tài liệu bàn giao:** Hướng dẫn vận hành & tương tác báo cáo `EVPlanning.pbix`  
> **Áp dụng cho:** Người sử dụng, Chuyên viên phân tích & Người thuyết trình  
> **Phiên bản:** Snapshot toàn quốc v2 (Bản 9 trang hoàn chỉnh)  

---

## MỤC LỤC
1. [Yêu cầu hệ thống & Cách khởi chạy](#1-yêu-cầu-hệ-thống--cách-khởi-chạy)
2. [Cài đặt cấu hình bắt buộc ban đầu (Bật bản đồ)](#2-cài-đặt-cấu-hình-bắt-buộc-ban-đầu-bật-bản-đồ)
3. [Quy tắc an toàn dữ liệu (Cảnh báo nút Refresh)](#3-quy-tắc-an-toàn-dữ-liệu-cảnh-báo-nút-refresh)
4. [Hướng dẫn thao tác chi tiết 9 trang báo cáo](#4-hướng-dẫn-thao-tác-chi-tiết-9-trang-báo-cáo)
5. [Quy trình thực hành mẫu: Kịch bản demo An Giang từ A đến Z](#5-quy-trình-thực-hành-mẫu-kịch-bản-demo-an-giang-từ-a-đến-z)
6. [Xử lý sự cố thường gặp (Troubleshooting)](#6-xử-lý-sự-cố-thường-gặp-troubleshooting)

---

## 1. YÊU CẦU HỆ THỐNG & CÁCH KHỞI CHẠY

### 1.1. Yêu cầu phần mềm
* **Phần mềm:** Microsoft Power BI Desktop (bản miễn phí, cập nhật từ năm 2023 trở lại đây).
* **Hệ điều hành:** Windows 10 hoặc Windows 11 (64-bit).
* **Cơ sở dữ liệu:** **KHÔNG CẦN CÀI ĐẶT SQL SERVER** hay bất kỳ phần mềm cơ sở dữ liệu nào khác, vì toàn bộ dữ liệu 14 triệu dòng đã được nén và đóng gói sẵn bên trong tệp `.pbix` ở chế độ *In-Memory VertiPaq (Import Mode)*.

### 1.2. Cách mở file
1. Tải tệp **`EVPlanning.pbix`** về máy tính (kích thước khoảng 60 MB).
2. Nhấp đúp chuột trực tiếp vào tệp `EVPlanning.pbix` (hoặc mở Power BI Desktop rồi chọn `File` $\to$ `Open`).
3. Chờ từ 5 – 10 giây để Power BI nạp bộ nhớ đệm và hiển thị 9 trang báo cáo ở thanh tab dưới cùng.

---

## 2. CÀI ĐẶT CẤU HÌNH BẮT BUỘC BAN ĐẦU (BẬT BẢN ĐỒ)

Do chính sách bảo mật mặc định của Microsoft, tính năng hiển thị bản đồ trực quan (Map Visuals) có thể bị tắt trên máy mới. Nếu mở lên thấy Trang 3 hoặc Trang 8 hiện khung cảnh báo màu xám, hãy thực hiện thao tác sau **một lần duy nhất**:

1. Trên thanh Menu của Power BI Desktop, bấm **`File`** $\to$ Chọn **`Options and settings`** $\to$ Bấm **`Options`**.
2. Tại bảng tùy chọn hiện ra, nhìn vào cột bên trái (nhóm **GLOBAL**), nhấp vào mục **`Security`**.
3. Ở khung bên phải, tìm mục **Map and Filled Map visuals**, tích chọn vào ô:  
   ☑️ **`Use Map and Filled Map visuals`**
4. Bấm **`OK`** ở góc dưới. Bản đồ vệ tinh và các điểm trạm sạc sẽ hiển thị ngay lập tức.

---

## 3. QUY TẮC AN TOÀN DỮ LIỆU (CẢNH BÁO NÚT REFRESH)

> ⛔ **CẢNH BÁO CỰC KỲ QUAN TRỌNG:**  
> **TUYỆT ĐỐI KHÔNG BẤM VÀO NÚT "REFRESH" (LÀM MỚI) TRÊN THANH CÔNG CỤ CỦA POWER BI!**

* **Lý do:** Nút Refresh dùng để kết nối ngược về máy chủ SQL Server gốc để kéo dữ liệu mới. Khi tệp `.pbix` này chạy trên máy cá nhân không có database gốc, bấm Refresh sẽ khiến hệ thống quét tìm cổng kết nối và báo lỗi đỏ màn hình.
* **Cách sử dụng đúng:** Tệp báo cáo đã lưu sẵn toàn bộ dữ liệu đã kiểm định. Bạn chỉ cần tương tác trên các bộ lọc (Slicers), bấm chọn các biểu đồ và chuyển đổi giữa 9 trang một cách hoàn toàn bình thường.

---

## 4. HƯỚNG DẪN THAO TÁC CHI TIẾT 9 TRANG BÁO CÁO

Thanh điều hướng nằm ở **dưới cùng màn hình**, gồm 9 tab tương ứng với 9 trang báo cáo.

---

### TRANG 1: `Bao phủ ở bán kính 3 km` (Tổng quan toàn quốc & Vùng trũng)
* **Mục tiêu:** Đánh giá mức độ bao phủ dịch vụ sạc trên 34 tỉnh/thành ở bán kính tiêu chuẩn 3 km.
* **Các thành phần giao diện:**
  * **Biểu đồ cột bên trái:** *Dân số ngoài bán kính 3 km* (thể hiện số lượng người dân tuyệt đối chưa có trạm sạc theo từng tỉnh, đơn vị triệu người).
  * **Biểu đồ cột bên phải:** *Tỷ lệ dân số đã biết nằm trong 3 km* (xếp hạng tỷ lệ % bao phủ từ thấp đến cao).
  * **Bảng chi tiết & Thẻ tóm tắt dưới cùng:** Thống kê Dân số có dữ liệu, Dân số đã phủ, Dân số chưa phủ và Tỷ lệ bao phủ.
* **Cách tương tác:**
  * Để nguyên không chọn gì để xem toàn cảnh quốc gia: Phủ **`81.75%`** (82.8 triệu dân đã phủ, 18.5 triệu dân chưa phủ).
  * Nhấp chuột vào một thanh tỉnh (ví dụ *Tỉnh An Giang*), toàn bộ bảng số liệu sẽ tự động lọc riêng cho An Giang (Dân số: 3.11 triệu, Chưa phủ: 1.15 triệu, Tỷ lệ: 62.94%).
  * Nhấp chuột lại vào thanh đó một lần nữa để hủy chọn và quay về toàn quốc.

---

### TRANG 2: `Đường và vùng thiếu phủ` (Bối cảnh giao thông vùng thiếu trạm)
* **Mục tiêu:** Khảo sát hạ tầng đường sá tại các ô dân cư nằm ngoài bán kính phục vụ.
* **Các thành phần giao diện:**
  * **Bộ lọc Tỉnh (Slicer):** Danh sách chọn tỉnh/thành phố.
  * **Biểu đồ cột ngang:** Tổng chiều dài đường (km) bóc tách theo từng nhóm đường OSM (quốc lộ, đường tỉnh, đường liên xã, ngõ xóm...).
  * **Bảng chi tiết cấp Xã:** Liệt kê từng xã, dân số chưa có trạm và số ô thiếu thông tin đường.
* **Cách tương tác:**
  * Tại ô Slicer, chọn **Tỉnh An Giang** $\rightarrow$ Biểu đồ sẽ tính toán và hiển thị tổng cộng **7.418,54 km đường** tại các khu vực thiếu trạm của An Giang.
  * Rê chuột vào từng thanh đường để xem số đo km chính xác.

---

### TRANG 3: `Bản đồ bao phủ và đường` (Không gian hóa ô lục giác H3)
* **Mục tiêu:** Xem vị trí không gian của các cụm dân cư theo chỉ mục lục giác Uber H3 (độ phân giải r8).
* **Các thành phần giao diện:**
  * **Bộ lọc kép:** Chọn Tỉnh $\rightarrow$ Chọn Xã/Phường.
  * **Bản đồ không gian:** Hiển thị tâm các ô lục giác H3.
* **Cách tương tác:**
  * *Mẹo vận hành:* Do dữ liệu cả nước có hàng trăm ngàn ô lục giác, hãy **chọn 1 Tỉnh và lọc xuống 1 Xã cụ thể** để bản đồ vẽ nhanh nhất và không bị quá tải bộ nhớ.
  * Các chấm xanh thể hiện ô lục giác đã nằm trong bán kính trạm; các chấm đỏ/xám thể hiện ô dân cư đang nằm ngoài bán kính.

---

### TRANG 4: `So sánh B0, B1 và P` (So sánh 3 phương pháp quy hoạch)
* **Mục tiêu:** Quyết định vị trí mở trạm mới tối ưu nhất ở cấp tỉnh.
* **Các thành phần giao diện:**
  * **Bộ lọc Tỉnh:** Chọn tỉnh cần khảo sát (ví dụ: *An Giang*).
  * **Bộ lọc Kịch bản:** Chọn kịch bản bán kính (chọn *3 km · Trạm hoạt động đã lọc*).
  * **Bảng so sánh 3 phương án:**
    * **$B_0$ (Baseline hiện trạng):** Giữ nguyên mạng lưới, tỷ lệ bao phủ đạt **62.94%**.
    * **$B_1$ (Chọn theo tổng dân số đông nhất):** Chọn điểm `cand-vietnam-11356`, dân số tăng thêm: **0 người** (do trùng lặp trạm cũ), tỷ lệ vẫn là 62.94%.
    * **$P$ (Thuật toán tham lam tối ưu dân số mới):** Chọn điểm `cand-vietnam-09763`, dân số tăng thêm: **+24.345 người**, nâng tỷ lệ bao phủ lên **63.72%**.
* **Cách tương tác:**
  * Nhấp chuột chọn lần lượt từng dòng phương pháp để xem các biểu đồ thành phần thay đổi tương ứng.

---

### TRANG 5: `So sánh các vị trí` (Drill-down chi tiết 2 điểm ứng viên)
* **Mục tiêu:** Giải trình chi tiết lý do chọn mảnh đất A mà không chọn mảnh đất B.
* **Các thành phần giao diện:**
  * **Bộ lọc ứng viên:** Chọn 2 mã điểm cần đối đầu (ví dụ: `cand-vietnam-11356` vs `cand-vietnam-09763`).
  * **Biểu đồ đối chiếu:** Hiển thị cột Dân số tăng thêm mới ($K_7$) và Dân số bị trùng lặp với trạm cũ ($K_8$).
  * **Bản đồ tọa độ:** Đánh dấu vị trí thực tế của 2 điểm trên bản đồ vệ tinh.
* **Cách tương tác:**
  * Quan sát sự tương phản: Điểm `cand-11356` có cột trùng lặp chiếm gần 100%; trong khi điểm `cand-09763` có cột dân số mới vượt trội (24.345 người).

---

### TRANG 6: `Độ nhạy bán kính` (Đánh giá kịch bản 1km - 3km - 5km)
* **Mục tiêu:** Kiểm tra xem thứ hạng của vị trí được chọn có bị xáo trộn khi thay đổi bán kính phục vụ hay không.
* **Các thành phần giao diện:**
  * Bảng xếp hạng các vị trí ứng viên theo 3 cột bán kính: **1 km**, **3 km**, **5 km**.
* **Cách tương tác:**
  * Chọn cùng 1 tỉnh (An Giang), quan sát điểm `cand-09763`: Dù ở bán kính 1km, 3km hay 5km, điểm này đều mang lại lượng dân số tăng thêm vượt trội, chứng minh đây là vị trí đầu tư cực kỳ an toàn và ổn định.

---

### TRANG 7: `Hiện trạng trạm` (Thống kê tài sản hạ tầng)
* **Mục tiêu:** Kiểm kê phân bố và trạng thái của **19.017 dòng trạm trong snapshot hạ tầng** trên 34 tỉnh/thành theo nguồn.
* **Các thành phần giao diện:**
  * Biểu đồ thanh theo 34 tỉnh/thành.
  * Phân rã trạng thái trong 19.017 dòng: 15.854 `OPERATIONAL` và 3.163 `MAINTENANCE`. Tập `OPERATIONAL_CLEAN` dùng tính bao phủ là 15.739 sau khi bỏ 115 trạm `OPERATIONAL` có cờ `DUP_COORD_SUSPECT`.
* **Cách tương tác:**
  * Bấm trạng thái `OPERATIONAL` để lọc trạm được nguồn ghi nhận hoạt động trong snapshot. Đây không phải số trạm đang có xe sạc tại thời điểm mở dashboard; hoạt động telemetry được xem ở trang riêng.

---

### TRANG 8: `Vị trí trạm trên bản đồ` (Bản đồ GIS toàn bộ trạm sạc)
* **Mục tiêu:** Quan sát tọa độ địa lý thực tế của các trạm sạc ngoài đời.
* **Các thành phần giao diện:**
  * Bản đồ tọa độ OpenStreetMap tích hợp.
  * Bộ lọc Tỉnh/Thành.
* **Cách tương tác:**
  * Chọn **An Giang** $\rightarrow$ Bản đồ sẽ zoom thẳng vào An Giang và hiển thị **390 chấm trạm sạc**.
  * Dùng con lăn chuột để phóng to/thu nhỏ đường phố.
  * Rê chuột vào một chấm bất kỳ để xem thông tin: Tên trạm, Mã trạm, Tọa độ kinh độ/vĩ độ, và địa chỉ xã/phường.

---

### TRANG 9: `Hoạt động sạc` (Telemetry tần suất sạc xe)
* **Mục tiêu:** Phân tích cường độ khai thác và tải trọng của các trạm sạc theo thời gian.
* **Các thành phần giao diện:**
  * **Biểu đồ thời gian theo 24 giờ:** Thể hiện nhịp sạc xe từ 0h đến 23h.
  * **Biểu đồ theo các ngày trong tuần:** Từ Thứ Hai đến Chủ Nhật.
  * **Bảng chỉ tiêu trung bình:** Số mẫu quan sát (18.038.335 mẫu), mức sử dụng trung bình (**1.0087 xe/trạm**).
* **Cách tương tác:**
  * Chọn một tỉnh hoặc một trạm cụ thể để xem biểu đồ giờ cao điểm của trạm đó (thường có 2 đỉnh: nghỉ trưa 12h và sau giờ làm việc 18h - 20h).

---

## 5. QUY TRÌNH THỰC HÀNH MẪU: KỊCH BẢN DEMO AN GIANG TỪ A ĐẾN Z

Khi thực hành hoặc demo cho người khác xem, hãy đi theo đúng kịch bản 5 bước mẫu sau:

```mermaid
flowchart LR
    Step1["BƯỚC 1<br/>Trang 1: Bán kính 3km<br/>(Xem toàn quốc 81.75% -> Chọn An Giang)"] --> Step2["BƯỚC 2<br/>Trang 8: Vị trí trạm<br/>(Xem 390 trạm co cụm ở Long Xuyên)"]
    Step2 --> Step3["BƯỚC 3<br/>Trang 4: So sánh B0, B1, P<br/>(B0: 62.94% -> B1: +0 -> P: +24.345 dân)"]
    Step3 --> Step4["BƯỚC 4<br/>Trang 5: So sánh vị trí<br/>(Drill-down cand-11356 vs cand-09763)"]
    Step4 --> Step5["BƯỚC 5<br/>Trang 9: Hoạt động sạc<br/>(Kiểm tra nhịp sạc 1.0087 xe/trạm)"]
```

1. **Bước 1 (Mở màn):** Mở **Trang 1**, để nguyên màn hình toàn quốc $\rightarrow$ Chỉ vào tỷ lệ **81.75%** $\rightarrow$ Sau đó chỉ vào thanh **Tỉnh An Giang** có lượng dân chưa có trạm cao nhất nước (**1.15 triệu người**).
2. **Bước 2 (Giải thích nguyên nhân):** Chuyển sang **Trang 8**, lọc chọn **An Giang** $\rightarrow$ Phóng to bản đồ cho người xem thấy: Tỉnh có tới 390 trạm nhưng đang bị cắm dồn cục ở TP. Long Xuyên và Châu Đốc, nông thôn hoàn toàn trống.
3. **Bước 3 (Đưa ra giải pháp tối ưu):** Chuyển sang **Trang 4**, chọn An Giang, bán kính 3km $\rightarrow$ Chỉ vào bảng kết quả:
   * Nếu chọn theo cách cũ ($B_1$): Chọn `cand-11356`, dân số tăng thêm là **0 người**.
   * Nếu chọn theo thuật toán của nhóm ($P$): Chọn `cand-09763`, dân số tăng thêm là **24.345 người mới**, kéo tỷ lệ bao phủ của tỉnh lên **63.72%**.
4. **Bước 4 (Chứng minh chi tiết):** Chuyển sang **Trang 5**, chọn 2 mã trạm trên để người xem nhìn thấy sự khác biệt giữa cột Dân số mới và Dân số trùng lặp trên bản đồ.
5. **Bước 5 (Đánh giá vận hành):** Chuyển sang **Trang 9**, cho người xem thấy các trạm hiện tại đang hoạt động ổn định với mức bình quân 1.0087 xe/trạm, sẵn sàng cho việc mở rộng mạng lưới.

---

## 6. XỬ LÝ SỰ CỐ THƯỜNG GẶP (TROUBLESHOOTING)

| Hiện tượng | Nguyên nhân | Cách khắc phục |
| :--- | :--- | :--- |
| **Bản đồ hiện khung xám báo "Map visuals are disabled"** | Do tính năng bản đồ chưa được bật trong cài đặt bảo mật của Power BI. | Vào `File` $\to$ `Options and settings` $\to$ `Options` $\to$ `Security` $\to$ Tích chọn `Use Map and Filled Map visuals` $\to$ Bấm OK. |
| **Lỡ tay bấm nút "Refresh" bị báo lỗi kết nối** | Power BI đang cố tìm database SQL Server trên máy gốc. | Bấm nút **Cancel** (Hủy) trên cửa sổ Refresh. Báo cáo vẫn giữ nguyên toàn bộ dữ liệu đã lưu và sử dụng bình thường. |
| **Bản đồ tải chậm hoặc đơ máy ở Trang 3** | Chọn toàn bộ tỉnh cả nước khiến hàng trăm ngàn điểm lục giác H3 vẽ cùng lúc. | Dùng bộ lọc Slicer: **Chọn 1 Tỉnh cụ thể**, sau đó **chọn tiếp 1 Xã cụ thể** để thu hẹp phạm vi hiển thị. |
| **Muốn bỏ chọn (Reset) bộ lọc trên biểu đồ** | Đang bấm chọn 1 cột khiến các biểu đồ khác bị mờ đi. | Nhấp chuột trái thêm 1 lần nữa vào đúng thanh/cột vừa chọn, hoặc nhấp vào khoảng trống màu trắng của biểu đồ. |
| **Chữ hoặc số hiển thị quá nhỏ** | Độ phân giải màn hình hoặc tỷ lệ phóng to chưa phù hợp. | Nhìn xuống góc dưới cùng bên phải của cửa sổ Power BI, chỉnh thanh trượt **Zoom** về mức `100%` hoặc chọn `Fit to page`. |

---
*Tài liệu được biên soạn phục vụ công tác nghiệm thu và bàn giao đồ án Kho dữ liệu trạm sạc xe điện.*
