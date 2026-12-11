# Bước 1 — Xác định yêu cầu nghiệp vụ

**Phạm vi hiện hành:** cả nước trong bộ nguồn, xem tổng quan và lọc tỉnh/thành. Đà Nẵng là trường hợp đã kiểm chứng sâu. Nội dung tài liệu đã được sửa theo phạm vi toàn quốc, theo [quyết định của người dùng](../00_Documentation/PHAM_VI_TOAN_QUOC.md).

Ngày lập: 16/11/2026.

Đề tài: **Xây dựng kho dữ liệu hỗ trợ phân tích độ bao phủ và định hướng phát triển mạng lưới trạm sạc xe điện.**

Trạng thái: yêu cầu toàn quốc đã được đối chiếu với [hồ sơ nguồn v2](../00_Documentation/CHOT_NGUON_DU_LIEU.md) và ánh xạ sang [thiết kế fact–dimension bước 3](../02_Design/MO_HINH_LOGICAL.md). D8 đã ghi nhận tiêu chí tính mới, ý nghĩa và baseline, còn thiếu yêu cầu công cụ/sản phẩm chi tiết.

Quy trình liên quan: [QUY_TRINH_TRIEN_KHAI.md](../00_Documentation/QUY_TRINH_TRIEN_KHAI.md).

## 1. Vấn đề cần giải quyết

Phân tích số trạm và hoạt động sạc theo địa phương, ngày, giờ giúp mô tả mạng lưới hiện có. Tuy nhiên, chỉ nhìn số trạm nhiều hay ít hoặc đỉnh hoạt động chưa đủ để xác định khu vực dân cư nào còn xa trạm và vị trí nào nên được xem xét để mở rộng phạm vi phục vụ.

Đề tài giữ phần phân tích hạ tầng và hoạt động sạc làm nền tảng, kết hợp thêm dân số, đường giao thông và địa giới. Kho dữ liệu tổ chức các nguồn này để phân tích nhất quán theo địa phương, thời gian quan sát và kịch bản bao phủ; giúp truy lại nguồn và điều kiện tính của các chỉ tiêu trên báo cáo.

Vấn đề cần giải quyết là nhận diện khoảng trống bao phủ dân cư và so sánh lợi ích khi bổ sung trạm tại các vị trí ứng viên. Đây là bài toán đặt ra cho đồ án; chưa có khảo sát doanh nghiệp để khẳng định một đơn vị cụ thể đang gặp vấn đề này.

## 2. Người sử dụng và quyết định cần hỗ trợ

Người sử dụng dự kiến: bộ phận phân tích và phát triển mạng lưới trạm sạc.

Hệ thống hỗ trợ:

- Theo dõi phân bố hạ tầng và hoạt động sạc được quan sát trong dữ liệu.
- Xác định địa phương hoặc khu vực còn nhiều dân cư ngoài vùng phục vụ giả định.
- Xem bối cảnh đường giao thông tại các khu vực thiếu bao phủ.
- So sánh các vị trí ứng viên để lập danh sách ưu tiên khảo sát thực địa theo mục tiêu mở rộng bao phủ.

Kết quả hỗ trợ sàng lọc và giải thích phương án. Để quyết định đầu tư cuối cùng vẫn cần nhu cầu xe điện, mặt bằng, khả năng cấp điện và chi phí. Dân số không được suy thành số khách hàng hoặc doanh thu.

## 3. Mục tiêu

Mục tiêu tổng quát: xây dựng kho dữ liệu hỗ trợ phân tích hiện trạng và độ bao phủ mạng lưới trạm sạc trong bộ dữ liệu Việt Nam, xem tổng quan và phân tích theo tỉnh/thành; so sánh phương án bổ sung từng trạm trong địa phương được chọn.

Mục tiêu cụ thể:

