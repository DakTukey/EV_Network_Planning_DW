# Kiểm tra nguồn cho bài toán bao phủ và phát triển mạng lưới

Hồ sơ này ghi lần kiểm tra khả thi ban đầu. Quyết định hiện hành và các kiểm tra bổ sung nằm trong [CHOT_NGUON_DU_LIEU.md](CHOT_NGUON_DU_LIEU.md): đã chọn Đà Nẵng; kiểm tra raster cho 413 ô thiếu, chốt cách công bố trên dân số có dữ liệu, quét lại telemetry và thử ba tập trạm. Các mục “cần chốt” trong nội dung lịch sử dưới đây được đọc cùng hồ sơ mới.

Ngày kiểm tra: 16/11/2026 (Asia/Saigon).

## Kết luận

**Đủ dữ liệu để triển khai bản đầu phân tích bao phủ dân cư theo khoảng cách địa lý và so sánh lợi ích bổ sung từng trạm trong tập ứng viên.** Cần hoàn thiện xử lý phạm vi dân số, bộ lọc trạm và nguồn gốc ứng viên trước khi công bố kết quả cuối cùng. Dữ liệu đường theo ô chỉ hỗ trợ bối cảnh tiếp cận; chưa chứng minh thời gian lái xe hoặc khả năng đi vào vị trí. Bộ này không đủ để suy nhu cầu EV, doanh thu, mức sinh lời hoặc khả năng đấu nối điện.

Hướng nghiệp vụ mới nhất của người dùng giữ phân tích hạ tầng và hoạt động theo địa phương/ngày/giờ làm nền tảng, bổ sung bao phủ và phương án. Lần kiểm tra này tập trung vào tính khả thi của phần bổ sung. Telemetry được đối chiếu qua hồ sơ kiểm tra sẵn có, chưa quét lại toàn bộ trong lần chạy này.

## Bằng chứng và khả năng chạy lại

- Nguồn local: [vgreen-charging-siting-data](../../vgreen-charging-siting-data).
- Repository nguồn: https://huggingface.co/datasets/Wanderer210w/vgreen-charging-siting-data
- Mã kiểm tra: [check_source_sufficiency.py](../03_Profile/check_source_sufficiency.py).
- Kết quả tính trực tiếp: [sufficiency_checks.json](../03_Profile/results/sufficiency_checks.json).
- Schema và NULL từng cột: [table_profiles.json](../03_Profile/results/table_profiles.json).
- SHA-256 các tệp Parquet thực đọc: [source_manifest.json](../03_Profile/results/source_manifest.json).
- Thống kê 34 tỉnh/thành: [province_readiness.csv](../03_Profile/results/province_readiness.csv).
- Phép thử ứng viên: [pilot_candidate_comparison.csv](../03_Profile/results/pilot_candidate_comparison.csv).

Script đọc toàn bộ 8 bảng logic, gồm cả 65 phân vùng trạm; không chỉ đọc sample. Không thay đổi nguồn hoặc database. Các phép kiểm tra mới gồm khóa, trường dữ liệu, mã H3/tọa độ, liên kết, trọng số, hình học và phép thử khoảng cách. Các cờ chất lượng sẵn có vẫn là đánh giá của tác giả nguồn; không tương đương khảo sát thực địa.

Python 3.12 đã tìm thấy qua Windows registry và chạy được ngoài sandbox; tái sử dụng thư viện tại `tmp/hf_audit_libs`. Ghi chú chưa đọc được Parquet trong hồ sơ khởi động là trạng thái cũ. Khi bàn giao cần đóng gói môi trường thay cho phụ thuộc thư mục tmp.

## Dữ liệu lõi thực đọc

| Nhóm | Kết quả | Khả năng sử dụng |
|---|---|---|
| Trạm canonical | 19.507 dòng, không trùng station_id | Có định danh, tọa độ, loại xe, quyền truy cập, trạng thái và cờ chất lượng để lọc nền |
| Trạm ô tô sau bộ lọc supply và tọa độ số hợp lệ | 19.017 dòng; 15.854 OPERATIONAL, 3.163 MAINTENANCE | Hiện diện tại 34 tỉnh; mã hành chính nối được, H3 khớp tọa độ |
| WorldPop 2025 H3 | 303.319 ô, không trùng H3, không NULL/âm/vô hạn dân số, H3 r8 hợp lệ | Dân số ước tính dùng để tính bao phủ; phải xử lý khác biệt phạm vi |
| Địa giới | 3.321 dòng, 34 tỉnh, mã xã duy nhất, hình học không rỗng và hợp lệ | Có mã và ranh giới để chọn AOI, phân tích địa phương |
| Ô–xã | 395.276 cặp, không trùng cặp, không mồ côi mã xã | Tổng w theo ô sai lệch tối đa 2,22e-16 so với 1 |
| Đường H3 | 255.052 ô, không trùng H3; độ dài theo lớp đường không âm | Bối cảnh đường; không có cấu trúc mạng định tuyến trong bảng này |
| Ứng viên | 16.686 dòng, ID duy nhất | Phải phân loại trước khi dùng làm phương án bổ sung |

