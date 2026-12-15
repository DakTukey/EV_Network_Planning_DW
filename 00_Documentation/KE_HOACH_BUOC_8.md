# Bước 8 · Nghiệm thu và bàn giao

Lập ngày 15/12/2026 cho nhóm ba người. **Trạng thái hiện tại là đã lập kế hoạch, chưa nghiệm thu.** Mục tiêu là nộp đúng phiên bản, trình bày được kết quả và để người nhận chạy lại trong phạm vi đã kiểm chứng.

**Việc làm trước tiên** là đối chiếu phân công thực tế của ba thành viên với bảng trong [bản Word hiện hành](../10_Report/BAO_CAO_TRAM_SAC_VIET_LAI.docx). Trong lúc chờ xác nhận, có thể thay hình, sửa phần kỹ thuật và chuẩn bị hướng dẫn chạy. Giữ [Power BI ngày 15/12](../09_Validation/POWERBI_CAI_TIEN_2026-12-15.json) làm mốc chung cho báo cáo, slide và demo.

## Lịch đề xuất

Chưa có hạn nộp, thời lượng bảo vệ hay rubric đầy đủ trong hồ sơ hiện có. Bốn buổi dưới đây là dự kiến để nhóm sắp việc. A phụ trách báo cáo và tổng hợp, B phụ trách kho dữ liệu và kiểm thử, C phụ trách Power BI và trình bày. Nhóm có thể đổi vai. Bảng phân công trong báo cáo cần phản ánh công việc từng người thực sự đã làm.

| Buổi | Người phụ trách | Việc cần làm | Đầu ra và điều kiện chuyển tiếp |
|---|---|---|---|
| 1 · Chốt nội dung | A cùng cả nhóm | Xác nhận phân công, yêu cầu nộp và thời gian thuyết trình nếu đã có. A rà báo cáo, B tập hợp minh chứng SQL, SSIS, SSAS, C ghép ảnh mới với chú thích theo tên từng trang. | Một danh sách nội dung cần sửa, một bộ số liệu chung và người kiểm lại từng phần. |
| 2 · Hoàn thiện báo cáo | A làm chính, B và C kiểm chéo | A cập nhật Word và xuất PDF. B viết hướng dẫn chạy, C soạn dàn ý slide và sửa tài liệu vấn đáp. | Bản Word và PDF cùng nội dung, ảnh rõ, số liệu khớp. Chỉ chốt bản nộp sau khi xác nhận phân công. |
| 3 · Làm slide và kiểm demo | C làm chính, B chạy thử, A đối chiếu | C hoàn thiện slide theo báo cáo đã duyệt. B thử các công cụ trên máy dự kiến trình bày. A kiểm lời nói, giới hạn kết quả và thời lượng. | Có PPTX, PDF dự phòng, kịch bản ba người và biên bản ghi rõ phần chạy được, phần chưa thử và cách xử lý sự cố. |
| 4 · Tổng duyệt và đóng gói | Cả nhóm, A tổng hợp | Một người khác làm theo hướng dẫn từ bản giải nén. Tập trọn lượt, thử tình huống mất mạng, sửa lỗi và kiểm lại phần đã sửa. | Gói nộp đã mở thử, có danh sách tệp, ngày kiểm, người kiểm và kết luận theo phạm vi. |

## Danh sách nghiệm thu

### Báo cáo Word và PDF