1. Tích hợp dữ liệu trạm, hoạt động sạc, dân số, đường và địa giới; lưu rõ niên đại, phạm vi và nguồn gốc.
2. Phân tích hạ tầng theo địa phương và hoạt động sạc theo thời gian thực sự được quan sát.
3. Ước tính dân số được bao phủ và chưa được bao phủ theo bán kính giả định.
4. So sánh dân số được bao phủ thêm khi bổ sung từng trạm ứng viên.
5. Trình bày kết quả bằng bảng, biểu đồ và bản đồ; cho phép đối chiếu giữa các kịch bản.

## 4. Câu hỏi nghiệp vụ và đầu ra

| Mã | Câu hỏi | Chỉ tiêu/thông tin cần xem | Góc phân tích | Đầu ra dự kiến |
|---|---|---|---|---|
| Q1 | Mạng lưới trạm hiện có phân bố thế nào? | Số trạm phân biệt, trạng thái và vị trí trạm | Địa phương, trạng thái, snapshot | Bản đồ trạm và bảng tổng hợp |
| Q2 | Hoạt động sạc được quan sát thay đổi thế nào theo địa phương, ngày, giờ? | Mức hoạt động trung bình, cực đại; số mẫu và độ đầy đủ quan sát | Trạm, địa phương, ngày, giờ | Biểu đồ thời gian và bảng đối chiếu |
| Q3 | Khu vực nào còn nhiều dân cư ngoài vùng phục vụ giả định? | Dân số được bao phủ, chưa được bao phủ, tỷ lệ bao phủ | Địa phương, ô dân số, bán kính, tập trạm nền | Bản đồ bao phủ và bảng so sánh |
| Q4 | Khu vực thiếu bao phủ có bối cảnh đường giao thông thế nào? | Dân số chưa được bao phủ, chiều dài/nhóm đường theo dữ liệu có thể sử dụng | Khu vực, nhóm đường | Bảng và bản đồ bổ trợ sàng lọc |
| Q5 | Thêm một trạm tại A hay B giúp mở rộng bao phủ nhiều hơn? | Dân số được bao phủ thêm và dân số trùng với mạng lưới hiện có | Ứng viên, cùng địa bàn và kịch bản | Bảng so sánh ứng viên và bản đồ |
| Q6 | Kết quả thay đổi thế nào khi đổi bán kính phục vụ giả định? | Bao phủ nền, lợi ích và thứ tự ưu tiên của ứng viên tại từng bán kính | Bán kính 1, 3, 5 km; các điều kiện khác giữ nguyên | Bộ lọc và bảng so sánh kịch bản |

Q1–Q4 hỗ trợ xem toàn quốc và lọc địa phương. Q5–Q6 so sánh phương án theo từng tỉnh; thực nghiệm B0–B1–P tổng hợp kết quả của các tỉnh trên cùng cấu hình, không chọn một vị trí thắng chung cả nước hoặc phân bổ ngân sách giữa các tỉnh. Tỷ lệ toàn quốc tính từ tổng tử số/mẫu số hợp lệ, không lấy trung bình đơn giản tỷ lệ các tỉnh.

Q2: đã xác minh theo hồ sơ nguồn là occupancy `n_cars_charging`, lấy mẫu không đều. Trung bình chính dùng tổng xe-giây chia tổng thời gian-trạm được mô hình hóa có dữ liệu; giữ quan sát tối đa 900 giây, dừng ở cuối giờ, không kéo ngược hoặc lấp giờ thiếu. Giữ phần giây thập phân và hiển thị ngưỡng cùng chỉ tiêu. Mẫu quan sát không phải lượt sạc; không cộng số xe tại các thời điểm thành số khách duy nhất.

Q4: dữ liệu đường dùng làm thông tin bổ trợ. Có đường trong ô không chứng minh vị trí cụ thể có lối vào phù hợp, cũng không đủ để suy ra thời gian lái xe. Tại cấu hình chính 3 km, tính tổng mét đường trên các ô ngoài bán kính có dân số đã biết, mỗi ô một lần trong tỉnh. Hiển thị số ô đủ điều kiện nhưng thiếu bản ghi đường.

