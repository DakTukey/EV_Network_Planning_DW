# Từ điển nguồn và cách liên kết — bước 2

Ngày lập: 16/11/2026. Áp dụng bản nguồn local có mã băm trong `03_Profile/results/step2/selected_source_manifest.json`.

Cập nhật toàn quốc v2 ngày 17/11/2026: mã băm đã được xác nhận lại tại `03_Profile/results/step2_v2/selected_source_manifest.json`. Schema và số NULL trong bảng `source_columns.csv` được kế thừa vì nội dung tệp không đổi. Đầu ra khảo sát v2 không phải bảng đích đã thiết kế.

Đây là mô tả dữ liệu đầu vào. Thiết kế bảng đích và source-to-target mapping thuộc bước 3–4.

## 1. Tệp sử dụng

Các đường dẫn nguồn dưới đây tính từ thư mục `vgreen-charging-siting-data` cạnh thư mục dự án.

| Nhóm | Đường dẫn | Một dòng đại diện cho | Khóa/liên kết |
|---|---|---|---|
| Trạm | `interim/canonical/stations/` — đọc toàn bộ phân vùng | Một bản ghi trạm canonical | `station_id`, `station_code`; chọn bản ghi chính theo `is_primary` |
| Hoạt động | `interim/evcs_timeseries.tar.zst` | Một quan sát occupancy của một trạm tại timestamp | Mã trạm lấy từ tên file, ghép `station_code`; cặp mã trạm–timestamp |
| Dân số | `interim/worldpop/worldpop_pop_2025_h3.parquet` | Dân số mô hình hóa của một ô H3 r8, năm 2025 | `h3_r8` |
| Địa giới | `interim/vnsdi/communes.parquet` | Một đơn vị cấp xã trong phiên bản địa giới nguồn | `maxa`; tỉnh/thành là `matinh` |
| Phân bổ | `interim/admin/cell_commune.parquet` | Một cặp ô H3–xã có giao nhau | `(h3_r8, commune_code)` |
| Đường | `interim/osm/osm_roads_h3.parquet` | Độ dài đường tổng hợp trong một ô H3 r8 | `h3_r8` |
| Ứng viên | `processed/candidate_sites.parquet` | Một vị trí ứng viên do tác giả bộ dữ liệu tạo | `candidate_id`; tọa độ, H3 và mã hành chính |

Đọc theo nội dung cột, không suy địa bàn hiện tại từ tên phân vùng `province_code`. Mã hành chính giữ dạng chuỗi để bảo toàn số 0 đầu.

## 2. Các cột được sử dụng và ý nghĩa

### Trạm

| Cột/nhóm cột | Ý nghĩa và cách dùng |
|---|---|
| `station_id`, `station_code`, `physical_id` | Định danh bản ghi, mã nối telemetry và định danh địa điểm do nguồn cung cấp; không tự coi các cột thay thế được nhau |
| `name`, `address`, `operator` | Nhãn hiển thị; operator là thông tin nhà vận hành/chủ sở hữu, không phải quyền tiếp cận |
| `lat`, `lng`, `h3_r8` | Tọa độ vĩ/kinh độ và ô H3 r8; dùng tọa độ đã giải quyết, kiểm tra H3 khớp |
| `admin_l1_code`, `province_name`, `commune_code`, `commune_name` | Mã/nhãn hành chính đã được nguồn gắn theo phiên bản địa giới |
| `vehicle_class`, `station_type` | Chọn ô tô bằng `vehicle_class=CAR`; station_type dùng phân nhóm |
| `access`, `is_primary`, `coord_resolved`, `is_operational` | Bộ lọc nguồn cung cơ sở; `is_operational=True` vẫn có thể đi với `MAINTENANCE` |
| `op_status`, `quality_flags` | Chọn kịch bản trạng thái và tách cờ `DUP_COORD_SUSPECT`; cờ chất lượng không thay thế xác minh thực địa |
| `has_timeseries` | Cờ nguồn; số trạm thực sự có quan sát phải tính từ telemetry sau phép nối |
| `n_guns_installed`, `n_guns_imputed` | Số súng được nguồn ghi nhận và số được nguồn suy bổ sung; báo riêng, không tự cộng hai cột |
| `max_power_kw_asset`, `site_power_kw`, `nameplate_power_kw` | Công suất tài sản, đơn vị kW; phân biệt định mức từng súng và công suất site; không suy thành điện năng tiêu thụ |
| `config_src`, `config_resolved`, `coord_src`, `admin_src` | Truy xuất nguồn và chất lượng cấu hình/tọa độ/hành chính |

