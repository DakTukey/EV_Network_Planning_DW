# Quy trình triển khai đồ án Kho dữ liệu trạm sạc

Ngày thống nhất quy trình: 16/11/2026 (Asia/Saigon).

Ngày đối chiếu trạng thái và cập nhật gần nhất: 15/12/2026.

Tên đề tài: **Xây dựng kho dữ liệu hỗ trợ phân tích độ bao phủ và định hướng phát triển mạng lưới trạm sạc xe điện.**

Đây là tài liệu chính để nhóm theo dõi thứ tự triển khai. Các bước dưới đây là kế hoạch; mục trạng thái ghi rõ công việc đã có bằng chứng. Tên thư mục và tệp đầu ra chưa tồn tại được ghi là dự kiến.

**Cách tiếp tục mỗi lần làm:** đọc mục 5, xác định bước đang làm và đầu ra còn thiếu; thực hiện công việc rồi cập nhật lại mục 5 bằng kết quả thực tế. Tám bước trong tài liệu này là thứ tự triển khai đã thống nhất. Số đầu tên thư mục hiện tại chỉ phục vụ lưu trữ, không đại diện cho thứ tự bước.

## 1. Hướng triển khai đã thống nhất

Giữ phân tích hạ tầng và hoạt động sạc theo địa phương, ngày, giờ làm nền tảng. Bổ sung dân số, đường và địa giới để nhận diện khoảng trống bao phủ, so sánh lợi ích khi bổ sung một trạm tại các vị trí ứng viên.

Người sử dụng là bộ phận phân tích và phát triển mạng lưới. Kết quả hỗ trợ ưu tiên khu vực/phương án theo mục tiêu bao phủ dân cư. Khảo sát thực địa là bước xác minh; quyết định đầu tư cần thêm nhu cầu EV, mặt bằng, cấp điện và chi phí.

Phạm vi hiện hành là cả nước trong bộ nguồn, hỗ trợ tổng quan và lọc tỉnh/thành. Tính trên dân số WorldPop 2025 có dữ liệu và phân bổ được, giữ riêng vùng chưa xác định. Tính khoảng cách địa lý với các bán kính giả định 1, 3, 5 km; so sánh B0–B1–P theo từng tỉnh và tập ứng viên hợp lệ của tỉnh đó. Đà Nẵng là trường hợp đã kiểm chứng sâu. Dân số không đại diện trực tiếp cho số khách hàng; đường tổng hợp theo ô chưa chứng minh thời gian lái xe. Phạm vi luôn gắn với snapshot và bộ lọc nguồn.

## 2. Tám bước và đầu ra

| Bước | Công việc chính | Công cụ/vị trí thao tác | Đầu ra trước khi chuyển bước |
|---|---|---|---|
| 1. Xác định yêu cầu | Người dùng, nỗi đau, quyết định, câu hỏi, chỉ số và phạm vi | Tài liệu nghiệp vụ | Đặc tả yêu cầu; mỗi câu hỏi có chỉ số và đầu ra tương ứng |
| 2. Khảo sát và chốt nguồn dữ liệu | Xuất xứ, niên đại, schema, khóa, NULL, trùng, đơn vị, tọa độ, liên kết và độ đầy đủ | Python, đọc tệp nguồn, hồ sơ nguồn | Data dictionary, QA, quy tắc xử lý; chốt AOI, nguồn và baseline |
| 3. Thiết kế mô hình kho | Chọn nghiệp vụ → grain → dimension → fact/measure; quan hệ, chiều dùng chung, phép tổng hợp | Sơ đồ và tài liệu thiết kế logical | Bus matrix, sơ đồ kho, grain, chỉ số và quy tắc tổng hợp được kiểm tra |
| 4. Thiết kế vật lý và luồng nạp | Tên bảng/cột, kiểu dữ liệu, khóa, chỉ mục, staging, mapping và xử lý lỗi/nạp lại | Tài liệu physical, mapping và script SQL | DDL cùng thiết kế luồng ETL đủ cụ thể để triển khai |
| 5. Tạo database và bảng | Chạy DDL đúng thứ tự phụ thuộc; kiểm tra bảng, khóa, kiểu và kết nối | SSMS / SQL Server Database Engine | Database staging và DW mới, cấu trúc khớp thiết kế |
| 6. Xây và kiểm thử ETL | Nguồn → staging → làm sạch/chuẩn hóa → dimension → fact; tính bao phủ, lợi ích ứng viên | SSIS, SQL, Python cho dữ liệu không gian | Package/script chạy lại được, log, dữ liệu lỗi và đối soát |
| 7. Xây lớp phân tích và báo cáo | Cube, measures, hierarchy, MDX, dashboard | SSAS, Power BI | Truy vấn và báo cáo trả lời yêu cầu; tổng khớp SQL |
| 8. Nghiệm thu và bàn giao | Chạy toàn luồng, kiểm thử, thực nghiệm, báo cáo, slide và hướng dẫn chạy | SQL/SSAS/BI và tài liệu | Bộ sản phẩm có bằng chứng, tái lập được và có demo |

Kiểm thử và viết báo cáo diễn ra ở từng bước. Có thể quay lại thiết kế nếu nguồn hoặc phép thử cho thấy mô hình chưa phù hợp. Trước khi triển khai rộng ở bước 6–7, chạy thử một phần dữ liệu xuyên suốt staging → DW → SSAS → BI; đây là một vòng thử trong quy trình, không thay thế bước thiết kế.

## 3. Thực hiện từng bước

### Bước 1. Xác định yêu cầu nghiệp vụ

Ghi cụ thể các câu hỏi:

- Hạ tầng trạm và hoạt động được quan sát theo địa phương/ngày/giờ như thế nào?
- Dân cư nào nằm ngoài phạm vi phục vụ giả định của tập trạm nền?
- Khu vực nào có nhiều dân cư chưa được bao phủ, với bối cảnh đường ra sao?
- Trong tập ứng viên, vị trí nào tăng bao phủ nhiều hơn khi thêm một trạm?
- Kết quả thay đổi thế nào giữa các bán kính và baseline?

Chốt định nghĩa, đơn vị, bộ lọc và điều kiện sử dụng của mỗi chỉ số. Dân cư tăng thêm là chỉ tiêu chính cho phần so sánh phương án; chồng lấn là thông tin giải thích, không tự coi chồng lấn là xấu trong mọi mục tiêu kinh doanh.

Đặc tả [YEU_CAU_NGHIEP_VU.md](../01_Requirements/YEU_CAU_NGHIEP_VU.md) được lập ngày 16/11/2026 và đã cập nhật theo hồ sơ nguồn toàn quốc v2 ngày 17/11/2026. Tài liệu ghi vấn đề, người dùng, Q1–Q6, chỉ tiêu, phạm vi và trạng thái các quyết định D1–D8. Các quyết định nguồn đã đủ cơ sở chuyển sang bước 3; yêu cầu công cụ/sản phẩm chi tiết của giảng viên còn cần bổ sung. Chưa chốt mô hình kho.

### Bước 2. Khảo sát và chốt nguồn

Các đầu vào đã chọn từ repository nguồn:

| Nhóm | Đường dẫn tương đối từ gốc vgreen-charging-siting-data |
|---|---|
| Trạm | `interim/canonical/stations/` |
| Hoạt động | `interim/evcs_timeseries.tar.zst` |
| Dân số | `interim/worldpop/worldpop_pop_2025_h3.parquet` |
| Địa giới | `interim/vnsdi/communes.parquet` |
| Phân bổ ô–địa phương | `interim/admin/cell_commune.parquet` |
| Đường | `interim/osm/osm_roads_h3.parquet` |
| Ứng viên | `processed/candidate_sites.parquet` |

Giữ README, manifest, QA và raster dân số 2025 để kiểm tra; bảng connectors hỗ trợ đối chiếu cấu hình khi cần. Dữ liệu đã ghép/lọc sẵn như demand_h3, clean_supply, covered0 dùng làm đối chứng, có ghi nguồn gốc.

Đã hoàn thành kiểm tra raster, quyết định ứng viên và độ nhạy cho phạm vi toàn quốc ngày 17/11/2026. Quy tắc, bằng chứng và kết quả nghiệm thu nằm trong [CHOT_NGUON_DU_LIEU.md](CHOT_NGUON_DU_LIEU.md).

Hồ sơ hiện hành gồm [quyết định nguồn toàn quốc](CHOT_NGUON_DU_LIEU.md), [từ điển nguồn/liên kết](TU_DIEN_NGUON_VA_LIEN_KET.md), [cấu hình v2](../03_Profile/source_decisions_v2.json) và bằng chứng trong `03_Profile/results/step2_v2/`. Đã kiểm tra raster toàn bộ 11.523 ô thiếu, chốt 2.935 ứng viên và thử ba tập trạm × ba bán kính trên 34 tỉnh.

