# Kiểm tra trước bảo vệ ngày 15/12/2026

**Bước 8 · Đã chạy được SSIS bằng F5 và kiểm chứng kết quả trên SQL, Power BI và MDX.** Phần cần chốt trước khi nộp là báo cáo, slide, nội dung vấn đáp và hướng dẫn bàn giao. Căn cứ kiểm tra là báo cáo hiện hành và snapshot v2 của `EV_Network_Planning_DW`.

> Sau lần kiểm ban đầu, nhóm đã cập nhật [dashboard](../08_Dashboard/EVPlanning.pbix) và [kịch bản 9 trang](../08_Dashboard/HUONG_DAN_THUYET_TRINH_POWERBI_CHO_BAN.md). Bản hiện hành có 71 visual, mở ở trang 04 và chọn sẵn 3 km trên trang 07. [Kết quả kiểm tra sau cải tiến](POWERBI_CAI_TIEN_2026-12-15.json) bổ sung cho số liệu bản cũ ở mục 2.

## 1. Việc cần chốt trước buổi bảo vệ

| Ưu tiên | Phát hiện và rủi ro | Điều kiện để chốt |
|---|---|---|
| 1 · Hồ sơ | [Word](../10_Report/BAO_CAO_TRAM_SAC_VIET_LAI.docx) và [PDF](../10_Report/BAO_CAO_TRAM_SAC_VIET_LAI.pdf) còn nhãn dự kiến, lời nhắc xác nhận và bảng phân công đề xuất ở trang vật lý 3. Danh mục trang 6 vẫn ghi phân công đề xuất. Không tìm thấy bộ slide bảo vệ trong workspace. | Ba thành viên xác nhận công việc thực tế, sửa tiêu đề, lời nhắc, tên bảng và cột, cập nhật danh mục, xuất lại PDF. Tách bản cũ có tên giảng viên bỏ trống khỏi bộ nộp. Hoàn thiện slide và tập trình bày ba người. |
| 2 · Vấn đáp | Tài liệu luyện nói có số liệu, cách gọi phương pháp, mã điểm và thứ tự trang khác với sản phẩm. | Đối chiếu mục 3 dưới đây và diễn tập bằng đúng tệp dùng trên lớp. |

**Phạm vi trình bày.** Bám theo chương 4 và 5 của [báo cáo hiện hành](../10_Report/BAO_CAO_TRAM_SAC_VIET_LAI.pdf). SSIS điều phối Python và SQL. Power BI nhập từ SQL qua ODBC. Cube Planning khai thác các kịch bản bằng [ba truy vấn MDX](../07_SSAS/MDX/). Các truy vấn trong dự án cũ dành cho Cube EV Charging và nằm ngoài phần trình bày này.

## 2. Bằng chứng kiểm tra trực tiếp