## Các việc phải xử lý

### 1. Không coi 16.686 điểm đều là vị trí mới

- 12.827 điểm `is_existing=True` gắn với mạng hiện hữu.
- 3.859 điểm `is_existing=False` là ứng viên mới.
- Trong ứng viên mới: 919 `gapfill_synthetic` là điểm do thuật toán tạo; 2.940 điểm còn lại có loại neo theo tiện ích (cây xăng, bãi đỗ, thương mại, chung cư...).
- 3.859 điểm mới có tọa độ/H3 hợp lệ và khớp nhau, có mã tỉnh thuộc địa giới, nằm trong lưới demand của nguồn.
- Toàn bộ điểm mới được lớp nguồn đánh dấu `buildable=True`, `access_tier=DIRECT`. Điều này chỉ kiểm tra sự nhất quán với sàng lọc sẵn có; không xác nhận quyền dùng đất, đường vào hay khả năng cấp điện.

Bản đầu nên báo cáo riêng điểm tổng hợp và điểm có nguồn tiện ích. Không dùng điểm hiện hữu như một trạm mới; nếu muốn nghiên cứu tăng công suất tại trạm cũ, cần bài toán và dữ liệu riêng. Kết luận xếp hạng chỉ áp dụng trong tập ứng viên đã xét.

### 2. Các lớp dân số và hành chính có phạm vi khác nhau

- Tổng WorldPop 2025 độc lập: 101.300.081,001 người ước tính.
- 234 ô không có bridge, tương ứng 1.959,574 người ước tính.
- Trong đó 23 ô nằm ngoài lưới demand của nguồn, tương ứng 109,627 người. Phần còn lại không có phân bổ hành chính vẫn phải được giữ trong nhóm chưa xác định hoặc báo ngoài phạm vi.
- Tổng dân số phân bổ được theo bridge: 101.298.121,427.
- Có 11.523 ô của bridge không có bản ghi trong file WorldPop 2025; chưa kết luận là dân số bằng 0. Cần kiểm tra quy tắc sinh lưới hoặc raster (0 so với NoData) trước khi quy đổi.
- `Đặc khu Hoàng Sa` có trong địa giới nhưng không có bridge; không tuyên bố mọi đơn vị hành chính đều có dân số và độ bao phủ đã tính.
- Dân số trên các ô chung giữa WorldPop 2025 và cột `pop_2025` của demand khớp tuyệt đối trong lần kiểm tra.

Dùng w để phân bổ dân số cho các địa phương; giải thích đây là phân bổ theo diện tích có chuẩn hóa của nguồn. Không tự dùng area_frac hoặc nhãn xã lớn nhất thay cho w. Phạm vi quốc gia, AOI và phần chưa ánh xạ cần thể hiện riêng để đối soát.

### 3. Bộ trạm nền cần công bố rõ

Trong 19.017 trạm ô tô đủ bộ lọc supply, 164 có cờ `DUP_COORD_SUSPECT`. Phép thử chọn nền chặt hơn: PUBLIC, is_primary, coord_resolved, is_operational, CAR, tọa độ hợp lệ, op_status=OPERATIONAL và không có cờ này, còn 15.739 trạm trên cả nước. Đây là lựa chọn thử nghiệm, cần so sánh độ nhạy với nền hạ tầng có MAINTENANCE; không tự coi cờ là bằng chứng đã xác minh ngoài thực địa.

Giữ các trạm ngoài AOI có thể phục vụ dân cư bên trong. Mã partition province_code không đồng nhất địa giới 34 tỉnh; sử dụng nhãn admin_l1_code/commune_code đã kiểm tra và đối chiếu không gian khi cần.

### 4. Đường mới đủ cho bối cảnh tiếp cận

Bảng roads có các cột m_MOTORWAY, m_TRUNK, m_PRIMARY... và bridge_m. Không có sẵn road_len_m/road_access_m; các tổng đó nằm ở bảng dẫn xuất khác. Định nghĩa tổng nhóm đường phải được công bố, tránh cộng thêm lane_m hoặc bridge_m làm trùng độ dài.

236.447 ô dân số có bản ghi đường; phần dân số ở ô không có bản ghi đường khoảng 1.413.267 người. Không có dòng đường không chứng minh không có đường thực tế. Không dùng điều kiện này để tự xóa dân số khỏi mẫu số bao phủ.