### Telemetry

| Trường | Ý nghĩa và quy tắc |
|---|---|
| Tên file CSV | Bỏ phần mở rộng để lấy `station_code`; không lấy mã tỉnh làm khóa trạm |
| `timestamp` | Unix epoch milliseconds; đổi UTC sang UTC+7 để phân tích ngày/giờ Việt Nam |
| `n_cars_charging` | Số xe đang sạc theo quan sát occupancy do nguồn báo; số nguyên không âm, không phải lượt sạc hoàn thành hoặc khách duy nhất |

Khóa quan sát là `(station_code, timestamp)`. Trùng chính xác thì giữ một bản và ghi log; cùng khóa nhưng giá trị khác thì đưa vào nhóm lỗi, không chọn tùy ý. Khóa trạm không khớp canonical được giữ trong vùng cách ly để đối soát. Thiếu giờ không được tạo thành giờ có hoạt động bằng 0.

### Dân số và hành chính

| Trường | Ý nghĩa và quy tắc |
|---|---|
| `population.h3_r8` | Ô H3 r8, khóa duy nhất |
| `population.pop` | Người ước tính trong ô, có thể là số thực; giữ độ chính xác khi tính, làm tròn lúc hiển thị |
| `communes.maxa`, `matinh`, `tenxa`, `tentinh` | Mã và tên xã/tỉnh; đọc đủ danh mục, lọc theo mã tỉnh người dùng chọn; `matinh='48'` là ví dụ Đà Nẵng |
| `geom_wkb`, `geom_valid` | Hình học WKB; kiểm tra hợp lệ và tọa độ WGS84 trước phép tính không gian |
| `ngayhieuluc`, `ngayxuatban` | Ngày hiệu lực/xuất bản ghi trong nguồn, không phải ngày tải dữ liệu |
| `communes.danso` | Dân số đăng ký của nguồn địa giới; chỉ đối chiếu bối cảnh, không cộng hoặc dùng thay `pop` |
| `bridge.h3_r8`, `commune_code` | Khóa ghép ô–xã, duy nhất theo cặp |
| `bridge.w` | Trọng số diện tích đã chuẩn hóa theo ô; tổng bằng 1 trong sai số số học |
| `bridge.area_frac` | Tỷ phần diện tích gốc; giữ để truy vết, không thay cho `w` khi phân bổ |

Dân số phân bổ cho xã = `pop × w`. Đây là xấp xỉ phân bố đều trong ô theo diện tích; không mô tả vị trí từng người. Tổng hợp về địa bàn bằng cách cộng các phần phân bổ tương ứng. Khi tính khoảng cách vẫn dùng tâm ô H3; phần cắt biên có sai số đại diện không gian cần nêu trong báo cáo.

### Đường và ứng viên

| Trường | Ý nghĩa và quy tắc |
|---|---|
| `roads.m_MOTORWAY`, `m_TRUNK`, `m_PRIMARY`, `m_SECONDARY`, `m_TERTIARY`, `m_LOCAL`, `m_SERVICE`, `m_TRACK`, `m_OTHER` | Độ dài đường theo lớp, mét; tổng nhóm `m_*` là tổng chiều dài theo cách tổng hợp của nguồn |
| `lane_m_*`, `lane_obs_m_*`, `bridge_m` | Đại lượng liên quan làn/cầu; không cộng thêm vào tổng `m_*` vì khác ý nghĩa hoặc có thể trùng |
| `candidate_id`, `lat`, `lng`, `h3_r8` | Định danh và vị trí ứng viên; kiểm tra tọa độ/H3 và nằm trong polygon địa bàn |
| `is_existing`, `anchor_type` | Chọn điểm mới, tách loại `gapfill_synthetic` ra khỏi tập so sánh chính |
| `source_ref` | Tham chiếu nguồn của điểm để truy vết, giữ nguyên |
| `admin_l1_code`, `province_name` | Nhãn hành chính gốc; giữ nguyên để truy vết. Khi phân tích dùng tỉnh được xác định bằng polygon duy nhất chứa điểm |
| `tier`, `built_up_frac`, `dist_substation_m`, `penalty`, `capex_class`, `exclusion_flags` | Thông tin dẫn xuất của tác giả; giữ để tham khảo, không dùng làm chi phí hay xác nhận đủ điện/mặt bằng |