| Bước | Đã kiểm và kết quả |
|---|---|
| 1 · Yêu cầu | Đã đối chiếu Q1–Q6 với các trang về hạ tầng, hoạt động, bao phủ, đường, lựa chọn điểm và độ nhạy. |
| 2 · Nguồn | Tính lại SHA-256, khớp 77/77 tệp trong [manifest nguồn](../03_Profile/results/step2_v2/selected_source_manifest.json) và 19/19 tệp trong [manifest bằng chứng](../03_Profile/results/step2_v2/evidence_manifest.json). Chọn độc lập lại 612 kết quả B1/P theo dân số và mã ứng viên, khớp toàn bộ. |
| 3–4 · Mô hình và mapping | [Mô hình logical](../02_Design/MO_HINH_LOGICAL.md), [mapping](../02_Design/SOURCE_TARGET_MAPPING.md), [DDL](../05_SQL/03_Warehouse.sql) và [view](../05_SQL/04_ReportingViews.sql) thể hiện các grain riêng. Kho có 6 fact, 10 bảng tên bắt đầu bằng Dim, 1 bridge và 4 bảng quản lý. Cube có 4 chiều. Truy vấn báo cáo dùng các run PUBLISHED. |
| 5 · SQL | LocalDB có 11 bảng staging, 21 bảng DW với 103 cột, 4 view. Không có FK bị vô hiệu hoặc mất tin cậy trong DW. Không thấy ô có tổng trọng số lệch quá 0,000001 hoặc dòng vi phạm phép cân đối dân số đã kiểm. |
| 6 · Dữ liệu sau ETL | Batch 2 READY, 9 run PUBLISHED, 918 dòng trạng thái OK. Dùng hàm đọc và đối chiếu `published` và `compare` trong [scenarios.py](../04_ETL/scenarios.py). Khớp đủ 306 dòng bao phủ tỉnh, 26.415 dòng ứng viên, 918 dòng phương án với CSV v2. Dung sai dưới 0,00001 người và 0,000000001 cho tỷ lệ. Đã kiểm 18.630.532 quan sát staging. |
| 6 · Khả năng chạy SSIS | **Đạt khi chạy F5 trong Visual Studio 2026**. Đã kiểm chứng lại cả năm tác vụ Python, Data Flow, bước kiểm 234 ô và chín kịch bản. [Biên bản F5 và cách mở](BIEN_BAN_BUOC_6.md). DTExec 17 độc lập của SQL Server thiếu thư viện Execute Process Task, xác thực lỗi 0xC001F02A. DTExec 13 qua xác thực nhưng [lần thực thi độc lập](BUOC_6_DTEXEC13.log) yêu cầu runtime phù hợp. |
| 7 · SSAS | Đối chiếu [truy vấn nguồn](../07_SSAS/ScenarioSource.sql) với EVPlanning_CubeSource trên EVPLAN, đủ 918 dòng, 0 giá trị lệch. Chạy lại 3 MDX trên EVPlanning_OLAP/Planning, khớp SQL 5/5, 15/15 và 15/15 ô. [Kết quả lần kiểm này](MDX_2026-12-15.json). |
| 7 · Power BI | [PBIX](../08_Dashboard/EVPlanning.pbix) qua kiểm tra CRC. Mở bản sao cùng SHA-256 trong Desktop và truy vấn DAX. Trước cải tiến có 9 trang, 51 visual. Chạy riêng cả 10 truy vấn Import của PBIP qua DSN. Số dòng từng bảng khớp mô hình PBIX. DAX không phát hiện sai thứ hạng đã chọn, công thức phần mới cộng phần trùng, tỷ lệ sau bổ sung hoặc tổng ngoài 3 km từ xã lên tỉnh. |
| 8 · Bàn giao | Kiểm tra nội dung Word, bản PDF 44 trang, đề cương, hướng dẫn và kịch bản. Còn các việc ở mục 1 và mục 4. |

Lần này đã khởi động LocalDB và dùng [Open-EVPlanning.ps1](../08_Dashboard/Open-EVPlanning.ps1) với `-PrepareOnly` để cập nhật DSN người dùng `EVPlanningDW_Local`. Địa chỉ cũ gây lỗi ODBC 08001. Đã kiểm kết nối sau cập nhật. F5 dùng lại batch 2 và chín kịch bản. Giữ nguyên cube, tệp BI và báo cáo gốc. Chưa nạp lại từ đầu, Process Full, bấm Refresh trong Desktop, thử từng tương tác bản đồ trên máy chiếu hay cài lại trên máy khác.

## 3. Mốc nói và đường demo dự phòng

1. Mở **EVPlanning.pbix** với dữ liệu đã lưu. Chọn trang **Bao phủ ở bán kính 3 km** theo tên. PBIX và PBIP cùng mở ở trang 04. Nếu cần Refresh trên máy có kho, mở qua [Mo_bao_cao.cmd](../08_Dashboard/Mo_bao_cao.cmd) để cập nhật DSN và mở PBIP.
2. Toàn quốc, 15.739 trạm hoạt động đã lọc, 3 km. Có 82,81 triệu trong 101,30 triệu dân có dữ liệu và phân bổ được nằm trong bán kính, tương đương **81,75%**. Gia Lai đứng đầu về số dân ngoài bán kính với khoảng 1.204.555 người. An Giang đứng thứ hai với 1.153.722 người. Lai Châu có tỷ lệ phủ thấp nhất, 38,26%.
3. Vào **So sánh B0, B1 và P**. Kiểm tra lựa chọn mặc định **Tỉnh An Giang** và **3 km · Trạm hoạt động đã lọc**. B0 đạt 62,94%. B1 chọn `cand-vietnam-11356`, phần tăng thêm bằng 0. P chọn `cand-vietnam-09763`, tăng khoảng **24.345 người**, đạt **63,72%**, tăng **0,78 điểm phần trăm**. Chạy [02_AnGiang_Methods.mdx](../07_SSAS/MDX/02_AnGiang_Methods.mdx) trong SSMS, kết nối Analysis Services tại `localhost\EVPLAN`, chọn `EVPlanning_OLAP` để kiểm chứng.
4. Đổi sang 1 và 5 km. P chọn lần lượt `cand-vietnam-11282` và `cand-vietnam-11332`, tăng khoảng 11.648 và 28.276 người. B1 tối đa hóa dân số quanh điểm, P tối đa hóa dân số mới được phủ khi thêm một trạm trong cùng tỉnh. Ở 3 km, P vượt B1 tại 34/34 tỉnh, B1 tăng 0 tại 33 tỉnh. P được định nghĩa theo chính chỉ tiêu này. Ý nghĩa thực nghiệm nằm ở mức chênh lệch và việc thay đổi vị trí ưu tiên khảo sát.
5. Khi được hỏi về ETL, mở [Mo_SSIS.cmd](../06_SSIS/Mo_SSIS.cmd), chọn `Load_EVPlanning.dtsx` trong Solution Explorer, xem Control Flow và Data Flow rồi nhấn F5. Giải thích checkpoint 234 ô, việc dùng lại batch 2 và phép đối soát ở bước 05 theo [biên bản](BIEN_BAN_BUOC_6.md). Nếu bản đồ hoặc dịch vụ gặp sự cố, dùng [ảnh chín trang](PowerBI_2026-12-15/) và [ảnh MDX](SSAS_MDX_AnGiang.png), ghi rõ đây là minh chứng đã lưu.

