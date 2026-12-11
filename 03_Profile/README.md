# Khảo sát nguồn và bằng chứng bước 2

Mã trong thư mục này chỉ đọc dữ liệu gốc và ghi kết quả kiểm tra vào `results/`. Không tạo database, không chạy SSIS, không thay đổi nguồn.

## Tệp chính

- `finalize_national_sources.py`: kiểm tra nguồn toàn quốc v2 — xác minh hash, phân loại mọi ô bridge thiếu dân số bằng raster, xác định tỉnh ứng viên bằng polygon, ba tập trạm × ba bán kính và so sánh B0/B1/P theo tỉnh. Kết quả ở `results/step2_v2/`.
- `source_decisions_v2.json`: quyết định sử dụng nguồn toàn quốc. Mã khảo sát hiện thực thi quy tắc v2 trực tiếp, chưa phải ETL tổng quát đọc mọi cấu hình tùy ý.

- `check_source_sufficiency.py`: khảo sát đầy đủ ban đầu và phép thử một tập trạm.
- `finalize_source_decisions.py`: kiểm tra hash nguồn, nguồn/khóa, polygon địa bàn, raster dân số, ba tập trạm × ba bán kính và toàn bộ archive telemetry.
- `source_decisions_v1.json`: cấu hình lịch sử cho Đà Nẵng, giữ để truy vết; không dùng làm cấu hình hiện hành toàn quốc.
- `requirements-step2.txt`: phiên bản các thư viện chính của lần chạy đã kiểm tra, Python 3.12.

## Chạy lại

Thư mục `vgreen-charging-siting-data` phải nằm cạnh `EV_Network_Planning_DW` như cấu trúc workspace hiện tại. Không đổi tên/move nguồn khi chưa cập nhật đường dẫn.

Trên môi trường Python 3.12 có các thư viện tương ứng, chạy từ thư mục workspace:

```powershell
python -m pip install -r EV_Network_Planning_DW/03_Profile/requirements-step2.txt
python -B EV_Network_Planning_DW/03_Profile/finalize_national_sources.py
```

Nên dùng môi trường ảo riêng khi cài trên máy khác. Trong lần kiểm tra local này, Python được gọi bằng đường dẫn cài đặt Windows; thư viện có sẵn tại `tmp/hf_audit_libs`, phần đọc raster bổ sung tại `tmp/step2_libs`. Script ưu tiên hai thư mục này nếu có, sau đó dùng thư viện của môi trường Python. Các thư mục tmp không phải dữ liệu đầu vào; máy khác có thể dùng môi trường riêng với tệp phụ thuộc.

Script v2 đối chiếu mọi tệp trong `results/step2/selected_source_manifest.json` của lần kiểm tra v1. Nếu nguồn đổi, script dừng: cần khảo sát bản nguồn mới và cập nhật hồ sơ quyết định có giải thích, không sửa hash để bỏ qua kiểm tra. Telemetry được kế thừa từ kết quả quét toàn quốc ở v1 khi archive, canonical và quy tắc 900 giây không đổi; lineage của bằng chứng được ghi bằng hash.

Một lần chạy đầy đủ v2 ghi bằng chứng trong `results/step2_v2/`, cuối cùng là `national_validation.json` và `evidence_manifest.json`. Tùy máy, đọc raster và tính khoảng cách có thể mất vài phút. Không dùng số liệu của lần chạy bị ngắt làm kết quả mới hoàn chỉnh. Muốn tái tạo lần quét telemetry v1 thì chạy riêng `finalize_source_decisions.py`.

## Bằng chứng v2 toàn quốc