[Hồ sơ nguồn ban đầu](SOURCE_INVENTORY.md), [đánh giá khả năng sử dụng](SOURCE_SUFFICIENCY_REVIEW.md) và `03_Profile/results/step2/` được giữ để truy vết. Telemetry đã được quét toàn quốc ở v1; v2 kế thừa bằng chứng đó sau khi xác nhận hash nguồn và quy tắc không đổi, không quét lại archive trong lần v2.

### Bước 3. Thiết kế mô hình kho logical

Làm theo bốn quyết định cho mỗi nhóm nghiệp vụ:

1. Chọn nhóm nghiệp vụ/phép đo cần mô hình hóa.
2. Khai báo grain bằng một câu: mỗi dòng đại diện cho điều gì.
3. Xác định các dimension phù hợp với grain.
4. Xác định fact/measure, đơn vị và quy tắc tổng hợp phù hợp.

Lập bus matrix để chỉ ra dimension nào dùng cho fact nào. Không nối tất cả dimension vào tất cả fact; không đưa ngày tải thành ngày quan sát. Sơ đồ có thể gồm nhiều fact dùng chung dimension; lựa chọn mô hình theo nghiệp vụ và grain, không theo số bảng muốn có.

Mô hình logical ngày 18/11/2026 nằm trong [MO_HINH_LOGICAL.md](../02_Design/MO_HINH_LOGICAL.md): Q1–Q6, grain của sáu fact, bridge ô–xã, hai kết quả tổng hợp, bus matrix, sơ đồ các ngôi sao dùng chung chiều và quy tắc K1–K9.

### Bước 4. Thiết kế physical, staging và mapping

Chuyển mô hình logical thành bảng/cột cụ thể, kiểu dữ liệu, khóa nguồn, khóa thay thế, khóa ngoại, ràng buộc duy nhất theo grain và chỉ mục cần thiết. Chốt cách quản lý phiên bản và thời điểm nguồn theo dữ liệu thật.

Staging tiếp nhận dữ liệu nguồn, giữ thông tin xuất xứ và lần nạp để đối soát. Không tự loại hết dữ liệu chưa hợp lệ trước khi lưu bằng chứng. Mapping cần có nguồn, cột nguồn, đích, cột đích, phép biến đổi, tra khóa và quy tắc NULL/lỗi.

Thiết kế luồng Parquet → bước Python → định dạng/bảng staging; telemetry cần lấy mã trạm từ tên tệp khi nguồn chỉ chứa timestamp và số xe. Chốt cách lưu hình học và đơn vị khoảng cách. SSIS có công việc nạp/điều phối và log rõ ràng.

Database đã triển khai gồm `EVPlanning_Staging`, `EVPlanning_DW` trên LocalDB. Phần SSAS dùng database `EVPlanning_OLAP`, Cube `Planning`, đọc bản sao tổng hợp `EVPlanning_CubeSource` trên SQL instance `EVPLAN`.

Đầu ra đã có: [mô hình physical và thứ tự chạy SQL](../02_Design/MO_HINH_PHYSICAL.md), [mapping](../02_Design/SOURCE_TARGET_MAPPING.md), [thiết kế ETL](../04_ETL/THIET_KE_LUONG_NAP.md) và năm script trong `05_SQL/`.

### Bước 5. Tạo database và bảng bằng SSMS

SSMS là công cụ chạy SQL, còn SQL Server Database Engine lưu database. Chạy DDL đã thiết kế theo thứ tự: database/schema → bảng quản lý/staging/dimension → fact và bridge theo phụ thuộc → các ràng buộc/chỉ mục liên quan. Chỉ chạy script tạo cấu trúc sau khi kiểm tra thiết kế và mapping, không tạo bảng tùy ý trong lúc kéo thả.

Đối soát metadata với thiết kế và thử kết nối SSIS/SSAS. Các lệnh tạo bảng có thể viết từ bước 4; bước 5 là thực thi và xác minh cấu trúc.

Đầu ra: database/bảng thực tế và biên bản/script kiểm tra trong `09_Validation/`.

### Bước 6. Xây ETL

Package đầu tiên nạp trạm vào staging để kiểm tra kết nối, schema, log và số dòng. Sau đó bổ sung các nguồn theo phụ thuộc. Nạp các dimension cần thiết trước fact, tra đúng khóa và giữ nhóm chưa xác định theo quy tắc đã thiết kế.

Phần không gian tính bao phủ và lợi ích ứng viên bằng cấu hình được lưu: AOI, dân số, baseline, bán kính, phương pháp khoảng cách và phiên bản mã. Giữ trạm ngoài AOI đủ gần để phục vụ dân cư bên trong; không cộng trùng dân số. Chỉ lưu ô trong vùng ứng viên phục vụ, tránh tích Descartes toàn bộ ô và ứng viên.

Nạp lại cùng cấu hình không nhân đôi kết quả công bố. Lần chạy lỗi không để BI đọc dữ liệu dang dở. Thiết kế chính sách cập nhật rõ ràng thay vì mặc định xóa toàn bộ lịch sử.

Đầu ra dự kiến: mã trong `04_ETL/`, package trong `06_SSIS/`, SQL nạp trong `05_SQL/`, log và đối soát trong `09_Validation/`.

### Bước 7. SSAS và Power BI

Power BI thuộc bước 7, dùng để xây biểu đồ, bản đồ, bộ lọc và dashboard. Bản đã triển khai dùng Import qua ODBC từ kho SQL. SSAS đã triển khai riêng cho bao phủ và B0/B1/P, đọc lớp tổng hợp theo tỉnh và kịch bản. Các kết quả được đối chiếu với cùng kho. Yêu cầu sản phẩm chi tiết của môn áp dụng theo giảng viên khi có.

Xây source/DSV, dimension, hierarchy, measure group và dimension usage phù hợp với mô hình. Xác định rõ phép Sum, Max, distinct count, tỷ lệ và các chiều không được cộng. Thử các quan hệ bridge và việc chọn nhiều kịch bản/lần chạy; không để tổng dân số lặp.

Viết MDX trả lời yêu cầu, đối chiếu với SQL rồi xây dashboard gồm hạ tầng, hoạt động, bao phủ và so sánh phương án. Hiển thị niên đại nguồn, phạm vi, baseline và bán kính. Slicer ngày hoạt động không làm người xem hiểu dân số hay snapshot hạ tầng thay đổi theo từng giờ.

Đầu ra dự kiến: `07_SSAS/`, `07_SSAS/MDX/`, `08_Dashboard/`.

### Bước 8. Nghiệm thu, báo cáo và demo

Kiểm tra khóa/grain, dân số thiếu, trọng số, tọa độ, biên AOI, chồng lấn, nạp lại và lần chạy lỗi. Giữ cùng baseline/dữ liệu thì tăng bán kính không giảm bao phủ nền; lợi ích tăng thêm của ứng viên phải tính lại, không áp cùng tính đơn điệu. Đối soát SQL → SSAS → dashboard.

Có một tình huống thực nghiệm hoàn chỉnh: xem hiện trạng → nhận diện khoảng trống → so sánh ứng viên → đổi giả định → giải thích phương án ưu tiên và giới hạn. Kết quả thử nguồn chưa được coi là kết quả cuối của hệ thống.

Bàn giao mã, cấu hình phụ thuộc, hồ sơ nguồn, mapping, sơ đồ, kết quả QA, truy vấn, dashboard, báo cáo, slide và hướng dẫn chạy lại. Chưa có rubric học kỳ hiện tại để coi Data Mining, số trang hoặc số truy vấn cụ thể là bắt buộc.

## 4. Nội dung lưu ở đâu và đưa vào báo cáo thế nào?

Đường dẫn dưới đây tính từ gốc `EV_Network_Planning_DW`. Đây là kế hoạch bố trí, không phải danh sách tệp đã hoàn thành.

| Nội dung | Vị trí lưu khi triển khai | Vị trí trong báo cáo dự kiến |
|---|---|---|
| Quy trình và trạng thái | `00_Documentation/QUY_TRINH_TRIEN_KHAI.md` | Mục phương pháp/quy trình thực hiện |
| Nỗi đau, mục tiêu, câu hỏi, phạm vi | `01_Requirements/` | Chương 1: Bài toán và mục tiêu |
| Nguồn, profiling, QA, niên đại | Hồ sơ nguồn trong `00_Documentation/`; script/kết quả trong `03_Profile/` | Chương 2: Khảo sát nguồn và chất lượng dữ liệu |
| Grain, dimension/fact, logical/physical, mapping | `02_Design/` | Chương 3: Phân tích và thiết kế kho |
| SQL, Python, SSIS, SSAS, BI | `04_ETL/` đến `08_Dashboard/` | Chương 4: Triển khai hệ thống |
| Đối soát và thực nghiệm | `09_Validation/` | Chương 5: Kiểm thử, thực nghiệm và đánh giá |
| Báo cáo, slide, hướng dẫn chạy | `10_Report/` | Bản báo cáo tổng hợp, phụ lục và tài liệu bàn giao |

