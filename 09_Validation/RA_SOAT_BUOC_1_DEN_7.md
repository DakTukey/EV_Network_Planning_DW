# Rà soát toàn bộ bước 1–8

Ngày 24/11/2026. Bản này thay kết luận rà soát trước khi hoàn thiện Power BI và cài SSAS.

## 1. Kết luận hiện hành

Chuỗi yêu cầu → khảo sát nguồn → logical → physical/mapping → database → ETL → phân tích/báo cáo phù hợp bài toán đã chốt. Kho đã chạy với snapshot toàn quốc trong nguồn. Power BI và SSAS có kết quả thực thi, kiểm tra lại trong đợt này vẫn khớp mốc đối chứng.

Đủ cơ sở viết báo cáo và chuẩn bị bảo vệ. Bước 8 còn thiếu báo cáo tổng hợp, slide, bộ ảnh demo SSAS và thử bàn giao môi trường. Các giới hạn về cập nhật nhiều snapshot và xử lý từng dòng lỗi phải trình bày đúng phạm vi triển khai.

Lần rà soát này đọc lại tài liệu, mã ETL, cấu hình SSIS/Power BI/SSAS, bằng chứng nguồn và chạy kiểm tra chỉ đọc trên SQL, SSAS, mô hình Power BI đang mở. Nguồn Parquet, raster, archive và toàn bộ ETL chưa được chạy lại trong đợt này. Bằng chứng nguồn và nạp đầy đủ kế thừa từ các đợt đã ghi ngày.

## 2. Đối chiếu tám bước

| Bước | Kết quả rà soát | Kết luận |
|---|---|---|
| 1. Yêu cầu | Có người dùng dự kiến, Q1–Q6, K1–K9, phạm vi toàn quốc theo nguồn, B0/B1/P theo tỉnh và thêm một trạm. Mục tiêu ưu tiên khảo sát đã rõ. Dân số là đại lượng bao phủ ước tính. | Đủ làm căn cứ thiết kế và viết chương bài toán. Nhu cầu doanh nghiệp là tình huống đồ án, chưa có khảo sát trực tiếp. |
| 2. Khảo sát/chốt nguồn | Bảy nhóm nguồn có từ điển, manifest, quy tắc và hồ sơ QA v2. Có 34 tỉnh theo bộ nguồn, 2.935 ứng viên hợp lệ, 11.523 ô thiếu giữ trạng thái chưa biết, ba tập trạm và ba bán kính. | Đủ trong snapshot đã chốt. Niên đại các lớp cần xuất hiện trong báo cáo. |
| 3. Logical | Sáu fact có grain riêng, dùng chung chiều, bridge ô–xã và phân cấp tỉnh–xã. Dân số phân bổ nhân trọng số một lần. F6 vật lý lưu quan hệ giao, view tra số đo ở F5 theo mapping. | Phù hợp mô hình nhiều fact. Khi trình bày gọi đúng fact constellation với nhánh địa lý tách bảng. |
| 4. Physical/mapping | Có DDL, PK/FK/CHECK, kiểu dữ liệu, staging và mapping. Q4 đã thống nhất tập ô ngoài 3 km có dân số đã biết. Tài liệu có ghi phạm vi ETL cố định và thiết kế mở rộng. | Đủ cho triển khai hiện có. Mục mở rộng cần nhận diện rõ khi trích vào báo cáo. |
| 5. Database/bảng | Kiểm trực tiếp 11 bảng staging, 21 bảng DW, bốn view, 0 FK bị tắt hoặc không tin cậy. | Đã triển khai. EVPlanning_CubeSource bổ sung trên SQL EVPLAN chứa bản sao tổng hợp phục vụ dịch vụ SSAS. |
| 6. ETL | Batch 2 READY, chín run PUBLISHED, sáu fact có dữ liệu. Có package SSIS và log, Python/SQL biến đổi và kiểm tính toán. Đã có bằng chứng chạy lại cùng snapshot. | Đạt phạm vi snapshot cố định. Lỗi dừng lô/pha và ghi trạng thái. RejectRow, nhiều snapshot và thay thế lịch sử còn là phần mở rộng. |
| 7. Phân tích/báo cáo | Power BI chín trang, mười bảng Import, 42 visual có dữ liệu gắn trường. Năm bảng từng ẩn số đo đã sửa. Cube Planning có bốn chiều, ba truy vấn MDX và 35 giá trị đối chiếu đạt. | Có đầu ra thực thi cho Q1–Q6 qua Power BI. SSAS hiện bao phủ phần hiện trạng bao phủ và phương án. |
| 8. Nghiệm thu/bàn giao | Có nhiều bằng chứng kiểm chứng và ví dụ An Giang. Thư mục 10_Report chưa có báo cáo tổng hợp. Chưa có kết quả chạy bàn giao trên máy khác. | Đang thực hiện. Cần hoàn thiện sản phẩm nộp và diễn tập demo. |