### Các điểm dễ trả lời sai

- [Bộ vấn đáp](../00_Documentation/BO_CAU_HOI_VA_TRA_LOI_VAN_DAP.md), dòng 52, 88, 98 và 228, có mã minh họa `CAND_DNA_01`, 16.686 điểm và 5 Dim. [Kịch bản](../00_Documentation/KICH_BAN_VAN_DAP_THEO_THOI_GIAN.md), dòng 49 và 102, ghi 9 Dim và 4 người. Thực tế có 3 người, 10 bảng Dim. Tệp thô có 16.686 dòng, 2.940 điểm qua lọc trước địa giới, 2.935 điểm được so sánh.
- Đã đồng bộ hai hướng dẫn Power BI với thứ tự trang, mã ứng viên và quy tắc chọn điểm của bản ngày 15/12. Kho dùng Fact Constellation. Đường và telemetry cung cấp bối cảnh.
- Phân biệt 19.507 trạm danh mục, 19.017 trạm hạ tầng, 18.818 trạm có dữ liệu hoạt động và 15.739 trạm tính bao phủ chính. Profile 900 giây có 2.211.042 dòng trạm–giờ và 18.038.335 mẫu. Bình quân bằng tổng xe-giây chia tổng giây-trạm quan sát, khoảng 1,008793 xe. Giờ 23 có bình quân cao nhất, 1,496 xe với 885.295 mẫu.
- Measure `Ô dân số chưa xác định` cộng theo xã, ra **13.812 phần ô–xã** toàn quốc. SQL đếm **11.523 ô H3 phân biệt** thiếu dân số. Dùng đúng đơn vị khi nói về tổng. Đường vùng thiếu phủ An Giang hiện là **7.418,54 km và 3.047 ô thiếu đường**. [Log DAX đời trước](BUOC_7_KIEM_TRA_DAX.txt) dùng phạm vi khác.

## 4. Trước khi chuyển máy hoặc nộp kho mã

- [README](../README.md) còn trạng thái chờ bước 7 và sơ đồ Power BI qua SSAS. Cập nhật kiến trúc thành hai nhánh từ kho SQL. Phân biệt bản nguồn PBIP và PBIX mang dữ liệu đã nhập.
- [load.py](../04_ETL/load.py) tham chiếu hai thư mục `tmp` bên ngoài dự án. Danh sách [thư viện bước 2](../03_Profile/requirements-step2.txt) thiếu pyodbc cho ETL. Gói bàn giao cần hướng dẫn lấy nguồn, cài thư viện và ODBC Driver 17, đặt ProjectDir và PythonExe, kiểm tra DSN và dịch vụ EVPLAN.
- Hash quy tắc phụ thuộc byte của tệp. Mã hiện tại khớp tiền tố `2bea5f0d` mà BI và SSAS lọc. Thử tính trong bộ nhớ khi chuẩn hóa toàn bộ sang LF cho `56db45c5`, sang CRLF cho `a9c04871`. Kiểm tra hash sau khi tải bằng Git và trước khi nạp lại trên máy mới. Chưa thử triển khai sạch trên máy thứ hai.
