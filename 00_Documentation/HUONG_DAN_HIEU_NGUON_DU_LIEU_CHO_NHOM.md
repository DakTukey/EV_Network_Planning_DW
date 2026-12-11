# TÀI LIỆU GIẢI THÍCH NGUỒN DỮ LIỆU ĐỒ ÁN KHO DỮ LIỆU (DÀNH CHO NHÓM)

> **Dự án:** Xây dựng kho dữ liệu hỗ trợ phân tích độ bao phủ và định hướng phát triển mạng lưới trạm sạc xe điện.  
> **Thư mục dự án:** `EV_Network_Planning_DW`  
> **Bộ dữ liệu nguồn:** `vgreen-charging-siting-data`  
> **Ngày lập:** 23/11/2026  

---

## 1. MỤC TIÊU BÀI TOÁN CỦA NHÓM LÀ GÌ?

Hãy tưởng tượng nhóm chúng ta đang làm việc tại **Ban phát triển mạng lưới trạm sạc xe điện (VinFast / V-Green)**. Sếp giao cho nhóm 2 nhiệm vụ:

1. **Đánh giá hiện trạng:** Các trạm sạc hiện tại đang phục vụ ra sao? Trạm nào đông, trạm nào vắng? Khu vực nào đông dân cư mà chưa có trạm sạc vươn tới?
2. **Quy hoạch tương lai:** Năm tới công ty muốn mở thêm trạm sạc mới thì nên cắm vào những vị trí nào để **phục vụ thêm được nhiều người dân nhất** mà không bị lãng phí do trùng lặp với trạm cũ?

Để làm được việc đó, nhóm cần **7 nguồn dữ liệu** từ bộ `vgreen-charging-siting-data`.

---

## 2. TẠI SAO LẤY TỪ `interim/` VÀ `processed/` MÀ KHÔNG LẤY TỪ `raw/`?

### Câu hỏi: "Lấy từ `interim/` có bị coi là vi phạm môn Kho dữ liệu không? Thường bài tập lấy từ `raw` mà?"

**Trả lời:** **Hoàn toàn KHÔNG vi phạm!** Đây là sự khác biệt giữa cách đặt tên của người làm GIS và định nghĩa của môn Kho dữ liệu:

* **Tầng `raw/` trong bộ dữ liệu là gì?**  
  Là ảnh vệ tinh viễn thám raster (`.tif`), file dump bản đồ thô của OpenStreetMap, 23.000 file JSON cào web. Các hệ quản trị cơ sở dữ liệu như **SQL Server / SSIS không thể đọc trực tiếp ảnh vệ tinh** để tính khoảng cách được.
* **Tác giả bộ dữ liệu đã làm gì?**  
  Họ đóng vai trò là **Nhà cung cấp dữ liệu (Data Provider)**. Họ đã dùng code Python/GIS để chuyển ảnh vệ tinh và bản đồ thô thành các **bảng dữ liệu có cấu trúc (Parquet / CSV)** đặt ở `interim/` và `processed/`.
* **Kho dữ liệu của nhóm làm gì?**  
  Đối với nhóm mình, 7 bảng này chính là **Dữ liệu nguồn (Source System)**. Nhóm mình vẫn phải tự làm toàn bộ nghiệp vụ Kho dữ liệu theo chuẩn Kimball:
  1. Nạp vào cơ sở dữ liệu Staging (`EVPlanning_Staging`).
  2. Lọc sạch dữ liệu (loại trạm hỏng, trạm nghi ngờ tọa độ, xử lý dữ liệu khuyết).
  3. Tạo các bảng Chiều (Dim Date, Dim Time, Dim Station, Dim Commune...) và Khóa thay thế (Surrogate Key).
  4. Xây dựng bảng Fact đo lường hoạt động trạm và Fact tính toán lợi ích ứng viên.
  5. Xây dựng Cube SSAS và Dashboard Power BI.

---

## 3. GIẢI THÍCH CHI TIẾT 7 NGUỒN DỮ LIỆU (DỄ HIỂU NHẤT)

Hãy hình dung chúng ta có **7 file Excel** như sau:

---

### Nguồn 1: Bảng Trạm sạc hiện có (`interim/canonical/stations/`)
* **Nó là gì?** Danh mục canonical có 19.507 bản ghi/định danh trạm trong snapshot nguồn. Sau bộ lọc nghiệp vụ, 19.017 trạm vào snapshot hạ tầng; 15.739 `OPERATIONAL_CLEAN` được dùng làm tập chính tính bao phủ.
* **Ví dụ các cột:**
  | Mã trạm (`station_code`) | Tên trạm (`name`) | Tọa độ (`lat, lng`) | Số súng sạc | Công suất (`site_power_kw`) | Trạng thái (`op_status`) |
  | :--- | :--- | :--- | :--- | :--- | :--- |
  | C.DNA001 | Vincom Ngô Quyền, Đà Nẵng | (16.071, 108.234) | 10 | 250 kW | OPERATIONAL |
  | C.DNA002 | Cây xăng Hòa Khánh | (16.062, 108.151) | 4 | 60 kW | MAINTENANCE |
