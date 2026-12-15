# Trình bày Power BI với ví dụ An Giang

Mở [EVPlanning.pbix](EVPlanning.pbix). Đi theo thứ tự **04 → 05 → 06 → 07 → 08 → 09** để trình bày bài toán mở rộng mạng lưới. Dùng trang 01–03 khi cần giải thích hạ tầng và hoạt động. Các bộ lọc thuộc từng trang.

## 04 · Tỉnh nào còn nhiều dân cư ngoài 3 km?

Khi chưa lọc tỉnh, chỉ vào bốn thẻ đầu trang.

> Trong khoảng 101,30 triệu người có dữ liệu dân số và phân bổ được, 82,81 triệu nằm trong phạm vi 3 km của mạng trạm hoạt động đã lọc. Tỷ lệ toàn quốc là 81,75%. Khoảng 18,49 triệu người nằm ngoài phạm vi này.

Đọc hai bảng xếp hạng. Gia Lai đứng đầu về số người ngoài bán kính với khoảng 1.204.555 người. An Giang đứng thứ hai với 1.153.722 người. Lai Châu có tỷ lệ bao phủ thấp nhất, khoảng 38,26%. Chọn An Giang để minh họa sự khác nhau giữa hai cách chọn điểm mới.

## 05–06 · Xem bối cảnh trước khi đề xuất vị trí

Chọn An Giang. Trang 05 ghi nhận khoảng 7.418,54 km đường trong các ô ngoài 3 km có dân số đã biết. Có 3.047 ô thiếu bản ghi đường. Tổng 123 lượt ô–xã thiếu dân số tương ứng 115 ô H3 riêng biệt.

Trên trang 06, chọn một xã và lọc **Ngoài 3 km**. Chỉ vào một tâm ô rồi đối chiếu bảng. Dữ liệu đường trong ô giúp sàng lọc. Thời gian lái xe, khả năng tiếp cận và nhu cầu sạc cần khảo sát thêm.

## 07 · Nếu chỉ được thêm một trạm thì chọn điểm nào?

Kiểm tra bộ lọc **Tỉnh An Giang** và **3 km · Trạm hoạt động đã lọc**.

| Phương án | Quy tắc chọn | Mã điểm | Người được phủ thêm | Tỷ lệ sau |
|---|---|---|---:|---:|
| B0 | Giữ mạng hiện tại | — | 0 | 62,94% |
| B1 | Nhiều dân nhất quanh điểm | cand-vietnam-11356 | 0 | 62,94% |
| P | Nhiều dân mới được phủ nhất | cand-vietnam-09763 | 24.345 | 63,72% |

> Điểm B1 có nhiều dân cư xung quanh nhưng phần dân số được tính ở đó đã nằm trong vùng phủ. Điểm P mở rộng bao phủ thêm khoảng 24.345 người trong tỉnh, tương đương 0,78 điểm phần trăm.

## 08–09 · Kiểm tra lý do và độ nhạy

Trên trang 08, chọn An Giang, `OPERATIONAL_CLEAN`, 3 km và hai mã ở bảng trên. So sánh phần trùng và phần phủ thêm. Mỗi lần chỉ giả định xây một trạm.

Sang trang 09, giữ An Giang và cùng tập trạm. Đọc ba cột và đối chiếu hạng P trong bảng.

| Bán kính | Mã đứng đầu | Mức tăng ước tính |
|---|---|---:|
| 1 km | cand-vietnam-11282 | 11.648 người |
| 3 km | cand-vietnam-09763 | 24.345 người |
| 5 km | cand-vietnam-11332 | 28.276 người |

Tập ứng viên được tạo ở 3 km và giữ cố định cho cả ba phép thử. Đổi bán kính có thể làm thay đổi điểm ưu tiên. P đứng đầu theo chính tiêu chí dùng để chọn P. Điều cần phân tích là mức chênh lệch và vị trí cần khảo sát.

## 01–03 · Nếu giảng viên hỏi về dữ liệu

- **Hạ tầng** gồm 19.017 trạm, trong đó 390 trạm ở An Giang. Tập tính bao phủ chính có 15.739 trạm hoạt động đã lọc trên toàn quốc.
- **Hoạt động** có 18.818 trạm có quan sát, 18.038.335 mẫu, trung bình khoảng 1,009 xe đang sạc trên mỗi trạm có quan sát theo thời gian. Giờ 23 có bình quân cao nhất, khoảng 1,496 xe. Số mẫu không đo số lượt sạc.
- **Kiến trúc** gồm kho SQL Server với nhiều bảng fact dùng chung các chiều (Fact Constellation). Power BI nhập dữ liệu qua ODBC. Cube Planning phục vụ truy vấn MDX riêng, gồm [phép đối chiếu An Giang](../07_SSAS/MDX/02_AnGiang_Methods.mdx).
- **Giới hạn** gồm dân số WorldPop 2025 có dữ liệu và phân bổ được, khoảng cách từ tâm ô H3 và lợi ích trong tỉnh. Cần thẩm định nhu cầu xe điện, mặt bằng, nguồn điện và chi phí trước khi đầu tư.

[Hướng dẫn thao tác](HUONG_DAN_SU_DUNG_DASHBOARD_EVPLANNING.md) · [Ảnh demo dự phòng](../09_Validation/PowerBI_2026-12-15/)
