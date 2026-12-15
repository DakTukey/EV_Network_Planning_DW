# Kế hoạch hoàn thiện báo cáo kho dữ liệu trạm sạc

**Bước 8, ngày 15/12/2026.** Phạm vi đợt này gồm báo cáo Word và PDF. Giữ bố cục năm chương, cập nhật kết quả và minh chứng tại đúng mục đang trình bày. Bảng phân công chờ nhóm xác nhận sau. Các phần khác có thể thực hiện ngay.

**Bản làm việc** là [Word ngày 25/11](BAO_CAO_TRAM_SAC_VIET_LAI.docx), đối chiếu với [PDF 44 trang](BAO_CAO_TRAM_SAC_VIET_LAI.pdf). Đã kiểm kê 43 bảng Word, 15 ảnh nhúng, hai trường mục lục và danh mục. Trong 15 ảnh có 9 ảnh Power BI. Giữ bản gốc và tạo bản làm việc riêng. Các số trang dưới đây tính từ bìa PDF hiện tại. Trang 8 của PDF mang số 1 trong nội dung.

**Kết quả ngày 15/12/2026.** Đã tạo [Word](BAO_CAO_TRAM_SAC_CAP_NHAT_2026-12-15.docx) và [PDF 46 trang](BAO_CAO_TRAM_SAC_CAP_NHAT_2026-12-15.pdf). Xem [biên bản kiểm tra](../09_Validation/KIEM_TRA_BAO_CAO_2026-12-15.md). Hình 5.5 trong bản mới so sánh B0, B1 và P ở 3 km. Hình 5.7 trình bày độ nhạy theo bán kính. Các số trang, hình và bảng trong kế hoạch dưới đây dùng để tra bản cũ.

## Thứ tự thực hiện

| Ưu tiên | Phần việc | Điều kiện để chuyển tiếp |
|---|---|---|
| 1 | Chương 5 và ảnh Power BI | Chín ảnh mới khớp tên trang, kịch bản, số liệu, chú thích và nhận xét. Người đọc giải thích được vì sao B1 và P khác nhau ở An Giang. |
| 2 | Chương 4, phần SSAS và phụ lục tái hiện | Mỗi kết quả có tệp kiểm chứng. Nêu đúng phạm vi chạy lại trên cùng bộ dữ liệu. Phân biệt cách mở PBIX và cách làm mới PBIP. |
| 3 | Mở đầu, chương 1–3, kết luận và tài liệu tham khảo | Câu hỏi Q1–Q6 có kết quả tương ứng. Các con số, thuật ngữ, giả định, đơn vị và nguồn trích dẫn thống nhất. |
| 4 | Bìa, phân công và bản in | Xuất bản rà soát để nhóm đọc. Sau khi nhóm xác nhận phân công, cập nhật trang đầu, mục lục và danh mục rồi xuất lại bản nộp. |

## Thay ảnh và sửa lập luận trong chương 5

Chọn ảnh theo nội dung của hình. Cột trang ghi lần lượt vị trí trong tệp PDF và số trang in. Giữ hình MDX 5.6 ở trang PDF 30 để đối chứng độc lập.

