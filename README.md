# Kho dữ liệu phân tích độ bao phủ mạng lưới trạm sạc

**Phạm vi hiện hành (người dùng chốt 16/11/2026): cả nước trong bộ dữ liệu, hỗ trợ lọc tỉnh/thành.** Xem [quyết định phạm vi và quy tắc dữ liệu thiếu](00_Documentation/PHAM_VI_TOAN_QUOC.md). Nhóm đã chốt nguồn, [mô hình logical](02_Design/MO_HINH_LOGICAL.md) và [thiết kế vật lý](02_Design/MO_HINH_PHYSICAL.md). Kho đã nạp đủ bảy nguồn cho snapshot v2 và đối soát chín kịch bản. Có thể bắt đầu bước 7. [Project SSIS và biên bản bước 6](09_Validation/BIEN_BAN_BUOC_6.md).

Ngày khởi động: 15/11/2026 (Asia/Saigon).

**Thư mục chính của dự án**, được người dùng thống nhất ngày 16/11/2026: `D:/My Data/VKU/HK1_2026_2027/DW/DataWH/EV_Network_Planning_DW`. Từ đây, tài liệu, thiết kế, SQL, ETL, SSIS, SSAS, dashboard và báo cáo mới được triển khai trong thư mục này. Dữ liệu gốc đang lưu ở thư mục dùng chung `../vgreen-charging-siting-data`; khi đọc nguồn phải ghi rõ đường dẫn và phiên bản.

Các thư mục đã tạo:

```text
EV_Network_Planning_DW/
├── 00_Documentation/  Quy trình và hồ sơ dự án
├── 01_Requirements/   Yêu cầu nghiệp vụ
├── 02_Design/         Logical, physical, sơ đồ và mapping
├── 03_Profile/        Mã và kết quả kiểm tra nguồn
├── 04_ETL/            Mã xử lý và thiết kế luồng nạp
├── 05_SQL/            Script tạo bảng, nạp và truy vấn SQL
├── 06_SSIS/           Project và package SSIS
├── 07_SSAS/           Project SSAS và thư mục MDX
├── 08_Dashboard/      Power BI
├── 09_Validation/     Kiểm thử, đối soát và thực nghiệm
└── 10_Report/         Báo cáo, slide và hướng dẫn bàn giao
```

Việc tạo thư mục không có nghĩa các thành phần bên trong đã được triển khai. Trạng thái công việc được theo dõi trong tài liệu quy trình.

**Khi tiếp tục dự án:** đọc mục 5 của [quy trình triển khai](00_Documentation/QUY_TRINH_TRIEN_KHAI.md) để biết bước đang làm và đầu ra còn thiếu. Số đầu tên thư mục không phải số bước; khảo sát và chốt nguồn luôn đứng trước thiết kế fact–dim.

Tên đề tài: **Xây dựng kho dữ liệu hỗ trợ phân tích độ bao phủ và định hướng phát triển mạng lưới trạm sạc xe điện.**

Đây là bản mới độc lập. Dự án `../EV_Charging_DW` được giữ làm bản tạm. Cập nhật 16/11/2026 theo hướng người dùng thống nhất: giữ phân tích hạ tầng và hoạt động theo địa phương/ngày/giờ làm nền, bổ sung phần bao phủ và phương án. Đã đọc trực tiếp các bảng lõi và chạy phép thử bao phủ; chưa tạo database, ETL hoặc cube mới. Xem [kiểm tra độ đầy đủ của nguồn](00_Documentation/SOURCE_SUFFICIENCY_REVIEW.md).

## 1. Mục tiêu và phạm vi đề xuất

Người sử dụng: bộ phận phân tích và phát triển mạng lưới.

Câu hỏi nghiệp vụ:

1. Hạ tầng phân bố thế nào so với dân cư?
2. Địa phương nào có nhiều dân cư chưa được bao phủ trong bán kính giả định?
3. Trong tập vị trí được xét, bổ sung một trạm ở đâu bao phủ thêm nhiều dân cư hơn?
4. Kết quả có thay đổi giữa các bán kính và tập trạm nền không?

