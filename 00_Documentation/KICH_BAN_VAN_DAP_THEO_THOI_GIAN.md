# KỊCH BẢN VẤN ĐÁP VÀ BẢN ĐỒ CÂU HỎI CỦA GIẢNG VIÊN
## Đề tài: Xây dựng kho dữ liệu hỗ trợ phân tích độ bao phủ và định hướng phát triển mạng lưới trạm sạc xe điện

> **Tài liệu luyện tập bảo vệ đồ án theo tiến trình thời gian (00:00 – 30:00)**  
> **Áp dụng cho:** Hệ thống `EV_Network_Planning_DW`  
> **Vị trí lưu:** `00_Documentation/KICH_BAN_VAN_DAP_THEO_THOI_GIAN.md`  
> **Ngày lập:** 23/11/2026  

---

## 🗺️ TỔNG QUAN TIẾN TRÌNH THẨM ĐỊNH (30 PHÚT)

```
[00:00 - 05:00] GIAI ĐOẠN 1: Mở đầu, Tên đề tài & Bài toán thực tế
       │
[05:00 - 10:00] GIAI ĐOẠN 2: Khảo sát nguồn gốc & Cấp chi tiết dữ liệu (Grain)
       │
[10:00 - 18:00] GIAI ĐOẠN 3: Kiến trúc Kho dữ liệu & Quy trình xử lý (ETL)
       │
[18:00 - 24:00] GIAI ĐOẠN 4: Bản chất Phép tính, Thuật toán & Telemetry
       │
[24:00 - 30:00] GIAI ĐOẠN 5: Soi Dashboard trực tiếp & Đánh giá tính khả thi
```

---

## GIAI ĐOẠN 1: Mở đầu, Tên đề tài & Bài toán thực sự (Phút 00:00 – 05:00)
*Bối cảnh: Nhóm vừa chiếu slide mở đầu và giới thiệu tên đề tài. Giảng viên sẽ "chặn đầu" ngay để kiểm tra xem nhóm có hiểu rõ bài toán không hay chỉ làm theo cảm tính.*

| STT | Câu hỏi của Giảng viên | Ý đồ kiểm tra của Giảng viên | Gợi ý từ khóa trả lời chuẩn xác |
|:---:|---|---|---|
| **1** | **Tóm lại, bài toán của em muốn giải quyết điều gì?** (V12) | Kiểm tra mục tiêu cốt lõi: Là xem trạm cũ hay tìm chỗ mở trạm mới? | Trả lời 2 ý: (1) Đánh giá hiện trạng bao phủ của trạm cũ; (2) Tối ưu hóa vị trí mở trạm mới để tăng tối đa độ phủ dân cư. |
| **2** | **Biết chỗ nào có trạm, chỗ nào chưa có trạm rồi thì mình làm gì tiếp?** | Đề tài có tính ứng dụng không hay chỉ vẽ biểu đồ cho vui? | Lập **Danh mục ưu tiên khảo sát thực địa** cho ban phát triển mạng lưới VinFast/V-Green. |
| **3** | **Em nói "định hướng phát triển mạng lưới", cụ thể hệ thống đưa ra được định hướng nào?** (V20) | Tên đề tài hứa hẹn rất kêu, sản phẩm thực tế có khớp không? | Đưa ra 3 định hướng: (1) Địa bàn ưu tiên (tỉnh/xã); (2) Tọa độ ứng viên tối ưu ($P$); (3) Định hướng theo kịch bản bán kính (1-3-5km). |
| **4** | **Hệ thống này được xây dựng để phục vụ ai?** (V19) | Nhóm có xác định đúng người dùng (B2B hay B2C)? | Phục vụ **Người quản lý & quy hoạch mạng lưới**, KHÔNG phục vụ tài xế tìm trạm sạc. |
| **5** | **Dữ liệu của em là thời gian thực hay dữ liệu offline?** (V11) | Nhóm có hiểu bản chất Kho dữ liệu (DW)? | Dữ liệu **Snapshot quy hoạch & Lịch sử**, không phải hệ thống vận hành thời gian thực (OLTP). |
| **6** | **Em nói hệ thống có cảnh báo: cảnh báo điều gì, như thế nào và cho ai?** (V14) | Tránh việc "chém gió" chức năng không có thật. | Cảnh báo **vùng trũng dịch vụ** (mật độ dân cao nhưng ngoài bán kính trạm) và **nguy cơ quá tải** ở các trạm có số xe sạc cao liên tục. |

