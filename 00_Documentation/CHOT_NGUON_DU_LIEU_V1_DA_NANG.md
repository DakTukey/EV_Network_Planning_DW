# Bước 2 — Khảo sát và chốt nguồn dữ liệu

**Lưu ý phạm vi:** hồ sơ này là quyết định v1 đã kiểm tra cho Đà Nẵng. Người dùng đã chốt [phạm vi toàn quốc](PHAM_VI_TOAN_QUOC.md); cần bổ sung kiểm tra và hồ sơ v2. Không diễn giải trạng thái hoàn thành v1 dưới đây là đã hoàn thiện nguồn cho toàn quốc.

Ngày chốt: 16/11/2026. Phiên bản quyết định: `source_decisions_v1`.

Đề tài: **Xây dựng kho dữ liệu hỗ trợ phân tích độ bao phủ và định hướng phát triển mạng lưới trạm sạc xe điện.**

Tài liệu này chốt phạm vi và quy tắc dùng dữ liệu cho bản đầu. Các quyết định D1–D7 đủ để chuyển sang thiết kế kho; giới hạn nguồn được đưa vào phạm vi công bố và yêu cầu kiểm thử. D8 đã có tiêu chí giảng viên do người dùng cung cấp: tính mới, ý nghĩa và baseline; chi tiết được bổ sung ở mục 7.1 tài liệu yêu cầu nghiệp vụ. Các yêu cầu công cụ/sản phẩm khác chưa được xác nhận.

## 1. Quyết định tổng thể

- Tiếp tục dùng bản local của bộ `Wanderer210w/vgreen-charging-siting-data` trên Hugging Face. Không cần tải lại toàn bộ hoặc đổi nguồn để triển khai bản đầu.
- Phần nền: hạ tầng và hoạt động sạc ô tô công cộng tại các địa phương có trong bộ dữ liệu Việt Nam. Phạm vi này không chứng minh bộ nguồn chứa mọi trạm của mọi nhà vận hành.
- Phần bao phủ: chọn **Thành phố Đà Nẵng, mã hành chính 48**, theo địa giới VNSDI trong bộ nguồn, hiệu lực ghi `16/6/2025`, xuất bản ghi `13/07/2025`. Địa bàn có 94 đơn vị cấp xã trong nguồn; không chọn riêng phân vùng tên DNA vì phiên bản địa giới này còn gồm các khu vực mang mã nguồn QNA.
- Chỉ tiêu bao phủ được tính trên **dân số WorldPop 2025 có bản ghi và phân bổ được vào Đà Nẵng**. Ô chưa xác định và địa phương không có bridge được hiển thị riêng. Không gọi kết quả này là tỷ lệ bao phủ đầy đủ toàn bộ dân số Đà Nẵng.
- So sánh từng ứng viên thêm một trạm tại bán kính 1, 3, 5 km. Khoảng cách đường tròn lớn trên mặt cầu từ tâm ô H3 r8, bán kính Trái Đất 6371,0088 km. Các bán kính là giả định phân tích.

Chọn Đà Nẵng vì nguồn đã có đủ trạm, địa giới, dân số và ứng viên để kiểm thử; có cả ứng viên tăng bao phủ và ứng viên lợi ích bằng 0 nên phân biệt được phương án. Quyết định này phục vụ phạm vi đồ án, không khẳng định đây là địa phương có nhu cầu đầu tư cao nhất.

## 2. Xuất xứ, niên đại và phiên bản