Phạm vi: các địa phương Việt Nam trong bộ nguồn, hiện có 34 tỉnh/thành; phân tích hạ tầng, hoạt động và bao phủ trên dân số WorldPop 2025 có dữ liệu/phân bổ được. Xem tổng quan và lọc tỉnh; so sánh B0–B1–P trong từng tỉnh tại 1/3/5 km, thêm một trạm. Giữ phần thiếu là chưa xác định và không tự loại cả tỉnh vì thiếu một nguồn. Đường giao thông là bối cảnh bổ trợ. Đà Nẵng là trường hợp đã kiểm chứng sâu. Xem [hồ sơ nguồn toàn quốc](00_Documentation/CHOT_NGUON_DU_LIEU.md).

Kết luận hướng đến ưu tiên theo bao phủ dân cư. Dân số không đại diện trực tiếp cho khách hàng EV, nhu cầu sạc, công suất đáp ứng hoặc lợi nhuận.

## 2. Quy trình triển khai đã thống nhất

**Tài liệu hướng dẫn chính:** [QUY_TRINH_TRIEN_KHAI.md](00_Documentation/QUY_TRINH_TRIEN_KHAI.md). Tài liệu này ghi công việc, đầu ra, vị trí lưu và trạng thái của từng bước, thay cho cách đánh số mốc M0–M7 trước đây.

1. Xác định yêu cầu nghiệp vụ.
2. Khảo sát và chốt nguồn dữ liệu.
3. Thiết kế mô hình kho logical: nghiệp vụ → grain → dimension → fact.
4. Thiết kế physical, staging, mapping và luồng nạp.
5. Tạo database và bảng bằng SQL trong SSMS.
6. Xây và kiểm thử ETL bằng SSIS, SQL và Python.
7. Xây SSAS/MDX và dashboard Power BI.
8. Nghiệm thu, thực nghiệm, báo cáo và bàn giao.

Kiểm thử, lưu bằng chứng và viết báo cáo diễn ra xuyên suốt. Chạy thử một luồng nhỏ từ staging đến BI trước khi mở rộng. Không ấn định thời lượng khi chưa giải quyết các vấn đề nguồn và thử kiến trúc.

## 3. Kiến trúc triển khai dự kiến

```text
Nguồn cố định + hồ sơ phiên bản
             ↓
Python: đọc Parquet, chuẩn hóa và xử lý không gian
             ↓
SQL Server staging → dimension/fact → kết quả phân tích
             ↓
SSAS: cube, measures, phân cấp và MDX
             ↓
Power BI: tổng quan, bao phủ, phương án, kịch bản

SSIS: điều phối nạp, gọi bước xử lý, ghi log và kiểm soát lỗi
```

Tên database dự kiến: `EVPlanning_Staging`, `EVPlanning_DW`; project SSAS mới: `EVPlanning_SSAS`. Đây là tên thiết kế, chưa triển khai.

SSIS cần thể hiện rõ công việc tích hợp/nạp và kiểm soát dữ liệu. Phần GIS là bước biến đổi chuyên biệt. Cube phải khai thác các fact và trả lời câu hỏi nghiệp vụ; không chỉ trưng bày hình ảnh công cụ.

## 4. Mô hình kho dữ liệu

Xem [thiết kế logical bước 3](02_Design/MO_HINH_LOGICAL.md) để đọc sơ đồ, grain, chiều dùng chung và cách tính K1–K9.

## 5. Quy tắc tính và nghiệm thu

- Một ô gần nhiều trạm chỉ đóng góp dân số một lần vào bao phủ nền.
- Lợi ích ứng viên chỉ tính dân số trước đó chưa được bao phủ.
- Không cộng dân số qua phiên bản, kịch bản hoặc lần chạy.
- Không cộng lợi ích riêng của nhiều ứng viên thành lợi ích xây đồng thời.
- Tỷ lệ bao phủ = tổng dân số được bao phủ / tổng dân số trong cùng phạm vi; không bình quân tỷ lệ từng xã.
- Ô cắt nhiều địa phương phải phân bổ bằng trọng số có giải thích; không nhân bản toàn bộ dân số.
- Tập trạm nền phải xét vùng đệm ngoài AOI. Khoảng cách gần nhất nếu bị giới hạn vùng tìm kiếm phải có trạng thái tương ứng.
- Phân biệt thiếu dữ liệu với 0; giữ phần địa lý chưa ánh xạ được trong báo cáo QA.
- Chỉ công bố lần chạy hoàn chỉnh. Nạp lại không nhân đôi dữ liệu công bố.
- Kiểm tra SQL, SSAS và BI khớp; kiểm thử cả lựa chọn nhiều kịch bản/lần chạy.
- Tăng bán kính không làm giảm bao phủ nền với cùng dữ liệu; lợi ích tăng thêm của ứng viên không nhất thiết tăng.

