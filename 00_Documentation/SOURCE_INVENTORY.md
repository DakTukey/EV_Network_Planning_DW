# Hồ sơ nguồn và kiểm tra ban đầu

Ghi chú cập nhật 16/11/2026: đây là hồ sơ lịch sử lần kiểm kê đầu. Các mục chưa kiểm tra bên dưới đã được xử lý tiếp trong [CHOT_NGUON_DU_LIEU.md](CHOT_NGUON_DU_LIEU.md); dùng hồ sơ chốt nguồn để xác định trạng thái hiện tại.

Ngày kiểm tra: 15/11/2026 (Asia/Saigon). Trạng thái: kiểm kê tệp và đọc CSV; chưa profile schema/nội dung Parquet.

Gốc nguồn local: từ `EV_Network_Planning_DW`, dùng **`../vgreen-charging-siting-data`**; từ `00_Documentation`, dùng **`../../vgreen-charging-siting-data`**.

Nguồn tổng hợp: https://huggingface.co/datasets/Wanderer210w/vgreen-charging-siting-data

Hồ sơ xuất xứ: `vgreen-charging-siting-data/README.md`, `raw/MANIFEST.json`. Manifest ghi `snapshot_id=2026-07-20`, `frozen_at=2026-07-31T12:29:41.240482+07:00`; cần giữ cả hai thay vì tự coi chúng là cùng ngày quan sát.

## Tệp đã xác nhận hiện diện

Đường dẫn tương đối từ gốc bộ nguồn. Dung lượng dưới đây được đọc trực tiếp từ filesystem, không phải số dòng dữ liệu.

| Nguồn | Tệp | Dung lượng byte | Vai trò |
|---|---:|---:|---|
| interim/canonical/stations/ | 65 Parquet | 4.869.265 | Dữ liệu trạm để xây lại baseline |
| interim/worldpop/worldpop_pop_2025_h3.parquet | 1 | 4.270.246 | Dân số chính dự kiến |
| interim/vnsdi/communes.parquet | 1 | 12.839.530 | Địa giới |
| interim/admin/cell_commune.parquet | 1 | 5.937.019 | Phân bổ ô vào địa phương |
| processed/candidate_sites.parquet | 1 | 963.574 | Ứng viên tham khảo |
| interim/osm/osm_roads_h3.parquet | 1 | 15.248.161 | Bối cảnh đường |
| interim/osm/osm_poi_h3.parquet | 1 | 78.912 | Bối cảnh tiện ích |
| processed/covered0.parquet | 1 | 704.823 | Đối chiếu tập trạm nền của nguồn |
| interim/clean_supply.csv | 1 | 3.434.853 | Kiểm tra sơ bộ tập trạm đã lọc của nguồn |

## Kết quả đọc trực tiếp clean_supply.csv

Đếm bằng PowerShell Import-Csv và Group-Object, không dùng số trong README để thay cho thống kê.

| Kiểm tra | Kết quả |
|---|---:|
| Số dòng | 19.181 |
| station_id phân biệt | 19.181 |
| vehicle_class = CAR | 19.017 |
| vehicle_class = UNKNOWN | 157 |
| vehicle_class = UNVERIFIED | 7 |
| op_status = OPERATIONAL | 15.861 |
| op_status = MAINTENANCE | 3.320 |

Hai nhóm thống kê loại xe và trạng thái độc lập; chưa phải bảng chéo CAR × OPERATIONAL. Không lấy 19.017 hoặc 15.861 làm tổng trạm cuối cùng của bản mới.

CSV này là tập đã lọc của tác giả nguồn, không thay thế canonical để kiểm tra access, is_primary, coord_resolved, định danh địa điểm và thông tin cấu hình. Bản mới sẽ đọc canonical và lập bảng giải trình giữ/loại.

Đã đọc header và các dòng đầu `interim/admin/province_crosswalk.csv`: có trạng thái `AMBIGUOUS`; không được mặc định mọi province_code ánh xạ chính xác sang địa giới mới. Cần kiểm tra trường hành chính canonical và tọa độ.

## Những việc chưa xác minh

- Schema, khóa, NULL, số dòng thực tế của các bảng Parquet.
- Tính toàn vẹn nguồn qua checksum; chưa lập manifest tệp đã chọn cho bản mới.
- Phạm vi phủ của H3, tổng/trọng số địa phương, dân số thiếu và ô ngoài địa giới.
- Ý nghĩa tọa độ ứng viên, bộ lọc sinh ứng viên, khả năng dùng lại dưới bán kính khác.
- Tổng trạm đủ điều kiện và địa phương phù hợp để chọn AOI.
- Tài nguyên và thời gian chạy xử lý không gian.

Trong lần kiểm tra này, lệnh `python` trỏ tới WindowsApps nhưng không chạy được. Chưa tìm thấy interpreter trong các vị trí cài Python phổ biến đã kiểm tra; điều này không chứng minh máy không có Python ở nơi khác. Chưa cài đặt môi trường mới. Đây là việc cần giải quyết trước khi profile Parquet.
