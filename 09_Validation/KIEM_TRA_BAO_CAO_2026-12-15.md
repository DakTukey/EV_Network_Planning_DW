# Kiểm tra báo cáo kho dữ liệu trạm sạc ngày 15/12/2026

**Bước 8 · Bản để nhóm rà soát** — [Word](../10_Report/BAO_CAO_TRAM_SAC_CAP_NHAT_2026-12-15.docx) · [PDF 46 trang](../10_Report/BAO_CAO_TRAM_SAC_CAP_NHAT_2026-12-15.pdf)

Giữ nguyên cặp tệp ngày 25/11. Trang 3 của bản mới vẫn ghi rõ phân công dự kiến. Nhóm cần xác nhận nội dung này trước khi chốt bản nộp.

## Đối chiếu nội dung

| Nội dung | Kết quả | Căn cứ |
|---|---|---|
| Phạm vi phân tích | Q1–Q6 ở Bảng 1.1 dẫn đến các mục 5.1–5.6. Phân biệt 19.017 trạm hạ tầng, 18.818 trạm có quan sát và 15.739 trạm dùng trong kịch bản chính. | [Nguồn dữ liệu](../00_Documentation/CHOT_NGUON_DU_LIEU.md) và [kết quả khảo sát](../03_Profile/results/step2_v2/) |
| Nạp dữ liệu | Hai lần F5 kéo dài 45 và 27 giây trên cùng bộ dữ liệu. Thời gian nạp từ kho trống chưa được đo. Mục 4.2 giải thích phép kiểm tra 234 ô chưa phân bổ. | [Biên bản bước 6](BIEN_BAN_BUOC_6.md) |
| Bao phủ | Tỷ lệ toàn quốc là 81,75% tại 3 km với tập OPERATIONAL_CLEAN. Ở An Giang, B0 và B1 đều đạt 62,94%. P tăng khoảng 24.345 người, đạt 63,72%. | [So sánh phương án](../03_Profile/results/step2_v2/baseline_method_comparison.csv) và [kiểm tra Power BI](POWERBI_CAI_TIEN_2026-12-15.json) |
| Độ nhạy | Bảng 5.6 nêu ứng viên tốt nhất tại mỗi bán kính. Bảng 5.7 theo dõi riêng cand-vietnam-09680, lần lượt hạng 10, 9 và 42 tại 1, 3 và 5 km. | [Số liệu từng ứng viên](../03_Profile/results/step2_v2/candidate_gains.csv) |
| SSAS và Power BI | 35/35 giá trị của ba truy vấn MDX khớp SQL. Phân biệt kiểm tra toàn bộ dữ liệu trước khi sửa giao diện và kiểm tra DAX trên PBIX sau cập nhật. | [MDX](MDX_2026-12-15.json), [đối soát Power BI](POWERBI_DOI_SOAT_2026-12-15.json), [DAX sau cập nhật](POWERBI_CAI_TIEN_2026-12-15.json) |
| Phụ lục | Đã kiểm tra đường dẫn trong Phụ lục A. Tên cột, kiểu dữ liệu và khả năng nhận NULL của 103 cột thuộc 21 bảng ở Phụ lục B khớp mã tạo kho. | [DDL của kho](../05_SQL/03_Warehouse.sql) |

## Kiểm tra bản đọc và bản in

- Word đã cập nhật hai trường tự động. Mục lục có 33 dòng nội dung. Danh mục có 14 hình và 46 bảng. Chín ảnh Power BI nhúng trong Word trùng từng tệp [ảnh chụp ngày 15/12](PowerBI_2026-12-15/).
- Lệnh xuất PDF trực tiếp của Word bị treo cả với tài liệu thử. Bản PDF được tạo từ dữ liệu dàn trang EMF của Word, kèm văn bản tìm kiếm được và ảnh gốc trong DOCX.
- Đã xem 46 trang PDF và kiểm tra chuỗi ký tự từng trang với bản dàn trang của Word sau khi chuẩn hóa Unicode và bỏ khoảng trắng. Phần nội dung đánh số từ 1 đến 39, bắt đầu tại trang thứ 8 của tệp. Chương 5 bắt đầu ở trang in 17.
- Cả 93 liên kết nội bộ trỏ đến trang có đúng tiêu đề hoặc chú thích. Sáu địa chỉ tài liệu tham khảo khớp giữa DOCX và PDF. Việc kiểm tra địa chỉ không xác nhận quyền truy cập tài liệu bên ngoài.

## Trước khi nộp

Sau khi nhóm xác nhận, sửa Bảng I, lời dẫn và chú thích tại trang 3, cập nhật lại hai danh mục trong Word, tạo PDF mới và kiểm tra lại số trang. Các phép thử trên máy khác, slide, vấn đáp và đóng gói thuộc phần còn lại của [bước 8](../00_Documentation/KE_HOACH_BUOC_8.md).
