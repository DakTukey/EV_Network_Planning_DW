# Sử dụng EVPlanning trong Power BI Desktop

Mở [EVPlanning.pbix](EVPlanning.pbix) để trình bày. Tệp có sẵn dữ liệu Import của 10 bảng và mở ở **trang 04 · Bao phủ ở bán kính 3 km**. Bản đồ cần kết nối mạng để tải nền. [Ảnh chín trang](../09_Validation/PowerBI_2026-12-15/) dùng khi trình chiếu gặp sự cố.

## Chọn cách mở

- **Xem dữ liệu đã lưu** — Mở PBIX và dùng các bộ lọc. Máy xem không cần kết nối SQL để đọc số liệu đã nhập.
- **Chỉnh sửa dự án** — Mở [EVPlanning.pbip](EVPlanning.pbip) cùng hai thư mục `EVPlanning.Report` và `EVPlanning.SemanticModel`. Khi bàn giao bản mới, dùng Save As trong Desktop để xuất PBIX từ dự án.
- **Đọc lại kho trên máy có dữ liệu** — Chạy [Mo_bao_cao.cmd](Mo_bao_cao.cmd) để khởi động LocalDB, cập nhật DSN cá nhân `EVPlanningDW_Local` và mở PBIP. Chọn Home → Refresh, dùng tài khoản Windows có quyền đọc `EVPlanning_DW`. Cần ODBC Driver 17 và kho đã nạp. Refresh đọc lại kho, còn việc nạp dữ liệu từ nguồn thuộc ETL.

## Tra cứu theo trang

| Trang | Thao tác và cách đọc |
|---|---|
| 01 · Hiện trạng trạm | Bấm tên tỉnh trên biểu đồ để xem số trạm và cơ cấu trạng thái. Tổng 19.017 gồm 15.854 hoạt động và 3.163 bảo trì. Tập dùng cho phân tích bao phủ chính còn 15.739 trạm sau khi loại 115 trạm hoạt động có tọa độ nghi vấn. |
| 02 · Vị trí trạm trên bản đồ | Lọc tỉnh, trạng thái hoặc mã trạm để đối chiếu vị trí và tên. Bảng nguồn cho biết niên đại của từng lớp dữ liệu. |
| 03 · Hoạt động sạc | Lọc tỉnh, ngày hoặc mã trạm. Đọc biểu đồ theo giờ và ngày, kèm số mẫu và số trạm có quan sát. Bình quân lấy tổng xe-giây chia tổng giây-trạm có quan sát. Mỗi mẫu được giữ tối đa 900 giây và dừng cuối giờ. |
| 04 · Bao phủ ở bán kính 3 km | Đọc bốn thẻ chỉ số. Bên trái xếp số người ngoài phạm vi từ cao xuống thấp, bên phải xếp tỷ lệ bao phủ từ thấp lên cao. Bấm một tỉnh để xem riêng, bấm lại để bỏ chọn. |
| 05 · Đường và vùng thiếu phủ | Chọn tỉnh. Đường chỉ tính một lần mỗi ô trong tỉnh khi ô ngoài 3 km có dân số đã biết. Một ô giao hai xã có thể đóng góp hai lượt vào tổng **Lượt ô–xã thiếu dân số**. Ở An Giang, 123 lượt ứng với 115 ô H3 riêng biệt. |
| 06 · Bản đồ bao phủ và đường | Lọc tỉnh rồi chọn một xã, trạng thái bao phủ và tình trạng dữ liệu dân số. Mỗi chấm là tâm ô H3. Km đường là số của cả ô, có thể lặp khi ô giao nhiều xã. Dùng trang 05 để đọc tổng chiều dài. |
| 07 · So sánh B0, B1 và P | Chọn một tỉnh và một kịch bản. Mặc định là An Giang, 3 km, trạm hoạt động đã lọc. Đọc dân số tăng thêm và tỷ lệ sau từng phương án. |
| 08 · So sánh các vị trí | Chọn lại tỉnh, tập trạm và bán kính. Chọn các mã ứng viên để so phần phủ thêm và phần đã phủ, thứ hạng và vị trí. Mỗi điểm là một phương án riêng. |
| 09 · Độ nhạy bán kính | Giữ nguyên tỉnh và tập trạm. Bảng hiển thị từng mã qua 1, 3 và 5 km. Biểu đồ cho biết mức tăng cao nhất từng bán kính. Mỗi bán kính có thể chọn một mã khác nhau. |

## Khi kết quả khác dự kiến

- Các trang giữ lựa chọn riêng. Khi đi từ trang 07 sang 08 và 09, kiểm tra lại tỉnh và tập trạm. `OPERATIONAL_CLEAN` tương ứng với trạm hoạt động đã lọc.
- Nếu danh sách trống sau khi đổi tỉnh, xóa lựa chọn xã, mã trạm hoặc mã ứng viên trước đó. Khi bản đồ có quá nhiều điểm, thu hẹp đến xã hoặc chọn một số mã cần xem.
- Nếu chỉ thấy chấm mà chưa thấy nền, chờ bản đồ tải và kiểm tra mạng. Nếu Desktop báo bản đồ bị tắt, kiểm tra File → Options and settings → Options → Security → Map and Filled Map visuals theo quyền sử dụng trên máy. Có thể dùng ảnh đã lưu thay thế.
- Nếu Refresh báo ODBC 08001 sau khi khởi động lại LocalDB, đóng bản dự án sau khi lưu công việc rồi mở lại qua `Mo_bao_cao.cmd`. Máy chỉ dùng để trình bày có thể mở thẳng PBIX.

[Kịch bản demo An Giang](HUONG_DAN_THUYET_TRINH_POWERBI_CHO_BAN.md) · [Quy trình và tiến độ](../00_Documentation/QUY_TRINH_TRIEN_KHAI.md)