Nguồn nội bộ gồm [yêu cầu](../01_Requirements/YEU_CAU_NGHIEP_VU.md), [chốt nguồn](../00_Documentation/CHOT_NGUON_DU_LIEU.md), [logical](../02_Design/MO_HINH_LOGICAL.md), [physical](../02_Design/MO_HINH_PHYSICAL.md), [mapping](../02_Design/SOURCE_TARGET_MAPPING.md), [ETL](../04_ETL/THIET_KE_LUONG_NAP.md), [hướng dẫn Power BI](../08_Dashboard/HUONG_DAN_VA_RA_SOAT_BUOC_7.md), [hướng dẫn SSAS](../07_SSAS/README.md).

## 3. Bằng chứng kiểm thực tế trong đợt này

### SQL

[RA_SOAT_HIEN_HANH_SQL.json](RA_SOAT_HIEN_HANH_SQL.json) ghi batch, run, metadata và số dòng. Tổng trọng số theo ô–phiên bản không có nhóm vượt sai số 0,000001. Cân bằng dân số phân bổ = đã phủ + chưa phủ không có dòng vượt sai số 0,00001. Có 918 dòng phương án trạng thái OK.

| Fact | Số dòng |
|---|---:|
| FactStationSnapshot | 19.017 |
| FactStationHour | 6.633.126 |
| FactCellPopulation | 303.319 |
| FactCellRoad | 2.295.468 |
| FactCellCoverage | 3.557.484 |
| FactCandidateCellGain | 1.498.998 |

F2 chứa ba profile 300/900/1800 giây. Power BI chọn profile 900 giây, có 2.211.042 dòng trạm–ngày–giờ. DimStation có 19.507 định danh, F1 chọn 19.017 trạm theo bộ lọc. DimCandidate giữ 2.940 điểm kể cả năm điểm bị loại, báo cáo so sánh dùng 2.935 điểm hợp lệ.

### SQL → nguồn Cube → SSAS

Đã so đủ 918 dòng ở từng cột của EVPlanning_CubeSource với truy vấn trên kho LocalDB, số sai khác bằng 0. Nguồn này là bản sao tổng hợp có kiểm chứng để dịch vụ SSAS truy cập. Cube hiện sử dụng grain tỉnh × tập trạm × bán kính × phương án, với các chiều Province, Network, Radius, Method.

[RA_SOAT_HIEN_HANH_SSAS.json](RA_SOAT_HIEN_HANH_SSAS.json) ghi cả 35 giá trị từ ba truy vấn chạy lại trực tiếp đều khớp SQL, gồm toàn quốc ở B0/3 km/OPERATIONAL_CLEAN, An Giang B0/B1/P và kết quả P tại ba bán kính. Các phép thử này có phạm vi ba truy vấn đã nêu, chưa kiểm mọi tổ hợp MDX tùy ý.

### SQL và Power BI

[RA_SOAT_HIEN_HANH_POWERBI.json](RA_SOAT_HIEN_HANH_POWERBI.json) ghi kết quả đọc mô hình đang mở. Khớp 19.017 trạm, 18.038.335 quan sát, 918 dòng phương án, 26.415 dòng ứng viên/kịch bản, 3.321 xã, 306 dòng đường và 395.276 dòng ô–xã. Hai grain trạm–ngày–giờ và ô–xã đều duy nhất. Tổng dân số phân bổ ở bảng tâm ô khớp tổng mẫu số.

Mốc toàn quốc với tập trạm hoạt động đã lọc, bán kính 3 km có 101.298.121,427 người có dữ liệu, 82.807.086,560 đã phủ, 18.491.034,867 ngoài bán kính và tỷ lệ 81,745925%.