## Phép thử khả thi tại Đà Nẵng

Chọn mã 48 theo địa giới trong nguồn để kiểm tra kỹ thuật, chưa chốt địa phương chính thức. Có 519 trạm ô tô thuộc supply trong địa phương; 442 trạm thuộc nền chặt hơn; 106 ứng viên mới, gồm 91 điểm không phải gapfill_synthetic và 15 điểm tổng hợp.

Phép thử sử dụng tâm ô H3, khoảng cách đường tròn lớn trên mặt cầu, dân số 2025 phân bổ bằng w và toàn bộ 15.739 trạm nền trên cả nước. Không cắt trạm theo tỉnh nên tránh khoảng trống giả tại biên tỉnh. Dân số tính được từ 8.220 ô có bản ghi là 2.789.980,606; còn 413 ô bridge thuộc AOI không có dòng dân số 2025. Tỷ lệ dưới đây chỉ áp dụng phần dân số đã nối được, chưa phải kết quả bao phủ cuối cùng.

| Bán kính giả định | Tỷ lệ dân số được bao phủ trong phép thử |
|---|---:|
| 1 km | 61,66% |
| 3 km | 88,10% |
| 5 km | 93,96% |

Đã tính toàn bộ 91 ứng viên mới không phải gapfill_synthetic của AOI theo nhãn tỉnh nguồn, cho 273 dòng kết quả ở ba bán kính:

| Bán kính | Số ứng viên có lợi ích > 0 | Dân số tăng thêm lớn nhất trong tập thử |
|---|---:|---:|
| 1 km | 74/91 | 16.333,286 |
| 3 km | 29/91 | 7.684,752 |
| 5 km | 21/91 | 6.771,526 |

Tại 3 km, cand-vietnam-09148 (fuel) có lợi ích tăng thêm khoảng 7.685 người ước tính; cand-vietnam-09147 (apartment) khoảng 7.380. Có 62 ứng viên lợi ích bằng 0 theo cấu hình này. Đây là kết quả tính trực tiếp trên nguồn, cho thấy có thể so sánh phương án; chưa phải xác nhận địa điểm đầu tư. Lợi ích tăng thêm không nhất thiết tăng theo bán kính vì bao phủ nền cũng mở rộng.

CSV kết quả ghi từng ứng viên ở ba bán kính. Các tỷ lệ không có ý nghĩa về mức đáp ứng công suất, khách hàng EV hoặc lợi nhuận. Các mẫu số chỉ gồm dân số nối được như đã nêu; phải giải quyết các ô chưa có bản ghi dân số trước khi công bố số cuối cùng.

Đã kiểm tra: tăng bán kính không giảm bao phủ nền; lợi ích ứng viên không vượt dân số chưa được bao phủ; tăng thêm + chồng lấn khớp dân số trong phạm vi ứng viên. Đây là kiểm tra nội bộ phép tính; chưa phải kiểm chứng thực địa hay đo sai số tâm ô.

## Phần hoạt động và dữ liệu còn thiếu cho các kết luận rộng hơn

Hồ sơ [verified_metrics.json](../../BaoCao/HuggingFace_Audit/verified_metrics.json) từ lần kiểm tra trước ghi 18.630.532 quan sát, 19.218 trạm, cửa sổ từ 13/07 đến 21/07/2026; có thể tiếp tục làm nền phân tích ngày/giờ. Không quét lại toàn bộ telemetry trong lần này. Chuỗi ngắn không đủ chứng minh nhu cầu dài hạn và không thay cho lịch sử nhiều snapshot hạ tầng.

Để phân tích thời gian lái xe, cần xử lý mạng đường có kết nối và quy tắc đi lại; raw OSM PBF đang có có thể là đầu vào để nghiên cứu tiếp, nhưng chưa được kiểm chứng định tuyến. Để quyết định đầu tư, còn cần nhu cầu EV, quyền sử dụng mặt bằng, năng lực đấu nối và chi phí thực tế. Các nhãn capex_class hay khoảng cách tới trạm điện trong nguồn không thay thế các dữ liệu đó.

## Quyết định triển khai

Tiếp tục dùng bộ nguồn. Chốt bản đầu là bao phủ theo khoảng cách địa lý và so sánh từng trạm bổ sung, kế thừa nền hạ tầng/hoạt động. Trước khi xuất kết quả chính thức: giải thích ô dân số thiếu, chốt baseline, phân loại ứng viên, ghi đúng phạm vi/niên đại và xác minh một số trường hợp trên bản đồ. Không cần đổi toàn bộ nguồn để bắt đầu thiết kế kho và ETL.
