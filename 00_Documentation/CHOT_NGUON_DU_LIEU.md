# Bước 2 — Khảo sát và chốt nguồn dữ liệu toàn quốc

Cập nhật: 17/11/2026. **Bước 2 đã hoàn thành cho phạm vi toàn quốc, theo các quy tắc và giới hạn công bố dưới đây.**

Phạm vi yêu cầu đã chốt: dữ liệu Việt Nam trong bộ nguồn, hỗ trợ xem tổng quan và lọc tỉnh/thành. Hồ sơ v1 đã hoàn thành cho Đà Nẵng được lưu tại [CHOT_NGUON_DU_LIEU_V1_DA_NANG.md](CHOT_NGUON_DU_LIEU_V1_DA_NANG.md); không dùng trạng thái hoàn thành v1 để kết luận phạm vi mới đã kiểm tra xong.

## 1. Phạm vi sử dụng và cấp phân tích

- Hạ tầng, hoạt động và bao phủ: toàn bộ các địa phương có trong bộ nguồn, hiện là 34 tỉnh/thành theo phiên bản địa giới nguồn.
- So sánh B0/B1/P theo từng tỉnh: B0 giữ nguyên mạng; B1 và P mỗi phương án thêm đúng một trạm. Khi chọn một tỉnh, chỉ dân số phân bổ vào tỉnh đó được tính vào lợi ích; trạm nền vẫn giữ toàn quốc để tránh khoảng trống giả tại biên.
- Tổng quan quốc gia: cộng các đại lượng hợp lệ theo quy tắc phân bổ, tính lại tỷ lệ từ tổng tử số và mẫu số; không bình quân tỷ lệ tỉnh, không cộng dân số nhiều lần qua kịch bản.
- Đà Nẵng là trường hợp đã kiểm tra sâu, không giới hạn chức năng hệ thống. Một vài tỉnh có thể được chọn để minh họa trong báo cáo.
- Không tự bỏ tỉnh vì thiếu một nguồn. Phần không tính được được ghi trạng thái rõ ràng; mọi loại trừ phải có lý do và số lượng đối soát.

## 2. Nguồn, phiên bản và xuất xứ

