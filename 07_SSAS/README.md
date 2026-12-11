# Bước 7 – Cube bao phủ và phương án phát triển

**Kết quả triển khai 24/11/2026.** SQL Server Setup kết thúc Passed lúc 15:17:53, mã thoát 0. Hai dịch vụ EVPLAN đang chạy. Đã tạo database EVPlanning_OLAP, xử lý Cube Planning và thực thi cả ba truy vấn MDX. Cả 35 giá trị khớp SQL trong ngưỡng kiểm tra. Xem [kết quả MDX](../09_Validation/BUOC_7_SSAS_MDX.json) và [kết quả cài đặt](../09_Validation/BUOC_7_CAI_DAT_EVPLAN.txt). Đã sửa cách gửi XMLA và làm mới metadata trong Run-Cube sau khi chạy thực tế. Khi kiểm, SSAS lắng nghe ở localhost:58681. Cổng có thể thay đổi khi khởi động lại, Run-Cube tự tìm cổng của dịch vụ.

Cube Planning phục vụ ba câu hỏi: toàn quốc còn bao nhiêu dân ngoài bán kính, tại An Giang phương án nào tăng bao phủ và lợi ích của P thay đổi thế nào ở ba bán kính. Đây là phần OLAP của đồ án. Chín trang Power BI đã kiểm tiếp tục dùng kho SQL ở chế độ Import.

## Kế hoạch và đầu ra

1. Lấy kết quả đã công bố từ EVPlanning_DW theo [câu SQL nguồn](ScenarioSource.sql). Giữ đúng bộ nguồn 1 và quy tắc không gian đã kiểm. Mỗi dòng ứng với một tỉnh, một tập trạm, một bán kính và một phương án. Ba mươi tư tỉnh × ba tập trạm × ba bán kính × ba phương án tạo 918 dòng. Đã kiểm trực tiếp số dòng, khóa và các số tham chiếu trong LocalDB.
2. Dùng một bản sao nhỏ của 918 dòng trong EVPlanning_CubeSource trên instance SQL EVPLAN. Dịch vụ SSAS chạy bằng tài khoản riêng có quyền đọc bảng ScenarioComparison. Script làm mới bản sao trong một giao dịch. Kho LocalDB do tài khoản sinh viên sở hữu.
3. Dùng [EVPlanning_OLAP.xmla](EVPlanning_OLAP.xmla) để tạo database SSAS đa chiều và Cube Planning. Định nghĩa XMLA đã được tạo bằng Microsoft AMO. Bốn chiều là Province, Network (tập trạm), Radius (km) và Method. Bán kính, tập trạm và phương án mặc định là 3 km, OPERATIONAL_CLEAN và B0. Ba chiều này không có mức cộng tất cả. Ở mức toàn quốc, dùng B0 để xem hiện trạng. Gain và AfterRate của B1/P được trình bày theo từng tỉnh vì mỗi tỉnh chọn một vị trí riêng. Khi truy vấn, chỉ chọn một phần tử mỗi chiều kịch bản và phương án, tránh cộng gộp các giả định. Tỷ lệ được tính sau khi cộng tử và mẫu.
4. Process Full rồi chạy ba tệp trong [MDX](MDX/). Run-Cube đối chiếu 35 ô kết quả MDX với SQL. Chỉ sau khi tất cả khớp mới ghi BUOC_7_SSAS_MDX.json vào 09_Validation. Các bước 2–4 đã chạy thành công trên máy dự án ngày 24/11/2026.

## Chạy trên máy dự án

Nhấp đúp **Trien_khai_Cube.cmd** bằng tài khoản Windows sở hữu LocalDB. Launcher dùng bộ cài Microsoft SQL Server 2025 Standard Developer ở D:\Programs\SQLServer2025\StdDev_ENU, chấp nhận điều khoản của bộ cài khi triển khai cho học tập, tạo instance EVPLAN gồm SQL Database Engine và Analysis Services Multidimensional. Windows yêu cầu người có quyền quản trị duyệt UAC. SQL dùng kết nối cục bộ, dịch vụ SSAS dùng tài khoản riêng. Giữ máy mở đến khi thấy PASS. Nếu bộ cài trả 3010, khởi động lại rồi mở lại launcher.

Khi EVPLAN đã có đủ hai dịch vụ đang chạy, launcher dùng lại instance, làm mới bản sao và xử lý lại Cube. XMLA dùng Create khi Cube chưa tồn tại. Nếu đã tự sửa định nghĩa Cube trên máy, cần so phiên bản trước khi cập nhật. Thư viện AMO và ADOMD dùng từ SSMS 22, provider MSOLEDBSQL19 lấy từ bộ cài đã có nếu thiếu.

## Demo

Trong SSMS chọn loại kết nối **Analysis Services**, máy chủ **localhost\EVPLAN**, database **EVPlanning_OLAP**. Nếu trình duyệt instance chưa hoạt động, kết nối bằng localhost:cổng của dịch vụ MSOLAP$EVPLAN. Mở các tệp MDX và thực thi trên database này.

| Tệp | Đối chiếu với kho SQL |
|---|---|
| 01_National | Khoảng 101.298.121 dân có dữ liệu, 82.807.087 đã phủ, 18.491.035 ngoài bán kính. Tỷ lệ 81,75%. |
| 02_AnGiang_Methods | An Giang mã 91, cùng tập trạm hoạt động và bán kính 3 km. B0 và B1 có tỷ lệ khoảng 62,94%, B1 tăng 0 dân. P tăng khoảng 24.345 dân và đạt 63,72%. |
| 03_AnGiang_Radius | Đọc riêng kết quả P ở 1, 3 và 5 km. Mỗi bán kính chọn ứng viên theo lợi ích tính ở bán kính đó. |

Các số trên là mốc SQL đã có trước khi chạy Cube. Ảnh demo và tệp đối soát MDX thuộc bằng chứng sau khi máy chủ triển khai thành công. Tài liệu cài đặt của [Microsoft](https://learn.microsoft.com/en-us/sql/analysis-services/instances/install-windows/install-analysis-services).
