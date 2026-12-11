# Bước 4 · Thiết kế luồng nạp và đối soát

**Phạm vi triển khai thực tế ngày 24/11/2026.** Với snapshot v2, SSIS điều phối Python/SQL, Data Flow kiểm đếm và các bước đối soát. Lỗi trích xuất làm lô FAILED và ghi thông báo ở LoadStep. Hai quan sát cùng khóa nhưng khác số xe làm pha biến đổi dừng. RejectRow là bảng đã tạo trong thiết kế. Việc ghi riêng từng dòng lỗi và công bố thay thế nhiều phiên bản là phần mở rộng. Việc chạy lại đã kiểm với cùng manifest, mã và cấu hình. Bảng tác vụ và phần phục hồi bên dưới mô tả thiết kế mục tiêu.
Đặc tả cho package SSIS ở bước 6. Hai connection manager dùng EVPlanning_Staging và EVPlanning_DW trên cùng instance. Tham số dự án gồm thư mục nguồn, manifest, cấu hình v2, đường dẫn Python và chuỗi kết nối Windows. Mật khẩu nếu có đặt trong cấu hình triển khai. Đơn vị chạy là một batch trích xuất; mỗi kịch bản bao phủ có một AnalysisRun.

```mermaid
flowchart TD
  A[Kiểm manifest và mở batch] --> B[Python đọc Parquet và archive theo lô]
  B --> C[Bulk load staging và ghi lỗi]
  C --> D[QA nguồn và khóa phiên bản]
  D --> E[Nạp chiều và bridge]
  E --> F[F1 trạm và F2 hoạt động]
  E --> G[F3 dân số và F4 đường]
  F --> H[F5 bao phủ theo lần chạy]
  G --> H
  H --> I[F6 giao ứng viên với ô và xã]
  I --> J[Đối soát rồi công bố V1 và V2]
```

| Tác vụ theo thứ tự | Công cụ và đầu ra | Điểm kiểm soát |
|---|---|---|
| 1. Mở batch | Execute SQL tạo LoadBatch LOADING. Script Task/Execute Process gọi Python SHA-256. Ghi SourceFile theo partition hoặc thành viên archive, tên thành viên rỗng cho file thường. | Manifest phải khớp bản chốt. Đổi nội dung tạo phiên bản mới sau khi cập nhật quyết định nguồn. |
| 2. Tiếp nhận | Python đọc từng row group Parquet và stream CSV trong tar.zst. SqlBulkCopy hoặc ODBC theo lô có FileId, RowNumber. WKB truyền dạng bytes, quality_flags dạng JSON UTF-8. | Đếm dòng đọc, ghi và lỗi theo file. Lỗi định dạng ghi RejectRow. Mã không nối được, xung đột khóa và giá trị âm được thống kê riêng trong QA. |
| 3. Chốt batch | Đối chiếu số dòng, khóa, mã xã, tọa độ, trọng số, trạng thái ứng viên; cập nhật LoadStep và LoadBatch READY. | Cân bằng đầu vào = dòng staging thành công + lỗi đọc. Các loại trừ nghiệp vụ sau staging phải có số đếm riêng. Lỗi phá grain hoặc sai hash dừng trước DW. |
| 4. Nạp dữ liệu nền | Execute SQL tra/nạp danh mục và F1–F4 theo mapping; Python xử lý hình học, H3, khoảng giữ mẫu. | Kiểm bản nguồn liên quan và FK. Dùng một transaction cho một phiên bản/đơn vị công bố đầy đủ, bật XACT_ABORT. F2 theo profile, sắp mẫu toàn trạm dù đọc nhiều lô. |
| 5. Tạo kịch bản | Với mỗi ScenarioKey tạo AnalysisRun BUILDING. Python tính khoảng cách, SQL nhân trọng số, chèn F5 rồi F6. | F5 phủ cả ô có bridge thiếu pop. F6 chỉ gồm điểm hợp lệ, cùng tỉnh, đúng bán kính; FK ghép buộc F6 tham chiếu đúng dòng F5. |
| 6. Nghiệm thu và công bố | SSIS gọi đối soát, cập nhật trạng thái trong transaction; lớp báo cáo đọc lần PUBLISHED. | Ghi số dòng, sai lệch, thời điểm và mã lỗi vào LoadStep; ghi FinishedUtc cho batch/run khi kết thúc. |