Không có dòng đường được gắn trạng thái `NO_ROAD_RECORD`; độ dài giữ NULL. Một dòng đường hợp lệ với tổng 0 là `RECORDED_ZERO_LENGTH`. Cả hai không chứng minh địa điểm không thể tiếp cận. Không loại dân số khỏi mẫu số chỉ vì thiếu dòng đường.

## 3. Quan hệ và cách kiểm tra

| Phép nối | Quan hệ dự kiến | Điều kiện kiểm tra |
|---|---|---|
| Telemetry → trạm bằng `station_code` | Nhiều–một | Mã trạm canonical duy nhất; thống kê quan sát không nối được |
| Dân số → bridge bằng `h3_r8` | Một–nhiều | Không cộng nguyên `pop` sau nối; dùng `pop × w` |
| Bridge → xã bằng `commune_code=maxa` | Nhiều–một | Không có mã xã mồ côi; mã xã duy nhất |
| Trạm → xã bằng `commune_code=maxa` | Nhiều–một | Giữ nhóm chưa xác định, không tự bỏ mất bản ghi |
| Đường → ô dân số bằng `h3_r8` | Tối đa một–một | Giữ các ô thiếu dòng đường |
| Ứng viên → địa bàn | Phép kiểm tra hình học trên toàn bộ tỉnh | Ghi `source_province_code`, `resolved_province_code`, trạng thái; chọn khi có đúng một tỉnh chứa điểm; không tự gán tỉnh gần nhất |

Bao phủ giữa ô dân số và trạm/ứng viên được tính bằng khoảng cách, không phải phép nối cùng mã ô. Hai điểm khác ô vẫn có thể nằm trong cùng bán kính phục vụ.

## 4. Bằng chứng cấu trúc đầy đủ

- [candidate_admin_resolution.csv](../03_Profile/results/step2_v2/candidate_admin_resolution.csv): tỉnh nguồn và tỉnh phân tích của mọi ứng viên mới không tổng hợp; bốn điểm gán lại nhãn, năm điểm loại khỏi so sánh.
- [raster_population_check.csv](../03_Profile/results/step2_v2/raster_population_check.csv): mọi ô thiếu có phân loại raster. NODATA_ONLY, ZERO_WITH_NODATA và OUTSIDE_RASTER vẫn giữ dân số chưa xác định; số 0 trong tổng pixel hợp lệ không được coi là toàn ô có dân số 0.

- [source_columns.csv](../03_Profile/results/step2/source_columns.csv): mọi cột của sáu nhóm Parquet chính, kiểu dữ liệu, số dòng và số NULL.
- [selected_source_manifest.json](../03_Profile/results/step2/selected_source_manifest.json): đường dẫn, dung lượng và SHA-256 của từng tệp đã chọn/đối chiếu.
- [table_profiles.json](../03_Profile/results/table_profiles.json): schema và kiểm tra đã có, các tệp chính được đối chiếu mã băm lại trong lần chốt nguồn.
- [decision_checks.json](../03_Profile/results/step2/decision_checks.json): kết quả tổng hợp mới.

Các bảng `demand_h3`, `clean_supply`, `covered0`, `buildable_h3` là sản phẩm đã xử lý của tác giả, được dùng làm đối chứng trong hồ sơ khảo sát ban đầu. Các phép tính bao phủ chính dùng nguồn đã chốt và tính lại; không dùng nhãn `buildable` để xác nhận vị trí có thể đầu tư.