* **Vai trò trong kho:** Dùng làm chiều **`DimStation`** và xác định vị trí trạm đang có để vẽ vòng tròn bán kính phục vụ (1km, 3km, 5km).

---

### Nguồn 2: Bảng Nhật ký số xe vào sạc theo giờ (`interim/evcs_timeseries.tar.zst`)
* **Nó là gì?** Hệ thống camera / cảm biến tự động ghi lại mỗi giờ trạm đang có bao nhiêu xe cắm sạc.
* **Ví dụ các cột:**
  | Tên trạm (lấy từ tên file) | Thời gian (`timestamp`) | Số xe đang cắm sạc (`n_cars_charging`) |
  | :--- | :--- | :--- |
  | C.DNA001 | 23/11/2026 08:00 | **8** xe |
  | C.DNA001 | 23/11/2026 09:00 | **10** xe (kín chỗ) |
  | C.DNA001 | 23/11/2026 02:00 | **1** xe (vắng) |
* **Vai trò trong kho:** Dùng làm **`FactStationActivity`** để phân tích trạm nào đông khách, giờ nào cao điểm, hiệu suất sử dụng trạm ra sao.

---

### Nguồn 3: Bảng Dân số theo từng ô đất (`interim/worldpop/worldpop_pop_2025_h3.parquet`)
* **Nó là gì?** Cả nước được chia thành các ô đất nhỏ hình lục giác (chuẩn H3 - giống tổ ong, mỗi ô khoảng 0,73 km²). File này ghi số người dân sống trong mỗi ô.
* **Ví dụ các cột:**
  | Mã ô đất (`h3_r8`) | Số dân sinh sống (`pop`) |
  | :--- | :--- |
  | 8864264627fffff | **4.500** người |
  | 8864264625fffff | **12.000** người (khu đô thị đông đúc) |
  | 8864264621fffff | **30** người (khu rừng núi, đồi cát) |
* **Vai trò trong kho:** Dùng làm thước đo dân cư. Khi đặt trạm sạc, ta xem trạm bao phủ được bao nhiêu ô đất này để cộng tổng số dân được phục vụ.

---

### Nguồn 4: Bảng Tên Xã / Phường / Tỉnh (`interim/vnsdi/communes.parquet`)
* **Nó là gì?** Danh mục 3.321 xã/phường và 34 tỉnh/thành của Việt Nam theo ranh giới hành chính chuẩn.
* **Ví dụ các cột:**
  | Mã xã (`maxa`) | Tên xã/phường (`tenxa`) | Mã tỉnh (`matinh`) | Tên tỉnh/thành (`tentinh`) |
  | :--- | :--- | :--- | :--- |
  | 20197 | Phường An Hải Bắc | 48 | Thành phố Đà Nẵng |
  | 20200 | Phường Phước Mỹ | 48 | Thành phố Đà Nẵng |
* **Vai trò trong kho:** Dùng làm chiều **`DimCommune`** / **`DimProvince`** để người dùng báo cáo có thể lọc và xem số liệu theo Quận/Huyện/Tỉnh thay vì xem theo mã ô đất khó hiểu.

---

### Nguồn 5: Bảng Cầu nối Ô đất ↔ Xã phường (`interim/admin/cell_commune.parquet`)
* **Nó là gì?** Một ô lục giác tổ ong có thể nằm vắt ngang qua ranh giới giữa 2 xã. File này ghi rõ ô đất đó thuộc về mỗi xã bao nhiêu % diện tích.
* **Ví dụ các cột:**
  | Mã ô đất (`h3_r8`) | Mã xã (`commune_code`) | Tỷ lệ diện tích (`w`) |
  | :--- | :--- | :--- |
  | 8864264627fffff | 20197 (An Hải Bắc) | **0.7** (70%) |
  | 8864264627fffff | 20200 (Phước Mỹ) | **0.3** (30%) |
* **Vai trò trong kho:** Làm bảng **`BridgeCellCommune`** (Cầu nối quan hệ nhiều - nhiều). Giúp phân bổ công bằng: Nếu ô đó có 10.000 dân thì xã An Hải Bắc nhận 7.000 dân, xã Phước Mỹ nhận 3.000 dân, **tránh việc cộng trùng gấp đôi dân số**!

---

### Nguồn 6: Bảng Chiều dài đường sá theo ô đất (`interim/osm/osm_roads_h3.parquet`)
* **Nó là gì?** Thống kê xem trong từng ô lục giác có bao nhiêu mét đường ô tô, quốc lộ, ngõ hẻm.
* **Ví dụ các cột:**
  | Mã ô đất (`h3_r8`) | Đường lớn (`m_PRIMARY`) | Đường cao tốc (`m_MOTORWAY`) | Đường ngõ (`m_LOCAL`) |
  | :--- | :--- | :--- | :--- |
  | 8864264627fffff | 1.500 m | 0 m | 3.200 m (xe vào dễ) |
  | 8864264621fffff | 0 m | 0 m | 0 m (không có đường) |
