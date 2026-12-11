# KỊCH BẢN & HƯỚNG DẪN THUYẾT TRÌNH POWER BI
## Đề tài: Xây dựng kho dữ liệu quy hoạch mạng lưới trạm sạc xe điện
> **Dành cho:** Thành viên phụ trách trình bày Dashboard Power BI  
> **Thời gian trình bày dự kiến:** 7 – 10 phút  
> **File thực hành:** `EVPlanning.pbix`  

---

## ⛔ ĐIỀU ĐẦU TIÊN CẦN NHỚ (SỐNG CÒN)

1. **TUYỆT ĐỐI KHÔNG BẤM NÚT "REFRESH" (Làm mới):**
   * Toàn bộ dữ liệu 14 triệu dòng đã được nạp sẵn vào file này rồi.
   * Nếu bấm Refresh, Power BI sẽ cố kết nối lại máy chủ SQL Server của bạn làm ETL và báo lỗi đỏ màn hình!
2. **NẾU BẢN ĐỒ BỊ ẨN / BÁO LỖI:**
   * Vào menu `File` $\to$ `Options and settings` $\to$ `Options` $\to$ Chọn mục `Security` $\to$ Tích chọn ô: **`Use Map and Filled Map visuals`** $\to$ Bấm OK là xong.

---

## 🎯 CÂU CHUYỆN MỞ ĐẦU (Nói trước khi bấm máy - 1 phút)

> *"Dạ thưa Thầy, Dashboard này được xây dựng để phục vụ cho **Ban phát triển mạng lưới trạm sạc xe điện (B2B)**. Hệ thống giúp giải quyết 2 bài toán lớn:  
> 1. **Khám hiện trạng:** Mạng lưới trạm sạc hiện tại đang phục vụ dân cư ra sao, khu vực nào đang 'đói trạm sạc' nhất nước?  
> 2. **Quy hoạch vị trí mới:** Trong hàng ngàn bãi đất trống tiềm năng, thuật toán của hệ thống sẽ chỉ ra **chính xác vị trí nào khi xây thêm trạm sẽ phục vụ được nhiều người dân mới nhất**, tránh lãng phí do trùng lặp với trạm cũ."*

---

## 🖥️ KỊCH BẢN THUYẾT MINH CHI TIẾT 9 TRANG BÁO CÁO

---

### PHẦN 1: BỨC TRANH TOÀN QUỐC & VÙNG TRŨNG THIẾU TRẠM (3 phút)

#### 📌 Trang 1: `Bao phủ ở bán kính 3 km` (Trang quan trọng nhất)
* **Thao tác tay:** Để nguyên toàn quốc, chưa bấm chọn tỉnh nào cả.
* **Mắt nhìn vào:** Bảng tổng hợp màu đen ở dưới cùng và biểu đồ bên trái.
* **Lời thoại trình bày:**
  > *"Thưa Thầy, ở bán kính phục vụ tiêu chuẩn đô thị 3 km:  
  > • Toàn quốc hiện đã bao phủ được **81.75%** dân số (tương đương **82.8 triệu người** sống gần trạm sạc trong vòng 3 km).  
  > • Tuy nhiên, vẫn còn tới **18.49 triệu người dân** (chiếm 18.25%) đang nằm ngoài vùng phục vụ. Đây chính là tệp khách hàng tiềm năng mà mạng lưới trạm sạc cần hướng tới.  
  > • Nhìn vào biểu đồ bên trái, **tỉnh An Giang** là 'vùng trũng' lớn nhất cả nước: có tới **1.15 triệu người dân** chưa có trạm sạc gần nhà, tỷ lệ bao phủ mới chỉ đạt **62.94%**. Do đó, em xin phép lấy An Giang làm trường hợp nghiên cứu trọng điểm cho các trang tiếp theo."*

#### 📌 Trang 2: `Đường và vùng thiếu phủ`
* **Thao tác tay:** Bấm chọn tỉnh **An Giang**.
* **Lời thoại trình bày:**
  > *"Trang này trả lời câu hỏi: Ở những nơi chưa có trạm sạc tại An Giang, đường sá giao thông thế nào để xe điện tiếp cận?  
  > Báo cáo cho thấy tại An Giang có **7.418 km đường** nằm ở các vùng thiếu trạm, trong đó hệ thống bóc tách rõ chiều dài đường quốc lộ, đường tỉnh và đường liên thôn để đánh giá khả năng lưu thông trước khi xây trạm."*