- [ ] Dùng cặp `10_Report/BAO_CAO_TRAM_SAC_VIET_LAI` làm bản làm việc. Theo [biên bản trước bảo vệ](../09_Validation/KIEM_TRA_BAO_VE_2026-12-15.md), rà nhãn dự kiến, lời nhắc và phân công ở trang 3, danh mục ở trang 6 của [PDF cũ](../10_Report/BAO_CAO_TRAM_SAC_VIET_LAI.pdf). Kiểm lại theo tiêu đề nếu số trang thay đổi.
- [ ] Đối chiếu Q1–Q6 trong [yêu cầu nghiệp vụ](../01_Requirements/YEU_CAU_NGHIEP_VU.md) với kết quả trình bày. Thay các hình Power BI bằng [ảnh 01–09 hiện hành](../09_Validation/PowerBI_2026-12-15/). Ghép theo tên trang vì thứ tự cũ đã thay đổi. Đối chiếu chú thích, bộ lọc, nhận xét và số liệu ngay dưới hình.
- [ ] Mô tả đúng hai nhánh từ kho SQL. Power BI dùng Import qua ODBC. SSAS dùng nguồn CubeSource và Cube Planning để chạy MDX. Phân biệt kết quả F5 dùng lại snapshot với thời gian nạp mới. Bổ sung hình Data Flow và cây Cube nếu cần minh họa hoặc giảng viên yêu cầu.
- [ ] Cập nhật mục lục, danh mục hình và bảng, tham chiếu chéo, số trang và phụ lục. Xuất PDF, đọc lại ở kích thước trình chiếu và kiểm trang bị cắt, bảng tràn, chữ nhỏ hoặc nhãn nháp.

### Kiểm thử và minh chứng

Kế thừa bằng chứng còn đúng phiên bản. Ghi ngày, máy, đầu vào, kỳ vọng, kết quả thực tế, đường dẫn minh chứng và người kiểm cho từng mục trong `09_Validation/BIEN_BAN_BUOC_8.md` dự kiến. Nếu đổi nguồn, quy tắc, mã hay mô hình, chạy lại các phép đối soát bị ảnh hưởng.

| Phần | Cách kiểm và điều kiện đạt |
|---|---|
| SQL và ETL | [Biên bản bước 6](../09_Validation/BIEN_BAN_BUOC_6.md) ghi nhận batch 2 READY, 9 run PUBLISHED, 306 dòng bao phủ, 26.415 dòng ứng viên và 918 dòng phương án. Kiểm khóa, trọng số, dân số thiếu, phần mới cộng phần trùng, chạy lại không nhân dòng và run lỗi không xuất hiện trong báo cáo. Nếu demo SSIS, mở [Mo_SSIS.cmd](../06_SSIS/Mo_SSIS.cmd), chạy F5 và so số đếm 234 ô chưa phân bổ xã. DTExec độc lập còn thiếu thư viện trên máy đã thử. |
| SSAS và MDX | Dùng [ba truy vấn MDX](../07_SSAS/MDX/) và [kết quả 35 giá trị khớp SQL](../09_Validation/MDX_2026-12-15.json). Trên máy demo có SSAS, chạy lại ít nhất ví dụ An Giang và đối chiếu trang 07. Giữ [ảnh kết quả](../09_Validation/SSAS_MDX_AnGiang.png) dự phòng. |
| Power BI | Mở [PBIX](../08_Dashboard/EVPlanning.pbix) trên máy trình chiếu. Kiểm trang 04 mở đúng, thử chọn và bỏ chọn tỉnh, tải nền bản đồ ở 02, 06, 08, đổi kịch bản 07 rồi trả về 3 km. Nếu demo làm mới dữ liệu, dùng [lối mở PBIP](../08_Dashboard/Mo_bao_cao.cmd) trên máy có kho, thử Refresh và đối chiếu lại KPI. Khi chỉ dùng dữ liệu đã nhập, ghi rõ chưa thử Refresh trên máy đó. |
| Khả năng chạy lại | Kiểm tra bản giải nén ở đường dẫn khác. Nếu cần xác nhận nạp từ đầu, dùng môi trường thử tách biệt và đối soát sau nạp. Chỉ xác nhận khả năng dựng mới sau khi đã chạy thành công. Giữ nguyên kho đang dùng để bảo vệ. |

### Slide và vấn đáp