Bố cục 5 chương là đề xuất cho nội dung thực tế của dự án, chưa phải quy định bắt buộc của giảng viên. Viết và lưu bằng chứng từ đầu, không đợi bước 8 mới viết báo cáo.

## 5. Trạng thái thực tế và việc tiếp theo

**Bước 8, kiểm tra tình trạng bàn giao ngày 15/12/2026.** Bản báo cáo 46 trang đang chờ nhóm xác nhận Bảng I. Đã kiểm tra hai tài liệu vấn đáp và phát hiện số bảng Dim ghi lần lượt 5 và 9, trong khi [DDL](../05_SQL/03_Warehouse.sql) có 10. [Kết quả ứng viên](../03_Profile/results/step2_v2/candidate_gains.csv) có 2.935 mã riêng biệt sau lọc từ 16.686 điểm nguồn, không có mã `CAND_DNA_01`. Cần sửa ví dụ, phân biệt hai phạm vi và điều chỉnh kịch bản từ bốn vai về ba. Chưa thấy slide hay gói nộp trong thư mục dự án. Đã có hướng dẫn riêng cho Power BI và SSAS, còn thiếu hướng dẫn chạy toàn bộ và bằng chứng thử trên máy khác. Tiếp tục theo [kế hoạch bước 8](KE_HOACH_BUOC_8.md).

**Bước 8, cập nhật báo cáo ngày 15/12/2026.** Đã lưu [Word](../10_Report/BAO_CAO_TRAM_SAC_CAP_NHAT_2026-12-15.docx) và [PDF 46 trang](../10_Report/BAO_CAO_TRAM_SAC_CAP_NHAT_2026-12-15.pdf) để nhóm rà soát, giữ nguyên bản ngày 25/11. Đã cập nhật năm chương, kết luận, phụ lục và 9 ảnh Power BI. Đã kiểm tra 35 giá trị MDX, 103 cột của 21 bảng và 93 liên kết nội bộ. Lệnh xuất PDF của Word bị treo nên đã tạo PDF từ bố cục từng trang do Word cung cấp. [Biên bản kiểm tra](../09_Validation/KIEM_TRA_BAO_CAO_2026-12-15.md) ghi kết quả đối chiếu và phạm vi đã thử.

Việc tiếp theo với báo cáo là đợi nhóm xác nhận phân công tại trang 3 rồi cập nhật Bảng I, mục lục, danh mục và PDF trước khi nộp. Phần còn lại của bước 8 gồm hướng dẫn chạy, slide, vấn đáp, kiểm thử demo và gói bàn giao trên máy khác. Chưa nghiệm thu toàn bộ dự án.

**Bước 8, kế hoạch ban đầu cho báo cáo ngày 15/12/2026.** Đã kiểm kê bản Word hiện hành và PDF 44 trang, xác định 9 ảnh Power BI trong 15 ảnh nhúng và lập [kế hoạch sửa theo chương, hình và trang](../10_Report/KE_HOACH_HOAN_THIEN_BAO_CAO.md). Nhóm sẽ xác nhận phân công sau. Tại thời điểm lập kế hoạch, bản cập nhật chưa được tạo.

Việc tiếp theo là tạo bản Word rà soát, cập nhật chương 5 trước, đặc biệt Hình 5.5a từ 1 km sang 3 km và phân tích ba bán kính ở Hình 5.5b. Sau đó cập nhật minh chứng triển khai và phụ lục, kiểm các chương còn lại và xuất bản rà soát. Phần phân công chờ xác nhận trước khi chốt bản nộp. Slide và vấn đáp thực hiện sau phần báo cáo.

**Bước 8, lập kế hoạch ngày 15/12/2026.** Đã lập [kế hoạch nghiệm thu và bàn giao](KE_HOACH_BUOC_8.md) theo bốn buổi dự kiến cho ba thành viên. Đã kiểm lại SHA-256 của PBIX trùng với bản cải tiến. Thư mục `10_Report/` còn hai cặp Word/PDF, bản hiện hành có trước lần đổi giao diện. Chưa thấy slide bảo vệ trong dự án. Tài liệu vấn đáp còn sai số thành viên, số bảng Dim và ví dụ ứng viên. Chưa nghiệm thu hoặc bàn giao.

Việc tiếp theo là xác nhận phân công thực tế, cập nhật ảnh và chú thích Power BI trong bản Word hiện hành, đồng thời chuẩn bị hướng dẫn chạy. Sau đó xuất lại PDF, hoàn thiện slide, sửa vấn đáp, kiểm demo trên máy trình bày và thử gói giải nén. Lịch và vai trò trong kế hoạch là đề xuất, chưa phải phân công được nhóm xác nhận.

**Bước 7, cải tiến Power BI ngày 15/12/2026.** Dùng [EVPlanning.pbix](../08_Dashboard/EVPlanning.pbix) để trình bày và [EVPlanning.pbip](../08_Dashboard/EVPlanning.pbip) để chỉnh sửa. Cả hai mở ở trang 04, bao phủ toàn quốc 3 km. Trang 07 mặc định chọn riêng An Giang và 3 km với trạm hoạt động đã lọc. Đã thống nhất bố cục, tiêu đề, bảng, màu, thẻ chỉ số, bộ lọc và thứ tự 9 trang. Trang 05 ghi rõ lượt ô–xã thiếu dân số. Trang 09 có thêm biểu đồ so sánh mức tăng lớn nhất theo bán kính. Giữ nguyên mô hình và 10 truy vấn nguồn.

- Đã kiểm tra [ảnh 9 trang](../09_Validation/PowerBI_2026-12-15/Tong_quan.png) từ Desktop. Mở lại PBIX xuất từ PBIP, kiểm tra CRC, khớp 83 tệp JSON định nghĩa báo cáo, 71 visual. [Kết quả DAX](../09_Validation/POWERBI_CAI_TIEN_2026-12-15.json) khớp các phép thử trước và cho mức tăng cao nhất tại An Giang lần lượt khoảng 11.648, 24.345 và 28.276 người ở 1, 3, 5 km. Đã cập nhật [hướng dẫn](../08_Dashboard/HUONG_DAN_SU_DUNG_DASHBOARD_EVPLANNING.md) và [kịch bản demo](../08_Dashboard/HUONG_DAN_THUYET_TRINH_POWERBI_CHO_BAN.md).
- Tiếp theo ở bước 8, kiểm tra bản đồ và Refresh trên máy trình bày nếu cần nạp lại kho, cập nhật ảnh trong báo cáo và slide. Chưa thử mọi tổ hợp bộ lọc. Các ghi nhận 1 km, thứ tự trang khác nhau và 51 visual bên dưới áp dụng cho [bản trước cải tiến](../09_Validation/EVPlanning_truoc_cai_tien_2026-12-15.zip).


**Bước 7, kiểm tra Power BI ngày 15/12/2026.** [Kết quả đối soát PBIX với SQL và PBIP](../09_Validation/POWERBI_DOI_SOAT_2026-12-15.json) ghi nhận 2.656.404 dòng trong 10 bảng. Không thiếu hoặc thừa dòng theo khóa, không có số liệu lệch quá ngưỡng. Có 20 tên trạm chỉ khác chữ hoa và chữ thường. Hai bản khớp 21 công thức DAX, 10 truy vấn Import và cấu hình 51 visual trên 9 trang. Thứ tự và trang mở đầu khác nhau. Tỷ lệ phủ toàn quốc ở 3 km là 81,75%. Đã cập nhật DSN bằng `-PrepareOnly` sau lỗi 08001 do LocalDB đổi địa chỉ. Giữ nguyên PBIX và PBIP.

- Khi demo **So sánh B0, B1 và P**, chọn riêng An Giang và **3 km · Trạm hoạt động đã lọc** để khớp báo cáo. P tăng khoảng 24.345 người ở 3 km, so với 11.648 ở 1 km đang lưu. Biểu đồ có thể trống khi chọn nhiều kịch bản cùng lúc.
- Cần ghi rõ đơn vị của tổng **Ô dân số chưa xác định**. An Giang có 123 lượt ô–xã thuộc 115 ô H3 riêng biệt. Toàn quốc có 13.812 lượt thuộc 11.523 ô. Trước buổi demo, mở [Mo_bao_cao.cmd](../08_Dashboard/Mo_bao_cao.cmd) để cập nhật kết nối, thử Refresh trong Desktop và kiểm tương tác bản đồ trên máy trình bày. Lần kiểm này chạy trực tiếp các truy vấn nguồn và DAX trên bản sao.