## 5. Phạm vi và giả định

| Nội dung | Phạm vi yêu cầu hiện hành | Quy tắc/giới hạn |
|---|---|---|
| Đối tượng | 19.017 trạm ô tô công cộng theo bộ lọc nguồn và tọa độ hợp lệ | Tập bao phủ chính chỉ giữ OPERATIONAL, bỏ cờ DUP_COORD_SUSPECT; có kịch bản so sánh |
| Phần nền | Hạ tầng/hoạt động tại các địa phương có trong bộ nguồn Việt Nam | 18.818 trạm nền có telemetry; thiếu quan sát không bằng 0 hoạt động |
| Phần nâng cấp | 34 tỉnh/thành theo địa giới trong bộ nguồn; xem tổng quan và lọc tỉnh | Dân số 2025 có dữ liệu và phân bổ được; hiển thị riêng phần thiếu. Đã kiểm tra raster toàn bộ 11.523 ô bridge thiếu dân số; giữ trạng thái chưa xác định cho NoData, ô trộn 0/NoData và ngoài raster |
| Trạm ngoài địa bàn | Giữ trạm hợp lệ toàn quốc khi tìm khoảng cách gần nhất | Chỉ dân số thuộc địa bàn được đưa vào mẫu số |
| Thời gian | Hạ tầng đóng băng tháng 7/2026; dân số 2025; telemetry 13–21/07/2026 | Các lớp không được quan sát đồng thời; giữ niên đại riêng |
| Khoảng cách | Khoảng cách đường tròn lớn từ tâm ô H3 r8, tọa độ WGS84 | Xấp xỉ theo tâm ô; phân bổ dân số về xã theo diện tích, không đại diện từng hộ |
| Bán kính | Các giả định phân tích 1, 3 và 5 km | Không coi là tiêu chuẩn phục vụ đã được xác nhận |
| Phương án | Thêm từng trạm trong tập ứng viên hợp lệ của tỉnh đang xét | Tập v2 có 2.935 ứng viên: 2.931 khớp nhãn gốc và 4 gán lại tỉnh theo polygon; 5 điểm ngoài polygon bị loại khỏi so sánh. Tập nguồn tạo theo R=3 km |

Giữ danh mục 34 tỉnh trong báo cáo. Không loại cả tỉnh chỉ vì thiếu một lớp dữ liệu: thiếu telemetry thì phần hoạt động ghi thiếu quan sát; thiếu ứng viên thì phần so sánh ghi chưa có ứng viên; thiếu mẫu số dân số thì không hiển thị tỷ lệ. Tỉnh không có trạm vẫn được xét các trạm ngoài ranh giới có thể phục vụ dân cư bên trong. Nguồn có phạm vi địa lý cả nước không đồng nghĩa đầy đủ mọi trạm hoặc mọi người dân.

Một snapshot hạ tầng không đủ để kết luận mạng lưới tăng trưởng qua nhiều năm. Các nguồn khác niên đại tạo thành một kịch bản phân tích cần công bố rõ, không được mô tả như cùng được quan sát tại một thời điểm.

Phạm vi đồ án hiện không bao gồm dự báo nhu cầu sạc, tính doanh thu/lợi nhuận, quyết định đầu tư cuối cùng, tối ưu đồng thời nhiều trạm hoặc tính tuyến đường lái xe thực tế.

## 6. Định nghĩa chỉ tiêu và quy tắc tính

Các chỉ tiêu dưới đây được tính trong cùng phạm vi địa lý, phiên bản dân số, tập trạm nền và kịch bản. Cột nguồn/quy tắc đã có trong hồ sơ bước 2; cách lưu vào bảng được thiết kế ở bước 3–4.

