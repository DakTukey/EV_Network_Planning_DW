# BỘ CÂU HỎI VÀ ĐÁP ÁN VẤN ĐÁP ĐỒ ÁN KHO DỮ LIỆU
## Đề tài: Xây dựng kho dữ liệu hỗ trợ phân tích độ bao phủ và định hướng phát triển mạng lưới trạm sạc xe điện

> **Tài liệu chuẩn bị vấn đáp & bảo vệ đồ án**  
> **Áp dụng cho:** Hệ thống `EV_Network_Planning_DW`  
> **Dữ liệu nguồn:** `vgreen-charging-siting-data` (Snapshot 2026-07-31)  
> **Ngày cập nhật:** 23/11/2026  

---

## MỤC LỤC 18 CHỦ ĐỀ VẤN ĐÁP

1. [Định hướng đề tài & Mục tiêu nghiệp vụ](#chủ-đề-1-khi-nhóm-giới-thiệu-tên-đề-tài)
2. [Đối tượng người dùng & Tình huống sử dụng](#chủ-đề-2-khi-nhóm-nói-hệ-thống-hỗ-trợ-người-dùng)
3. [Bảy nhóm dữ liệu nguồn & Cách tích hợp](#chủ-đề-3-khi-nhóm-giới-thiệu-bảy-nhóm-dữ-liệu)
4. [Sự khác biệt giữa các con số trạm sạc (19.017 vs 15.739)](#chủ-đề-4-khi-báo-cáo-xuất-hiện-nhiều-số-lượng-trạm-khác-nhau)
5. [Khác biệt thời gian giữa các nguồn (Dân số 2025 vs Trạm 2026)](#chủ-đề-5-khi-nhóm-trình-bày-thời-gian-dữ-liệu)
6. [Giá trị của Kho dữ liệu so với kéo file vào Power BI](#chủ-đề-6-khi-giảng-viên-hỏi-giá-trị-của-kho-dữ-liệu)
7. [Mô hình Fact - Dimension (Tại sao có 6 Fact?)](#chủ-đề-7-khi-nhóm-trình-bày-mô-hình-factdimension)
8. [Ý nghĩa số liệu hoạt động sạc (Cột n_cars_charging)](#chủ-đề-8-khi-nhóm-giới-thiệu-hoạt-động-sạc)
9. [Công thức tính trung bình số xe sạc & Quy tắc 900 giây](#chủ-đề-9-khi-nhóm-nói-lấy-trung-bình-telemetry)
10. [Ý nghĩa chỉ tiêu Tỷ lệ bao phủ (81.7%)](#chủ-đề-10-khi-nhóm-đưa-ra-tỷ-lệ-bao-phủ)
11. [Khoảng cách địa lý & Bán kính giả định (1, 3, 5 km)](#chủ-đề-11-khi-nhóm-giải-thích-bán-kính-và-khoảng-cách)
12. [Dân số không gian H3, Bảng Bridge ô-xã & Dữ liệu thiếu](#chủ-đề-12-khi-nhóm-sử-dụng-dân-số-địa-giới-và-dữ-liệu-thiếu)
13. [So sánh 3 phương pháp B0, B1 và P](#chủ-đề-13-khi-nhóm-giới-thiệu-b0-b1-và-p)
14. [Tại sao P có kết quả tốt hơn B1?](#chủ-đề-14-khi-nhóm-nói-phương-pháp-p-có-kết-quả-tốt-hơn)
15. [Nguồn gốc và cách kiểm tra tập vị trí ứng viên](#chủ-đề-15-khi-nhóm-giới-thiệu-tập-vị-trí-ứng-viên)
16. [Đề xuất mở trạm & Ranh giới quyết định đầu tư](#chủ-đề-16-khi-nhóm-đề-xuất-vị-trí-mở-rộng)
17. [Đổi tình huống giả định & Tính phi cộng dồn](#chủ-đề-17-khi-giảng-viên-thay-đổi-tình-huống)
18. [Kiểm tra tính hợp lý của số liệu trực tiếp trên báo cáo](#chủ-đề-18-khi-giảng-viên-kiểm-tra-kết-quả-trực-tiếp-trên-báo-cáo)

---

### CHỦ ĐỀ 1: Khi nhóm giới thiệu tên đề tài

**Câu 1. Tóm lại, bài toán của em là muốn biết cái gì?**  
* **Trả lời:** Bài toán giải quyết 2 câu hỏi cốt lõi:
  1. *Hiện trạng:* Mạng lưới trạm sạc hiện tại đang phục vụ dân cư ra sao, khu vực nào đông dân mà chưa có trạm, và các trạm đang hoạt động với cường độ thế nào?
  2. *Quy hoạch:* Trong hàng ngàn vị trí đất tiềm năng, vị trí nào khi đặt thêm 1 trạm sạc sẽ **tăng thêm độ bao phủ dân số lớn nhất** (tránh đặt trùng lặp với trạm cũ)?

**Câu 2. Biết chỗ nào có trạm, chỗ nào chưa có trạm rồi thì mình làm gì tiếp?**  
* **Trả lời:** Dùng kết quả đó để làm căn cứ lập **Danh mục ưu tiên khảo sát mở trạm mới**. Thay vì đi tìm kiếm mù quáng, ban phát triển mạng lưới sẽ tập trung nguồn lực vào các khu vực "trũng" dịch vụ sạc có mật độ dân cư cao nhất.

**Câu 3. Em nói "định hướng phát triển mạng lưới", cụ thể hệ thống đưa ra được định hướng nào?**  
* **Trả lời:** Hệ thống đưa ra 3 định hướng cụ thể:
  * *Định hướng theo địa bàn:* Xếp hạng các tỉnh/thành hoặc xã/phường có tỷ lệ dân cư chưa được bao phủ cao nhất.
  * *Định hướng vị trí ứng viên:* Chỉ định cụ thể tọa độ điểm ứng viên mang lại dân số tăng thêm cao nhất (phương pháp P).
  * *Định hướng theo kịch bản:* Đánh giá độ nhạy khi thay đổi bán kính phục vụ (1km, 3km, 5km) để phù hợp với định hướng trạm sạc đô thị (bán kính nhỏ) hay trạm sạc liên tỉnh/ngoại ô (bán kính lớn).

**Câu 4. Bây giờ em chọn một tỉnh rồi chỉ cho thầy xem: từ kết quả này, em đề nghị người dùng làm việc gì?**  
* **Trả lời:** *(Ví dụ chọn Đà Nẵng, bán kính 3km)*  
  Thầy nhìn vào báo cáo Đà Nẵng: Hiện tại tỷ lệ bao phủ là 85%. Còn 15% dân số chưa có trạm. Trong 82 điểm ứng viên của Đà Nẵng, hệ thống chỉ ra điểm `CAND_DNA_01` giúp tăng thêm 14.500 người dân được phục vụ. Nhóm đề nghị đội ngũ phát triển mạng lưới cử chuyên viên đến đúng tọa độ của điểm `CAND_DNA_01` để khảo sát mặt bằng và thỏa thuận đấu nối điện.

---

### CHỦ ĐỀ 2: Khi nhóm nói hệ thống hỗ trợ người dùng

**Câu 1. Ai là người dùng chính của hệ thống này?**  
* **Trả lời:** Chuyên viên phân tích và Lãnh đạo **Ban phát triển mạng lưới trạm sạc xe điện** (Network Planning & Development Team).

**Câu 2. Người quản lý mạng lưới với người đi xe điện cần thông tin khác nhau, vậy em đang phục vụ người nào?**  
* **Trả lời:** Hệ thống này phục vụ **Người quản lý mạng lưới**, KHÔNG phục vụ người đi xe điện tìm trạm sạc (vì người đi xe điện cần app thời gian thực xem trạm nào trống để đến cắm sạc). Người quản lý cần dữ liệu phân tích vĩ mô, bao phủ dân cư và tối ưu hóa vị trí mở trạm mới.

**Câu 3. Giả sử thầy phụ trách phát triển mạng lưới và cần chọn nơi khảo sát mở trạm, thầy bắt đầu xem từ đâu?**  
* **Trả lời:** 
  1. Thầy vào trang **Tổng quan tỉnh/thành**: chọn tỉnh thầy phụ trách (ví dụ: Đà Nẵng).
  2. Xem **Chỉ số bao phủ hiện tại**: Xem tỷ lệ dân số chưa được phủ ($K_5$) và bản đồ nhiệt những ô đất chưa có trạm.
  3. Chuyển sang bảng **So sánh ứng viên**: Lọc theo bán kính (ví dụ 3km), hệ thống tự động xếp hạng Top ứng viên mang lại dân số tăng thêm lớn nhất.

**Câu 4. Xem xong những màn hình đó, thầy có căn cứ chọn A thay vì B chưa? Em chỉ ra căn cứ đó.**  
* **Trả lời:** Có căn cứ định lượng rõ ràng:
  * Điểm A bao phủ thêm **12.000 người dân mới**, phần trùng với trạm cũ chỉ 1.000 người.
  * Điểm B nằm trong khu dân cư 20.000 dân, nhưng có tới 18.000 dân đã nằm trong bán kính của trạm cũ bên cạnh $\rightarrow$ Điểm B chỉ tăng thêm được **2.000 người mới**.
  * $\rightarrow$ Thầy chọn điểm A vì hiệu quả mở rộng mạng lưới gấp 6 lần điểm B!

---

### CHỦ ĐỀ 3: Khi nhóm giới thiệu bảy nhóm dữ liệu

**Câu 1. Bảy nhóm dữ liệu này, mỗi nhóm cung cấp thông tin gì?**  
* **Trả lời:** 
  1. *Trạm sạc:* 19.507 bản ghi/định danh trong danh mục canonical, có vị trí và thuộc tính thiết bị; sau bộ lọc foundation còn 19.017 dòng snapshot hạ tầng.
  2. *Telemetry:* Lịch sử số xe sạc theo giờ của từng trạm.
  3. *Dân số WorldPop:* Ước tính số người dân trong từng ô lục giác H3 r8 toàn quốc.
  4. *Địa giới VNSDI:* Danh mục 3.321 xã/phường và 34 tỉnh/thành mới.
  5. *Cầu nối ô–xã (Bridge):* Tỷ lệ diện tích giao nhau giữa ô H3 và xã phường.
  6. *Đường sá OSM:* Chiều dài các loại đường (cao tốc, quốc lộ, ngõ hẻm) trong từng ô H3.
  7. *Vị trí ứng viên:* 16.686 vị trí tiềm năng mở trạm mới.

**Câu 2. Dữ liệu trạm, dân số và đường đang khác nhau như vậy, em nối chúng bằng cái gì?**  
* **Trả lời:** 
  * Nối giữa Dân số và Đường sá: Bằng **Mã ô lục giác H3 (`h3_r8`)**.
  * Nối giữa Dân số (ô H3) và Địa giới hành chính (Xã/Tỉnh): Qua **Bảng cầu nối `BridgeCellCommune`** bằng cặp khóa `(h3_r8, commune_code)`.
  * Nối giữa Trạm sạc và Dân số: Bằng **Khoảng cách không gian địa lý** (tính toán xem tâm ô H3 có nằm trong vòng tròn bán kính 1, 3, 5 km của trạm hay không), không nối bằng mã bằng phẳng.

**Câu 3. Bộ nguồn đã có dữ liệu chuẩn hóa và vị trí ứng viên rồi, vậy phần nhóm em tự xử lý nằm ở đâu?**  
* **Trả lời:** Phần nhóm tự làm là toàn bộ quy trình xây dựng Kho dữ liệu (DW):
  1. Thiết kế kiến trúc kho đa chiều (Mô hình Fact Constellation với 6 Fact, 5 Dim, 1 Bridge).
  2. Lọc sạch dữ liệu nghiệp vụ (Supply filter loại bỏ trạm lỗi tọa độ, trạm trùng, trạm out-of-service).
  3. Xây dựng ETL nạp Staging và nạp Kho, sinh Surrogate Keys.
  4. **Tự tính toán lại toàn bộ ma trận bao phủ dân cư** và **tính toán lợi ích tăng thêm của từng ứng viên** theo từng kịch bản bán kính (chứ không dùng bảng tính sẵn của tác giả).
  5. Dựng SSAS Cube, viết MDX và xây dựng Power BI Dashboard.

---

### CHỦ ĐỀ 4: Khi báo cáo xuất hiện nhiều số lượng trạm khác nhau

**Câu 1. Ở đây em nói 19.017 trạm, chỗ tính bao phủ lại dùng 15.739 trạm. Hai con số này khác nhau vì sao?**  
* **Trả lời:**
  * **19.017 trạm nền được chọn (`foundation=True`):** Là danh mục sau bộ lọc nguồn cho trạm công cộng, trạm chính, xe CAR và tọa độ hợp lệ; gồm **15.854 OPERATIONAL** và **3.163 MAINTENANCE**. Tập này dùng để mô tả hạ tầng theo trạng thái; không gọi là `INSTALLED_CLEAN`.
  * **15.739 trạm (`OPERATIONAL_CLEAN`):** Là trạm `OPERATIONAL` không mang cờ tọa độ nghi vấn `DUP_COORD_SUSPECT`. Đây là tập chính dùng tính bao phủ. So với 19.017, phần chênh **3.278** gồm 3.163 trạm bảo trì và **115 trạm OPERATIONAL có cờ tọa độ nghi vấn**; không phải toàn bộ đều đang bảo trì.
  * Để đối chiếu: `INSTALLED_CLEAN` là **18.853** (OPERATIONAL/MAINTENANCE, bỏ cờ nghi vấn); `OPERATIONAL_WITH_SUSPECT` là **15.854** (giữ cờ nghi vấn). Có **18.818 trạm trong tập 19.017 có telemetry**, còn 199 trạm không có tệp quan sát. Telemetry dùng cho Q2; thiếu telemetry tự nó không loại trạm khỏi phép tính bao phủ.

**Câu 2. Vậy khi thầy hỏi cả nước có bao nhiêu trạm trong nghiên cứu, em sẽ trả lời con số nào?**  
* **Trả lời:** Nhóm trả lời theo mục đích thống kê: nguồn canonical có **19.507 bản ghi/định danh trạm**; sau bộ lọc đưa vào snapshot hạ tầng còn **19.017**; có **18.818** trạm có telemetry; còn phép tính bao phủ chính dùng **15.739 OPERATIONAL_CLEAN**. Các con số thuộc những tập và câu hỏi khác nhau, không phải bốn phép đo cùng một tập trạm. Dữ liệu phản ánh snapshot nguồn tháng 7/2026, không phải kiểm kê hiện trạng ngoài thực địa.

**Câu 3. Một trạm không có telemetry thì em có bỏ luôn khỏi phần tính bao phủ không?**  
* **Trả lời:** Không loại trạm khỏi phép tính bao phủ chỉ vì thiếu telemetry. Nếu trạm vẫn thuộc tập nền `OPERATIONAL_CLEAN` thì nó vẫn được tính theo vị trí, kể cả khi không có mẫu hoạt động. Trạm `MAINTENANCE` hoặc có cờ tọa độ nghi vấn được xử lý theo các tiêu chí trạng thái/chất lượng riêng, không suy ra tình trạng thực tế chỉ từ việc có hay không có telemetry.

---

### CHỦ ĐỀ 5: Khi nhóm trình bày thời gian dữ liệu

**Câu 1. Dân số của em là năm 2025, còn trạm là tháng 7/2026, đúng không? Vậy con số bao phủ em đang trình bày là kết quả của thời điểm nào?**  
* **Trả lời:** Đúng ạ. Kết quả bao phủ phản ánh **Mô phỏng năng lực mạng lưới trạm sạc tại thời điểm snapshot tháng 7/2026 trên nền phân bố dân cư dự báo năm 2025**. Trong các bài toán quy hoạch dài hạn, việc kết hợp giữa hạ tầng hiện tại và dữ liệu dân số mốc gần nhất là thông lệ tiêu chuẩn.

**Câu 2. Em chọn một ngày trong dữ liệu telemetry thì mạng lưới và dân số có thay đổi theo ngày đó không?**  
* **Trả lời:** Không ạ! Dân số và mạng lưới trạm là dữ liệu tĩnh theo snapshot quy hoạch. Telemetry chỉ dùng để phân tích hoạt động sử dụng trạm theo giờ. Trên Dashboard, bộ lọc ngày/giờ chỉ tác động lên các biểu đồ xe sạc, không làm thay đổi con số dân số hay số lượng trạm.

---

### CHỦ ĐỀ 6: Khi giảng viên hỏi giá trị của kho dữ liệu

**Câu 1. Nếu chỉ muốn vẽ bản đồ trạm sạc, thầy đưa file vào Power BI cũng được. Kho dữ liệu của em giải quyết thêm việc gì?**  
* **Trả lời:** Kéo file phẳng vào Power BI chỉ vẽ được vị trí các điểm chấm chấm trên bản đồ. Power BI không thể giải quyết được các bài toán phức tạp sau:
  1. *Tránh cộng trùng dân số:* Khi 1 ô H3 nằm giữa 2 xã, Power BI thông thường sẽ làm sai số liệu do quan hệ nhiều-nhiều. Kho dữ liệu xử lý bằng bảng Bridge và trọng số $w$.
  2. *Tính toán không gian lớn:* Tính toán hàng triệu cặp khoảng cách giữa trạm, ứng viên và ô dân số trên 34 tỉnh $\times$ 9 kịch bản. Nếu để Power BI chạy trực tiếp sẽ bị tràn bộ nhớ (Out of Memory) hoặc đơ máy. Kho dữ liệu tính toán và lưu trữ sẵn theo mô hình Fact chuẩn.
  3. *Tính nhất quán (Single Source of Truth):* Đảm bảo mọi báo cáo từ hạ tầng, hoạt động đến quy hoạch đều truy vấn chung các bảng Chiều (DimStation, DimCommune, DimDate) có cùng một định nghĩa chuẩn.

---

### CHỦ ĐỀ 7: Khi nhóm trình bày mô hình Fact–Dimension

**Câu 1. Em có sáu fact, vậy một dòng trong từng fact đang đại diện cho cái gì (Grain)?**  
* **Trả lời:**
  * **F1 (`FactStationSnapshot`):** 1 dòng = 1 trạm sạc $\times$ 1 thời điểm snapshot hạ tầng.
  * **F2 (`FactStationHour`):** 1 dòng = 1 trạm $\times$ 1 ngày $\times$ 1 giờ quan sát.
  * **F3 (`FactCellPopulation`):** 1 dòng = 1 ô lục giác H3 $\times$ 1 phiên bản dân số.
  * **F4 (`FactCellRoad`):** 1 dòng = 1 ô lục giác H3 $\times$ 1 nhóm phân loại đường.
  * **F5 (`FactCellCoverage`):** 1 dòng = 1 lần phân tích $\times$ 1 ô H3 $\times$ 1 xã được phân bổ.
  * **F6 (`FactCandidateCellGain`):** 1 dòng = 1 lần phân tích $\times$ 1 vị trí ứng viên $\times$ 1 ô H3 trong bán kính $\times$ 1 xã thuộc tỉnh của ứng viên.

**Câu 2. Một ô nằm ở hai xã thì em lưu hai dòng. Khi cộng lên tỉnh, có bị tính dân số hai lần không?**  
* **Trả lời:** Không bao giờ bị tính 2 lần, vì trên mỗi dòng số dân đã được nhân với trọng số diện tích $w$ của xã đó ($w_1 + w_2 = 1.0$). Khi cộng dồn lên tỉnh, tổng hai dòng bằng đúng số dân ban đầu của ô.

---

### CHỦ ĐỀ 8: Khi nhóm giới thiệu hoạt động sạc

**Câu 1. Cột `n_cars_charging` cho biết số xe đang sạc hay số lượt xe đã vào sạc?**  
* **Trả lời:** Cho biết **Số lượng xe đang cắm sạc tại thời điểm quan sát (Occupancy / Đồng thời)**, KHÔNG PHẢI số lượt xe hoàn thành hay số khách hàng duy nhất.

**Câu 2. Nếu cùng một xe xuất hiện trong nhiều lần quan sát, em có đếm thành nhiều lượt sạc không?**  
* **Trả lời:** Dữ liệu nguồn không chứa biển số hay ID của xe, chỉ đếm số đầu súng đang có xe cắm. Do đó, hệ thống không tính "lượt sạc", mà tính chỉ số **"Tổng thời gian sạc (Giây-xe)"** và **"Số xe sạc trung bình trong giờ"**.

---

### CHỦ ĐỀ 9: Khi nhóm nói lấy trung bình telemetry

**Câu 1. Em tính số xe đang sạc trung bình bằng cách nào?**  
* **Trả lời:** Tính theo phương pháp trung bình gia quyền theo thời gian:
  $$\text{Số xe trung bình} = \frac{\sum (\text{Số xe} \times \text{Số giây duy trì})}{\sum \text{Tổng số giây quan sát được}}$$

**Câu 2. Vì sao em giữ một quan sát tối đa 900 giây (15 phút)? Nếu khoảng trống dài hơn thì xử lý thế nào?**  
* **Trả lời:** Một tín hiệu ping chỉ phản ánh trạng thái trong một khoảng thời gian ngắn. Áp mức trần 900 giây để ngăn chặn việc trạm bị mất mạng nhiều giờ mà hệ thống vẫn giả định xe đang cắm sạc liên tục. Nếu khoảng trống $> 900$ giây, thời gian vượt quá được coi là **Mất dữ liệu (No Data)**, mẫu số không được cộng dồn và không tự ý gán bằng 0.

---

### CHỦ ĐỀ 10: Khi nhóm đưa ra tỷ lệ bao phủ

**Câu 1. Em nói bao phủ 81,7459%, vậy 81,7459% của cái gì?**  
* **Trả lời:** Là tỷ lệ của **Dân số sống trong các ô H3 có trạm sạc bao phủ** chia cho **Tổng dân số có dữ liệu và phân bổ được** của địa bàn đó:
  $$\text{Tỷ lệ bao phủ} = \frac{\text{Dân số đã bao phủ (K4)}}{\text{Tổng dân số có dữ liệu (K3)}}$$

**Câu 2. Nếu ô đó gần ba trạm thì dân số được tính một lần hay ba lần?**  
* **Trả lời:** **Chỉ tính đúng 1 lần!** Ô đất chỉ cần nằm trong bán kính của *ít nhất một trạm* là được gắn nhãn `is_covered = True`. Dân số của ô không bị nhân theo số lượng trạm xung quanh.

---

### CHỦ ĐỀ 11: Khi nhóm giải thích bán kính và khoảng cách

**Câu 1. Tại sao em chọn bán kính 1, 3 và 5 km? Ba ki-lô-mét ở đây đo như thế nào?**  
* **Trả lời:**
  * Ba bán kính đại diện cho 3 tiêu chuẩn tiếp cận dịch vụ: 1 km (đi bộ / xe máy điện tiện lợi), 3 km (chuẩn dịch vụ đô thị cho ô tô điện), 5 km (khu vực ven đô hoặc ngoại thành).
  * Khoảng cách đo theo **Đường chim bay (Euclidean / Haversine)** từ tâm ô lục giác H3 đến tọa độ trạm sạc.

**Câu 2. Nếu trạm ở bên kia sông, khoảng cách gần nhưng phải đi vòng xa thì hệ thống có thể hiện được không?**  
* **Trả lời:** Dạ chưa ạ. Đây là **giới hạn nghiên cứu** mà nhóm đã nêu rõ trong tài liệu: Khoảng cách ở đây là **khoảng cách địa lý giả định**, chưa phải khoảng cách theo mạng lưới đường giao thông thực tế (Network Distance). Tuy nhiên, nhóm có đưa thêm lớp dữ liệu đường OSM (`FactCellRoad`) để người dùng tham khảo bối cảnh giao thông xung quanh ô đó.

---

### CHỦ ĐỀ 12: Khi nhóm sử dụng dân số, địa giới và dữ liệu thiếu

**Câu 1. Những ô thiếu dữ liệu dân số, em tính bằng 0 hay xử lý thế nào?**  
* **Trả lời:** Nhóm **giữ nguyên trạng thái `NULL` / `UNRESOLVED`**, tuyệt đối **không coi thiếu dữ liệu là bằng 0**! Nếu coi là 0 sẽ làm sai lệch mẫu số tính tỷ lệ bao phủ của cả tỉnh.

---

### CHỦ ĐỀ 13 & 14: Khi nhóm giới thiệu B0, B1 và P

**Câu 1. B0, B1 và P khác nhau ở chỗ nào?**  
* **Trả lời:**
  * **B0 (Baseline 0):** Hiện trạng mạng lưới, không mở thêm trạm nào.
  * **B1 (Baseline 1 - Chọn theo quy mô dân số):** Chọn ứng viên có **tổng dân số trong bán kính lớn nhất** (cách làm truyền thống).
  * **P (Proposed - Chọn theo độ phủ tăng thêm):** Chọn ứng viên mang lại **dân số mới chưa từng được trạm nào phủ là lớn nhất**.

**Câu 2. B1 chọn nơi có nhiều dân nhất, tại sao lại không phải nơi bao phủ thêm nhiều nhất?**  
* **Trả lời:** Vì nơi có nhiều dân nhất thường là khu trung tâm thành phố, nơi đó **đã có sẵn các trạm cũ phục vụ rồi**. Đặt trạm B1 vào đó sẽ bị trùng lặp vùng phủ gần như 100%, không giúp thêm được người dân mới nào.

**Câu 3. P tốt hơn B1 có phải do cách chọn định nghĩa như vậy không? Thực nghiệm cho biết thêm điều gì?**  
* **Trả lời:** Đúng một phần, P tốt hơn về chỉ tiêu dân số tăng thêm là do hàm mục tiêu của P nhắm thẳng vào chỉ tiêu đó. Tuy nhiên, thực nghiệm cung cấp giá trị thực tế quan trọng: **Định lượng chính xác mức độ lãng phí của B1**. Ví dụ tại Hà Nội, thực nghiệm cho thấy B1 chọn điểm trùng lặp tới 95% (tăng thêm 0 người), trong khi P chọn điểm tăng thêm hơn 10.000 người dân mới!

---

### CHỦ ĐỀ 15: Khi nhóm giới thiệu tập vị trí ứng viên

**Câu 1. Các vị trí ứng viên này do nhóm em tạo hay kế thừa từ tác giả nguồn?**  
* **Trả lời:** Kế thừa từ bộ dữ liệu gốc `candidate_sites.parquet` (16.686 điểm toàn quốc do tác giả sinh ra bằng thuật toán loại trừ vùng cấm, độ dốc, trạm điện).

**Câu 2. Vậy nhóm em đã kiểm tra thêm những gì trước khi dùng?**  
* **Trả lời:** Nhóm thực hiện 2 bước kiểm tra nghiêm ngặt:
  1. *Kiểm tra ranh giới hành chính:* Dùng đa giác xã VNSDI để xác định lại tỉnh thực tế của từng ứng viên (phát hiện và sửa nhãn 4 điểm bị gán sai tỉnh ở nguồn, loại 5 điểm nằm ngoài biên giới).
  2. *Kiểm tra khả năng tính toán:* Lọc ra tập 2.935 ứng viên hợp lệ để đưa vào ma trận tính toán độ nhạy 34 tỉnh.

---

### CHỦ ĐỀ 16: Khi nhóm đề xuất vị trí mở rộng

**Câu 1. Bây giờ thầy chỉ được chọn một vị trí để đi khảo sát, em chọn điểm nào? Vì sao?**  
* **Trả lời:** *(Chỉ vào màn hình Dashboard)*  
  Em chọn điểm có mã `[CAND_ID]` đứng đầu bảng xếp hạng P của tỉnh. Điểm này có con số **dân số tăng thêm ròng (`additional_population`)** cao nhất toàn tỉnh với **X người dân mới**, tỷ lệ trùng lặp chỉ Y%, và nằm cách đường lớn dưới 100 mét.

**Câu 2. Điểm này bao phủ thêm nhiều dân nhưng chưa biết nhu cầu xe điện, vậy em đề xuất đến mức nào?**  
* **Trả lời:** Nhóm đề xuất đây là **Vị trí ưu tiên số 1 để cử đoàn đi khảo sát thực địa**, chứ không khẳng định đây là điểm chắc chắn sinh lời 100%. Doanh nghiệp cần bước khảo sát thực tế về mặt bằng, nhu cầu xe taxi/cá nhân tại chỗ và khả năng cấp điện trước khi ký hợp đồng thuê đất.

---

### CHỦ ĐỀ 17: Khi giảng viên thay đổi tình huống

**Câu 1. Thầy đổi bán kính từ 1 km lên 3 km thì kết quả nào phải thay đổi? Lợi ích của ứng viên có nhất thiết tăng không?**  
* **Trả lời:**
  * Độ bao phủ nền của mạng lưới (B0) **chắc chắn tăng** (vì vòng tròn phủ rộng hơn).
  * Nhưng lợi ích tăng thêm của một ứng viên **KHÔNG NHẤT THIẾT TĂNG**, thậm chí có thể giảm! Vì khi bán kính trạm cũ tăng từ 1km lên 3km, các trạm cũ đã tự "liếm" hết phần dân xung quanh đó rồi, khiến cho phần dân số mới dành cho ứng viên bị co hẹp lại.

**Câu 2. Nếu thầy muốn xây 3 trạm, em có lấy 3 điểm đứng đầu rồi cộng lợi ích lại được không?**  
* **Trả lời:** **Tuyệt đối không được cộng gộp!** Vì 3 điểm đứng đầu có thể nằm gần nhau và cùng phủ chung một nhóm dân cư (bị chồng lấn lẫn nhau). Để chọn 3 trạm, phải giải bài toán tối ưu tổ hợp (Greedy / Facility Location): sau khi chọn trạm thứ nhất, cập nhật lại nền bao phủ rồi mới tìm tiếp trạm thứ hai.

---

### CHỦ ĐỀ 18: Khi giảng viên kiểm tra kết quả trực tiếp trên báo cáo

**Câu 1. Màu đỏ ở đây có nghĩa là gì? Khu vực không có dữ liệu có hiển thị giống khu vực bằng 0 không?**  
* **Trả lời:** 
  * Màu đỏ thể hiện **Khu vực có dân số chưa được bao phủ cao** (vùng trũng dịch vụ cần ưu tiên).
  * Khu vực **Không có dữ liệu (No Data / Out of Raster)** được tô màu xám nhạt và gắn nhãn "Chưa xác định", tách biệt hoàn toàn với màu trắng/xanh của khu vực "Dân số = 0" hoặc "Tỷ lệ = 0%".

**Câu 2. Nếu thầy thấy một kết quả không hợp lý, em sẽ kiểm tra lại theo thứ tự nào?**  
* **Trả lời:** Kiểm tra ngược theo chuỗi phả hệ dữ liệu (Lineage):
  1. *Kiểm tra tầng Báo cáo:* Xem có bị dính bộ lọc ẩn (Slicer) nào trên Power BI không.
  2. *Kiểm tra tầng Fact kho dữ liệu:* Viết câu lệnh SQL `SELECT` trực tiếp trên bảng Fact xem số liệu tổng hợp có khớp không.
  3. *Kiểm tra tầng Staging:* Xem dữ liệu sau khi làm sạch có bị loại nhầm bản ghi không.
  4. *Kiểm tra dữ liệu nguồn gốc:* Mở file Parquet/CSV gốc để đối soát giá trị thô ban đầu.