## 6. Nội dung môn học cần xác nhận

Đã ghi nhận tiêu chí giảng viên qua người dùng: **“Nên lựa chọn đề tài/giải pháp có tính mới, có ý nghĩa, có baseline sẽ được đánh giá cao”**. Mục 7.1 của [yêu cầu nghiệp vụ](01_Requirements/YEU_CAU_NGHIEP_VU.md) ghi cách đáp ứng và kế hoạch so sánh baseline phương pháp; phân biệt với tập trạm nền. Các yêu cầu công cụ/sản phẩm chi tiết vẫn chưa có.

Các bài mẫu đã đọc cho thấy mô hình kho, ETL, cube/MDX và báo cáo là những phần cần chú trọng. Một bài có thêm Data Mining; chưa có rubric học kỳ hiện tại để xác định tính bắt buộc, số truy vấn hay công cụ phải dùng. Ghi nhận yêu cầu chính thức khi có để cập nhật kế hoạch; không tự coi phân tích bán kính là Data Mining.

Nguồn tham khảo đã đọc trên Drive:

- [Báo cáo kho dữ liệu – ĐẶNG QUỐC VIỆT.docx](https://docs.google.com/document/d/1z-b51BhdB1bzztl1zdLt_dOANpB277lQ/edit): thiết kế kho, ETL, Power BI.
- [DataWarehouse-Report – NGUYỄN VIẾT KHÔI.docx](https://docs.google.com/document/d/1TVnmlMpLR1VaMbJWOxSkLBZqOYhQETTO/edit): logical/physical, SSIS, SSAS, MDX, Data Mining.
- [22ite.075-Bùi Lê Nhật Thông-data warehouse – BÙI LÊ NHẬT THÔNG.docx](https://docs.google.com/document/d/1FArarOO_wiNuWmodJPf3RsShZaJP_0g-/edit): nguồn, mô hình sao, nạp SSIS.

## 7. Trạng thái và việc tiếp theo

Đã chạy [phép thử toàn quốc](00_Documentation/DANH_GIA_PHAM_VI_THUC_NGHIEM.md) cho cả 34 tỉnh; người dùng đã chốt phạm vi toàn quốc. Cấu hình v1 được giữ làm lịch sử kiểm chứng Đà Nẵng. Các kiểm tra bổ sung đã hoàn tất trong hồ sơ nguồn v2 ngày 17/11/2026.

Đã lập [đặc tả yêu cầu nghiệp vụ — bước 1](01_Requirements/YEU_CAU_NGHIEP_VU.md) ngày 16/11/2026, gồm bài toán, người dùng, câu hỏi, chỉ tiêu, phạm vi và các quyết định cần kiểm tra ở bước 2.

Đã kiểm tra nguồn trực tiếp và chạy phép thử bao phủ. Sau khi nạp dữ liệu bằng ETL, nhóm sẽ đối chiếu kết quả trong kho với các bảng khảo sát.

**Bước 2 toàn quốc đã hoàn thành ngày 17/11/2026.** N1–N4 có bằng chứng trong [hồ sơ nguồn](00_Documentation/CHOT_NGUON_DU_LIEU.md): kiểm tra 11.523 ô thiếu, xử lý 9 ứng viên, chốt 2.935 điểm và thử ba tập trạm toàn quốc. [Cấu hình v2](03_Profile/source_decisions_v2.json) là bản hiện hành. Nhóm đã thiết kế logical ngày 18/11, chốt thiết kế vật lý ngày 22/11, tạo và kiểm cấu trúc SQL Server ngày 23/11/2026. Hai kết nối SSIS đã đạt. Phép thử trực tiếp từ dịch vụ SSAS còn chờ instance. D8 đã có tiêu chí tính mới/ý nghĩa/baseline; yêu cầu công cụ/sản phẩm chi tiết còn chưa có.

- [Quy trình và trạng thái chi tiết](00_Documentation/QUY_TRINH_TRIEN_KHAI.md).
- [Kết quả kiểm tra độ đầy đủ nguồn](00_Documentation/SOURCE_SUFFICIENCY_REVIEW.md).
- [Hồ sơ kiểm kê ban đầu](00_Documentation/SOURCE_INVENTORY.md) — ghi trạng thái lần khởi động, được bổ sung bằng báo cáo kiểm tra sau đó.