---

## GIAI ĐOẠN 2: Khảo sát nguồn gốc & Cấp chi tiết dữ liệu (Phút 05:00 – 10:00)
*Bối cảnh: Nhóm chuyển sang phần giới thiệu dữ liệu. Giảng viên kiểm tra xem nhóm có mở dữ liệu ra xem thật không hay chỉ lấy file có sẵn trên mạng.*

| STT | Câu hỏi của Giảng viên | Ý đồ kiểm tra của Giảng viên | Gợi ý từ khóa trả lời chuẩn xác |
|:---:|---|---|---|
| **7** | **Các bảng dữ liệu này đến từ một nguồn hay nhiều nguồn?** (V06) | Xuất xứ dữ liệu có rõ ràng, minh bạch không? | **Đa nguồn**: evcs.vn (trạm + telemetry), VinFast locator (phần cứng), WorldPop (dân số), VNSDI (địa giới), OSM (đường sá). |
| **8** | **Bảy nhóm dữ liệu này, mỗi nhóm cung cấp thông tin gì? Có bao nhiêu cột?** (V01, V02) | Nhóm có nắm được schema dữ liệu không? | Kể tên 7 nguồn: Trạm (56 cột), Telemetry (2 cột), Dân số H3, Địa giới xã, Cầu nối ô-xã, Đường OSM, Ứng viên. |
| **9** | **Dữ liệu dân số theo năm 2025, còn trạm sạc tháng 7/2026 thì kết hợp hai mức thời gian này thế nào?** (V03, V04) | Ghép 2 mốc thời gian có bị khập khiễng không? | Coi đây là **Ảnh chụp hiện trạng (Planning Snapshot)** để mô phỏng năng lực phục vụ mạng lưới tại thời điểm quy hoạch. |
| **10** | **Bộ nguồn đã có dữ liệu và vị trí ứng viên rồi, vậy phần nhóm em tự làm nằm ở đâu?** | Tránh hiểu lầm lấy sẵn kết quả của tác giả. | Tự thiết kế DW (6 Fact, 9 Dim, Bridge), tự viết ETL làm sạch, **tự tính toán lại toàn bộ ma trận bao phủ và so sánh B0/B1/P**, tự làm Power BI. |
| **11** | **Ở đây em nói 19.017 trạm, chỗ tính bao phủ lại dùng 15.739 trạm. Hai con số này khác nhau vì sao?** | Kiểm tra bộ lọc dữ liệu nghiệp vụ. | **19.017 (`foundation=True`)**: Danh mục sau bộ lọc nguồn, gồm 15.854 `OPERATIONAL` và 3.163 `MAINTENANCE`; không đồng nghĩa `INSTALLED_CLEAN`. **15.739 (`OPERATIONAL_CLEAN`)**: `OPERATIONAL` nhưng bỏ cờ `DUP_COORD_SUSPECT`; tập chính tính bao phủ. Chênh lệch 3.278 = 3.163 bảo trì + 115 trạm hoạt động có cờ tọa độ nghi vấn. `INSTALLED_CLEAN` riêng là 18.853; 18.818 trạm có telemetry là tập dùng cho Q2. |
| **12** | **Một trạm không có telemetry thì em có bỏ luôn khỏi phần tính bao phủ không?** | Nhóm có hiểu bản chất trạm vật lý? | **Không bỏ!** Mất kết nối telemetry chỉ là lỗi truyền thông, trạm vật lý vẫn phục vụ người dân bình thường. |

---

## GIAI ĐOẠN 3: Kiến trúc Kho dữ liệu & Quy trình xử lý (Phút 10:00 – 18:00)
*Bối cảnh: Trọng tâm môn học. Giảng viên kiểm tra kiến trúc Fact-Dimension, Staging và cách giải quyết bài toán quan hệ nhiều-nhiều.*