**Bước 6 và bước 8, kiểm tra trước bảo vệ ngày 15/12/2026.** Đã chạy được SSIS bằng F5, Power BI, SQL và MDX trên máy đã kiểm. Theo ưu tiên của nhóm, dùng [báo cáo hiện hành](../10_Report/BAO_CAO_TRAM_SAC_VIET_LAI.pdf) làm căn cứ cho demo và nghiệm thu. Đề cương ban đầu chỉ dùng để truy vết. Chưa chốt bàn giao. Xem [biên bản kiểm tra và kịch bản demo](../09_Validation/KIEM_TRA_BAO_VE_2026-12-15.md).

- Đã kiểm lại SHA-256 của 77 tệp nguồn và 19 tệp bằng chứng. LocalDB có batch 2 READY, 9 run PUBLISHED. Đối chiếu trực tiếp với CSV v2 khớp 306 dòng bao phủ, 26.415 dòng ứng viên và 918 dòng so sánh. Bản sao CubeSource khớp 918 dòng. Ba truy vấn trên Cube Planning [khớp SQL 35/35 giá trị](../09_Validation/MDX_2026-12-15.json).
- Đã khởi động LocalDB, dùng chế độ PrepareOnly cập nhật DSN dự án đang trỏ tới địa chỉ cũ, chạy được 10 truy vấn nguồn và kiểm tra DAX trên bản sao PBIX bằng Power BI Desktop. Trang so sánh lưu ở 1 km. Để khớp báo cáo, chọn An Giang, trạm hoạt động đã lọc, 3 km. P tăng khoảng 24.345 người, B1 tăng 0. Chưa thử lại toàn bộ thao tác bản đồ hay Refresh trong Desktop.
- Đã thêm [lối mở SSIS](../06_SSIS/Mo_SSIS.cmd) kiểm tra Visual Studio 2026, thư viện Execute Process, Python và LocalDB. [Hai lần F5](../09_Validation/BIEN_BAN_BUOC_6.md) thành công sau 45 và 27 giây, lần thứ hai sau Rebuild Solution. Cả hai kiểm được 234 ô, hoàn thành 5 tác vụ Python và kết thúc với mã 0. [Kết quả](../09_Validation/BUOC_6_KET_QUA.json) giữ nguyên sáu tổng fact và chín RunKey 1–9 của batch 2. Phù hợp mục 4.2 về chạy lại cùng snapshot. Chưa thử nạp từ kho trống. DTExec 17 độc lập của SQL Server vẫn thiếu thư viện Execute Process trên máy này.
- Tiếp theo, chốt phân công ba người, cập nhật danh mục và xuất lại báo cáo, chuẩn bị slide, sửa tài liệu vấn đáp và kiểm tra gói bàn giao.

### Lịch sử các lần kiểm tra trước ngày 15/12/2026

**Bước 8, đánh giá tổng thể dự án ngày 12/12/2026.** Rà soát chỉ đọc toàn bộ hồ sơ và sản phẩm trong `EV_Network_Planning_DW/` cùng đề cương ban đầu `DCCT_EV_Charging.pdf` (lần kiểm này không chạy lại SQL/SSIS/SSAS trong sandbox). Bước 1–7 đã có bằng chứng hoàn chỉnh và đối soát khớp xuyên suốt từ nguồn v2 → SQL (`EVPlanning_Staging` 11 bảng, `EVPlanning_DW` 21 bảng, 4 view, 0 lỗi FK) → SSAS (`EVPlanning_OLAP`/`Planning`, 918 dòng, 35 giá trị MDX khớp SQL) → Power BI (9 trang, 10 bảng Import). Bước 8 đã có báo cáo 44 trang (`10_Report/BAO_CAO_TRAM_SAC_VIET_LAI.docx` và `.pdf`), song còn bốn nhóm việc cần khóa sổ trước khi nộp và bảo vệ: (1) xóa nhãn nháp `PHÂN CÔNG NHIỆM VỤ DỰ KIẾN` / lời nhắc xác nhận trong báo cáo sau khi nhóm chốt phân công và xuất lại PDF (cân nhắc bổ sung ảnh Data Flow Designer và cây Cube SSMS nếu cần bám sát bài mẫu); (2) chuẩn hóa các điểm lệch thuật ngữ/con số trong bộ tài liệu hỗ trợ thuyết trình và vấn đáp (`BO_CAU_HOI_VA_TRA_LOI_VAN_DAP.md` còn ghi 16.686 ứng viên, 5 Dim và ví dụ mã giả định `CAND_DNA_01`; `KICH_BAN_VAN_DAP_THEO_THOI_GIAN.md` chia vai 4 thành viên thay vì 3 thành viên thực tế và ghi 9 Dim; `HUONG_DAN_THUYET_TRINH_POWERBI_CHO_BAN.md` và `HUONG_DAN_SU_DUNG_DASHBOARD_EVPLANNING.md` còn gọi `P` là "thuật toán tham lam tối ưu của nhóm" và mô hình Star Schema thay vì Fact Constellation / quy tắc chọn 1 trạm); (3) tạo bộ slide thuyết trình bảo vệ (`.pptx`, hiện chưa có trong dự án) và cập nhật các dòng trạng thái cũ trong `EV_Network_Planning_DW/README.md`; (4) đóng gói hướng dẫn môi trường/thư viện Python (hiện tham chiếu `tmp/step2_libs`, `tmp/hf_audit_libs`) để đảm bảo tái lập khi bàn giao.

**Bước 8, đối chiếu cách viết báo cáo với bài mẫu ngày 25/11/2026.** Đã liệt kê lại thư mục Drive và đọc nội dung hiện tại của `DataWarehouse-Report - NGUYỄN VIẾT KHÔI.docx` (ID `1TVnmlMpLR1VaMbJWOxSkLBZqOYhQETTO`) và `Báo-Cáo-Kho-DLL - Gemini Hyu.docx` (ID `1wFzbkiAiJ7TB5iojLOLGpgHim7OmoYwt`). Bản viết lại có các phần nghiệp vụ, nguồn, thiết kế, ETL và kết quả, nhưng khác cách triển khai trình bày. Mẫu Khôi chia rõ logical/physical, SSIS, SSAS và từng câu phân tích kèm truy vấn, kết quả, đề xuất. Mẫu Gemini Hyu tách bảy chương và minh họa chi tiết Data Flow từng bảng, xây Cube và truy vấn MDX. Bản viết lại còn gộp SSAS vào phần phân tích và dùng nhiều bảng tóm tắt, từ điển cột nằm ở phụ lục. Cần điều chỉnh cấu trúc và minh chứng theo các điểm này nếu tiếp tục hoàn thiện mức độ bám bài mẫu. Lần đối chiếu này dùng nội dung đọc qua kết nối Drive, chưa xác minh trực quan phông/lề của hai tệp mẫu.

**Bước 8, báo cáo viết lại ngày 25/11/2026.** Đã xuất [bản Word](../10_Report/BAO_CAO_TRAM_SAC_VIET_LAI.docx) và [bản PDF 44 trang](../10_Report/BAO_CAO_TRAM_SAC_VIET_LAI.pdf). Đã kiểm tra bản in, tên giảng viên ThS. Mai Lam, ba thành viên và bốn số lượng trạm theo phạm vi sử dụng. Báo cáo có từ điển dữ liệu, chín trang Power BI, mô tả thành phần Data Flow theo gói SSIS và kết quả MDX tại An Giang. Bảng phân công chờ nhóm xác nhận. Minh chứng giao diện có Control Flow và kết quả MDX, còn thiếu ảnh bên trong Data Flow Designer và cây Cube trên SSMS. Cặp Word/PDF cũ được lưu riêng.

