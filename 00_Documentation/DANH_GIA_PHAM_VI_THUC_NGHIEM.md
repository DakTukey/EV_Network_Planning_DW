# Đánh giá có cần thu hẹp phạm vi thực nghiệm

Ngày kiểm tra: 16/11/2026. Đánh giá theo dữ liệu thực tế và phép tính kiểm chứng toàn quốc, không dựa trên quy tắc bắt buộc chọn một địa phương.

## 1. Kết luận

**Không có bằng chứng về thiếu dữ liệu cơ bản hoặc khối lượng tính toán buộc đồ án phải giới hạn ở Đà Nẵng. Đề xuất giữ phạm vi hệ thống theo các địa phương Việt Nam có trong bộ nguồn, chạy thực nghiệm định lượng theo 34 tỉnh và chọn một số trường hợp để giải thích sâu.**

Giới hạn nên đặt ở loại câu hỏi: bao phủ dân số có dữ liệu, khoảng cách địa lý và thêm từng trạm trong tập ứng viên đã có. Chưa cần mở rộng sang tối ưu nhiều trạm, định tuyến, dự báo nhu cầu hoặc hiệu quả đầu tư.

Phạm vi Đà Nẵng trong quyết định v1 là lựa chọn triển khai trước đó, không phải kết luận rằng nguồn chỉ đủ cho Đà Nẵng. Báo cáo này đề xuất mở rộng dựa trên bằng chứng mới; chưa tự chuyển cấu hình nguồn v1 sang v2 hoặc tuyên bố ETL/cube/dashboard toàn quốc đã hoàn thành.

## 2. Phần đã kiểm tra mới

- Đọc lại trạm, dân số, địa giới, bridge, đường và ứng viên từ Parquet.
- Tổng hợp số trạm, ứng viên, ô dân số có/thiếu bản ghi và phần thiếu dòng đường cho từng tỉnh.
- Kiểm tra mọi ứng viên mới không tổng hợp bằng polygon của tỉnh được nguồn gắn nhãn.
- Tính bao phủ trên dân số có dữ liệu/phân bổ được tại 1, 3, 5 km cho cả 34 tỉnh, sử dụng cùng 15.739 trạm OPERATIONAL_CLEAN toàn quốc.
- Tính lợi ích từng ứng viên trên phần dân số thuộc tỉnh của ứng viên; trạm nền được giữ toàn quốc để tránh sai tại biên.
- So sánh B1 chọn tổng dân số trong bán kính lớn nhất và P chọn dân số tăng thêm lớn nhất trong từng tỉnh, tại cả ba bán kính. Khi bằng điểm, chọn candidate_id tăng dần.
- Đối chiếu kết quả Đà Nẵng với phép tính toàn bộ cặp khoảng cách đã kiểm tra trước: 273 dòng khớp, sai lệch dân số tối đa khoảng 9,1e-13.

Đây là phép thử khả thi và kiểm tra lựa chọn phạm vi. Phần NoData raster ngoài Đà Nẵng và hai tập trạm nhạy cảm còn chưa được kiểm tra toàn quốc trong lần này.

## 3. Dữ liệu có đủ độ rộng để phân tích nhiều tỉnh?

| Nội dung | Kết quả thực đọc/tính |
|---|---:|
| Tỉnh/thành trong địa giới nguồn | 34 |
| Trạm nền OPERATIONAL_CLEAN | 15.739 |
| Ô dân số có bản ghi và có bridge | 303.085 |
| Ứng viên mới không tổng hợp | 2.940 |
| Ứng viên nằm trong polygon tỉnh được gắn nhãn | 2.931 |
| Ứng viên không nằm trong polygon tỉnh được gắn nhãn | 9 |
| Số ứng viên hợp lệ theo kiểm tra trên mỗi tỉnh | 11–356 |
| Tỉnh có ít nhất một ứng viên tăng bao phủ tại 3 km | 34/34 |
| Dòng kết quả ứng viên ở ba bán kính | 8.793 |