| STT | Câu hỏi của Giảng viên | Ý đồ kiểm tra của Giảng viên | Gợi ý từ khóa trả lời chuẩn xác |
|:---:|---|---|---|
| **13** | **Dữ liệu từ nhiều nguồn khác nhau, em sắp xếp và đưa vào hệ thống thế nào?** (V07, V08) | Quy trình ETL và Staging chuẩn Kimball. | Nguồn thô $\rightarrow$ `EVPlanning_Staging` (kiểm tra lỗi) $\rightarrow$ Làm sạch, sinh Surrogate Keys $\rightarrow$ Kho `EVPlanning_DW`. |
| **14** | **Nếu chỉ muốn vẽ bản đồ trạm sạc, kéo file vào Power BI cũng được. Kho dữ liệu giải quyết thêm việc gì?** | Giá trị cốt lõi của môn Kho dữ liệu. | Tính toán không gian hàng triệu cặp khoảng cách; xử lý quan hệ nhiều-nhiều tránh trùng dân số; tạo Single Source of Truth. |
| **15** | **Sơ đồ của em có tới 6 Fact, vậy một dòng trong từng Fact đại diện cho cái gì (Grain)?** | Kiểm tra xem sinh viên có thuộc Grain của 6 Fact không. | F1 (Trạm $\times$ Snapshot), F2 (Trạm $\times$ Giờ), F3 (Ô H3), F4 (Ô H3 $\times$ Loại đường), F5 (Lần chạy $\times$ Ô $\times$ Xã), F6 (Lần chạy $\times$ Ứng viên $\times$ Ô $\times$ Xã). |
| **16** | **Dân số theo ô H3, còn hoạt động theo trạm–giờ khác nhau như vậy, em gom nhóm thế nào?** (V09) | Khác Grain thì không được gộp chung 1 Fact. | Thiết kế theo mô hình **Fact Constellation (Chòm sao)** gồm 6 Fact chuyên biệt dùng chung các Dimension. |
| **17** | **Một ô nằm ở hai xã thì em lưu hai dòng. Khi cộng lên tỉnh, có bị tính dân số hai lần không?** | Bẫy cộng trùng dân số (Cực kỳ quan trọng!). | Dùng bảng **`BridgeCellCommune`** với trọng số diện tích $w$ ($w_1 + w_2 = 1.0$), dân số phân bổ $= \text{Pop} \times w$, tổng bảo toàn nguyên vẹn. |
| **18** | **Những ô đất thiếu dữ liệu dân số, em gán bằng 0 hay xử lý thế nào?** | Bẫy về dữ liệu khuyết tật (NoData vs 0). | Giữ nguyên trạng thái `NULL` / `UNRESOLVED`, tuyệt đối **không coi thiếu dữ liệu là bằng 0** để không làm sai mẫu số. |

---

## GIAI ĐOẠN 4: Bản chất Phép tính, Thuật toán & Telemetry (Phút 18:00 – 24:00)
*Bối cảnh: Giảng viên đi sâu vào công thức toán học, thuật toán quy hoạch và logic xử lý chuỗi thời gian.*

| STT | Câu hỏi của Giảng viên | Ý đồ kiểm tra của Giảng viên | Gợi ý từ khóa trả lời chuẩn xác |
|:---:|---|---|---|
| **19** | **Cột `n_cars_charging` cho biết số xe đang sạc hay số lượt xe vào sạc?** | Đọc hiểu đúng biến đo lường. | Là **Số xe đang cắm sạc đồng thời tại thời điểm quan sát (Occupancy)**, không phải lượt sạc hoàn thành. |
| **20** | **Em nói lấy giá trị trung bình xe sạc, cụ thể tính trung bình bằng cách nào?** (V10) | Công thức toán học tính trung bình. | Trung bình gia quyền: **Tổng giây-xe chia tổng giây quan sát** (`SUM(car_seconds) / SUM(covered_seconds)`). |
| **21** | **Vì sao em giữ một quan sát tối đa 900 giây (15 phút)? Nếu mất mạng lâu hơn thì sao?** | Xử lý dữ liệu ngoại lai trong IoT. | Tránh giả định xe cắm sạc liên tục khi trạm mất mạng. Vượt quá 900s coi là **Mất dữ liệu (No Data)**, không cộng dồn. |
| **22** | **Em nói tỷ lệ bao phủ 81,7%, vậy 81,7% của cái gì? Một người được tính bao phủ khi nào?** | Khái niệm tỷ lệ bao phủ. | Dân số ô có trạm chia Tổng dân số có dữ liệu. Điều kiện: Tâm ô nằm trong bán kính của **ít nhất một trạm**. |
| **23** | **Tại sao em chọn bán kính 1, 3, 5 km? Đây là khoảng cách chim bay hay khoảng cách đường phố?** | Giới hạn nghiên cứu không gian. | 1km (tiện lợi đô thị), 3km (chuẩn ô tô điện), 5km (ngoại thành). Đo theo **Đường chim bay (Euclidean/Haversine)** từ tâm ô H3. |
| **24** | **B0, B1 và P khác nhau ở chỗ nào? Tại sao P lại có kết quả tốt hơn B1?** | So sánh 3 phương pháp quy hoạch. | B0 (không thêm), B1 (chọn chỗ đông dân nhất $\rightarrow$ dễ trùng trạm cũ), P (chọn chỗ tăng thêm nhiều dân mới nhất). |
| **25** | **P tốt hơn B1 có phải xuất phát ngay từ tiêu chí chọn không? Thực nghiệm cho biết thêm gì?** | Nhận thức bản chất toán học. | P tối ưu phần tăng thêm nên đương nhiên cao hơn; thực nghiệm giúp **định lượng mức độ lãng phí của B1** (có nơi B1 tăng 0 người). |