#### 📌 Trang 3: `Bản đồ bao phủ và đường`
* **Thao tác tay:** Chọn tỉnh **An Giang** (có thể lọc xuống 1 xã bất kỳ).
* **Lời thoại trình bày:**
  > *"Trang này không gian hóa dân số theo các ô lục giác Uber H3 (độ phân giải r8). Thầy có thể thấy rõ các ô màu xanh là khu vực dân cư đã có trạm sạc, còn các ô màu đỏ/xám là các cụm dân cư vùng sâu đang bị bỏ trống hạ tầng."*

---

### PHẦN 2: QUY HOẠCH VỊ TRÍ MỚI - ĐIỂM SÁNG TẠO NHẤT ĐỒ ÁN (3 phút)
*(Chỗ này thầy cô hay chấm điểm cao nhất vì có thuật toán tối ưu)*

#### 📌 Trang 4: `So sánh B0, B1 và P` (Trang đắt giá nhất)
* **Thao tác tay:** Bấm chọn **Tỉnh An Giang** và chọn bán kính **3 km · Trạm hoạt động đã lọc**.
* **Lời thoại trình bày:**
  > *"Bây giờ công ty muốn xây thêm trạm mới ở An Giang thì chọn vị trí nào? Hệ thống so sánh 3 phương pháp:  
  > 1. **$B_0$ (Hiện trạng):** Không xây thêm, tỷ lệ bao phủ giữ nguyên **62.94%**.  
  > 2. **$B_1$ (Chọn theo cảm tính - nơi đông dân nhất):** Hệ thống chọn điểm mã `cand-11356`. Điểm này dân cư xung quanh rất đông, nhưng trớ trêu là nó nằm ngay sát một trạm cũ đã có! Kết quả: **Tăng thêm 0 người dân mới (0%)**, gây lãng phí hàng tỷ đồng vốn đầu tư!  
  > 3. **$P$ (Thuật toán tham lam tối ưu của nhóm):** Hệ thống tự động quét và chọn điểm mã `cand-09763`. Điểm này nằm đúng vào vùng trũng dân cư chưa có trạm. Kết quả: **Tăng thêm tới 24.345 người dân mới**, nâng tỷ lệ bao phủ của cả tỉnh An Giang lên **63.72%**!  
  > $\rightarrow$ Điều này chứng minh thuật toán tối ưu $P$ mang lại giá trị kinh tế và xã hội vượt trội so với cách chọn cảm tính $B_1$."*

#### 📌 Trang 5: `So sánh các vị trí`
* **Thao tác tay:** Chọn so sánh 2 điểm ứng viên `cand-11356` và `cand-09763`.
* **Lời thoại trình bày:**
  > *"Trang này cho phép đối chiếu trực tiếp: Điểm bên trái bị trùng lặp $K_8$ hoàn toàn với trạm cũ; trong khi điểm bên phải có phần dân số mới $K_7$ đạt cực đại 24.345 người. Tọa độ hai điểm hiển thị trực quan ngay trên bản đồ bên cạnh."*

#### 📌 Trang 6: `Độ nhạy bán kính`
* **Thao tác tay:** Bấm chọn chuyển đổi giữa các bán kính **1 km**, **3 km**, **5 km**.
* **Lời thoại trình bày:**
  > *"Trang này đánh giá độ nhạy: Khi đổi từ bán kính đô thị (1km) sang bán kính liên tỉnh (5km), thứ hạng các vị trí thay đổi ra sao, giúp nhà đầu tư linh hoạt theo từng phân khúc xe máy điện hay ô tô điện."*

---

### PHẦN 3: HIỆN TRẠNG TÀI SẢN & HOẠT ĐỘNG SẠC (2 phút)