* **Vai trò trong kho:** Cung cấp thông tin bối cảnh. Nếu một chỗ đông dân nhưng **không có đường ô tô đi vào** thì cũng không thể đặt trạm sạc xe điện được.

---

### Nguồn 7: Bảng Vị trí gợi ý mở trạm mới (`processed/candidate_sites.parquet`)
* **Nó là gì?** Thuật toán máy tính đã rà quét khắp bản đồ Việt Nam, né các vùng cấm (ao hồ, rừng núi, đường sắt) và tìm ra **16.686 vị trí tiềm năng** có thể đặt trạm sạc mới.
* **Ví dụ các cột:**
  | Mã ứng viên (`candidate_id`) | Tọa độ đề xuất (`lat, lng`) | Tỉnh đề xuất | Gần trạm biến áp (m) |
  | :--- | :--- | :--- | :--- |
  | CAND_001 | (16.065, 108.220) | Đà Nẵng | 120 m (rất thuận lợi kéo điện) |
  | CAND_002 | (16.080, 108.240) | Đà Nẵng | 350 m |
* **Vai trò trong kho:** Dùng làm chiều **`DimCandidate`** và Fact **`FactCandidateBenefit`**. Kho dữ liệu sẽ tính thử: *"Nếu xây trạm tại CAND_001 thì phục vụ thêm được bao nhiêu người dân mà các trạm cũ chưa với tới?"*

---

## 4. BỨC TRANH TOÀN CẢNH KHI NẠP VÀO KHO DỮ LIỆU

```
             ┌────────────────────────────────────────────────────────┐
             │       7 NGUỒN DỮ LIỆU BAN ĐẦU (Files)                  │
             └────────────────────────────────────────────────────────┘
                                         │
                                         ▼ (ETL trích xuất)
             ┌────────────────────────────────────────────────────────┐
             │            DATABASE: EVPlanning_Staging                │
             │           (Lưu trữ thô, kiểm tra lỗi)                  │
             └────────────────────────────────────────────────────────┘
                                         │
                                         ▼ (Làm sạch, gắn Surrogate Key, tính khoảng cách)
             ┌────────────────────────────────────────────────────────┐
             │              DATABASE: EVPlanning_DW                   │
             │                                                        │
             │  CÁC BẢNG CHIỀU (DIM):                                 │
             │   - DimStation (Trạm sạc hiện có)                      │
             │   - DimDate, DimHour (Thời gian)                       │
             │   - DimCellH3 (Ô đất) & DimRoad (Đường sá)             │
             │   - DimCommune, DimProvince (Xã, Phường, Tỉnh)         │
             │   - DimCandidate (Vị trí ứng viên quy hoạch)           │
             │                                                        │
             │  CÁC BẢNG ĐO LƯỜNG (FACT):                             │
             │   - FactStationActivity (Xe sạc theo giờ)              │
             │   - FactPopulation (Dân số theo ô)                     │
             │   - FactCoverage (Độ bao phủ trạm cũ trên dân cư)      │
             │   - FactCandidateBenefit (Lợi ích tăng thêm nếu mở trạm)│
             └────────────────────────────────────────────────────────┘
                                         │
                                         ▼
             ┌────────────────────────────────────────────────────────┐
             │            LỚP BÁO CÁO: SSAS CUBE & POWER BI           │
             │  - Bản đồ nhiệt trạm sạc & mật độ dân số              │
             │  - Biểu đồ giờ cao điểm sạc xe                         │
             │  - Dashboard gợi ý: Top 10 vị trí nên mở trạm sạc mới  │
             └────────────────────────────────────────────────────────┘
```

---

## 5. LỜI KHUYÊN KHI BÁO CÁO VỚI GIẢNG VIÊN

* **Khi thầy cô hỏi về nguồn:**
  > *"Nhóm em sử dụng bộ dữ liệu chuyên ngành gồm 7 tập dữ liệu nguồn (Source Datasets): danh mục trạm sạc chuẩn hóa, dữ liệu telemetry hoạt động trạm theo giờ, lưới dân số không gian H3 từ WorldPop, ranh giới hành chính từ VNSDI, mạng lưới đường từ OpenStreetMap và tập vị trí ứng viên quy hoạch trạm."*
* **Khi thầy cô hỏi về quy trình:**
  > *"Toàn bộ dữ liệu được nạp vào Staging `EVPlanning_Staging` để kiểm tra chất lượng (Data Profiling & Quality Gates). Sau đó luồng ETL thực hiện làm sạch, sinh khóa thay thế, xây dựng bảng cầu nối không gian Bridge, tính toán các chỉ số bao phủ và nạp vào mô hình hình sao (Star Schema) tại `EVPlanning_DW`."*