Các nhóm dữ liệu chính không chỉ tập trung ở Đà Nẵng. Tất cả tỉnh có thể tạo được phép so sánh ứng viên trên phần dân số có dữ liệu. Điều này chứng minh khả năng tính toán với bộ nguồn, không chứng minh dữ liệu đầy đủ mọi trạm/người/vị trí thực tế.

## 4. Ví dụ về khác biệt giữa các địa phương

Số dưới đây dùng OPERATIONAL_CLEAN, bán kính 3 km và phiên bản địa giới nguồn. Tỷ lệ bao phủ chỉ có mẫu số là dân số có dữ liệu/phân bổ được. Tỷ lệ ô thiếu là tỷ lệ ô trong bridge của địa bàn, **không phải tỷ lệ dân số bị thiếu**.

| Địa phương | Trạm nền trong tỉnh | Ứng viên đã qua polygon | Tỷ lệ ô thiếu bản ghi dân số | Bao phủ trên dân số có dữ liệu |
|---|---:|---:|---:|---:|
| Hà Nội | 1.979 | 134 | 0,89% | 99,91% |
| TP. Hồ Chí Minh | 1.792 | 356 | 1,29% | 98,46% |
| Đà Nẵng | 442 | 91 | 4,78% | 88,10% |
| Cao Bằng | 93 | 11 | 5,49% | 39,80% |
| Lai Châu | 75 | 17 | 7,55% | 38,26% |

Đà Nẵng không nổi trội nhất về độ đầy đủ bản ghi dân số. Giữ nhiều tỉnh còn giúp thể hiện những tình huống bao phủ khác nhau thay vì lấy một địa phương đại diện cho toàn quốc.

## 5. Khối lượng tính toán có bắt buộc thu hẹp?

Không trong phép thử hiện tại. Nếu tính mọi cặp ô dân số–trạm sẽ có 4.770.254.815 cặp. Script đánh giá dùng chỉ mục không gian để lọc các trạm lân cận trong hộp tìm kiếm bảo thủ bao quanh bán kính lớn nhất 5 km, rồi tính khoảng cách đường tròn lớn chính xác cho các cặp còn lại. Hộp tìm kiếm chỉ giảm cặp cần tính, không thay đổi bán kính chấp nhận.

- Cặp ô–trạm được xét sau lọc: 1.864.784.
- Cặp ứng viên–ô nằm trong 5 km trước khi giới hạn theo tỉnh: 257.702.
- Thời gian tính bao phủ toàn quốc: khoảng 5,82 giây.
- Toàn bộ phần tính không gian, ứng viên và so sánh: khoảng 12,93 giây.
- Toàn script gồm đọc, ghép nguồn, kiểm tra hình học và xuất bằng chứng: khoảng 51,97 giây.

Đây là một lần đo trên máy hiện tại, chạy trong bộ nhớ với một tập trạm chính. Chưa đo hiệu năng nạp SQL, SSAS, Power BI hoặc toàn bộ nhiều kịch bản/lần chạy. Không dùng các thời gian này để cam kết hiệu năng dashboard. Tuy nhiên, chúng bác bỏ lý do thu hẹp chỉ vì phép tính khoảng cách cả nước chắc chắn quá lớn.

## 6. Các vấn đề cần xử lý khi mở phạm vi chính thức