## Chạy lại và phục hồi
- Nếu việc đọc file bị ngắt, đánh FAILED và tạo batch mới. File nguồn và định vị dòng cho phép truy ngược, các batch cũ vẫn tra được. Lỗi sau khi staging đã READY cho phép dùng lại batch đó. Không cắt bớt dữ liệu rồi đánh READY.
- Khi nạp dữ liệu nền, khóa theo phiên bản bằng sp_getapplock với chủ sở hữu transaction, tra khóa tự nhiên trước khi thêm. Cùng grain và cùng giá trị thì tái sử dụng; cùng grain mà khác dữ liệu thì rollback và báo lỗi phiên bản. Số dòng/giá trị ngoài tập đã duyệt chặn công bố. Ghi nhật ký lỗi sau rollback bằng transaction riêng.
- Với kịch bản, ghi dữ liệu mới dưới RunKey riêng. Nếu thất bại, đánh FAILED, giữ kết quả cũ. Để kiểm chính các view chỉ đọc PUBLISHED, dùng transaction ngắn và khóa theo (SetKey,ScenarioKey,RuleHash): đánh SUPERSEDED bản cũ, PUBLISHED bản mới, chạy kiểm cuối V1/V2 trên cùng kết nối rồi COMMIT. Lỗi thì ROLLBACK và đánh FAILED run mới sau rollback. Các đối soát lớn trên F5/F6 chạy trước transaction này. Tránh đọc bẩn ở lớp BI. Khi xem Q6 chỉ mở đủ bộ chín kịch bản đạt cùng SetKey/RuleHash, tránh trộn phiên bản.
- B1/P chỉ dùng dân số đủ dữ liệu trong tỉnh. Các dashboard chọn đúng profile/cấu hình. Báo cáo trực tiếp Q1/Q2 chọn các phiên bản đã nạp hoàn chỉnh ở tác vụ 4.

## Điều kiện nghiệm thu bước 6 cho snapshot đã chốt
| Nhóm | Đối chứng bắt buộc |
|---|---|
| Địa giới và bridge | 34 tỉnh, 3.321 xã, 395.276 cặp ô–xã. Duy nhất theo grain, tổng w mỗi ô lệch 1 dưới 1e-9. Giữ xã không có bridge ở danh mục. |
| Hạ tầng và hoạt động | 19.017 dòng F1; ba tập lần lượt 15.739 / 18.853 / 15.854 trạm. F2 của profile chính có 18.818 trạm, SUM(SampleCount)=18.038.335. So hai tổng xe-giây, giây-trạm và tỷ số với telemetry_gap_cap_sensitivity.json theo từng cap; 199 trạm thiếu file không sinh dòng giờ. |
| Dân số và đường | F3 có 303.319 ô. 303.085 ô nối được, 234 ngoài bridge; 11.523 ô bridge thiếu pop. F4 có 255.052 × 9 dòng; đối chiếu tổng mét từng nhóm với tổng cột nguồn. Giữ đường thiếu khác 0. |
| F5 | 395.276 dòng mỗi run. Tổng dân số phân bổ khoảng 101.298.121,42681645. So từng dòng tỉnh với coverage_by_province.csv, đủ 306 dòng cho chín run. Tổng tử và mẫu tỉnh khớp quốc gia; bao phủ nền không giảm khi tăng bán kính trên cùng tập trạm. |
| F6 và phương pháp | 2.935 điểm hợp lệ; 4 đổi nhãn, 5 loại. Đối soát từng khóa và ba số đo V1 với 26.415 dòng candidate_gains.csv, từng phương pháp và điểm chọn với 918 dòng baseline_method_comparison.csv. Sai lệch tổng dân số < 1e-5 người, tỷ lệ < 1e-9; khóa/tập ứng viên khớp tuyệt đối. K7 + K8 = tổng dân số quanh ứng viên trong phạm vi đo được. |
| Chạy lại | Nạp lại cùng batch/config: số dòng theo grain và kết quả công bố giữ nguyên. Giả lập lỗi sau F5: run mới không xuất hiện trong báo cáo và bản công bố trước vẫn truy cập được. |

Đối chứng nằm trong [kết quả toàn quốc v2](../03_Profile/results/step2_v2/national_validation.json) và [độ nhạy telemetry](../03_Profile/results/step2/telemetry_gap_cap_sensitivity.json). Giai đoạn chạy thử bắt đầu bằng một lát nhỏ có ô giao biên, ô thiếu và ứng viên có lợi ích bằng 0. Nạp đầy đủ và đối soát toàn quốc trước demo.