| Hình hiện tại | PDF / trang in | Ảnh mới | Nội dung cần kiểm hoặc cập nhật |
|---|---|---|---|
| 5.1 | 24 / 17 | [04 — Bao phủ](../09_Validation/PowerBI_2026-12-15/04.png) | Đọc bốn chỉ số toàn quốc. Phân biệt Gia Lai đứng đầu về số dân ngoài 3 km với Lai Châu có tỷ lệ phủ thấp nhất. Giải thích việc chọn An Giang, tỉnh đứng thứ hai về số dân ngoài bán kính. |
| 5.2 | 25 / 18 | [01 — Hạ tầng](../09_Validation/PowerBI_2026-12-15/01.png) | Nêu rõ 19.017 trạm hạ tầng gồm 15.854 hoạt động và 3.163 bảo trì. Tập dùng cho bao phủ chính giữ 15.739 trạm. |
| 5.3 | 25 / 18 | [03 — Hoạt động](../09_Validation/PowerBI_2026-12-15/03.png) | Phân biệt 18.818 trạm có quan sát với 18.038.335 mẫu. Giữ công thức bình quân theo thời gian và ngưỡng 900 giây. |
| 5.4 | 26 / 19 | [05 — Đường và vùng thiếu phủ](../09_Validation/PowerBI_2026-12-15/05.png) | Tách 3.047 ô thiếu đường khỏi 123 lượt ô–xã thiếu dân số ở An Giang. 123 lượt này thuộc 115 ô H3 riêng biệt. Giữ đơn vị km cho 7.418,54 km đường. |
| 5.5 | 27 / 20 | [08 — Vị trí ứng viên](../09_Validation/PowerBI_2026-12-15/08.png) | Ảnh đang hiển thị danh sách ứng viên xếp theo hạng P. Dùng Bảng 5.1 để đối chiếu riêng hai mã B1 và P. Giữ ghi chú các cột dân số được làm tròn độc lập. |
| 5.5a | 29 / 22 | [07 — B0, B1 và P](../09_Validation/PowerBI_2026-12-15/07.png) | Đổi chú thích từ 1 km sang 3 km, sửa tiêu đề phụ và đoạn ngay dưới hình. Đối chiếu Bảng 5.1 và MDX. Chuyển ví dụ 1 km đến phần giải thích Hình 5.5b. |
| 5.5b | 29 / 22 | [09 — Độ nhạy](../09_Validation/PowerBI_2026-12-15/09.png) | Nêu rõ bảng theo dõi từng mã và biểu đồ lấy mức tăng lớn nhất ở mỗi bán kính. Đối chiếu ba mã đứng đầu với Bảng 5.3. |
| 5.7 | 32 / 25 | [06 — Bản đồ ô H3](../09_Validation/PowerBI_2026-12-15/06.png) | Nêu đúng bộ lọc trong hình. Giải thích dân số theo phần ô–xã và chiều dài đường theo cả ô. |
| 5.8 | 33 / 26 | [02 — Bản đồ trạm](../09_Validation/PowerBI_2026-12-15/02.png) | Chỉ rõ bộ lọc tỉnh, trạng thái và mã trạm. Phân biệt tọa độ trạm hiện hữu với vị trí đề xuất khảo sát. |

### Đoạn phân tích đề xuất cho trang PDF 29

**Tiêu đề phụ đề xuất** — So sánh phương án tại 3 km và độ nhạy khi thay đổi bán kính.

**Hình 5.5a. So sánh B0, B1 và P tại An Giang ở bán kính 3 km với tập trạm hoạt động đã lọc.**

Tại An Giang, B0 đạt 62,94%. B1 chọn `cand-vietnam-11356`. Dân số quanh điểm này đã nằm trong vùng phủ nên tỷ lệ giữ nguyên. P chọn `cand-vietnam-09763`, giúp khoảng 24.345 người được phủ thêm. Tỷ lệ sau bổ sung đạt 63,72%, tăng 0,78 điểm phần trăm.

**Hình 5.5b. Mức tăng lớn nhất và thứ hạng ứng viên tại An Giang theo ba bán kính.**

Ở bán kính 1, 3 và 5 km, mức tăng lớn nhất lần lượt là 11.648, 24.345 và 28.276 người. Mỗi mức thuộc một điểm đứng đầu khác nhau. Với riêng `cand-vietnam-09680`, phần tăng thêm lần lượt là 5.263, 8.430 và 162 người. Khi bán kính tăng, mạng trạm hiện hữu cũng phủ thêm dân cư nên lợi ích của một điểm cụ thể có thể giảm.

Nguồn đối chiếu gồm [ảnh 09](../09_Validation/PowerBI_2026-12-15/09.png), [kết quả DAX](../09_Validation/POWERBI_CAI_TIEN_2026-12-15.json) và [kết quả MDX](../09_Validation/MDX_2026-12-15.json). Nếu hai ảnh và phần phân tích quá dày, chuyển Hình 5.5a về mục 5.3 cạnh Bảng 5.1 và rà lại toàn bộ số hình, tham chiếu.

## Rà soát các phần còn lại