Nguồn tổng hợp: [Hugging Face — Wanderer210w/vgreen-charging-siting-data](https://huggingface.co/datasets/Wanderer210w/vgreen-charging-siting-data). Nội dung khảo sát là bản local tại `../vgreen-charging-siting-data` tính từ thư mục chính của dự án; không mặc định repository trực tuyến luôn giữ nguyên bản này.

README nguồn ghi snapshot `2026-07-31`; manifest ghi `snapshot_id=2026-07-20`, `frozen_at=2026-07-31T12:29:41.240482+07:00`. Lưu cả mã snapshot và thời điểm đóng băng, không coi chúng là một ngày quan sát chung của mọi lớp.

| Thành phần | Nguồn gốc theo hồ sơ đi kèm | Niên đại/cách sử dụng |
|---|---|---|
| Trạm và occupancy | evcs.vn; canonical đối chiếu VinFast locator | Một bộ hạ tầng đóng băng tháng 7/2026; trạng thái không phải dữ liệu thời gian thực hiện nay |
| Telemetry | evcs.vn, archive theo từng mã trạm | Quan sát 13/07/2026 20:51:56.935 đến 21/07/2026 00:32:01.302, UTC+7 |
| Dân số | WorldPop 2025 CN 100m R2024B v1, được tác giả tổng hợp lên H3 r8 | Chọn năm 2025; không cộng với 2020 hoặc các lớp dân số sửa/di chuyển theo đường |
| Địa giới | VNSDI `34DVHC/MapServer/2` | Phiên bản nêu ở mục 1; nguồn ghi lấy về 29/07/2026 |
| Đường | OpenStreetMap/Geofabrik | Manifest ghi replication `2026-07-20T20:21:16Z`; đường đã tổng hợp theo H3 |
| Ứng viên | Sản phẩm dẫn xuất của tác giả bộ tổng hợp | QA ghi xây tập ứng viên theo cấu hình R=3 km; có phụ thuộc dữ liệu dân số/đất/POI của tác giả |

Độ bao phủ là kết quả của kịch bản kết hợp các niên đại trên. Không suy tăng trưởng hạ tầng nhiều năm từ một snapshot, không suy nhu cầu dài hạn từ cửa sổ telemetry ngắn.

**Thông tin sử dụng nguồn:** README tổng hợp ghi `license: unknown`. Manifest tác giả ghi WorldPop CC-BY 4.0, OSM ODbL 1.0, EVCS/VinFast proprietary; mô tả VNSDI là bản đồ công khai. Đây là thông tin do tác giả đóng gói, chưa phải xác nhận quyền tái phân phối toàn bộ bộ dữ liệu. Bản đầu dùng nguồn đã có để học tập/nghiên cứu và dẫn xuất xứ trong báo cáo; hồ sơ bàn giao ưu tiên mã, quyết định, kết quả tổng hợp và hướng dẫn lấy nguồn. Nếu cần công bố lại dữ liệu gốc, phải xác minh điều kiện tương ứng trước.

## 3. D2 — Chọn tệp, phiên bản và khóa

| Nguồn chính | Đường dẫn trong bộ dữ liệu | Cách dùng |
|---|---|---|
| Trạm | `interim/canonical/stations/` | Đọc toàn bộ 65 phân vùng rồi áp dụng bộ lọc; không chỉ tải một phân vùng tên tỉnh |
| Hoạt động | `interim/evcs_timeseries.tar.zst` | Đọc archive; mã trạm lấy từ tên CSV |
| Dân số | `interim/worldpop/worldpop_pop_2025_h3.parquet` | Dân số chính cho bao phủ |
| Địa giới | `interim/vnsdi/communes.parquet` | Địa phương và polygon |
| Phân bổ | `interim/admin/cell_commune.parquet` | Phân bổ dân số theo trọng số `w` |
| Đường | `interim/osm/osm_roads_h3.parquet` | Bối cảnh giao thông |
| Ứng viên | `processed/candidate_sites.parquet` | Lọc tập ứng viên trong địa bàn và tính lại lợi ích |

Giữ README, manifest, raster WorldPop 2025, QA ứng viên và báo cáo địa giới để truy vết/kiểm tra. Các lớp `clean_supply`, `covered0`, `demand_h3`, `buildable_h3` đã được dùng làm đối chứng trong khảo sát; không phải nguồn dân số hoặc kết quả bao phủ cuối cùng của dự án. Connector chi tiết, dân số 2020, điện giá/chi phí, land-use raster và POI tổng hợp không nằm trong luồng nạp chính bản đầu.

Từng tệp có dung lượng và SHA-256 trong [selected_source_manifest.json](../03_Profile/results/step2/selected_source_manifest.json). Sáu nhóm Parquet chính đã được đối chiếu hash với lần kiểm tra đầy đủ trước; nội dung không đổi. Hash định danh bản local và phát hiện thay đổi, không tự chứng minh tính đúng thực địa.

Ý nghĩa cột, khóa và quan hệ nằm trong [TU_DIEN_NGUON_VA_LIEN_KET.md](TU_DIEN_NGUON_VA_LIEN_KET.md). Chi tiết mọi cột và số NULL nằm trong [source_columns.csv](../03_Profile/results/step2/source_columns.csv).

## 4. D3 — Tập trạm dùng cho phần nền và bao phủ

Chọn tập hạ tầng/hoạt động nền bằng các điều kiện đồng thời: `is_operational=True`, `access=PUBLIC`, `is_primary=True`, `coord_resolved=True`, `vehicle_class=CAR`, tọa độ hữu hạn và đúng miền giá trị. Kết quả **19.017 trạm**, so với **19.181** của bộ lọc nguồn cung cũ. Chênh lệch 164 là các bản ghi UNKNOWN/UNVERIFIED về loại xe; không được dùng số đối soát cũ cho bộ lọc mới.

| Tập | Điều kiện bổ sung trên tập nền | Trạm cả nước | Trạm mang mã Đà Nẵng | Vai trò |
|---|---|---:|---:|---|
| `OPERATIONAL_CLEAN` | `op_status=OPERATIONAL`, không có `DUP_COORD_SUSPECT` | 15.739 | 442 | Kịch bản chính |
| `INSTALLED_CLEAN` | `op_status` thuộc OPERATIONAL/MAINTENANCE, không có cờ trên | 18.853 | 519 | So sánh ảnh hưởng của trạm bảo trì |
| `OPERATIONAL_WITH_SUSPECT` | `op_status=OPERATIONAL`, giữ cờ tọa độ nghi vấn | 15.854 | 442 | Kiểm tra độ nhạy theo cờ chất lượng |

Tập chính phản ánh trạng thái ghi trong snapshot. Cờ nghi vấn là quy tắc sàng lọc, không kết luận trạm không tồn tại. Cờ `is_operational` của nguồn không đủ để phân biệt OPERATIONAL và MAINTENANCE.

Dùng trạm hợp lệ trên cả nước để tìm trạm gần nhất cho ô dân số của địa bàn, tránh cắt sai tại biên tỉnh. Phần dân số trong mẫu số vẫn chỉ thuộc Đà Nẵng. Đã kiểm tra 519 trạm ô tô mang mã 48 đều nằm trong polygon hợp nhất của địa bàn.

Bằng chứng từng dòng: [station_selection.csv](../03_Profile/results/step2/station_selection.csv), [station_aoi_geometry_check.csv](../03_Profile/results/step2/station_aoi_geometry_check.csv). Khi xây ETL, giữ cờ và lý do loại; không xóa nguồn.

## 5. D4 — Dân số thiếu, phân bổ và mẫu số

Kết quả đối chiếu:

- Dân số 2025 toàn bộ bảng: 303.319 ô; 234 ô không có bridge, khoảng 1.959,574 người ước tính. Giữ danh sách trong nhóm chưa phân bổ, không ép gán tỉnh.
- Đà Nẵng có **8.220 ô có bản ghi dân số**, phân bổ theo `w` cho tổng **2.789.980,606 người ước tính**; đây là mẫu số của các kết quả thử.
- **413 ô** thuộc bridge của Đà Nẵng thiếu bản ghi dân số. Đã kiểm tra toàn bộ tâm pixel raster thuộc từng ô H3: **413/413 là NODATA_ONLY**, không có pixel giá trị dân số hợp lệ trong phép kiểm tra này.
- Kiểm tra bổ sung 30 ô có dân số: tổng pixel hợp lệ gán theo H3 khớp dân số Parquet, sai lệch lớn nhất 0. Đây là đối chiếu mẫu, không khẳng định đã tái tạo toàn bộ raster.
- Đặc khu Hoàng Sa, mã xã `20333`, có trong địa giới nhưng không có bridge. Hiển thị ngoài phạm vi có kết quả bao phủ; không tự coi dân số hoặc tỷ lệ là 0.

**Quyết định:** giữ 413 ô là `UNKNOWN_POPULATION`. NoData trong raster constrained không đủ để xác nhận dân số thực bằng 0. Không thêm dân số giả, không lấy `communes.danso` bù vào, không đổi sang lớp đã di chuyển dân số theo đường. Chỉ tính tỷ lệ trên phần dân số 2025 có dữ liệu và phân bổ được; chưa ước tính phần dân số thực bị thiếu.

Nhãn bắt buộc trên báo cáo: **“Tỷ lệ bao phủ trên dân số WorldPop 2025 có dữ liệu và phân bổ được trong địa bàn”**. Hiển thị số ô chưa xác định và phạm vi không có bridge; nếu một xã không có mẫu số hợp lệ thì hiển thị “Chưa đủ dữ liệu”, không hiển thị 0%.

Phân bổ `pop × w` là xấp xỉ theo diện tích, dùng tâm ô để tính khoảng cách. Không tuyên bố mức chính xác đến hộ dân. Đếm một ô được nhiều trạm phục vụ chỉ một lần; không cộng dân số qua bán kính/lần chạy.

Bằng chứng: [raster_missing_population_check.csv](../03_Profile/results/step2/raster_missing_population_check.csv), [population_scope.csv](../03_Profile/results/step2/population_scope.csv), [population_without_admin.csv](../03_Profile/results/step2/population_without_admin.csv).

## 6. D5 — Tập ứng viên

Chọn `admin_l1_code='48'`, `is_existing=False`, `anchor_type!='gapfill_synthetic'`, tọa độ/H3 hợp lệ và điểm nằm trong polygon Đà Nẵng. Kết quả **91 ứng viên**; cả 91 đều qua kiểm tra polygon. Có 15 điểm mới tổng hợp trong địa bàn được giữ để truy vết, không vào tập chính. Vị trí hiện hữu không được coi là phương án xây thêm một trạm mới.

Giữ `source_ref` và loại neo như cây xăng, bãi đỗ, chung cư. Nguồn tiện ích không xác nhận quyền sử dụng mặt bằng, đường vào hoặc cấp điện. Xếp hạng chỉ có nghĩa trong 91 ứng viên được xét.

Tập ứng viên nguồn được tạo với cấu hình R=3 km và dữ liệu nền của tác giả. Bản đầu giữ tập ứng viên cố định để so sánh lại lợi ích tại 1/3/5 km bằng WorldPop 2025 và các tập trạm đã chốt. Không gọi đây là tập vị trí tối ưu hoặc đầy đủ cho mọi bán kính; không dùng điểm QA của tác giả thay cho kết quả kiểm tra dự án.

Bằng chứng: [candidate_selection.csv](../03_Profile/results/step2/candidate_selection.csv).

## 7. D6 — Hoạt động sạc và cách tổng hợp

`n_cars_charging` được sử dụng theo ngữ nghĩa occupancy trong hồ sơ nguồn: số xe đang sạc được báo tại một timestamp. Dữ liệu có khoảng lấy mẫu không đều, nên tên chỉ tiêu phải nêu rõ cách tính.

- Đổi epoch milliseconds sang ngày/giờ UTC+7; không dùng thời điểm tải làm ngày hoạt động.
- Cặp `(station_code, timestamp)` là khóa quan sát. Giữ chỉ các trạm thuộc tập nền 19.017; quan sát không khớp hoặc không đủ bộ lọc đưa vào nhóm loại có đối soát.
- Giữ số mẫu, mẫu có hoạt động, cực đại và mức đầy đủ dữ liệu. Cực đại nhiều trạm không được cộng thành đỉnh đồng thời toàn mạng.
- Chỉ tiêu trung bình chính: `SUM(car_seconds) / SUM(covered_seconds)`. Một quan sát được giả định giữ đến quan sát tiếp theo, tối đa **900 giây**, và luôn dừng ở cuối giờ. Không kéo ngược trước quan sát đầu, không kéo qua giờ, không tự lấp các giờ không có dữ liệu.
- Ngưỡng 900 giây kế thừa quy tắc đã có ở bản cũ; đây là giả định biến đổi, không phải chu kỳ lấy mẫu cố định hoặc thời lượng phiên sạc. Đã tính thử thêm 300 và 1.800 giây để thấy ảnh hưởng.
- Tính thời lượng từ milliseconds và giữ phần giây thập phân khi tổng hợp; không làm tròn từng đoạn thành số nguyên giây. Vì vậy kết quả mới không bị buộc khớp tuyệt đối chỉ tiêu thời lượng đã làm tròn của bản cũ.
- Khi tổng hợp nhiều trạm, mẫu số là tổng thời gian trạm được mô hình hóa có dữ liệu; tỷ số là trung bình theo thời gian-trạm, không phải tổng xe đồng thời cả mạng hay tỷ lệ sử dụng súng.
- Một trạm có 0 ở một quan sát là quan sát hợp lệ. Thiếu quan sát là thiếu dữ liệu, không tương đương 0 xe.

Đã có quy tắc xử lý trùng/xung đột trong từ điển nguồn. Số dòng, trạm nối được, khoảng thiếu và kết quả độ nhạy được ghi trực tiếp trong [decision_checks.json](../03_Profile/results/step2/decision_checks.json), [telemetry_station_profile.csv](../03_Profile/results/step2/telemetry_station_profile.csv) và [telemetry_gap_cap_sensitivity.json](../03_Profile/results/step2/telemetry_gap_cap_sensitivity.json).

Kết quả quét lại toàn bộ archive: **19.218 file, 18.630.532 quan sát**, tất cả mã nối được canonical; không có timestamp trùng trong một trạm hoặc bản ghi số không hợp lệ. Sau bộ lọc phần nền còn **18.818 trạm có quan sát, 18.038.335 quan sát**; 400 file nằm ngoài tập chọn. Trong 19.017 trạm nền có 199 trạm không có file quan sát, phải giữ là thiếu quan sát thay vì coi không hoạt động.

Trung vị của khoảng cách thời gian trung vị từng trạm là 539,46 giây; khoảng thiếu lớn nhất là 300.970,827 giây (khoảng 83,6 giờ). Vì lấy mẫu không đều, ngưỡng giữ ảnh hưởng đáng kể tới kết quả:

| Ngưỡng giữ tối đa | Trung bình xe đang sạc theo thời gian-trạm được mô hình hóa |
|---|---:|
| 300 giây | 1,261343 |
| 900 giây — chọn cho bản đầu | 1,008793 |
| 1.800 giây | 0,897031 |

Phải ghi ngưỡng 900 giây cùng chỉ tiêu. Mức thay đổi này là giới hạn thực tế của dữ liệu hoạt động; không dùng chỉ tiêu đó để suy nhu cầu dài hạn hoặc làm căn cứ xếp hạng ứng viên bao phủ.

## 8. D7 — Dữ liệu đường

Giữ tổng chiều dài theo chín lớp `m_*`, đơn vị mét; đổi sang km chỉ khi trình bày. Không cộng `lane_m_*` hoặc `bridge_m` vào tổng này. Không có dòng đường được giữ NULL và trạng thái thiếu; không loại ô dân số vì thiếu dòng đường.

Q4 được chốt là mô tả bối cảnh giao thông tại khu vực thiếu bao phủ: chiều dài theo lớp đường trên các ô cùng địa bàn, xem cùng dân số chưa được bao phủ. Nếu phân bổ chiều dài ô về xã bằng `w`, phải gọi đó là ước tính theo trọng số diện tích, không phải chiều dài đã cắt chính xác theo đường ranh giới. Khi thiết kế có thể giữ mức ô để tránh phép phân bổ này.

Không xếp hạng một vị trí là “tiếp cận tốt” chỉ dựa vào đường trong ô. Bộ đường tổng hợp chưa xác định mạng định tuyến hoặc quyền tiếp cận. Chiều dài đường là thông tin giải thích, không được tự thêm thành trọng số ưu tiên đầu tư.

Bằng chứng: [aoi_road_context.csv](../03_Profile/results/step2/aoi_road_context.csv).

## 9. Kết quả kiểm chứng không gian

Mẫu số chung: 2.789.980,606 người ước tính có dữ liệu và phân bổ được. Các kết quả dưới đây là kiểm chứng nguồn/phép tính trước khi xây kho.

| Bán kính | OPERATIONAL_CLEAN | INSTALLED_CLEAN | OPERATIONAL_WITH_SUSPECT |
|---|---:|---:|---:|
| 1 km | 61,66% | 64,61% | 61,66% |
| 3 km | 88,10% | 88,52% | 88,10% |
| 5 km | 93,96% | 93,98% | 93,96% |

Việc giữ cờ tọa độ nghi vấn không đổi kết quả trong địa bàn/kịch bản thử này; không suy rằng cờ vô hại ở nơi khác. Trạm bảo trì làm thay đổi kết quả, rõ nhất tại bán kính 1 km.

Ví dụ kịch bản chính 3 km: `cand-vietnam-09148` tăng khoảng 7.684,752 người; `cand-vietnam-09147` tăng khoảng 7.380,331 người. Kết quả xếp hạng phục vụ mục tiêu bao phủ, không chứng minh hiệu quả đầu tư.

Đã kiểm tra: bao phủ nền không giảm khi tăng bán kính trên cùng tập trạm/dân số; lợi ích ứng viên không vượt phần chưa bao phủ; lợi ích thêm + chồng lấn bằng dân số trong vùng ứng viên. Tọa độ được kiểm tra với polygon/H3; chưa khảo sát thực địa hoặc xác minh đường vào.

Kết quả đầy đủ gồm 9 dòng bao phủ (3 tập trạm × 3 bán kính) và 819 dòng ứng viên (91 × 3 × 3): [coverage_sensitivity.csv](../03_Profile/results/step2/coverage_sensitivity.csv), [candidate_sensitivity.csv](../03_Profile/results/step2/candidate_sensitivity.csv).

## 10. Đối chiếu yêu cầu và trạng thái quyết định

| Yêu cầu | Kết luận nguồn |
|---|---|
| Q1 — Hạ tầng | Đáp ứng trong tập trạm ô tô công cộng của bộ dữ liệu, có phân biệt snapshot và trạng thái |
| Q2 — Hoạt động | Đáp ứng cho quan sát ngắn hạn; quy tắc thời lượng và khoảng thiếu đã xác định |
| Q3 — Khoảng trống bao phủ | Đáp ứng cho dân số 2025 có bản ghi/phân bổ được; phần chưa xác định được báo riêng |
| Q4 — Bối cảnh đường | Đáp ứng ở mức ô và nhóm đường; chưa trả lời thời gian lái xe hoặc tính khả thi của lối vào |
| Q5 — So sánh ứng viên | Đáp ứng trong 91 điểm đã chọn, từng phương án một trạm, với điều kiện so sánh đồng nhất |
| Q6 — Độ nhạy | Đáp ứng bằng 1/3/5 km và ba tập trạm trên cùng dữ liệu |

D1–D7: đã chốt theo các mục trên. D4 được đóng bằng bằng chứng raster và giới hạn mẫu số rõ ràng, không bằng cách khẳng định phần NoData không có dân cư. D8: đã ghi nhận tiêu chí tính mới, ý nghĩa, baseline; bổ sung kế hoạch so sánh phương pháp ở tài liệu bước 1. Bộ nguồn hiện tại đáp ứng việc so sánh dự kiến, không cần thay đổi lựa chọn nguồn. Vẫn giữ kế hoạch SQL Server, SSIS, SSAS/MDX và Power BI; điều chỉnh khi có yêu cầu công cụ/sản phẩm chi tiết.

## 11. Bàn giao sang bước 3

Các đầu ra của bước 2:

1. Hồ sơ quyết định này và [từ điển nguồn/liên kết](TU_DIEN_NGUON_VA_LIEN_KET.md).
2. [Cấu hình quyết định](../03_Profile/source_decisions_v1.json) để đối chiếu khi xây ETL.
3. [Mã kiểm tra](../03_Profile/finalize_source_decisions.py), [hướng dẫn chạy lại](../03_Profile/README.md) và tệp phụ thuộc.
4. Các CSV/JSON bằng chứng trong `03_Profile/results/step2/`; hồ sơ kiểm kê/khả thi cũ được giữ để truy vết.

Bước tiếp theo: thiết kế grain, dimension, fact, quan hệ phân bổ và phiên bản/kịch bản theo đúng các quyết định trên. Mô hình cần biểu diễn trạng thái thiếu dân số, mẫu số tỷ lệ, trạng thái chất lượng, nguồn/snapshot và các đại lượng thời lượng có phần thập phân. Không cộng dân số qua kịch bản, không nối trực tiếp hai fact làm nhân bản số liệu.