1. **Dân số thiếu:** toàn quốc có 11.523 ô bridge không có bản ghi dân số. Tỷ lệ ô thiếu theo tỉnh từ khoảng 0,055% đến 14,14%; Quảng Trị cao nhất trong phép kiểm tra này. Ngoài 413 ô Đà Nẵng đã kiểm tra raster, chưa kết luận các ô còn lại đều là NoData. Phải giữ là chưa xác định, kiểm tra raster và công bố mẫu số rõ ràng.
2. **Nhãn tỉnh ứng viên:** 9/2.940 điểm nằm ngoài polygon của tỉnh được gắn nhãn; có thể do biên/nhãn hành chính hoặc vị trí. Phép thử tạm loại 9 điểm khỏi so sánh theo tỉnh; cần xác minh và ghi cách xử lý, không tự coi mọi điểm đều sai tọa độ. Hà Nội vì vậy có 134 ứng viên, khác 136 điểm nếu chỉ lọc theo nhãn nguồn.
3. **Thiên lệch ứng viên:** tập được tác giả tạo với cấu hình 3 km và dữ liệu nền của họ. So sánh tại 1/3/5 km trên tập cố định không phải chứng minh tìm được địa điểm tối ưu toàn tỉnh/cả nước.
4. **Độ nhạy:** đã có ba tập trạm tại Đà Nẵng; lần thử toàn quốc này chỉ dùng OPERATIONAL_CLEAN. Khi chuyển thành thực nghiệm chính thức, mở kiểm tra bảo trì/tọa độ nghi vấn ra các địa phương cần công bố.
5. **Cấp quyết định:** thực nghiệm hiện chọn một ứng viên trong từng tỉnh, đánh giá dân số tăng thêm trong tỉnh đó. Không diễn giải thành quyết định phân bổ ngân sách giữa các tỉnh hoặc phương án xây đồng thời 34 trạm.

Đây là các công việc chất lượng dữ liệu và định nghĩa phạm vi, không phải lý do tự động loại toàn bộ địa phương khỏi hệ thống. Bước 2 v1 chỉ đóng cho phạm vi Đà Nẵng; mở toàn quốc cần bổ sung quyết định nguồn và bằng chứng tương ứng trước khi gọi bước 2 cho phạm vi mới là hoàn thành.

## 7. Cách tổ chức thực nghiệm được đề xuất

- **Phạm vi kho và phân tích:** dữ liệu Việt Nam trong nguồn; cho phép tổng quan và lọc tỉnh/thành, có chỉ báo chất lượng/phạm vi mẫu số.
- **So sánh định lượng:** B0/B1/P theo từng tỉnh trong cả 34 tỉnh, ở các cấu hình chung. Giữ cả trường hợp lợi ích nhỏ, bằng 0 hoặc hai cách chọn trùng nhau nếu có ở cấu hình khác.
- **Giải thích sâu trong báo cáo/demo:** có thể dùng Hà Nội, Đà Nẵng và Cao Bằng để minh họa ba mức bao phủ khác nhau theo phép thử 3 km; hoặc đổi địa phương theo mục tiêu trình bày. Đây là lựa chọn minh họa, không phải điều kiện bắt buộc để bài kho dữ liệu hợp lệ.
- **Phạm vi phương pháp:** giữ bài toán thêm từng trạm, mục tiêu bao phủ dân số có dữ liệu; chưa mở rộng định tuyến/tối ưu nhiều trạm/dự báo kinh doanh.

Ở 3 km, P đạt lợi ích cao hơn B1 trong cả 34 tỉnh của lần thử. Vì P được chọn để tối đa hóa đúng chỉ tiêu lợi ích, kết quả này dùng minh họa tác động của xét chồng lấn, không chứng minh thuật toán mới. So sánh toàn bộ tỉnh giúp trình bày minh bạch thay vì chỉ chọn một ví dụ thuận lợi.

## 8. Bằng chứng

- [Mã đánh giá phạm vi](../03_Profile/assess_national_scope.py).
- [Tổng hợp lần chạy](../03_Profile/results/scope_assessment/scope_assessment.json).
- [Bảng đánh giá 34 tỉnh](../03_Profile/results/scope_assessment/province_scope_assessment.csv).
- [Kiểm tra hình học ứng viên](../03_Profile/results/scope_assessment/national_candidate_geometry.csv).
- [Lợi ích ứng viên toàn quốc](../03_Profile/results/scope_assessment/national_candidate_gains.csv).
- [So sánh B1/P theo tỉnh và bán kính](../03_Profile/results/scope_assessment/baseline_comparison_by_province.csv).

Mã chạy với Python và các thư viện đã có của bước 2. Chỉ đọc nguồn và ghi kết quả khảo sát. Không thay đổi database hoặc nguồn gốc.