| Mã | Chỉ tiêu | Định nghĩa nghiệp vụ | Đơn vị |
|---|---|---|---|
| K1 | Số trạm | Đếm trạm phân biệt đáp ứng bộ lọc đã chọn | Trạm |
| K2 | Hoạt động quan sát | Tổng xe-giây / tổng giây-trạm có dữ liệu theo giả định giữ tối đa 900 giây và dừng cuối giờ; cực đại tính bằng Max | Xe đang sạc trung bình theo thời gian-trạm; xe cho cực đại |
| K3 | Dân số trong phạm vi tính toán | Tổng dân số ước tính có dữ liệu hợp lệ, được phân bổ vào địa bàn phân tích | Người ước tính |
| K4 | Dân số được bao phủ | Phần dân số K3 có điểm đại diện nằm trong bán kính của ít nhất một trạm thuộc tập nền | Người ước tính |
| K5 | Dân số chưa được bao phủ | K3 − K4 | Người ước tính |
| K6 | Tỷ lệ bao phủ | K4 / K3 × 100%; K3 bằng 0 hoặc không xác định thì không công bố tỷ lệ có nghĩa | % |
| K7 | Dân số được bao phủ thêm | Phần dân số thuộc K5 nằm trong vùng phục vụ giả định của ứng viên đang xét | Người ước tính |
| K8 | Dân số trùng bao phủ | Phần dân số thuộc K4 đồng thời nằm trong vùng phục vụ giả định của ứng viên đang xét | Người ước tính |
| K9 | Thông tin đường | Chiều dài và nhóm đường theo khu vực, sau khi xác minh đơn vị và tránh cộng trùng | Mét/km theo quy ước chốt |

Quy tắc sử dụng:

- Một ô gần nhiều trạm chỉ đóng góp dân số một lần vào bao phủ nền.
- Ô giao nhiều địa phương phải được phân bổ theo quy tắc thống nhất; không nhân bản toàn bộ dân số cho từng địa phương.
- Thiếu dữ liệu không được tự đổi thành 0. Phải công bố phạm vi có dữ liệu và phần chưa xác định, tránh trình bày tỷ lệ trên phần có dữ liệu như tỷ lệ của toàn bộ địa bàn.
- So sánh A và B trên cùng dữ liệu, tập trạm nền và bán kính. Ưu tiên theo K7 chỉ phản ánh mục tiêu mở rộng bao phủ dân cư.
- Chồng lấn là thông tin giải thích; không tự coi mọi chồng lấn là bất lợi vì đồ án chưa đánh giá nhu cầu hoặc công suất đáp ứng.
- Không cộng lợi ích riêng của A và B thành lợi ích xây đồng thời cả hai.
- Không cộng dân số qua các phiên bản, bán kính hoặc lần chạy; tỷ lệ tổng hợp phải tính lại từ tử số và mẫu số phù hợp.

Ví dụ minh họa, không phải kết quả dữ liệu: nếu A bao phủ thêm 8.000 người và B thêm 2.000 người trong cùng điều kiện, A được ưu tiên hơn theo mục tiêu mở rộng bao phủ. Kết luận này chưa chứng minh A có hiệu quả đầu tư cao hơn.

## 7. Yêu cầu đối với sản phẩm và kiểm chứng

- Kho dữ liệu tích hợp được các nguồn phục vụ Q1–Q6, với quy tắc chất lượng và xuất xứ rõ ràng.
- Báo cáo có bốn nhóm nội dung: hạ tầng, hoạt động, bao phủ và so sánh phương án. Power BI được triển khai ở bước 7; số trang và bố cục cụ thể thiết kế sau.
- Người xem biết địa bàn, niên đại nguồn, bộ lọc trạm và bán kính đang được sử dụng.
- Kết quả trên báo cáo phải đối chiếu được với dữ liệu và phép tính trong kho; có bằng chứng kiểm tra theo từng câu hỏi.
- Nạp lại cùng dữ liệu/cấu hình không làm nhân đôi kết quả công bố; chỉ đưa lần chạy hoàn chỉnh lên báo cáo.
- Cần có ví dụ thực nghiệm từ hiện trạng đến so sánh ứng viên và giải thích giới hạn của phương án.

