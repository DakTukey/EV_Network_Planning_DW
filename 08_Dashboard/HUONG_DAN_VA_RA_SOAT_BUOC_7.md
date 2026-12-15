# Sử dụng báo cáo EVPlanning
**Bản ngày 15/12/2026** mở ở trang 04 với bốn thẻ tổng quan 3 km. Trang 07 chọn sẵn An Giang, 3 km và trạm hoạt động đã lọc. Xem [kết quả DAX sau khi xuất PBIX](../09_Validation/POWERBI_CAI_TIEN_2026-12-15.json), [ảnh giao diện](../09_Validation/PowerBI_2026-12-15/Tong_quan.png) và [hướng dẫn chín trang](HUONG_DAN_SU_DUNG_DASHBOARD_EVPLANNING.md).

Mô hình dùng bộ nguồn 1, chín kịch bản đã công bố cùng phiên bản quy tắc không gian và profile hoạt động 900 giây đã đối soát.

## Mở và làm mới
Nhấp đúp **Mo_bao_cao.cmd**, hoặc mở PowerShell trong thư mục này rồi chạy `.\Open-EVPlanning.ps1`. Script khởi động LocalDB, cập nhật DSN cá nhân 64-bit EVPlanningDW_Local cho phiên SQL hiện tại và mở project Power BI. Cần SQL Server LocalDB chứa EVPlanning_DW, ODBC Driver 17 và Power BI Desktop trên máy. Trong Power BI chọn Home → Refresh khi cần đọc lại kho. Nếu Desktop hỏi thông tin đăng nhập ODBC, dùng Windows với tài khoản sở hữu LocalDB. Refresh nhập dữ liệu hiện có từ kho. ETL nguồn thực hiện ở bước 6.

## Demo cho nhóm
1. Mở **Bao phủ ở bán kính 3 km**. Khi chưa chọn tỉnh, bốn thẻ cho biết dân số có dữ liệu, dân số trong/ngoài bán kính và tỷ lệ. Trong snapshot này có khoảng 101.298.121 người có dữ liệu, 82.807.087 trong bán kính, 18.491.035 ngoài bán kính. Tỷ lệ chung 81,75% tính từ tổng dân số đã phủ chia tổng dân số có dữ liệu.
2. Mở **Đường và vùng thiếu phủ**, chọn An Giang. Đồ thị trình bày km theo nhóm đường trên 7.573 ô ngoài bán kính có dân số đã biết. Tổng chiều dài ghi nhận khoảng 7.418,54 km. Có 3.047 ô thiếu bản ghi đường. Số km toàn ô có thể lặp nếu cộng qua nhiều tỉnh. Bảng xã cho biết dân số ngoài bán kính và phần dữ liệu thiếu.
3. Mở **Bản đồ bao phủ và đường**, chọn tỉnh rồi chọn xã. Xem các tâm ô H3 trong/ngoài 3 km và bảng dân số phân bổ cho xã. Bộ lọc dữ liệu dân số cho phép tách phần chưa biết. Km đường chỉ có ý nghĩa trên ô ngoài 3 km có dân số đã biết. Một ô giao nhiều xã có cùng số km toàn ô. Khi đổi tỉnh, xóa lựa chọn xã cũ nếu cần. Lọc xuống xã để tránh giới hạn số điểm vẽ của bản đồ.
4. Mở **So sánh B0, B1 và P**, chọn An Giang và **3 km · Trạm hoạt động đã lọc**. B0 giữ hiện trạng 62,94%. B1 chọn điểm có tổng dân số trong bán kính lớn nhất, cand-vietnam-11356, tăng 0 người. P chọn điểm có dân số mới được phủ lớn nhất, cand-vietnam-09763, tăng khoảng 24.345 người, đạt 63,72%.
5. Mở **So sánh các vị trí**, chọn lại An Giang, OPERATIONAL_CLEAN và 3 km. Chọn hai mã trên để so dân số mới, phần trùng, thứ hạng và tọa độ hai điểm trên bản đồ. Mỗi phương án giả định thêm một trạm. Lợi ích chỉ tính trên phần dân số có dữ liệu trong tỉnh.
6. Mở **Độ nhạy bán kính**, giữ cùng tỉnh và tập trạm. So cùng mã ứng viên ở 1/3/5 km để xem lợi ích hoặc thứ hạng thay đổi. Tập ứng viên nguồn tạo ở 3 km được giữ cố định. Kết quả hỗ trợ chọn nơi khảo sát theo mục tiêu bao phủ.

## Xem phần hạ tầng và hoạt động
| Trang | Cách đọc |
|---|---|
| Hiện trạng trạm | So số trạm theo tỉnh và trạng thái ở snapshot nguồn |
| Vị trí trạm trên bản đồ | Chọn tỉnh để xem vị trí, mã và tên trạm hiện hữu. Bảng bên trên ghi niên đại từng vai trò nguồn |
| Hoạt động sạc | Chọn tỉnh, ngày hoặc mã trạm. Hai đồ thị biểu diễn mức hoạt động theo giờ/ngày. Bảng hiển thị số trạm có quan sát, số mẫu, thời lượng, bình quân và cực đại. Bình quân = tổng xe-giây / tổng giây-trạm có quan sát, giữ mẫu tối đa 900 giây và dừng cuối giờ |

Các trang dùng bộ lọc riêng. Khi theo một tình huống qua nhiều trang, chọn lại đúng tỉnh, tập trạm và bán kính. Hai trang phân tích vùng thiếu phủ và bản đồ tâm ô cố định tập trạm hoạt động đã lọc ở 3 km. Hạ tầng dùng snapshot tháng 7/2026, dân số WorldPop 2025, hoạt động quan sát 13–21/07/2026 theo UTC+7. Đường là thông tin bổ trợ. Quyết định đầu tư cần khảo sát mặt bằng, nhu cầu xe điện, khả năng cấp điện và chi phí.

[Bằng chứng kiểm tra và trạng thái hiện hành](../00_Documentation/QUY_TRINH_TRIEN_KHAI.md).