#### 📌 Trang 7: `Hiện trạng trạm`
* **Lời thoại trình bày:**
  > *"Thống kê toàn bộ **19.017 trạm sạc** trên 34 tỉnh/thành theo các trạng thái: đang hoạt động, đang lắp đặt hoặc đang bảo trì."*

#### 📌 Trang 8: `Vị trí trạm trên bản đồ`
* **Thao tác tay:** Chọn tỉnh An Giang.
* **Lời thoại trình bày:**
  > *"Đưa toàn bộ tọa độ trạm sạc lên bản đồ GIS. Thầy có thể thấy ở An Giang có **390 trạm sạc**, nhưng đang bị co cụm ở TP. Long Xuyên và Châu Đốc, giải thích vì sao các vùng nông thôn vẫn thiếu trạm sạc."*

#### 📌 Trang 9: `Hoạt động sạc`
* **Lời thoại trình bày:**
  > *"Phân tích nhịp thở hoạt động từ dữ liệu telemetry: Tỷ lệ sử dụng trung bình đạt **1.0087 xe/trạm** theo quy tắc giữ mẫu 900 giây, các khung giờ cao điểm tập trung vào 11h - 13h trưa và 18h - 20h tối."*

---

## 🛡️ BỘ CÂU HỎI THẦY HAY "VẶN" & CÁCH PHÒNG THỦ

#### ❓ Câu 1: *"Ủa sao An Giang có tới 390 trạm sạc rồi mà tỷ lệ phủ mới có 62.94%?"*
👉 **Trả lời:** *"Dạ thưa Thầy, vì 390 trạm này đang bị phân bố không đồng đều, tập trung quá dày đặc ở các trục phố lớn và trung tâm thương mại của TP. Long Xuyên, trong khi các huyện ngoại thành có diện tích rộng lớn thì mật độ trạm còn rất thưa thớt ạ."*

#### ❓ Câu 2: *"Em giải thích vì sao phương pháp P lại tăng được 24.345 dân mà B1 lại tăng 0 dân?"*
👉 **Trả lời:** *"Dạ, vì $B_1$ chỉ nhìn vào tổng dân số xung quanh điểm đó mà không quan tâm trạm cũ đã phục vụ hay chưa (nên chọn trúng điểm bị bao phủ 100% rồi). Còn giải thuật $P$ là bài toán Greedy tối ưu hóa trực tiếp **dân số MỚI chưa từng được phục vụ**, nên $P$ tìm ra đúng khu vực trũng dân cư để đặt trạm ạ."*

#### ❓ Câu 3: *"Báo cáo đề xuất điểm `cand-09763` này rồi thì công ty có xuống tiền xây ngay được không?"*
👉 **Trả lời:** *"Dạ chưa thể xuống tiền ngay. Kết quả của kho dữ liệu là **bước sàng lọc không gian ban đầu**, chỉ định tọa độ ưu tiên số 1 để cử đội ngũ kỹ thuật đến **khảo sát thực địa**: kiểm tra mặt bằng, đàm phán giá thuê đất và làm việc với điện lực EVN về trạm biến áp cấp điện ạ."*

#### ❓ Câu 4: *"Dữ liệu này kết nối trực tiếp đến đâu?"*
👉 **Trả lời:** *"Dạ, mô hình Semantic Model của Power BI kết nối trực tiếp vào Kho dữ liệu `EVPlanning_DW` trên SQL Server, thông qua các View báo cáo chuẩn hóa và mô hình hình sao (Star Schema) để tối ưu hóa tốc độ tính toán DAX ạ."*

---

### 🌟 BẢNG TÓM TẮT SỐ LIỆU "VÀNG" ĐỂ NÓI TRÔN TRỤ:
* **Toàn quốc:** Dân số có dữ liệu: `101,298,121` | Đã phủ: `82,807,087` (chiếm **`81.75%`**) | Chưa phủ: `18,491,035`.
* **An Giang (Bán kính 3km):** Dân số: `3,113,008` | Đã phủ: `1,959,285` (chiếm **`62.94%`**) | Chưa phủ: `1,153,722`.
* **So sánh An Giang:** $B_0$: 62.94% $\to$ $B_1$: +0 dân $\to$ $P$: **+24.345 dân** (nâng lên 63.72%).