## Kế hoạch thực hiện bước 6

Ngày 23/11/2026. [Biên bản bước 5](../09_Validation/BIEN_BAN_BUOC_5.md) xác nhận hai database và hai kết nối SSIS đã sẵn sàng. Các mốc sau là kế hoạch xây dựng. Package sẽ nằm trong `06_SSIS/`, mã đọc nguồn và xử lý không gian trong `04_ETL/`, SQL nạp và kiểm tra trong `05_SQL/`, bằng chứng chạy trong `09_Validation/`.

| Mốc | Việc thực hiện và đầu ra | Cách xác nhận |
|---|---|---|
| 1. Dựng project và thử nguồn dân số | Trong Visual Studio kiểm tra mẫu Integration Services Project và phiên bản runtime đích. Tạo project, một package điều phối, hai ADO.NET Connection Manager. Khai báo tham số thư mục nguồn, Python, manifest và cấu hình. Trên Control Flow nối Execute SQL Task mở batch thử → Execute Process Task gọi Python đọc Parquet theo lô vào `EVPlanning_Staging.dbo.Population` → Execute SQL Task đối chiếu. | Chạy từ Visual Studio dưới tài khoản sở hữu LocalDB. Đọc thử các mã H3 và giá trị pop ở cả tệp và staging, khớp số dòng nhận/lỗi. Dùng batch thử riêng với trạng thái, định danh và phạm vi rõ ràng; chỉ chốt READY cho batch chính sau khi đủ bảy nguồn. |
| 2. Tiếp nhận đủ bảy nguồn | Hoàn thiện bộ đọc cho 65 phân vùng trạm, archive quan sát và năm nguồn Parquet còn lại. Ghi FileId/RowNumber, nhật ký và lỗi từng tệp. Tra [mapping từng cột](../02_Design/SOURCE_TARGET_MAPPING.md). | Khớp manifest, khóa, số dòng và quy tắc thiếu. Tách 18.630.532 quan sát đầu vào với 18.038.335 mẫu thuộc tập phân tích. |
| 3. Nạp chiều và bốn fact nền | Ghim phiên bản nguồn. Nạp danh mục tỉnh/xã, trạm, ô H3, thời gian, ứng viên, kịch bản và bảng trọng số trước các fact phụ thuộc. Nạp snapshot trạm, tổng hợp trạm–giờ theo UTC+7, nạp dân số ô và chuyển chín cột đường thành chín dòng theo loại. | Kiểm 34 tỉnh, 3.321 xã, 395.276 cặp ô–xã, 19.017 trạm hạ tầng và 303.319 ô dân số. Đối chiếu riêng số mẫu, xe-giây và giây quan sát theo profile. |
| 4. Tính hiện trạng và thử vị trí mới | Với mỗi kịch bản, tạo AnalysisRun. Tính bao phủ của mạng nền toàn quốc theo khoảng cách tâm ô. Phân bổ dân số theo trọng số ô–xã rồi ghi FactCellCoverage. Ghi các phần ô–xã trong bán kính từng ứng viên và thuộc tỉnh của điểm đó vào FactCandidateCellGain. | Thử một lát có ô giao biên, thiếu dân số, ứng viên lợi ích 0; dùng phiên bản thử tách biệt. Chạy đủ ba tập trạm × ba bán kính trên toàn quốc. |
| 5. Đối soát và bàn giao | Dùng SQL so từng khóa và số đo của các view với CSV đối chứng bước 2. Thử nạp lại và giả lập lỗi giữa lúc tính. Công bố theo transaction đã đặc tả. | Đạt các điều kiện nghiệm thu ở mục trên, gồm 306 dòng bao phủ tỉnh, 26.415 dòng ứng viên và 918 dòng so phương pháp. Lưu cấu hình chạy, kết quả, sai lệch và bằng chứng phục hồi trước khi bàn giao bước 7. |

Control Flow điều phối thứ tự, nhánh thành công và nhánh lỗi. Những phép biến đổi theo dòng có thể đặt trong một Data Flow Task, ví dụ Unpivot cho chín cột đường. Nếu dùng cách này, giữ nguyên khóa phiên bản, giao dịch và cơ chế chạy lại của phần nạp fact. Các khối SQL và Python cũng thực hiện Transform như đã nêu trong mapping. Bộ CSV bước 2 dùng để so kết quả do package tính từ bảy nguồn.
