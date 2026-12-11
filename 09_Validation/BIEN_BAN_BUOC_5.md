# Bước 5 · Tạo và kiểm tra cấu trúc SQL Server

Ngày 23/11/2026, hai database của đồ án được tạo trên máy `LAPTOP-QS3IABKC`, instance phát triển `(localdb)\MSSQLLocalDB`, bằng Windows Authentication. Database Engine là SQL Server Express LocalDB 64-bit, phiên bản 17.0.4025.3. Trước khi tạo, DB_ID của cả hai tên đều trả NULL. Sau khi tạo, cả hai ở trạng thái ONLINE, compatibility level 170.

## Kết quả triển khai

Đã chạy [bộ script SQL](../05_SQL/) bằng sqlcmd với các tùy chọn `-E -C -b -I`. Cả năm lệnh kết thúc thành công theo thứ tự sau.

| Script | Kết quả đã kiểm |
|---|---|
| 01_CreateDatabases.sql | Tạo EVPlanning_Staging và EVPlanning_DW trên cùng instance |
| 02_Staging.sql | 11 bảng dbo, gồm 7 bảng nhận nguồn có PK (FileId, RowNumber) và 4 bảng quản lý |
| 03_Warehouse.sql | 21 bảng dbo, gồm 6 fact. Chỉ mục duy nhất UX_Run_Public lọc theo trạng thái PUBLISHED |
| 04_ReportingViews.sql | Cả 4 view truy vấn được. Mỗi view trả 0 dòng trước lần nạp đầu tiên |
| 05_CheckStructure.sql | Đủ đối tượng yêu cầu. Kết quả trả 18 cột khóa thuộc 6 fact, theo đúng thứ tự trong thiết kế |

Đối chiếu với [thiết kế vật lý](../02_Design/MO_HINH_PHYSICAL.md) và [kết quả trực tiếp từ SQL Server](BUOC_5_METADATA.txt).

| Fact | Khóa chính theo thứ tự trên SQL Server |
|---|---|
| FactStationSnapshot | StationVersion, StationKey |
| FactStationHour | ProfileKey, StationKey, DateKey, HourKey |
| FactCellPopulation | PopVersion, CellKey |
| FactCellRoad | RoadVersion, CellKey, RoadClass |
| FactCellCoverage | RunKey, CellKey, CommuneKey |
| FactCandidateCellGain | RunKey, CandidateKey, CellKey, CommuneKey |

SQL Server báo 10 khóa ngoại ở staging và 38 ở kho. Tất cả đều bật và được SQL Server xác nhận tin cậy. Tệp metadata cũng ghi kiểu dữ liệu, khả năng nhận NULL và cờ cột tính toán của từng cột fact.

## Kết nối và bàn giao

- **SSMS.** Chọn Database Engine, nhập `(localdb)\MSSQLLocalDB`, chọn Windows Authentication bằng tài khoản sở hữu instance. Trong Object Explorer, mở Databases → EVPlanning_DW → Tables hoặc Views.
- **SSIS.** Đã tạo và thử hai ADO.NET Connection Manager bằng SSIS runtime 13 và System.Data.SqlClient dưới tài khoản Windows hiện tại. AcquireConnection thành công và truy vấn sys.tables lần lượt trả 11 và 21. Chuỗi kết nối cho bước 6 là `Data Source=(localdb)\MSSQLLocalDB;Initial Catalog=EVPlanning_Staging;Integrated Security=SSPI` và `Data Source=(localdb)\MSSQLLocalDB;Initial Catalog=EVPlanning_DW;Integrated Security=SSPI`.
- **SSAS.** Đã thử MSOLEDBSQL đọc vProvinceCoverage từ nguồn quan hệ EVPlanning_DW thành công dưới tài khoản Windows hiện tại. Máy không có dịch vụ Analysis Services trong danh sách dịch vụ và phép thử kết nối localhost bằng MSOLAP 64-bit báo provider chưa đăng ký. Kết nối từ một instance SSAS thực tế và quyền đọc DW của danh tính chạy SSAS còn chờ xác minh khi có môi trường SSAS.

Để kiểm tra lại cấu trúc, chạy riêng [05_CheckStructure.sql](../05_SQL/05_CheckStructure.sql) ở SQLCMD Mode trong SSMS. Các script 02–03 dành cho lần tạo schema mới. Bước 6 có thể dùng hai database hiện có để xây và kiểm ETL.