- [ ] Dự kiến 10–12 slide, điều chỉnh theo thời lượng thực tế. Trình bày bài toán và Q1–Q6 → bảy nguồn và chất lượng → mô hình kho, grain và mapping → SSIS và kiểm thử → SSAS/MDX → Power BI và An Giang → độ nhạy, kết luận và giới hạn. Dành phần lớn thời gian cho kết quả và demo.
- [ ] Phân vai nói thử. A trình bày bài toán, nguồn và mô hình. B trình bày ETL, SQL, Cube và minh chứng. C trình bày Power BI, so sánh phương án và kết luận. Cả ba tập trả lời ít nhất một câu ngoài phần mình trình bày.
- [ ] Sửa [bộ câu hỏi](BO_CAU_HOI_VA_TRA_LOI_VAN_DAP.md) và [kịch bản theo thời gian](KICH_BAN_VAN_DAP_THEO_THOI_GIAN.md). Dùng ba vai, 6 fact, 10 bảng Dim và 1 bridge trong kho. Phân biệt 16.686 dòng ứng viên thô với 2.935 điểm hợp lệ. Thay ví dụ mã giả định bằng mã thực nghiệm.
- [ ] Tập theo [kịch bản Power BI](../08_Dashboard/HUONG_DAN_THUYET_TRINH_POWERBI_CHO_BAN.md). Đi từ 04 → 05 → 06 → 07 → 08 → 09. Nếu thiếu thời gian, ưu tiên 04 → 07 → 09. Khi mất mạng, dùng ảnh đã lưu và nói rõ đây là minh chứng của lần chạy trước.

**Mốc kiểm tra khi tập nói**

| Phạm vi | Kết quả cần khớp |
|---|---|
| Toàn quốc, 3 km, trạm hoạt động đã lọc | 15.739 trạm dùng cho bao phủ. Khoảng 82,81 triệu trong 101,30 triệu người có dữ liệu và phân bổ được nằm trong vùng phủ, tương đương 81,75%. Gia Lai đứng đầu về số người ngoài bán kính, An Giang đứng thứ hai. |
| An Giang, 3 km | B0 đạt 62,94%. B1 chọn `cand-vietnam-11356`, tăng 0 người. P chọn `cand-vietnam-09763`, tăng khoảng 24.345 người và đạt 63,72%, tăng 0,78 điểm phần trăm. |
| Đổi bán kính | P tăng khoảng 11.648, 24.345 và 28.276 người ở 1, 3 và 5 km. Dân số nền được phủ không giảm khi tăng bán kính trên cùng tập trạm. Lợi ích tăng thêm của một điểm phải tính lại ở mỗi bán kính. |

P chọn điểm có nhiều người mới được phủ nhất trong tỉnh. Chênh lệch với B1 cho thấy tác động của tiêu chí chọn. Kết quả hỗ trợ ưu tiên khảo sát. Nhu cầu sạc, khả năng cấp điện, mặt bằng và chi phí cần đánh giá riêng.

### Gói bàn giao

- [ ] Cập nhật [README](../README.md) và hướng dẫn chạy theo hai nhu cầu, xem PBIX đã nhập dữ liệu hoặc dựng lại hệ thống. Ghi đường dẫn nguồn, phiên bản, thư viện Python gồm `pyodbc`, các phụ thuộc ngoài dự án trong `tmp`, `ProjectDir`, `PythonExe`, LocalDB, ODBC Driver 17, DSN và dịch vụ EVPLAN.
- [ ] Đóng gói đúng bản Word/PDF, slide PPTX/PDF, PBIX và nguồn PBIP, mã SQL/Python, SSIS, SSAS/MDX, hồ sơ nguồn, sơ đồ, mapping, minh chứng QA và hướng dẫn chạy. Loại bản nháp, bản sao lưu, cache và cấu hình cá nhân khỏi gói nộp. Kiểm liên kết tương đối, hash quy tắc và cách lấy dữ liệu nguồn sau giải nén.
- [ ] Ghi rõ kết quả từng phần trong biên bản. Chỉ cập nhật [mục 5 của quy trình](QUY_TRINH_TRIEN_KHAI.md#5-trạng-thái-thực-tế-và-việc-tiếp-theo) thành đã bàn giao khi có bản nộp được kiểm tra và bằng chứng bàn giao thực tế.