**Chuẩn bị vấn đáp ngày 25/11/2026 — giải thích các số lượng trạm.** Đối chiếu `station_selection.csv`, bộ lọc v2 và row count SQL: 19.507 bản ghi canonical; 19.017 dòng foundation (15.854 `OPERATIONAL`, 3.163 `MAINTENANCE`); 18.818 trạm trong foundation có telemetry; 15.739 `OPERATIONAL_CLEAN` dùng cho baseline bao phủ. Chênh 3.278 giữa 19.017 và 15.739 gồm 3.163 bảo trì và 115 trạm hoạt động mang cờ tọa độ nghi vấn. Đã sửa các ghi chú ôn tập từng gọi nhầm 19.017 là `INSTALLED_CLEAN` hoặc quy toàn bộ chênh lệch cho bảo trì. Xem [câu hỏi và trả lời vấn đáp](BO_CAU_HOI_VA_TRA_LOI_VAN_DAP.md), [kịch bản trình bày](KICH_BAN_VAN_DAP_THEO_THOI_GIAN.md) và [quyết định nguồn](CHOT_NGUON_DU_LIEU.md).

**Bước 8, cập nhật dự thảo tối 24/11/2026.** Đã tạo [bản Word cập nhật](../10_Report/BAO_CAO_KHO_DU_LIEU_TRAM_SAC_BAN_CAP_NHAT.docx), bổ sung tên giảng viên theo thông tin nhóm cung cấp, mục thuật ngữ, bảng cấu trúc 103 cột của 21 bảng, Data Flow kiểm đếm, định nghĩa chiều/measure Cube và ba ảnh Power BI còn thiếu (B0/B1/P, độ nhạy bán kính, bản đồ trạm). Đã kiểm cấu trúc OpenXML, 15 ảnh nhúng và các liên kết ảnh. Bảng nhiệm vụ là phương án đề xuất để nhóm xác nhận; mẫu Nguyễn Quyến trên Drive có bảng nhiệm vụ nhưng không có phần trăm. Dòng ngày/nhận xét vẫn để trống cho giảng viên ghi.

Theo đề nghị mới nhất, đã khôi phục tệp Word chính về bản trước khi bổ sung để nội dung khớp PDF đang có; bản mở rộng vẫn được giữ riêng tại `BAO_CAO_KHO_DU_LIEU_TRAM_SAC_BAN_CAP_NHAT.docx`. Chưa đánh dấu báo cáo hoàn tất: đã thử `render_docx.py` theo quy trình kiểm tài liệu nhưng kết xuất dừng vì không tìm thấy LibreOffice `soffice.exe`; do đó chưa kiểm tra dàn trang, mục lục sau phân trang hoặc xuất PDF mới. Trường mục lục/danh mục của bản cập nhật được đặt tự cập nhật khi Word mở nhưng chưa được kiểm bằng bản in. Yêu cầu duyệt thao tác giao diện Cube/SSMS gần nhất bị automatic approval review chặn do hết hạn mức đến 25/11/2026 01:32; thao tác chụp ảnh Cube chưa chạy và không tìm cách vòng qua lượt duyệt. Còn nhóm xác nhận phân công thực tế, bổ sung ảnh Cube Browser/SSMS thật nếu giảng viên yêu cầu, kiểm tra bản mở rộng bằng renderer phù hợp và bàn giao. Đã truy vấn lại SQL cho phân bố trạm theo tỉnh và bình quân xe đang sạc theo giờ (profile 900 giây). Tại An Giang, `02_AnGiang_Methods.mdx` trên Cube Planning cho phần tăng thêm B0/B1/P lần lượt là 0, 0 và khoảng 24.345,34 người; xem [ảnh cửa sổ kết quả MDX](../09_Validation/SSAS_MDX_AnGiang.png). Các nhận xét cũ bên dưới ghi theo thời điểm rà soát tương ứng.

**Kết luận rà soát toàn bộ tám bước ngày 24/11/2026.** Bước 1–5 đủ căn cứ cho triển khai. Bước 6 đạt phạm vi snapshot cố định. Power BI và phần Cube bao phủ/phương án ở bước 7 có bằng chứng chạy. Kiểm lại trực tiếp cho thấy 0 FK lỗi trạng thái, 0 nhóm trọng số ô sai, 0 dòng mất cân bằng dân số, 918 phương án OK. Nguồn Cube khớp kho ở toàn bộ 918 dòng/từng cột. Ba truy vấn MDX khớp 35 giá trị SQL. Các chỉ tiêu Power BI và hai grain mới vẫn khớp. Đủ cơ sở viết báo cáo, bước 8 còn báo cáo tổng hợp, slide, ảnh demo SSAS và chạy thử bàn giao. Xem [kết luận tám bước và giới hạn triển khai](../09_Validation/RA_SOAT_BUOC_1_DEN_7.md). Tệp giữ tên cũ để các liên kết tiếp tục hoạt động, nội dung đã cập nhật bước 8.

Các đoạn theo thời điểm bên dưới ghi quá trình triển khai. Những nội dung từng ghi chờ cài SSAS, thiếu Q4 hoặc thiếu kết quả Power BI được đánh giá theo kết luận hiện hành phía trên.

**Cập nhật SSAS thực tế ngày 24/11/2026.** Bộ cài SQL 2025 cho EVPLAN kết thúc Passed, mã thoát 0 lúc 15:17:53. Chỗ giao diện trông đứng yên đang thực hiện đăng ký WMI, sau đó hoàn tất bình thường. Hai dịch vụ SQL/SSAS đã chạy. Đã nạp 918 dòng từ kho sang lớp nguồn Cube, triển khai EVPlanning_OLAP/Planning, Process Full và thực thi ba tệp MDX. Cả 35 giá trị khớp SQL gồm hiện trạng quốc gia, B0/B1/P ở An Giang và P tại ba bán kính. Đã sửa hai lỗi script gặp khi chạy là khai báo XML trong yêu cầu AMO và lệnh Refresh metadata. [Bằng chứng cài đặt](../09_Validation/BUOC_7_CAI_DAT_EVPLAN.txt), [đối soát 35 giá trị](../09_Validation/BUOC_7_SSAS_MDX.json), [hướng dẫn Cube](../07_SSAS/README.md). Hoàn thành phần thực thi Cube cho bao phủ và so phương án của bước 7. Bước 8 còn tổng hợp báo cáo, ảnh demo SSAS và bàn giao môi trường. Ghi nhận chuẩn bị trước triển khai bên dưới được giữ theo thời điểm.

**Bước 7 – triển khai SSAS/MDX theo lựa chọn của nhóm ngày 24/11/2026.** Đã bổ sung [kế hoạch và hướng dẫn chạy](../07_SSAS/README.md), Cube đa chiều Planning ở dạng XMLA, ba tệp MDX và chương trình đối soát 35 ô MDX với SQL. Đã truy vấn LocalDB, xác nhận 918 khóa tỉnh–tập trạm–bán kính–phương án và mốc bao phủ toàn quốc, An Giang. Đã tạo XMLA bằng AMO và kiểm cấu trúc bốn chiều, bốn số đo nguồn. [Kiểm tra trước triển khai](../09_Validation/BUOC_7_SSAS_TRUOC_TRIEN_KHAI.json). Windows báo yêu cầu nâng quyền cài EVPLAN đã bị hủy. Chưa deploy, process hoặc chạy MDX trên SSAS. Việc tiếp theo là mở `07_SSAS/Trien_khai_Cube.cmd`, duyệt cài đặt, kiểm kết quả đối soát và lưu ảnh demo. Power BI chín trang đã được kiểm riêng.

