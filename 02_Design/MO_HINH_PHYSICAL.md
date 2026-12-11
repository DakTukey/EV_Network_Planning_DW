# Bước 4 · Thiết kế vật lý trên SQL Server
Ngày 22/11/2026. [Yêu cầu Q1–Q6](../01_Requirements/YEU_CAU_NGHIEP_VU.md) → [nguồn toàn quốc v2](../00_Documentation/CHOT_NGUON_DU_LIEU.md) → [grain đã chốt](MO_HINH_LOGICAL.md) → [mapping](SOURCE_TARGET_MAPPING.md) → [luồng ETL và nghiệm thu](../04_ETL/THIET_KE_LUONG_NAP.md).

## Kế hoạch và phạm vi
1. Cố định grain, phiên bản và mẫu số theo bước 3.
2. Định nghĩa staging, dimension, bridge, sáu fact và kết quả B0/B1/P bằng T-SQL.
3. Ánh xạ bảy nhóm nguồn, thiết kế nạp lại, kiểm lỗi và đối chiếu với bằng chứng bước 2.
4. Bàn giao các script theo thứ tự cho bước 5. Các định nghĩa cột, kiểu, NULL, PK, FK, CHECK và chỉ mục chính xác nằm trong DDL liên kết bên dưới.

## Hai database
| Database | Đối tượng và vai trò |
|---|---|
| EVPlanning_Staging | Bảy bảng nhận nguồn có khóa (FileId, RowNumber). LoadBatch nhận diện lần trích xuất, SourceFile nhận diện tệp và thành viên archive, RejectRow lưu lỗi, LoadStep lưu nhật ký các tác vụ cả hai database. [DDL staging](../05_SQL/02_Staging.sql) |
| EVPlanning_DW | SourceVersion định danh từng vai trò nguồn theo nội dung. SourceSet ghim bảy phiên bản. Dimension mô tả đối tượng, sáu fact lưu kết quả ở các grain riêng, AnalysisRun quản lý kịch bản. [DDL kho](../05_SQL/03_Warehouse.sql) |

## Khóa, lịch sử và phép tổng hợp
| Bảng | Khóa nghiệp vụ/PK của phép đo | Cách dùng |
|---|---|---|
| FactStationSnapshot | StationVersion, StationKey | Q1 đếm trạm trong một snapshot. Tên, trạng thái, xã, ô và tọa độ thuộc snapshot. DimStation giữ định danh xuyên snapshot. |
| FactStationHour | ProfileKey, StationKey, DateKey, HourKey | Q2 giữ tổng xe-giây, giây-trạm, số mẫu và cực đại. Profile cố định nguồn, trạm và quy tắc. Trung bình bằng tỷ số hai tổng theo một profile. |
| FactCellPopulation | PopVersion, CellKey | Dân số WorldPop ở cấp ô trước phân bổ. |
| FactCellRoad | RoadVersion, CellKey, RoadClass | Q4 đo mét. Tổng theo tập ô duy nhất của vùng chọn. |
| BridgeCellCommune | BridgeVersion, CellKey, CommuneKey | Hệ số diện tích theo cặp ô–xã. Tổng trọng số theo phiên bản và ô bằng 1. |
| FactCellCoverage | RunKey, CellKey, CommuneKey | Q3/Q6 lưu phần dân số phân bổ và cờ phủ. Hai số đo có/chưa phủ là cột tính từ hai giá trị đó. NULL ở cả hai khi thiếu dân số. |
| FactCandidateCellGain | RunKey, CandidateKey, CellKey, CommuneKey | Q5/Q6 lưu thành viên trong bán kính theo từng điểm. FK ghép đến đúng một dòng bao phủ. View vCandidateCellGain trả ba số đo bằng phép tra nhiều–một; mỗi dòng chi tiết vẫn có đúng grain F6. |

Mã hành chính giữ dạng chuỗi có số 0 đầu. Các khóa số thay thế tách các phiên bản của xã/tỉnh và ứng viên. Cột ngày dùng DATE; báo cáo lấy năm, tháng từ DateKey. Giờ địa phương dùng 0–23. Tọa độ, trọng số và ước tính dân số dùng FLOAT(53) như nguồn. Giây dùng DECIMAL với ba chữ số thập phân để giữ mili giây. WKB giữ nguyên byte, hệ tọa độ kiểm tra WGS84 khi đọc. DimCell giữ tâm H3 r8, đủ để tính khoảng cách và dựng biên ô từ mã H3 ở lớp bản đồ.

SourceVersion lấy hash theo vai trò và manifest tệp đã sắp thứ tự. Với nguồn phụ thuộc, hash nhận dạng phải bao gồm phiên bản tham chiếu dùng để giải nghĩa (đặc biệt địa giới cho snapshot trạm và bridge). Nạp lại cùng nội dung trả về cùng khóa. Cùng SourceSet chỉ có một phiên bản cho mỗi vai trò. ETL kiểm tra SourceRole ở từng FK, xã thuộc đúng bản địa giới, mã xã duy nhất trong bản và ứng viên thuộc đúng tỉnh của xã trước công bố. Quan hệ StageBatchId giữa hai database được kiểm tra trong ETL.

Chỉ mục PK phục vụ tra theo grain. Chỉ mục phụ phục vụ tổng hợp trạm theo giờ/địa bàn và bao phủ theo xã/lần chạy. Chỉ mục duy nhất có điều kiện trên AnalysisRun giữ một bản công bố cho mỗi bộ nguồn, kịch bản và quy tắc. Q6 so các bán kính với cùng bộ nguồn, tập trạm và RuleHash. RuleHash gồm quy tắc và phiên bản mã; bán kính/tập trạm được quản lý bằng ScenarioKey.

## Lớp đọc và bàn giao SQL
[Cả bốn view báo cáo](../05_SQL/04_ReportingViews.sql), kể cả view chi tiết vCandidateCellGain, chỉ trả lần chạy đã công bố. Mỗi hàng V1 là một ứng viên trong lần chạy. Mỗi hàng V2 là một tỉnh × phương pháp × lần chạy. Cột MissingCells đếm ô phân biệt. Báo cáo tổng quốc gia tính SUM(CoveredPopulation)/NULLIF(SUM(KnownPopulation),0) trong một lần chạy. Tổng MissingCells toàn quốc phải đếm lại theo ô từ chi tiết. Q4 lấy các ô chưa phủ có dân số đã biết từ F5, DISTINCT CellKey rồi nối F4 đúng RoadVersion của SourceSet.

**Thực hiện ở bước 5** bằng SSMS bật Query → SQLCMD Mode hoặc sqlcmd có tùy chọn -b, trên cùng SQL Server 2019 trở lên. Chọn instance phát triển, xác nhận quyền tạo hai database và đối tượng. Chạy lần lượt [01 tạo database](../05_SQL/01_CreateDatabases.sql), [02 staging](../05_SQL/02_Staging.sql), [03 kho](../05_SQL/03_Warehouse.sql), [04 view](../05_SQL/04_ReportingViews.sql), [05 kiểm metadata](../05_SQL/05_CheckStructure.sql). Ghi instance, phiên bản, kết quả script 05 và lệnh kết nối của SSIS vào biên bản bước 5. Script 02–03 dành cho schema mới, đóng gói trong transaction. Nếu đã triển khai thành công thì tiếp tục từ script kế tiếp. Nếu tên database đã thuộc hệ thống khác, chọn instance riêng trước khi chạy. Sau khi có dữ liệu, thay đổi schema bằng migration.