Tiếp tục dùng bản local của [Wanderer210w/vgreen-charging-siting-data](https://huggingface.co/datasets/Wanderer210w/vgreen-charging-siting-data). Gốc nguồn nằm cạnh thư mục dự án: `../vgreen-charging-siting-data`.

README ghi snapshot 31/07/2026; manifest ghi `snapshot_id=2026-07-20`, đóng băng `2026-07-31T12:29:41.240482+07:00`. Không dùng thời điểm đóng băng làm thời gian quan sát chung của mọi lớp. Cột, kiểu dữ liệu và cách nối xem [từ điển nguồn](TU_DIEN_NGUON_VA_LIEN_KET.md).

| Nhóm | Đường dẫn trong bộ nguồn | Vai trò và niên đại |
|---|---|---|
| Trạm | `interim/canonical/stations/` | Danh mục canonical, đọc toàn bộ 65 phân vùng; EVCS đối chiếu VinFast locator, bản đóng băng tháng 7/2026 |
| Hoạt động | `interim/evcs_timeseries.tar.zst` | Quan sát occupancy EVCS, 13–21/07/2026 UTC+7; mã trạm lấy từ tên file |
| Dân số | `interim/worldpop/worldpop_pop_2025_h3.parquet` | WorldPop 2025 CN 100m R2024B v1, tổng hợp lên H3 r8 |
| Địa giới | `interim/vnsdi/communes.parquet` | VNSDI 34DVHC; giữ phiên bản nguồn, không suy tỉnh mới từ tên phân vùng trạm cũ |
| Phân bổ | `interim/admin/cell_commune.parquet` | Phân bổ dân số ô vào xã/tỉnh theo trọng số `w` |
| Đường | `interim/osm/osm_roads_h3.parquet` | OSM/Geofabrik, manifest replication 20/07/2026; tổng hợp độ dài theo ô |
| Ứng viên | `processed/candidate_sites.parquet` | Tập do tác giả nguồn tạo với cấu hình R=3 km; giữ nguồn gốc và tính lại lợi ích |

Giữ README, manifest, raster dân số 2025 và các báo cáo QA để kiểm tra. Dữ liệu đã ghép/lọc như demand_h3, clean_supply, covered0, buildable_h3 dùng làm đối chứng; không lấy kết quả sàng lọc sẵn làm xác nhận đủ điều kiện đầu tư. Không cộng hoặc trộn dân số 2020, các lớp dân số đã sửa/di chuyển, dân số đăng ký của địa giới vào mẫu số WorldPop 2025.

Đã kiểm tra lại dung lượng và SHA-256 của mọi tệp trong [selected_source_manifest.json](../03_Profile/results/step2_v2/selected_source_manifest.json): nguồn không đổi so với lần kiểm tra v1. Hash giúp nhận diện bản dữ liệu, không chứng minh tính đúng thực địa. Telemetry được kế thừa vì archive, canonical và quy tắc 900 giây không đổi; hash bằng chứng kế thừa nằm trong `evidence_manifest.json` của v2.

README bộ tổng hợp ghi `license: unknown`; manifest tác giả ghi WorldPop CC-BY 4.0, OSM ODbL 1.0, EVCS/VinFast proprietary và mô tả VNSDI là bản đồ công khai. Đây là thông tin xuất xứ được đóng gói, không phải giấy phép chung cho toàn bộ bộ dữ liệu. Dẫn nguồn khi sử dụng và xác minh điều kiện tương ứng nếu cần phân phối lại dữ liệu gốc.

## 3. Quy tắc kế thừa đã có bằng chứng

### 3.1. Trạm và hoạt động

Tập `foundation`: `is_operational=True`, `access=PUBLIC`, `is_primary=True`, `coord_resolved=True`, `vehicle_class=CAR`, tọa độ hữu hạn và hợp lệ. Có 19.017 dòng; trong `op_status` gồm 15.854 `OPERATIONAL` và 3.163 `MAINTENANCE`. `is_operational` là cờ điều kiện nguồn, không đồng nhất với `op_status`. Tập này khác 19.181 dòng của hồ sơ cũ do đã bỏ loại xe UNKNOWN/UNVERIFIED.

| Tập bao phủ | Bộ lọc bổ sung | Số trạm toàn quốc |
|---|---|---:|
| OPERATIONAL_CLEAN — chính | OPERATIONAL, không có DUP_COORD_SUSPECT | 15.739 |
| INSTALLED_CLEAN — độ nhạy | OPERATIONAL/MAINTENANCE, không có cờ trên | 18.853 |
| OPERATIONAL_WITH_SUSPECT — độ nhạy | OPERATIONAL, giữ cờ nghi vấn | 15.854 |

Giữ trạm hợp lệ ngoài tỉnh khi tính bao phủ trong tỉnh. Trạng thái là trạng thái được nguồn ghi nhận trong snapshot, không phải trạng thái hiện thời. Đã kiểm tra cả ba tập trên toàn quốc, ba bán kính mỗi tập. Kết quả theo tỉnh và tổng quốc gia được đối soát cùng mẫu số.

Đã quét toàn bộ archive: 19.218 file, 18.630.532 quan sát; các mã nối được canonical, không có timestamp trùng trong trạm hoặc giá trị số không hợp lệ ở lần quét. Theo bộ lọc mới, 18.818 trạm có 18.038.335 quan sát; 199 trạm hạ tầng chưa có file quan sát.

`n_cars_charging` là số xe đang sạc được nguồn báo tại timestamp. Chỉ tiêu trung bình là tổng xe-giây / tổng thời gian-trạm được mô hình hóa có dữ liệu. Giữ quan sát tới lần tiếp theo, tối đa 900 giây và dừng ở cuối giờ; không kéo ngược, không lấp giờ thiếu; giữ phần giây thập phân. Phân tích nhạy cảm 300/900/1800 giây đã có trong [hồ sơ telemetry](../03_Profile/results/step2/telemetry_gap_cap_sensitivity.json). Mẫu quan sát không phải lượt sạc hoặc khách hàng duy nhất.

### 3.2. Dân số và bao phủ

Dùng `pop × w` để phân bổ dân số ô vào địa phương. Đây là xấp xỉ phân bổ theo diện tích; khoảng cách dùng tâm ô H3 r8, không mô tả vị trí từng hộ. Bao phủ là khoảng cách đường tròn lớn, bán kính giả định 1/3/5 km, bán kính Trái Đất 6371,0088 km.

Tỷ lệ chỉ tính trên dân số có dữ liệu và phân bổ được trong phạm vi đã chọn. Thiếu dữ liệu giữ là chưa xác định; không đổi thành 0 hoặc lấy dân số đăng ký để bù tùy ý. Ô được nhiều trạm phục vụ chỉ được tính dân số một lần.

Đã kiểm tra raster cho toàn bộ 11.523 ô bridge thiếu bản ghi dân số: **11.504 NODATA_ONLY, 12 ZERO_WITH_NODATA, 7 OUTSIDE_RASTER**. Các ô đều giữ trạng thái chưa xác định: có một số pixel bằng 0 không đủ để suy toàn bộ ô bằng 0 khi phần còn lại là NoData. Bảng phân loại theo tỉnh được lưu để hiển thị phạm vi thiếu; một ô giao hai tỉnh có thể xuất hiện trong cả hai bảng tỉnh, không cộng các số đó thành số ô duy nhất cả nước.

Mẫu số quốc gia là **101.298.121,427 người ước tính** trên 303.085 ô có dữ liệu và nối được bridge. Giữ riêng 234 ô dân số chưa phân bổ hành chính; Đặc khu Hoàng Sa có trong danh mục nhưng không có bridge. Không coi các phần ngoài phạm vi đo được là đã có tỷ lệ bao phủ bằng 0. Nhãn báo cáo phải ghi tỷ lệ trên dân số WorldPop 2025 có dữ liệu và phân bổ được.

### 3.3. Đường

Cộng chín cột độ dài lớp `m_*`, đơn vị mét. Không cộng thêm `bridge_m` hoặc `lane_m_*`. Thiếu dòng đường giữ NULL/NO_ROAD_RECORD; không loại dân số vì thiếu dòng đường. Đường chỉ mô tả bối cảnh, chưa xác định tuyến lái xe hoặc lối vào vị trí cụ thể.

### 3.4. Ứng viên và baseline phương pháp

Chọn điểm mới `is_existing=False`, loại `gapfill_synthetic` khỏi tập chính, kiểm tra tọa độ và polygon hành chính. Đã kiểm tra mọi ứng viên với toàn bộ polygon tỉnh: **2.931 điểm khớp nhãn gốc, 4 điểm gán lại tỉnh theo polygon duy nhất chứa điểm, 5 điểm không nằm trong polygon tỉnh nào bị loại khỏi so sánh**. Tập cuối gồm **2.935 ứng viên**. Đây là quyết định theo phiên bản địa giới nguồn, không xác nhận vị trí thực địa.

Quy tắc tỉnh của ứng viên: lưu đồng thời `source_province_code` và `resolved_province_code`; chỉ chọn điểm có đúng một polygon tỉnh chứa điểm. Không tự kéo điểm ngoài biên vào tỉnh gần nhất. Nguồn gốc không bị sửa; nhãn phân tích được ghi ở lớp xử lý kèm trạng thái và bằng chứng.

| Điểm gán lại nhãn | Mã tỉnh nguồn | Mã tỉnh theo polygon |
|---|---|---|
| cand-vietnam-03526 | 33 | 37 |
| cand-vietnam-06549 | 25 | 01 |
| cand-vietnam-06854 | 01 | 24 |
| cand-vietnam-06916 | 01 | 33 |

Năm điểm loại khỏi so sánh: cand-vietnam-15636, cand-vietnam-15639, cand-vietnam-15675, cand-vietnam-15789, cand-vietnam-15941. Không kết luận tọa độ của chúng chắc chắn sai; chỉ chưa phân bổ được theo bộ polygon đã chọn. Xem [quyết định từng điểm](../03_Profile/results/step2_v2/candidate_admin_exceptions.csv).

Trong từng tỉnh và cấu hình: B0 là hiện trạng; B1 chọn tổng dân số trong bán kính lớn nhất; P chọn dân số tăng thêm lớn nhất. B1/P dùng cùng tập ứng viên của tỉnh, cùng dân số, bán kính và tập trạm nền; thêm một trạm; hòa điểm xử lý bằng candidate_id tăng dần. Tập nguồn tạo theo R=3 km, nên kết quả chỉ áp dụng tập được xét, không khẳng định tối ưu mọi vị trí ngoài tập đó.

## 4. Bằng chứng toàn quốc đã có

| Nội dung | Kết quả |
|---|---:|
| Tỉnh/thành trong địa giới nguồn | 34 |
| Ô dân số có bản ghi và nối được bridge | 303.085 |
| Ô bridge thiếu bản ghi dân số — đếm duy nhất toàn quốc | 11.523 |
| Ô dân số không có bridge | 234 |
| Ứng viên mới không tổng hợp | 2.940 |
| Ứng viên cuối sau xác định tỉnh qua polygon | 2.935 |
| Điểm gán lại nhãn / loại khỏi so sánh | 4 / 5 |
| Tỉnh có ứng viên tăng bao phủ tại 3 km | 34/34 |
| Dòng lợi ích ứng viên tại ba bán kính × ba tập trạm | 26.415 |
| Dòng bao phủ theo 34 tỉnh × ba bán kính × ba tập trạm | 306 |
| Dòng B0/B1/P theo tỉnh × bán kính × tập trạm | 918 |

Kết quả v2 được đối chiếu với toàn bộ 819 dòng ứng viên Đà Nẵng của ba tập trạm trước đó. Có thêm kiểm tra chỉ mục không gian với cách tính mọi trạm trên mẫu ô ở các tỉnh. Thời gian chạy và sai lệch nằm trong [national_validation.json](../03_Profile/results/step2_v2/national_validation.json); chưa phải đo hiệu năng SQL/SSAS/Power BI.

Bằng chứng hiện hành: [thống kê 34 tỉnh v2](../03_Profile/results/step2_v2/province_readiness_v2.csv), [bao phủ theo tỉnh](../03_Profile/results/step2_v2/coverage_by_province.csv), [so sánh B0/B1/P](../03_Profile/results/step2_v2/baseline_method_comparison.csv). Hồ sơ đánh giá phạm vi trước đó là kết quả lịch sử, dùng tập 2.931 ứng viên trước khi xử lý 9 điểm lệch nhãn.

## 5. Xử lý phần không có dữ liệu

| Tình huống | Cách thể hiện và xử lý |
|---|---|
| Tỉnh thiếu telemetry | Giữ phân tích hạ tầng/bao phủ; hoạt động ghi thiếu quan sát |
| Không có trạm trong tỉnh | Vẫn tính ảnh hưởng từ trạm hợp lệ ngoài tỉnh |
| Không có ứng viên hợp lệ | Giữ hiện trạng/bao phủ; so sánh ghi chưa có ứng viên |
| Ô thiếu dân số hoặc chưa nối địa giới | Giữ nhóm chưa xác định; không tự điền 0 hoặc gán tỉnh |
| Không có mẫu số hợp lệ | Không công bố tỷ lệ, hiển thị chưa đủ dữ liệu |
| Thiếu dòng đường | Giữ NULL và cờ thiếu; không suy không có đường hoặc bỏ dân số |

Danh mục tỉnh vẫn được giữ đầy đủ theo nguồn; không tự bỏ cả tỉnh khỏi dashboard. Báo cáo phải hiển thị phạm vi mẫu số và tình trạng dữ liệu, phân biệt thiếu với quan sát bằng 0.

## 6. Nghiệm thu N1–N4 ngày 17/11/2026

| Mục | Kết quả | Bằng chứng |
|---|---|---|
| N1 — dân số | Đã kiểm tra 11.523 ô thiếu; giữ phần NoData/ngoài raster là chưa xác định. 101 ô có dữ liệu lấy mẫu theo các tỉnh khớp tổng raster, sai lệch lớn nhất 0.0 | `raster_population_check.csv`, `missing_population_by_province.csv` |
| N2 — ứng viên | Đã xử lý cả 9 ngoại lệ: sửa nhãn 4 điểm theo polygon duy nhất, loại 5 điểm ngoài polygon; giữ 2.935 ứng viên | `candidate_admin_resolution.csv`, `candidate_admin_exceptions.csv` |
| N3 — độ nhạy | Đã chạy 34 tỉnh × 3 tập trạm × 3 bán kính; kiểm tra tổng quốc gia, tính đơn điệu bán kính/tập trạm và đối chiếu khoảng cách | `coverage_by_province.csv`, `coverage_national.csv`, `indexed_distance_validation.csv` |
| N4 — bàn giao | Có hồ sơ, từ điển cập nhật, cấu hình v2, hash nguồn/bằng chứng và hướng dẫn chạy lại | `source_decisions_v2.json`, `selected_source_manifest.json`, `evidence_manifest.json`, README khảo sát |

Các kiểm tra tổng hợp đều đạt. Có 909 phép đối chiếu quyết định trong bán kính với cách tính mọi trạm trên mẫu ô; 819 kết quả ứng viên Đà Nẵng ở ba tập trạm được đối chiếu, sai lệch tối đa 9.09e-13. Đối soát dân số phân bổ và bao phủ giữa tỉnh–quốc gia đạt trong sai số số học. Các kiểm tra này không thay thế khảo sát thực địa.

Kết quả bao phủ quốc gia trên dân số có dữ liệu/phân bổ được:

| Bán kính | OPERATIONAL_CLEAN | INSTALLED_CLEAN | OPERATIONAL_WITH_SUSPECT |
|---|---:|---:|---:|
| 1 km | 53,8003% | 56,4185% | 53,8082% |
| 3 km | 81,7459% | 83,2995% | 81,7459% |
| 5 km | 90,8078% | 91,9066% | 90,8078% |

Không diễn giải các tỷ lệ này là tỷ lệ phục vụ đầy đủ dân số thực tế hoặc đáp ứng công suất sạc. Sự khác nhau giữa các tập trạm là thông tin độ nhạy phải giữ trong báo cáo.

Telemetry dùng bằng chứng quét toàn quốc v1 sau khi xác nhận hash archive/canonical không đổi; quy tắc thời gian không đổi. Không báo đã quét lại telemetry trong lần v2 này. D7 được đối soát qua phần dân số thiếu dòng đường theo tỉnh trong `province_readiness_v2.csv`. D8 đã có tiêu chí tính mới/ý nghĩa/baseline; yêu cầu công cụ/sản phẩm chi tiết còn chờ, không tự suy từ bài mẫu.

## 7. Bàn giao sang bước 3

**Bước 1 và bước 2 đã đủ cơ sở để bắt đầu thiết kế mô hình kho toàn quốc.** N1–N4 đã hoàn tất; thiếu dân số vẫn tồn tại và được quản lý bằng trạng thái/mẫu số rõ ràng, không bị che thành số 0. Cấu hình hiện hành là [source_decisions_v2.json](../03_Profile/source_decisions_v2.json).

- [Kết quả nghiệm thu](../03_Profile/results/step2_v2/national_validation.json).
- [Danh mục hash nguồn](../03_Profile/results/step2_v2/selected_source_manifest.json).
- [Hash bằng chứng và mã](../03_Profile/results/step2_v2/evidence_manifest.json).
- [Mã kiểm tra toàn quốc](../03_Profile/finalize_national_sources.py) và [hướng dẫn chạy lại](../03_Profile/README.md).
- [Từ điển nguồn và liên kết](TU_DIEN_NGUON_VA_LIEN_KET.md).

Bước 2 đã bàn giao các quy tắc này cho [mô hình logical bước 3](../02_Design/MO_HINH_LOGICAL.md). Trạng thái hiện hành và việc tiếp theo được theo dõi tại mục 5 của [quy trình](QUY_TRINH_TRIEN_KHAI.md).

Lịch sử: [hồ sơ v1 Đà Nẵng](CHOT_NGUON_DU_LIEU_V1_DA_NANG.md) và [cấu hình v1](../03_Profile/source_decisions_v1.json). Kết quả đánh giá phạm vi 2.931 ứng viên là mốc trước xử lý nhãn; không dùng số đó thay cho tập v2.