Mốc An Giang cùng cấu hình có khoảng 7.418,54 km đường trên tập ô ngoài bán kính có dân số đã biết, 3.047 ô thiếu bản ghi đường. B1 tăng 0 người, P tăng khoảng 24.345,34 người, tỷ lệ tăng từ 62,94% lên 63,72%.

Power BI nhập từ kho SQL qua ODBC. SSAS đọc lớp tổng hợp trên EVPLAN. Đây là hai nhánh được đối chiếu cùng số liệu. [Ảnh giao diện và phép thử bộ lọc trước đó](PowerBI_9_trang/) được giữ làm bằng chứng hình ảnh. Đợt hiện tại kiểm dữ liệu và cấu hình, kế thừa kiểm hình ảnh đã thực hiện cùng ngày.

## 4. Các điểm phải trình bày đúng

1. Cube hiện triển khai từ kết quả tổng hợp bao phủ/phương án. Q1, Q2, Q4 được khai thác qua Power BI. Cube chưa có measure group cho toàn bộ sáu fact chi tiết.
2. Dữ liệu nguồn phần lớn đã được tác giả chuẩn hóa. Nhóm đóng góp khảo sát, quy tắc chọn, mô hình kho, biến đổi, kiểm chứng và báo cáo. Tập ứng viên được kế thừa. Các điểm ứng viên cần xác minh khả năng xây trạm ở thực địa.
3. Phương án so sánh thêm một trạm trong tỉnh. P chọn tối đa phần dân số tăng thêm, nên P ≥ B1 theo cùng chỉ tiêu là hệ quả của cách chọn. Đường và hoạt động sạc cung cấp bối cảnh, chưa tham gia điểm xếp hạng P.
4. Phân tích dùng tâm H3, khoảng cách địa lý và dân số phân bổ theo diện tích. Tỷ lệ chỉ tính trên phần có dữ liệu. Đường toàn ô có thể lặp khi chia xã hoặc tỉnh, cần theo quy tắc chống cộng trùng.
5. Dữ liệu trạm là snapshot tháng 7/2026, dân số WorldPop 2025, quan sát hoạt động 13–21/07/2026. Trường Vintage trong danh mục nguồn có nhãn snapshot cho telemetry, niên đại quan sát lấy theo cửa sổ thời gian đã xác minh.
6. ETL kiểm chạy lại trên cùng manifest/mã/quy tắc. Chèn danh mục khi đổi RuleHash, thay thế run lịch sử và ghi RejectRow theo từng dòng chưa được triển khai đầy đủ. Bảng RejectRow có 0 dòng, cơ chế đang dùng dừng lô/pha khi lỗi.
7. Thư viện Python tham chiếu tmp và nhiều đường dẫn gắn máy hiện tại. Bộ bàn giao cần nêu rõ phụ thuộc, cấu hình và chạy thử trên máy nhận.
8. SSAS/MDX đã được nhóm chọn bổ sung và đã thực thi. Yêu cầu chi tiết về số truy vấn, slide, định dạng hoặc Data Mining vẫn cần theo hướng dẫn chính thức của môn khi có.

## 5. Việc tiếp theo ở bước 8

- Viết báo cáo tổng hợp theo các phần bài toán, nguồn, thiết kế, triển khai, kiểm chứng/thực nghiệm. Có thể viết ngay dựa trên đầu ra đã kiểm.
- Chụp ảnh SSAS cho Cube, Process và các kết quả MDX. Dùng ảnh Power BI hiện hành, kèm tỉnh, bán kính, tập trạm và niên đại.
- Chuẩn bị slide và một kịch bản demo hiện trạng → khoảng trống → so B0/B1/P → đổi giả định → giải thích ưu tiên khảo sát.
- Hoàn thiện hướng dẫn môi trường và thử chạy trên máy bàn giao, ghi lại điều kiện và kết quả.
- Kiểm đủ danh sách sản phẩm phải nộp theo giảng viên trước khi chốt.

Chưa có cơ sở chấm phần trăm hoặc cam kết điểm. Với snapshot đã kiểm, đợt rà soát này chưa phát hiện sai khác mới giữa số liệu kho, nguồn Cube, MDX và các chỉ tiêu Power BI đã đối chiếu.