---

## GIAI ĐOẠN 5: Soi Dashboard, Tính hợp lý & Nghiệm thu (Phút 24:00 – 30:00)
*Bối cảnh: Nhóm mở Power BI Desktop lên thao tác trực tiếp. Giảng viên chỉ tay vào màn hình hỏi từng chi tiết.*

| STT | Câu hỏi của Giảng viên | Ý đồ kiểm tra của Giảng viên | Gợi ý từ khóa trả lời chuẩn xác |
|:---:|---|---|---|
| **26** | **Màu đỏ, màu xanh trên biểu đồ thể hiện điều gì?** (V21) | Thiết kế trực quan có chuẩn không? | Màu đỏ: Vùng trũng thiếu trạm sạc / trạm quá tải. Màu xanh: Vùng đã bao phủ tốt / trạm hoạt động bình thường. |
| **27** | **Khu vực không có dữ liệu (NoData) có đang hiển thị giống khu vực bằng 0 không?** | Tránh làm sai lệch nhận thức người xem. | Tách màu xám nhạt cho `NoData`, không tô cùng màu với khu vực Dân số = 0 hoặc Tỷ lệ = 0%. |
| **28** | **Bây giờ thầy chọn một tỉnh rồi chỉ cho thầy xem: từ kết quả này, em đề nghị chọn vị trí nào?** | Thao tác demo thực tế. | Chọn Slicer Tỉnh (ví dụ Đà Nẵng) $\rightarrow$ Xem tỷ lệ bao phủ $\rightarrow$ Đọc mã và tọa độ điểm Top 1 theo phương pháp P. |
| **29** | **Nếu thầy muốn xây 3 trạm sạc, em có lấy 3 điểm đứng đầu rồi cộng dồn lợi ích lại được không?** | Bẫy về tính phi cộng dồn (Non-additive). | **Tuyệt đối không cộng gộp!** Vì các điểm có thể trùng vùng phủ của nhau. Phải giải bài toán tối ưu chọn tuần tự (Greedy). |
| **30** | **Từ vị trí đề xuất trên màn hình đến lúc quyết định xuống tiền xây trạm thật, người dùng cần kiểm tra thêm những gì?** | Đánh giá tính thực tiễn & ranh giới hệ thống. | Đây là **Ưu tiên địa điểm khảo sát**. Ra quyết định đầu tư cần thêm: **Khảo sát mặt bằng**, **Khả năng cấp điện**, **Nhu cầu xe điện thực tế**, và **Chi phí thuê đất**. |

---

### 👥 PHÂN CÔNG VAI TRÒ BẢO VỆ CHO 4 THÀNH VIÊN:

* **Thành viên 1 (Thuyết trình & Nghiệp vụ):** Nắm chắc **Giai đoạn 1 & Giai đoạn 5** (Bài toán VinFast, đối tượng người dùng, thao tác demo Power BI, ranh giới khảo sát).
* **Thành viên 2 (Dữ liệu & Khảo sát nguồn):** Nắm chắc **Giai đoạn 2** (7 nguồn dữ liệu, xuất xứ, cột dữ liệu, 19.017 vs 15.739 trạm, xử lý file Parquet/tar.zst).
* **Thành viên 3 (Kiến trúc Kho dữ liệu & SQL):** Nắm chắc **Giai đoạn 3** (Mô hình Fact Constellation 6 Fact, Bảng Bridge trọng số $w$, Staging, tránh cộng trùng dân số).
* **Thành viên 4 (Tính toán, Phép đo & Thuật toán):** Nắm chắc **Giai đoạn 4** (Công thức trung bình telemetry 900s, bán kính 1-3-5km, bản chất B0 vs B1 vs P).