**Kiểm riêng SSAS/MDX trong bài mẫu Drive ngày 24/11/2026.** Đã đọc lại danh sách thư mục và nội dung bốn báo cáo. Nguyễn Viết Khôi, mục 3.2–3.3, trình bày tạo/deploy/process cube, kiểm Browser và các câu MDX. Trần Lê Nhất Gô, mục 3.2.6–3.2.7, có tạo dự án SSAS, nguồn/DSV, dimension và cube, phần khai thác ghi SQL/Report Builder. Phạm Phú Nhân, chương triển khai, có mục SSAS và Hình 3.8 Khối Cube, mô tả deploy, chưa thấy MDX trong văn bản trích xuất. Đặng Quốc Việt có nêu SSAS ở lý thuyết/môi trường, phần triển khai đọc được tập trung SSIS và Power BI. Ba trong bốn bài được chọn có mô tả triển khai cube, một bài có câu MDX rõ ràng. Đây là căn cứ đề xuất bổ sung SSAS/MDX vào bước 7 để bám các mẫu có cube, còn tính bắt buộc của học kỳ phải theo giảng viên. Lần kiểm này chưa cài hay triển khai SSAS. Nguồn bổ sung [Báo cáo đồ án dataware house – PHẠM PHÚ NHÂN.docx](https://docs.google.com/document/d/1Kyzccab1ck0EK6dZLqUxtRg4ynZMla2X/edit), mục SSAS/Hình 3.8. Ba tệp còn lại được dẫn ở mục 6. Phần Power BI giữ trạng thái đã kiểm và lưu. Việc tiếp theo là chốt phạm vi SSAS/MDX của bước 7 và viết báo cáo bước 8.

**Đối chiếu trước khi viết Chương 4.** Cả 10 bảng Power BI dùng chế độ Import qua ODBC từ EVPlanning_DW. Trang đường chỉ chọn ô ngoài bán kính 3 km của tập trạm hoạt động đã lọc và có giá trị dân số phân bổ. Thư mục `10_Report/` còn trống tại lần kiểm này. Có thể viết ngay phần triển khai SQL, ETL và Power BI, đồng thời xác nhận với giảng viên về sản phẩm SSAS/MDX.

**Kiểm Power BI ngày 24/11/2026.** Bản chín trang đã Refresh mười bảng qua DSN cập nhật theo phiên LocalDB, xác nhận lưu dữ liệu vào project. Đã giảm mức cấp bộ nhớ cho ba truy vấn đọc kho. Đọc DAX xác nhận 2.211.042 dòng trạm–ngày–giờ và 395.276 dòng ô–xã, cả hai duy nhất theo khóa. Tỷ lệ bao phủ 3 km toàn quốc 81,75% trên dân số có dữ liệu. An Giang với trạm hoạt động đã lọc và bán kính 3 km có 3.047 ô thiếu đường, B1 tăng 0 người, P tăng khoảng 24.345 người. Đã đóng và mở lại project, chạy lại DAX trên dữ liệu đã lưu và xác nhận các số đo giữ nguyên. Đã sửa năm bảng trực quan có cột số đo bị ẩn và kiểm ảnh giao diện sau sửa. Trang Độ nhạy bán kính hiện đủ mã ứng viên, bán kính, phần phủ thêm, phần trùng và thứ hạng. Đã mở chín trang, thử lọc “Chưa biết” và quan sát bản đồ cùng bảng chi tiết thay đổi. Phạm vi kiểm gồm số liệu đối chứng, cấu hình và các tình huống giao diện nêu trên. [Kết quả DAX](../09_Validation/BUOC_7_DAX_9_TRANG.json), [cấu hình 9 trang](../09_Validation/BUOC_7_KIEM_TRA_CAU_HINH.json), [ảnh giao diện](../09_Validation/PowerBI_9_trang/). Tiếp theo xác nhận yêu cầu SSAS/MDX và tổng hợp báo cáo, demo, hướng dẫn bàn giao ở bước 8.

**Đối chiếu bài mẫu ngày 24/11/2026, trước lần kiểm Power BI cuối.** Đã đọc lại danh sách thư mục Drive (100 mục trả về, không coi là toàn bộ thư mục) và nội dung ba báo cáo của Nguyễn Viết Khôi, Đặng Quốc Việt, Trần Lê Nhất Gô; các liên kết ở mục 6. Các bài có khảo sát/thiết kế fact–dimension, triển khai nạp và phần khai thác/báo cáo, phù hợp các nhóm công việc bước 1–7 của dự án. Bài Khôi có triển khai SSAS, MDX và Data Mining; bài Gô có tạo dimension/cube SSAS và Report Builder; bài Việt trình bày chi tiết staging/SSIS và Power BI, có nêu SSAS trong môi trường nhưng phần văn bản đọc được chưa chứng minh đầy đủ triển khai cube. Không suy ra SSAS/MDX hoặc Data Mining bắt buộc trong học kỳ hiện tại chỉ từ bài mẫu. Bài mẫu cũng có chỗ thiếu nhất quán, nên dùng để tham khảo bố cục và bằng chứng, không coi là đặc tả kỹ thuật chuẩn.

So với các bài đã đọc, dự án có phần hỗ trợ quyết định cụ thể qua B0/B1/P và bằng chứng đối soát nguồn–kho–báo cáo. P tối đa hóa chính phần dân số tăng thêm nên P ≥ B1 không chứng minh một thuật toán mới. Có thể bắt đầu viết báo cáo, nhưng chưa chốt đủ sản phẩm nộp: còn hoàn tất kiểm tra bản Power BI sửa, xác nhận SSAS/MDX và bàn giao bước 8.

**Lịch sử trước lần Refresh thành công ngày 24/11.** Đã sửa cấu hình thành chín trang, bổ sung tổng quốc gia, chi tiết hoạt động theo trạm, bản đồ tâm ô/ứng viên, chỉ báo thiếu đường; Q4 chỉ lấy ô chưa phủ có dân số đã biết; đã ghim bộ nguồn/quy tắc và ghi rõ phạm vi ETL snapshot cố định. Đây là thay đổi tệp, chưa phải bằng chứng Refresh thành công. Lần làm mới cuối được kiểm tra đang chờ tài nguyên SQL; chưa xác nhận dữ liệu mới đã nạp và lưu. Bằng chứng tám trang/chín bảng bên dưới thuộc bản trước khi sửa, không dùng nghiệm thu bản mới. Thao tác tự động hủy Refresh để điều chỉnh bị chặn vì hệ thống duyệt quyền tự động hết hạn mức; thao tác chưa thực hiện, không phải kết luận thao tác không an toàn. Việc tiếp theo: giải quyết lượt Refresh đang chờ, kiểm SQL–Power BI và tương tác chín trang, lưu bản đã kiểm; sau đó tổng hợp báo cáo, demo và hướng dẫn bàn giao. Chi tiết đối chiếu Drive được bổ sung trong biên bản rà soát bước 1–7.

**Rà soát xuyên bước 1–7 ngày 24/11/2026.** Trình tự và logic chính phù hợp cho snapshot đã chốt, đủ cơ sở bắt đầu viết báo cáo. Kiểm trực tiếp SQL xác nhận batch 2 READY, chín run PUBLISHED, số dòng sáu fact khớp bằng chứng và không có FK bị tắt hoặc không tin cậy trong DW. Còn chênh lệch thiết kế–triển khai về tập ô Q4, RejectRow, cập nhật nhiều phiên bản/quy tắc và ghim cấu hình BI. Bước 7 và nghiệm thu bàn giao chưa hoàn tất. Xem [kết quả rà soát, mức ảnh hưởng và nội dung có thể viết](../09_Validation/RA_SOAT_BUOC_1_DEN_7.md). Việc tiếp theo là thống nhất các điểm lệch, hoàn thiện đầu ra bước 7, xác nhận yêu cầu SSAS/MDX và thực hiện bước 8 song song với viết báo cáo.

**Ngày 23/11/2026, bước 6 đã nạp và đối soát snapshot toàn quốc trên LocalDB. Bước 7 đã có tám trang Power BI đọc kho qua ODBC. Bản đồ đã hiển thị được điểm theo tọa độ sau khi sửa gán trường.** [Biên bản bước 6](../09_Validation/BIEN_BAN_BUOC_6.md).

Đã đối chiếu kết quả thực tế trong kho với nguồn v2 trên 306 dòng tổng hợp bao phủ theo tỉnh, 26.415 dòng lợi ích ứng viên và 918 dòng B0/B1/P. [Kết quả theo lần chạy](../09_Validation/BUOC_6_KET_QUA.json).

| Bước | Trạng thái hiện hành |
|---|---|
| 1 | Yêu cầu cả nước, lọc tỉnh/thành, trạng thái thiếu dữ liệu và B0–B1–P theo tỉnh đã rõ |
| 2 | N1–N4 hoàn tất: 11.523 ô thiếu đã kiểm tra raster, 9 ứng viên đã xử lý, 2.935 điểm cuối, ba tập trạm × ba bán kính trên 34 tỉnh; có hồ sơ/cấu hình v2 và đối soát |
| 3 | Hoàn thành [thiết kế logical](../02_Design/MO_HINH_LOGICAL.md): grain, chiều, fact, sơ đồ, ma trận, quy tắc tổng hợp và ví dụ đối chứng |
| 4 | Đã có DDL staging và DW, mapping bảy nguồn, bốn view, thiết kế luồng nạp, phục hồi và đối soát |
| 5 | Đã chạy 01–05, kiểm 11 bảng staging, 21 bảng DW, 4 view, khóa chính của 6 fact và kết nối SSIS. Đã thử nguồn quan hệ qua OLE DB. SSAS dùng EVPLAN và đọc bản sao 918 dòng đã đối soát |
| 6 | Batch 2 READY, sáu fact có dữ liệu, chín kịch bản PUBLISHED. Đã kiểm Data Flow, chạy lại và thử ẩn run lỗi trên các view |
| 7 | Power BI chín trang đã kiểm. SSAS EVPlanning_OLAP/Planning đã deploy, process và chạy ba truy vấn MDX cho bao phủ/phương án. Cả 35 giá trị khớp SQL. |
| 8 | Đã kiểm bản viết lại `10_Report/BAO_CAO_TRAM_SAC_VIET_LAI.docx` (44 trang, 8.208 từ, 15 ảnh nhúng) và bản xuất `BAO_CAO_TRAM_SAC_VIET_LAI.pdf` ngày 25/11/2026: đã đủ tên GVHD, bảng phân công, danh mục thuật ngữ, đủ ảnh 9 trang Power BI, bảng chi tiết Data Flow SSIS, giải thích Cube/MDX và Phụ lục B Từ điển dữ liệu 21 bảng (103 cột). Còn sửa tiêu đề/lời nhắc nháp ở mục Phân công nhiệm vụ (`DỰ KIẾN`/`cần xác nhận`) và xuất lại PDF cuối, kiểm tra số trang La Mã phần đầu nếu cần, cùng slide bảo vệ |

Đối chiếu bài mẫu Drive ngày 23/11/2026 sau khi đọc lại danh sách thư mục và nội dung ba báo cáo. DataWarehouse-Report – NGUYỄN VIẾT KHÔI, mục 3.2, mô tả kiểm tra cube qua Browser và thử measure/dimension; mục 4.3 trình bày đánh giá mô hình khai phá dữ liệu. Báo cáo kho dữ liệu – ĐẶNG QUỐC VIỆT, mục 2.1 của chương triển khai, trình bày luồng nạp/xác minh dữ liệu và log ETL. BaoCaoKhoDuLieu – Trần Lê Nhất Gô, mục 3.2.7, trình bày truy vấn và biểu đồ kết quả. Trong phần văn bản đọc được của ba tệp, chưa thấy một bước riêng mang tên “nghiệm thu” hay yêu cầu ký biên bản nghiệm thu. Căn cứ này xác nhận việc trình bày kết quả và kiểm tra hệ thống trong bài mẫu; yêu cầu chính thức của học kỳ hiện tại vẫn cần theo giảng viên. Giữ bước 8 của dự án để tổng hợp kiểm thử, đối chiếu SQL với báo cáo, demo nghiệp vụ và bàn giao. Nguồn được dẫn đầy đủ ở mục 6 dưới đây; lần đối chiếu này chưa thực hiện nghiệm thu hệ thống.

**Bằng chứng:** [hồ sơ nguồn v2](CHOT_NGUON_DU_LIEU.md), [nghiệm thu toàn quốc](../03_Profile/results/step2_v2/national_validation.json), [cấu hình v2](../03_Profile/source_decisions_v2.json), [từ điển nguồn](TU_DIEN_NGUON_VA_LIEN_KET.md). Dữ liệu gốc giữ nguyên; các thay đổi nhãn ứng viên được lưu ở lớp xử lý có lineage.

**Rà soát chốt ngày 24/11/2026 — bước 7 đang triển khai.** Đã đối chiếu từng khóa và từng cột của chín bảng Power BI với SQL. Tất cả khớp số dòng, tám bảng khớp giá trị trong ngưỡng kiểm tra. Có 20 tên trạm chỉ khác chữ hoa/thường. Đã kiểm tra công thức phần tăng thêm, phần trùng, tỷ lệ sau bổ sung, hạng B1/P và tổng dân số ngoài 3 km từ xã lên tỉnh. Xem [bằng chứng đối soát](../09_Validation/BUOC_7_DOI_SOAT_MO_HINH.json) và [hướng dẫn tám trang, ví dụ An Giang và đánh giá Q1–Q6](../08_Dashboard/HUONG_DAN_VA_RA_SOAT_BUOC_7.md).

Tiếp theo cần hoàn thiện lớp bản đồ vùng thiếu phủ/ứng viên, tổng bao phủ quốc gia, chi tiết hoạt động theo trạm, chỉ báo thiếu dữ liệu đường và khung gauge trống. Kiểm tương tác các trang và xác nhận yêu cầu SSAS/MDX trước khi chốt bước 7.

Bản tám trang đã Refresh và lưu trong Power BI Desktop. Đã đọc riêng từ mô hình bằng DAX và đối chiếu với SQL: 306 dòng đường theo tỉnh/nhóm, 26.415 dòng ứng viên theo kịch bản, 3.321 xã, 19.017 vị trí trạm, 7 nguồn, 34 tỉnh và 918 dòng so phương án. Lần kiểm tra ban đầu ghi nhận bản đồ bị tắt. Người dùng đã bật chức năng. Sau đó đã sửa cấu hình map để dùng X = kinh độ, Y = vĩ độ và kiểm tra trực tiếp hình ảnh các điểm quanh An Giang. DAX xác nhận bộ lọc An Giang có 390 trạm, vĩ độ 9,404472–10,960804 và kinh độ 103,842644–105,52346, theo phiên bản địa giới nguồn. [Kết quả truy vấn kho](../09_Validation/BUOC_7_TRUY_VAN.json).

Rà soát bản bốn trang trước khi mở rộng theo Q1–Q6 trên truy vấn nhập, công thức và bố cục Power BI đã lưu. Q1 có phân bố và trạng thái theo tỉnh, còn thiếu bản đồ trạm. Q2 đúng phép bình quân theo giây-trạm và có số mẫu, cực đại; báo cáo còn thiếu chỉ tiêu thời lượng quan sát để đánh giá độ đầy đủ. Q3 có dân số ngoài bán kính 3 km và tỷ lệ theo tỉnh, còn thiếu phân tích không gian chi tiết và phần dân số chưa xác định. Q4 chưa đưa dữ liệu đường vào báo cáo. Q5 có B0/B1/P, còn thiếu so sánh hai ứng viên theo phần mới và phần trùng. Q6 đổi được kịch bản, còn thiếu đối chiếu thứ hạng ứng viên giữa các bán kính khi giữ nguyên tập trạm. Cần ghi rõ niên đại từng nguồn trên báo cáo và xử lý một khung biểu đồ thanh chưa gắn trường trên trang bao phủ. Đây là rà soát cấu hình và bằng chứng hiện có, chưa nghiệm thu bước 7.

Đã kiểm tra cả tám biểu đồ trên bốn trang trong Power BI Desktop. Đối chiếu bằng DAX trực tiếp trên mô hình đã nạp cho kết quả 19.017 trạm, 18.038.335 mẫu, chín ngày và 24 khung giờ. Với mức giữ mẫu 900 giây, tổng xe-giây chia tổng giây-trạm có dữ liệu bằng 1,008793 xe đang sạc bình quân. Trang so sánh dùng cùng một tỉnh và kịch bản cho cả ba phương án.

Power BI Desktop đã nhập dữ liệu từ `EVPlanning_DW.dbo.vMethodComparison` qua tài khoản Windows trên máy. Truy vấn báo cáo trả 918 dòng cho 34 tỉnh, 9 kịch bản và 3 phương án. Đã kiểm tra trực tiếp trên giao diện: Cà Mau có khoảng 955.271 người ngoài bán kính 3 km với tập trạm hoạt động đã lọc; ở An Giang, tập trạm đã lắp đã lọc và bán kính 1 km, B1 tăng 0 người, P tăng khoảng 11.648 người. Đã xác nhận Power BI lưu dữ liệu cục bộ cùng project.

Môi trường bước 7 ngày 23/11/2026 có Power BI Desktop, Visual Studio 2026 với SSIS và SSMS 22. Lần kiểm kê SSAS chưa thấy dịch vụ và phần mở rộng Analysis Services Projects. Có sẵn bộ cài SQL Server tại D:/Programs/SQLServer2025/StdDev_ENU/SETUP.EXE.

Các ghi nhận dưới đây lưu lại trạng thái tại thời điểm thực hiện từng đợt khảo sát và thiết kế trước khi tạo database.

Đối chiếu bổ sung bước 4 ngày 22/11/2026: chạy phần SELECT của vMethodComparison trên SQLite với đầu vào tổng hợp candidate_gains.csv và coverage_by_province.csv của bước 2. Cả 918 dòng khớp baseline_method_comparison.csv về ứng viên chọn, dân số tăng thêm (sai số dưới 1e-5) và tỷ lệ sau bổ sung (dưới 1e-9). Phép thử này kiểm tra phần chọn phương án từ số liệu đã tổng hợp. Phần tính từ nguồn đến fact chi tiết vẫn cần kiểm sau nạp.

Kiểm tra thiết kế ngày 22/11/2026: năm script được phân tích bằng Microsoft ScriptDom theo cú pháp T-SQL 150. Logic SELECT của các view được thử độc lập bằng SQLite trên dữ liệu mẫu, chín kiểm tra đạt, gồm ô giao hai xã, ô thiếu, điểm hòa, ứng viên lợi ích 0, thiếu ứng viên, thiếu mẫu số và lọc lần chạy. Việc tạo đối tượng trên SQL Server và nạp nguồn thực tế thuộc bước 5–6.

Rà riêng fact–dimension ngày 19/11/2026: đã tách miền ô của fact dân số gốc khỏi phiên bản địa giới và làm rõ cách giữ ô thiếu khi lập fact bao phủ. Sơ đồ hiển thị riêng chiều ngày, giờ đúng như đặc tả. Bước 4 cần chuyển các grain thành khóa duy nhất và các quan hệ thành khóa ngoại; kiểm thử số dòng và tổng sau nạp khi triển khai ETL.

Rà soát chéo bước 1–3 ngày 18/11/2026: Q1–Q6 và K1–K9 có nguồn, grain và phép tổng hợp tương ứng. Từ bảng lợi ích ứng viên đã chọn lại 612 kết quả B1/P, kiểm tra 306 mốc B0 và phép cộng bao phủ trước/sau cho cả 918 dòng; không có sai khác ngoài ngưỡng 0,00001 người. Đã sửa câu mô tả B0 và dẫn chiếu tiến độ cũ; làm rõ cách hiển thị K6 và phạm vi xếp hạng Q6. Đây là đối soát trên đầu ra khảo sát, chưa thay cho kiểm thử fact sau nạp.

Giới hạn đã chốt: tỷ lệ chỉ tính trên dân số có dữ liệu/phân bổ được; NoData không bằng 0; định vị theo bộ polygon nguồn không xác nhận thực địa. D8 đã ghi nhận tính mới/ý nghĩa/baseline, còn thiếu yêu cầu công cụ/sản phẩm chi tiết từ giảng viên. Các giới hạn này không được ghi là đã xác minh ngoài phạm vi bằng chứng.

Cập nhật mục này theo bằng chứng sau mỗi đợt làm, không coi tạo thư mục hoặc phép thử là hệ thống đã triển khai.

Rà soát logic ngày 17/11/2026: đã đối chiếu yêu cầu bước 1 với quyết định nguồn bước 2; chưa thấy mâu thuẫn cốt lõi trong phạm vi đã công bố. Khi trình bày phải gọi B1 là ứng viên có tổng dân số trong cùng bán kính lớn nhất; P tối đa hóa phần dân số tăng thêm nên không dùng P ≥ B1 làm bằng chứng thuật toán mới. Lợi ích ứng viên chỉ tính dân số trong tỉnh đang xét, chưa bao gồm lợi ích ngoài tỉnh; đường và telemetry là lớp phân tích bổ trợ, chưa tham gia điểm xếp hạng P.

Rà soát tài liệu ngày 22/11/2026: đã đọc tám tệp trong `00_Documentation/` để tóm tắt nội dung, phân biệt hồ sơ hiện hành toàn quốc v2 với hồ sơ lịch sử Đà Nẵng/khảo sát ban đầu. Lần rà soát này chỉ đối chiếu nội dung tài liệu, không xác minh thêm việc thực thi SQL hoặc ETL; trạng thái vẫn là hoàn thành thiết kế bước 4, còn bước 5–8. Việc tiếp theo vẫn là chọn SQL Server instance, chạy script 01–05 và kiểm metadata theo hướng dẫn bước 5.

Rà soát cấu trúc nguồn ngày 22/11/2026: đã đối chiếu từ điển nguồn với `source_columns.csv`, `table_profiles.json`, `decision_checks.json` và mã đọc telemetry để giải thích định dạng, số dòng, kiểu cột, khóa và liên kết của bảy nhóm nguồn. Đây là diễn giải bằng chứng khảo sát đã có, không phải lần quét lại dữ liệu gốc; không thay đổi quyết định nguồn v2. Còn bước 5–8; việc tiếp theo vẫn là tạo và kiểm cấu trúc database trên SQL Server.

Rà soát bước 1–4 ngày 22/11/2026. Đã bổ sung điều kiện PUBLISHED cho view chi tiết vCandidateCellGain theo quy tắc công bố ở thiết kế ETL. Script view qua kiểm tra cú pháp T-SQL 150. Thử SELECT trên SQLite với bốn trạng thái BUILDING, FAILED, SUPERSEDED, PUBLISHED chỉ trả dòng PUBLISHED. Chạy lại phần chọn B0/B1/P từ các bảng tổng hợp bước 2 cho kết quả khớp cả 918 dòng về ứng viên, dân số tăng thêm và tỷ lệ sau bổ sung trong ngưỡng đối soát. Tiếp theo là bước 5 tạo và kiểm cấu trúc trên SQL Server, sau đó bước 6 nạp và kiểm dữ liệu từ nguồn đến báo cáo.

Hướng dẫn đọc nguồn ngày 23/11/2026. Đã đọc lại từ điển nguồn, source_columns.csv và table_profiles.json để xác định thứ tự xem bảy nhóm nguồn, bắt đầu từ trạm. Minh họa giá trị trạm lấy từ station_selection.csv của khảo sát v2; chưa mở lại dòng Parquet trong lần này do lệnh Python trên PATH chưa chạy được. Trạng thái triển khai vẫn chờ bước 5 tạo và kiểm cấu trúc SQL Server.

Kiểm tra phân vùng trạm ngày 23/11/2026. Thư mục stations có 65 phân vùng province_code. README mô tả Hive partitioning; province_crosswalk.csv xác nhận mã nhóm nguồn và mã tỉnh hành chính có ánh xạ, với AC mang trạng thái AMBIGUOUS. Ví dụ trong station_selection.csv, C.AC000010 thuộc mã hành chính 15 và C.AC000013 thuộc 25. Khi phân tích, dùng mã hành chính đã kiểm tra ở từng bản ghi, không coi mỗi thư mục là một tỉnh phân tích. Không thay đổi thiết kế hay trạng thái bước 5.

Diễn giải cấu trúc bảy nguồn ngày 23/11/2026. Đã đối chiếu lại source_columns.csv, từ điển nguồn và hồ sơ telemetry. Sáu nhóm Parquet lần lượt có 56/2/10/4/29/16 cột cho trạm, dân số, địa giới, ô–xã, đường, ứng viên. CSV telemetry có hai cột timestamp và n_cars_charging, mã trạm lấy từ tên file. Đây là đọc lại bằng chứng khảo sát để giải thích dữ liệu, chưa quét lại nguồn hay triển khai database. Việc tiếp theo vẫn là bước 5.

## 6. Cơ sở tham khảo

- [Kimball: Four-Step Dimensional Design Process](https://www.kimballgroup.com/data-warehouse-business-intelligence-resources/kimball-techniques/dimensional-modeling-techniques/four-4-step-design-process/): nghiệp vụ → grain → dimension → fact.
- [Kimball: Lifecycle in a Nutshell](https://www.kimballgroup.com/2009/08/design-tip-115-kimball-lifecycle-in-a-nutshell/): mô hình đa chiều, physical, ETL và các nhánh kiến trúc/BI.
- Thư mục bài mẫu Kho dữ liệu: https://drive.google.com/drive/folders/1rNozKPtZ54LQUub1EP_Mc7_hTeVOc7LewYQF64yREjAZlT6zMMBb2-syE_gElW8vOXVz8Wil
- [Báo cáo kho dữ liệu – ĐẶNG QUỐC VIỆT.docx](https://docs.google.com/document/d/1z-b51BhdB1bzztl1zdLt_dOANpB277lQ/edit): khảo sát nguồn, dimension/fact, mô hình sao, staging/ETL và Power BI.
- [DataWarehouse-Report – NGUYỄN VIẾT KHÔI.docx](https://docs.google.com/document/d/1TVnmlMpLR1VaMbJWOxSkLBZqOYhQETTO/edit): nguồn → logical → physical/SQL → SSIS → SSAS/MDX → Data Mining.
- [BaoCaoKhoDuLieu – Trần Lê Nhất Gô.docx](https://docs.google.com/document/d/1J5i9J63IZyKko5xnroFYbYLuJS6MLFjU/edit): logical → physical → SSIS/ánh xạ → SSAS → báo cáo.
- [22ite.075-Bùi Lê Nhật Thông-data warehouse – BÙI LÊ NHẬT THÔNG.docx](https://docs.google.com/document/d/1FArarOO_wiNuWmodJPf3RsShZaJP_0g-/edit): dataset, tiền xử lý, lược đồ sao và SSIS.

Các báo cáo mẫu đã được đọc qua kết nối Drive. Chúng xác nhận cách trình bày và các thành phần triển khai tương tự, chưa chứng minh trình tự thao tác thực tế hoặc toàn bộ 8 bước được thực hiện đầy đủ trong từng nhóm.