| Tệp trong results/step2_v2 | Nội dung |
|---|---|
| `selected_source_manifest.json` | SHA-256 toàn bộ file nguồn chọn, đã đối chiếu không đổi |
| `raster_population_check.csv` | Mọi ô thiếu và các ô có dữ liệu lấy mẫu đối chứng trên các tỉnh |
| `missing_population_by_province.csv` | Phân loại ô thiếu theo tỉnh; một ô giao tỉnh có thể xuất hiện ở nhiều tỉnh, không cộng số ô tỉnh thành số ô duy nhất quốc gia |
| `population_unallocated.csv`, `communes_without_bridge.csv` | Phần chưa phân bổ và đơn vị chưa có bridge |
| `candidate_admin_resolution.csv`, `candidate_admin_exceptions.csv` | Nhãn tỉnh gốc, tỉnh xác định qua polygon, quyết định giữ/sửa nhãn/loại và lý do |
| `station_selection.csv` | Tập hạ tầng và ba tập trạm bao phủ |
| `indexed_distance_validation.csv` | Đối chiếu quyết định trong bán kính với tính khoảng cách toàn bộ trạm trên mẫu ô theo tỉnh |
| `coverage_by_province.csv`, `coverage_national.csv` | Bao phủ theo tỉnh và tổng quốc gia, mẫu số thống nhất |
| `candidate_gains.csv` | Lợi ích và phần chồng lấn từng ứng viên theo cấu hình |
| `baseline_method_comparison.csv` | B0/B1/P, ứng viên chọn, trước/sau và cấu hình |
| `province_readiness_v2.csv` | Dân số, ô thiếu, ứng viên và thiếu dữ liệu đường theo tỉnh |
| `national_validation.json` | Tổng hợp số liệu, kết quả đối soát và thời điểm chạy |
| `evidence_manifest.json` | Hash bằng chứng và mã kiểm tra, gồm lineage telemetry kế thừa |

## Phạm vi kiểm chứng

| Bằng chứng | Ý nghĩa |
|---|---|
| `selected_source_manifest.json` | File local, bytes, SHA-256 |
| `source_columns.csv` | Schema, số dòng, số NULL từng cột nguồn Parquet |
| `station_selection.csv` | Mỗi trạm có cờ chọn vào phần nền và ba tập bao phủ, lý do loại |
| `aoi_communes.csv` | Các đơn vị hành chính thuộc mã 48 theo phiên bản nguồn |
| `population_scope.csv` | Ô có/thiếu dân số, trọng số địa bàn và dân số được phân bổ |
| `population_without_admin.csv` | Dân số chưa có bridge, giữ để đối soát |
| `raster_missing_population_check.csv` | Kiểm tra mọi ô thiếu của AOI và 30 ô có dữ liệu đối chứng |
| `station_aoi_geometry_check.csv` | Kiểm tra tọa độ trạm mang mã AOI với polygon |
| `candidate_selection.csv` | Tất cả điểm mang mã 48, cờ trong polygon và chọn/loại |
| `coverage_sensitivity.csv` | Bao phủ của ba tập trạm tại ba bán kính |
| `candidate_sensitivity.csv` | Lợi ích và chồng lấn của từng ứng viên theo từng cấu hình |
| `telemetry_station_profile.csv` | Quét toàn bộ archive: số dòng, trạm nối được, khoảng thiếu, khóa trùng |
| `telemetry_gap_cap_sensitivity.json` | Tác động của ngưỡng giữ quan sát 300/900/1800 giây |
| `aoi_road_context.csv` | Dòng đường có/thiếu và tổng lớp `m_*` theo ô |
| `decision_checks.json` | Tổng hợp kết quả và phiên bản runtime |

Chỉ đọc từng CSV trong archive qua bộ nhớ, không giải nén đường dẫn của archive ra filesystem. Kiểm tra raster gán tâm từng pixel cho H3 r8; NoData được giữ là không xác định. Tính không gian dùng khoảng cách địa lý tâm ô và trạm, không mô phỏng đường lái xe.

Hồ sơ chính: [CHOT_NGUON_DU_LIEU.md](../00_Documentation/CHOT_NGUON_DU_LIEU.md).