SSAS/MDX đang nằm trong kế hoạch phân tích; tính bắt buộc, số truy vấn và yêu cầu bổ sung như Data Mining phải đối chiếu yêu cầu chính thức của môn học. Bài mẫu chỉ là tham khảo.

### 7.1. Tiêu chí đánh giá giảng viên — người dùng cung cấp

> Nên lựa chọn đề tài/giải pháp có tính mới, có ý nghĩa, có baseline sẽ được đánh giá cao

Đây là tiêu chí khuyến khích được ghi nhận từ lời giảng viên qua người dùng, chưa phải toàn bộ rubric hoặc cam kết mức điểm. Cách đáp ứng dự kiến:

| Tiêu chí | Cách thể hiện trong bài | Bằng chứng cần có |
|---|---|---|
| Tính mới | Mở rộng phần phân tích hạ tầng/hoạt động bằng tích hợp dân số, địa giới, đường và so sánh kịch bản bổ sung trạm | So sánh năng lực bản cũ–bản mới; chỉ rõ phần nhóm tự xây và phần dữ liệu/ứng viên kế thừa |
| Có ý nghĩa | Phục vụ bộ phận phát triển mạng lưới ưu tiên vị trí khảo sát theo phần dân số được bao phủ thêm | Tình huống dùng hệ thống: hiện trạng → khoảng trống → phương án → giải thích ưu tiên |
| Có baseline | So sánh với cách chọn vị trí cơ sở trên cùng dữ liệu, ngoài việc so trước/sau bổ sung trạm | Định nghĩa phương pháp, cấu hình và chỉ tiêu; lưu kết quả của cả baseline và cách đề xuất |

Tính mới ở đây được đề xuất ở mức ứng dụng/tích hợp trong đồ án và so với bản cũ. Chưa có khảo sát nghiên cứu để tuyên bố mới so với các công trình đã công bố. Phép đo bao phủ và tập ứng viên của nguồn không phải thuật toán mới do nhóm phát minh.

Phân biệt: **tập trạm nền** là mạng lưới dùng tính hiện trạng; **baseline phương pháp** là cách chọn phương án cơ sở để đối chiếu. Diễn giải baseline phương pháp là lựa chọn của nhóm để đáp ứng tiêu chí; chưa có lời giải thích chi tiết của giảng viên về loại baseline bắt buộc.

Thiết kế thực nghiệm dự kiến cho bước 3/8:

- B0: mạng lưới hiện có, chưa thêm trạm — mốc trước/sau.
- B1: chọn ứng viên có tổng dân số trong bán kính lớn nhất, chưa trừ phần đã được mạng hiện hữu bao phủ — phương pháp cơ sở dễ giải thích.
- P: chọn ứng viên có dân số chưa được bao phủ trong bán kính lớn nhất — cách ưu tiên mở rộng bao phủ của đề tài.
- Trong từng tỉnh, B1 và P dùng cùng tập ứng viên hợp lệ của tỉnh đó, dân số phân bổ vào tỉnh, địa giới, tập trạm nền, bán kính và số trạm thêm bằng 1. Trạm nền vẫn giữ toàn quốc. Nếu bằng điểm, dùng thứ tự `candidate_id` tăng dần để tái lập; không đổi tiêu chí sau khi xem kết quả.
- So sánh dân số được bao phủ thêm, tỷ lệ sau bổ sung và phần trùng bao phủ. Lặp tại 1/3/5 km và các tập trạm đã chốt; báo cáo cả trường hợp hai phương pháp chọn giống nhau.
- Vì P được chọn bằng chính chỉ tiêu tăng bao phủ, lợi ích của P không thấp hơn B1 trên cùng tập ứng viên là hệ quả của quy tắc chọn. Kết quả cho thấy tác động của việc xét chồng lấn, không chứng minh thuật toán mới hoặc hiệu quả đầu tư thực tế.