| Vị trí PDF | Công việc và bằng chứng |
|---|---|
| 1–7, phần đầu | Xác minh tháng trên bìa theo đợt nộp. Giữ trang nhận xét của giảng viên. Trang 3 còn nhãn dự kiến, câu nhắc, chú thích Bảng I và cột “Phần việc dự kiến”. Giữ trạng thái chờ xác nhận. Sau xác nhận, sửa cả bốn vị trí và cập nhật danh mục ở trang 6. |
| 8–10, mở đầu và chương 1 | Thống nhất mục tiêu ưu tiên khảo sát một điểm trong tỉnh. Đối chiếu [Q1–Q6](../01_Requirements/YEU_CAU_NGHIEP_VU.md) với kết quả. Q1–Q2 ở mục 5.2, Q3 ở 5.1, Q4 ở 5.2 và 5.6, Q5 ở 5.3, Q6 ở 5.4. |
| 11–13, chương 2 | Đối chiếu [quyết định nguồn](../00_Documentation/CHOT_NGUON_DU_LIEU.md). Giữ riêng 11.523 ô thiếu dân số và 234 ô có dân số chưa phân bổ được. Phân biệt 2.940 điểm trước kiểm địa giới với 2.935 điểm được so sánh. |
| 14–19, chương 3 | So [mô hình logical](../02_Design/MO_HINH_LOGICAL.md) và [DDL](../05_SQL/03_Warehouse.sql) với Hình 3.1–3.3. Kiểm sáu fact, mười bảng Dim, một bridge, bốn bảng quản lý và đơn vị của mỗi dòng. Giữ sơ đồ hai nhánh phân tích, Power BI nhập qua ODBC và SSAS đọc CubeSource. |
| 20–23, chương 4 | Bổ sung [bằng chứng F5](../09_Validation/BIEN_BAN_BUOC_6.md) ở mục 4.2. Hai lần 45 và 27 giây là chạy lại cùng snapshot. Kiểm 234 ô, 9 run PUBLISHED, 306 dòng bao phủ, 26.415 dòng ứng viên và 918 dòng phương án. Phân biệt phím F5 với mã fact F5. Kiểm lại thứ tự Bảng 4.2a và 4.2, ưu tiên đánh số liên tiếp và cập nhật nơi dẫn chiếu. |
| 30–31, mục 5.5 | Giữ truy vấn [An Giang](../07_SSAS/MDX/02_AnGiang_Methods.mdx) cạnh kết quả. Xác nhận 35/35 giá trị từ ba truy vấn khớp SQL, nêu phạm vi bốn chiều Cube. Chỉ thêm ảnh Data Flow hoặc cây Cube khi có minh chứng thật, rõ và giúp giải thích nội dung. |
| 34–35, kết luận và nguồn | Giữ giới hạn về khoảng cách, dân số, thời gian quan sát, nhu cầu và chi phí. Phân biệt kết quả đã kiểm với việc cần thử trên máy khác. Rà các trích dẫn [1] đến [6], tên tác giả, đường dẫn và chỗ sử dụng trong bài. |
| 36–44, phụ lục | Thống nhất tên Phụ lục A và B. Sửa Bảng PL.1 để dẫn tới [PBIX](../08_Dashboard/EVPlanning.pbix), [lối mở PBIP](../08_Dashboard/Mo_bao_cao.cmd), [lối mở SSIS](../06_SSIS/Mo_SSIS.cmd), ảnh và log ngày 15/12. Đối chiếu 21 bảng, 103 dòng mô tả cột ở Phụ lục B với DDL. |

## Kiểm tra trước khi giao

- [x] Giữ bản ngày 25/11. Tạo cặp Word/PDF rà soát có cùng tên gốc, phân biệt rõ với bản nộp.
- [x] Kiểm số liệu trên hình, trong bảng, trong nhận xét và kết luận. Mọi hình có chú thích, bộ lọc và đơn vị phù hợp, không che chữ hoặc mất nền bản đồ.
- [x] Cập nhật trường mục lục, danh mục theo kiểu Caption, số trang và tham chiếu. Kiểm lại sau khi phân trang ổn định. Giữ cách đánh số riêng của phần đầu và nội dung chính.
- [x] Mở lại Word, xuất PDF và xem từng trang. Ưu tiên trang có hai ảnh, bảng dài, mã MDX, đường dẫn và trang chuyển chương. Cho phép số trang thay đổi để bảo đảm khả năng đọc.
- [ ] Sau khi nhóm xác nhận phân công, bỏ lời nhắc nội bộ và kiểm lại cả bản Word lẫn PDF. Ghi phiên bản cuối và việc còn lại vào [mục 5](../00_Documentation/QUY_TRINH_TRIEN_KHAI.md).