Phép thử B0/B1/P cho 34 tỉnh × 3 bán kính × 3 tập trạm đã được triển khai trong kho và đưa lên Power BI. Bằng chứng bước 6 đối soát đủ 918 dòng phương án với kết quả khảo sát, bước 7 đã kiểm tra bảng nhập và công thức. Xem [rà soát hiện hành ngày 24/11/2026](../09_Validation/RA_SOAT_BUOC_1_DEN_7.md) về phần báo cáo còn cần hoàn thiện. Lưu phương pháp chọn, địa phương, ứng viên được chọn và cấu hình để giải thích được sự khác nhau. Không cộng lợi ích riêng của các phương án thành lợi ích một dự án xây đồng thời nhiều trạm.

## 8. Điều kiện hoàn thành và bàn giao sang bước 2

Nội dung đã được lập trong tài liệu này:

- [x] Vấn đề, người sử dụng và quyết định cần hỗ trợ.
- [x] Mục tiêu và các câu hỏi nghiệp vụ Q1–Q6.
- [x] Chỉ tiêu, đầu ra và quy tắc sử dụng ban đầu.
- [x] Phạm vi dự kiến, giới hạn kết luận và các điểm cần kiểm tra nguồn.

Các quyết định được theo dõi từ bước 1; cập nhật sau bước 2:

| Mã | Quyết định/trạng thái | Tác động |
|---|---|---|
| D1 | Đã chốt cả nước trong bộ nguồn, có lọc tỉnh; Đà Nẵng là ví dụ kiểm chứng sâu | Mở phạm vi bao phủ và thực nghiệm theo tỉnh |
| D2 | Đã chốt bảy nhóm nguồn, có SHA-256, schema và khóa liên kết | Khả năng tích hợp và tái lập |
| D3 | Đã kiểm tra tập chính OPERATIONAL_CLEAN và hai tập so sánh trên toàn quốc | Bao phủ nền và lợi ích ứng viên |
| D4 | Đã phân loại raster mọi ô thiếu, chốt giữ trạng thái chưa xác định và mẫu số dân số có dữ liệu/phân bổ được | Mẫu số và phạm vi công bố tỷ lệ |
| D5 | Đã chốt 2.935 ứng viên; 4 điểm gán lại nhãn, 5 điểm loại khỏi so sánh; có lineage | Tập ứng viên hợp lệ theo từng tỉnh |
| D6 | Đã quét archive, chốt ý nghĩa occupancy, giả định giữ 900 giây, không lấp giờ thiếu | Công thức K2 và Q2 |
| D7 | Đã chốt tổng lớp m_* đơn vị mét, giữ dòng thiếu là NULL, chỉ mô tả bối cảnh | Giới hạn Q4 |
| D8 | Đã ghi nhận tiêu chí giảng viên: tính mới, có ý nghĩa, có baseline; yêu cầu chi tiết về công cụ/sản phẩm còn chưa có | Bổ sung so sánh baseline phương pháp và minh chứng đóng góp ứng dụng |

Bước 1 và bước 2 là căn cứ của thiết kế bước 3. Khi thay đổi yêu cầu hoặc nguồn, đối chiếu lại phần thiết kế bị ảnh hưởng. Xem tiến độ tại mục 5 của [quy trình](../00_Documentation/QUY_TRINH_TRIEN_KHAI.md).

## 9. Vị trí sử dụng trong báo cáo

Đây là tài liệu làm việc chính của bước 1. Khi viết báo cáo tổng hợp, chuyển các mục vấn đề, mục tiêu, người dùng, câu hỏi và phạm vi vào chương mở đầu/phân tích yêu cầu theo mẫu giảng viên. Phần định nghĩa chỉ tiêu có thể dẫn sang chương phân tích và thiết kế. Kết quả khảo sát nguồn thuộc bước 2 và được trình bày riêng.
