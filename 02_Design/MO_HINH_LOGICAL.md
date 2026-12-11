# Bước 3 — Thiết kế mô hình kho dữ liệu trạm sạc

Trạng thái triển khai cập nhật ngày 24/11/2026 ở [mục 5 quy trình](../00_Documentation/QUY_TRINH_TRIEN_KHAI.md). Nội dung thiết kế dưới đây được lập trước khi tạo kho. Mô hình vật lý đã thực thi, phần SSAS hiện dùng kết quả tổng hợp bao phủ/phương án.

Ngày thiết kế: 18/11/2026. Đọc cùng [yêu cầu Q1–Q6 và K1–K9](../01_Requirements/YEU_CAU_NGHIEP_VU.md), [quyết định nguồn v2](../00_Documentation/CHOT_NGUON_DU_LIEU.md) và [cấu hình phân tích](../03_Profile/source_decisions_v2.json). Đây là thiết kế logical để bàn giao sang bước 4; chưa có bảng SQL hay cube.

## 1. Đi từ câu hỏi đến bảng

Người phụ trách chọn tỉnh, xem dân số còn xa mạng hiện hữu, rồi so sánh hai vị trí **ưu tiên khảo sát**. Kho giữ đủ 34 tỉnh theo bộ nguồn. Các báo cáo hạ tầng và hoạt động trả lời câu hỏi riêng; xếp hạng vị trí chỉ dựa trên dân số và vùng bao phủ giả định.

| Bước 1: cần trả lời | Bước 2: căn cứ | Bước 3: đọc kết quả ở đâu |
|---|---|---|
| Q1. Trạm phân bố ở đâu? | Danh mục trạm canonical, bộ lọc hạ tầng | F1: đếm trạm theo địa phương, trạng thái và một snapshot (K1) |
| Q2. Trong giờ có dữ liệu, có bao nhiêu xe đang sạc? | Telemetry nối mã file với `station_code` | F2: bình quân, đỉnh quan sát, số mẫu và thời gian có dữ liệu (K2) |
| Q3. Dân cư nào ngoài bán kính? | Ô WorldPop, địa giới, trọng số ô–xã, tọa độ trạm | F3 + bridge tạo mẫu số; F5 cho bản đồ và tỷ lệ (K3–K6) |
| Q4. Ở vùng thiếu bao phủ có các loại đường nào? | Đường OSM tổng hợp trong ô H3 | F4 theo nhóm đường, đối chiếu F5 ở cùng tập ô (K5, K9) |
| Q5. A hay B giúp bao phủ thêm nhiều dân hơn? | Ứng viên đã xác định tỉnh, mạng hiện hữu và dân số phân bổ | F6 tính phần mới và phần trùng; V1 so từng điểm, V2 so B0/B1/P (K7–K8) |
| Q6. Đổi bán kính thì sao? | Cùng bộ nguồn, cùng ứng viên, 1/3/5 km | So sánh các kịch bản F5, V1, V2; không cộng các kịch bản |

## 2. Grain: một dòng đại diện cho gì?

Các tổ hợp ghi ở cột grain là khóa duy nhất nghiệp vụ. Ký hiệu F là fact chi tiết lưu số đo; V là kết quả suy ra để báo cáo. Bước 4 có thể chọn lưu sẵn V để tăng tốc, nhưng không tạo nguồn số liệu độc lập.

| Fact | Grain (không được lặp) | Số đo hoặc thuộc tính đi cùng |
|---|---|---|
| F1 `FactStationSnapshot` | Một trạm × một snapshot trạm | Đếm trạm phân biệt; trạng thái, cờ nghi tọa độ, địa bàn và vị trí theo snapshot. Tập hạ tầng 19.017 khác tập bao phủ chính 15.739. |
| F2 `FactStationHour` | Một trạm × một ngày × một giờ địa phương × một phiên bản telemetry/quy tắc | `car_seconds`, `covered_seconds`, `sample_count`, `max_cars`. Chỉ tạo dòng giờ có quan sát. |
| F3 `FactCellPopulation` | Một ô H3 r8 có bản ghi nguồn × một phiên bản dân số | Lưu `population` đúng cấp ô, kể cả ô chưa phân bổ được. Không sinh thêm dòng F3 vì thay đổi địa giới. |
| F4 `FactCellRoad` | Một ô H3 × một phiên bản đường × một nhóm đường | Chiều dài mét từ cột `m_*` tương ứng; giữ 9 nhóm tách biệt. Ô không có dòng nguồn giữ trạng thái thiếu khi tra, khác 0 mét. |
| F5 `FactCellCoverage` | Một lần phân tích × một ô H3 × một xã được phân bổ | `population_allocated`, `covered_population`, `uncovered_population`, cờ trong bán kính và tình trạng dân số. Một dòng mỗi cặp ô–xã có bridge, bất kể bao nhiêu trạm phủ ô đó. |
| F6 `FactCandidateCellGain` | Một lần phân tích × một ứng viên × một ô trong bán kính của ứng viên × một xã thuộc tỉnh của ứng viên có phần trong ô | `reachable_population`, `additional_population`, `overlap_population`, tình trạng dân số. Chỉ lưu giao hợp lệ; không tạo mọi tổ hợp ứng viên × ô. |

**V1 — tổng hợp ứng viên:** một lần phân tích × một ứng viên hợp lệ. Bắt đầu từ danh mục ứng viên rồi tổng hợp F6, giữ cả điểm không tăng bao phủ. Công bố lợi ích **trên phần dân số có dữ liệu**; kèm số ô thiếu, phân biệt không có dân số đã biết trong bán kính với thiếu mẫu số cả tỉnh.

**V2 — so phương pháp:** một lần phân tích × một tỉnh × một phương pháp. Ghi ứng viên chọn (rỗng với B0), dân số nền, tăng thêm, sau bổ sung, tỷ lệ và trạng thái. Một tỉnh thiếu ứng viên vẫn có B0; B1/P để trống kết quả và ghi lý do. Không cộng V1/V2 với fact chi tiết.

## 3. Chiều dùng chung và bảng phân bổ

- **Trạm** định danh bằng `station_id`; giữ `station_code` để nối telemetry. Tên/loại dùng để lọc; trạng thái và địa bàn lịch sử phải theo phiên bản trạm dùng cho phép đo. F2 dùng tỉnh/xã theo bộ trạm tham chiếu, không khẳng định trạm đã ở đó trong mọi năm.
- **Địa lý:** `DimCell` là ô H3 r8, có tâm dùng tính khoảng cách; `DimCommune` là xã theo phiên bản địa giới (`maxa`); `DimProvince` là tỉnh cùng phiên bản (`matinh`). Một tỉnh có nhiều xã. Mã giữ dạng chuỗi, bảo toàn số 0 đầu. Lọc theo địa bàn gán cho trạm/ứng viên khác phân bổ dân số.
- **BridgeCellCommune:** một phiên bản địa giới × ô × xã, có trọng số diện tích `w`; tổng `w` theo ô trong phiên bản bằng 1. F5/F6 đã dùng `population × w`: không nhân trọng số lần hai. 234 ô dân số không nối được địa giới giữ riêng ở F3; xã không có bridge vẫn có trong danh mục với trạng thái ngoài phạm vi đo được.
- **Ứng viên:** `candidate_id` theo phiên bản tập ứng viên; giữ tọa độ, loại, tham chiếu gốc, mã tỉnh nguồn, tỉnh xác định bằng polygon và trạng thái chọn/loại. Giữ dấu vết cả 5 điểm bị loại; chỉ 2.935 điểm hợp lệ vào V1. Tỉnh so sánh là tỉnh đã xác định, kể cả 4 điểm được sửa nhãn.
- **Thời gian:** `DimDate` và `DimHour` là ngày/giờ quan sát UTC+7. **Phiên bản nguồn** ghi snapshot trạm, kỳ telemetry, năm dân số, bản đường, địa giới, bridge và tập ứng viên theo vai trò. Không dùng ngày chạy làm ngày quan sát.
- **Kịch bản** = một tập trạm nền và một bán kính 1/3/5 km, cùng quy tắc khoảng cách từ tâm ô. **Lần phân tích** tham chiếu đúng một kịch bản, bộ phiên bản nguồn, phiên bản quy tắc/mã và trạng thái kiểm tra. Khi nạp lại, chỉ một kết quả đạt được công bố cho mỗi cấu hình và bộ phiên bản. **Phương pháp** B0/B1/P là chiều của V2, độc lập với ba tập trạm nền. **Nhóm đường** là chiều riêng của F4.

## 4. Bus matrix và sơ đồ đọc nhanh

`●` dùng trực tiếp; `↳` suy qua quan hệ đã nêu; `–` không áp dụng. Cột địa bàn ghi cấp lọc, cột phiên bản gồm cả phiên bản kế thừa qua lần chạy.

| Phép đo | Trạm | Ngày/giờ | Ô | Địa bàn | Ứng viên | Nhóm đường | Phiên bản | Lần chạy → kịch bản | Phương pháp |
|---|---|---|---|---|---|---|---|---|---|
| F1 hạ tầng | ● | – | ● | xã/tỉnh trạm | – | – | ● | – | – |
| F2 hoạt động | ● | ● | – | xã/tỉnh trạm | – | – | ● | – | – |
| F3 dân số | – | – | ● | ↳ bridge | – | – | ● | – | – |
| F4 đường | – | – | ● | ↳ tập ô | – | ● | ● | – | – |
| F5 bao phủ | – | – | ● | xã → tỉnh | – | – | ↳ | ● | – |
| F6 lợi ích | – | – | ● | xã → tỉnh | ● | – | ↳ | ● | – |
| V1 ứng viên | – | – | – | tỉnh ứng viên | ● | – | ↳ | ● | – |
| V2 phương pháp | – | – | – | tỉnh so sánh | ↳ điểm chọn | – | ↳ | ● | ● |

Đây là mô hình nhiều fact dùng chung chiều (fact constellation); nhánh tỉnh → xã là phân cấp tách bảng, nên toàn mô hình không phải một star schema thuần. Mũi tên từ phía một sang phía nhiều, không phải trình tự ETL. V1/V2 là kết quả tổng hợp ở mục 2, không nối trực tiếp hai fact chi tiết trong báo cáo.

```mermaid
flowchart LR
  Station[Trạm] --> F1[FactStationSnapshot]
  Station --> F2[FactStationHour]
  DateDim[Ngày quan sát] --> F2
  HourDim[Giờ địa phương] --> F2
  Province[Tỉnh] --> Commune[Xã]
  Commune --> F1
  Commune --> F2
  Cell[Ô H3] --> F1
  Version[Phiên bản nguồn theo vai trò] --> F1
  Version --> F2
  Version --> F3[FactCellPopulation]
  Version --> F4[FactCellRoad]
  Version --> Bridge[BridgeCellCommune: w]
  Commune --> Bridge
  Cell --> Bridge
  Cell --> F3
  Cell --> F4
  RoadClass[Nhóm đường] --> F4
  Version --> Run[Lần phân tích]
  Scenario[Tập trạm và bán kính] --> Run
  Run --> F5[FactCellCoverage]
  Run --> F6[FactCandidateCellGain]
  Cell --> F5
  Commune --> F5
  Cell --> F6
  Commune --> F6
  Candidate[Ứng viên] --> F6
```

## 5. Quy tắc số đo cho SQL, SSAS và Power BI

**Đường nối dân số:** chọn đúng phiên bản bridge của lần phân tích, bắt đầu từ các cặp ô–xã rồi nối trái với F3 theo ô và đúng phiên bản dân số. Nhờ đó 11.523 ô có bridge nhưng thiếu bản ghi dân số vẫn có trạng thái chưa xác định ở F5 (và F6 nếu thuộc vùng ứng viên); 234 ô có dân số nhưng không có bridge vẫn ở F3 để đối soát. Không cộng trực tiếp dân số gốc sau khi nối bridge: ví dụ một ô 100 người giao hai xã với trọng số 0,6 và 0,4 phải cho 60 và 40, không phải 100 và 100.

K6 lưu dưới dạng tỷ số từ 0 đến 1 để khớp bằng chứng bước 2; báo cáo định dạng phần trăm đúng một lần (ví dụ 0,82 hiển thị 82%). Với Q6, thứ hạng chỉ áp dụng trong tập ứng viên nguồn đã tạo ở 3 km: khi đổi bán kính thì giữ nguyên tập điểm và tính lại lợi ích, không tuyên bố tìm được vị trí tối ưu ngoài tập đó.

| Chỉ tiêu | Phép tính đúng ở cấp đang xem | Trường hợp dễ sai |
|---|---|---|
| K1 | Đếm `station_id` phân biệt trong một snapshot và bộ lọc đã chọn | Không cộng nhiều snapshot hoặc dùng số mẫu telemetry để đếm trạm. |
| K2 | `SUM(car_seconds) / SUM(covered_seconds)`; đỉnh một trạm là `MAX(max_cars)`. Giữ số mẫu, giây có dữ liệu và số trạm quan sát để giải thích. | Đỉnh này không phải số xe sạc đồng thời toàn tỉnh. Giờ không có mẫu không tạo 0; mẫu số 0 trả NULL. |
| K3–K6 | Với một lần chạy: K3 = tổng dân số phân bổ đã biết; K4 = tổng phần đã phủ; K5 = K3 − K4; K6 = K4/K3. Tổng quốc gia cộng tử và mẫu rồi chia. | Không lấy trung bình tỷ lệ tỉnh. Ô thiếu dân số giữ NULL; nếu cả địa bàn không có mẫu số hợp lệ, không hiển thị tỷ lệ. |
| K7–K8 | Trong một tỉnh, một ứng viên và một lần chạy: phần dân số đã biết trong bán kính = phần mới K7 + phần đã có trạm phủ K8. Khi thêm một trạm, phần phủ sau = K4 trước + K7. | Không cộng lợi ích nhiều ứng viên, nhiều phương pháp, phiên bản hay bán kính. Khi chọn nhiều kịch bản, tách cột/dòng so sánh thay vì xuất tổng. |
| K9 | Lấy danh sách **ô phân biệt** cần xem từ F5 rồi tổng mét theo nhóm đường từ F4. Khi lọc tỉnh, nhãn là “chiều dài đường trong các ô giao địa bàn”; ô giao biên có thể thuộc hai tập ô. | Không nối thẳng từng dòng ô–xã với 9 nhóm đường để cộng dân số. Không cộng số mét các tỉnh thành tổng quốc gia; tính lại từ tập ô duy nhất. Thiếu bản ghi giữ NULL. |

F2 dùng UTC+7; mỗi mẫu giữ đến thời điểm sớm nhất giữa mẫu kế tiếp, cuối giờ và mốc +900 giây. Với mẫu cuối không có mẫu kế tiếp vẫn áp hai giới hạn còn lại. Giữ phần giây lẻ. Một giờ có đủ 3.600 giây-trạm cho mỗi trạm được quan sát trọn giờ; phần thiếu không có nghĩa là không có xe sạc.

F5 xét mọi trạm nền hợp lệ trên toàn quốc, gồm cả trạm sát biên ngoài tỉnh. Tâm ô chỉ cần nằm trong bán kính của **ít nhất một** trạm. F6 xét khoảng cách ứng viên–tâm ô theo cùng bán kính và cùng mạng nền, chỉ tính `pop × w` của các xã trong tỉnh đã xác định của ứng viên. Giữ đủ 34 tỉnh làm trục hiển thị, kể cả khi thiếu một lớp dữ liệu. Không dùng ngày telemetry để lọc năm dân số hoặc tái tạo trạng thái mạng theo giờ.

**B0** không thêm trạm. **B1** lấy ứng viên có `reachable_population` cao nhất. **P** lấy ứng viên có `additional_population` cao nhất. So trong cùng tỉnh, cùng lần chạy, cùng tập ứng viên; hòa điểm chọn `candidate_id` tăng dần. Việc P không thấp hơn B1 về K7 là hệ quả của tiêu chí chọn. Đường và hoạt động sạc bổ sung bối cảnh, không tham gia xếp hạng này.

## 6. Đối chiếu thiết kế và bàn giao

Ngày 18/11/2026 đã đối chiếu grain của các đầu ra báo cáo với [bộ bằng chứng bước 2](../03_Profile/results/step2_v2/national_validation.json): 306 dòng bao phủ cấp tỉnh (34 × 9 kịch bản), 26.415 dòng ứng viên (2.935 × 9), 918 dòng so phương pháp (34 × 9 × 3). Đây là số dòng **sau tổng hợp**, không phải số dòng F5/F6. Đã kiểm tra trên 26.415 dòng rằng phần mới + phần trùng khớp tổng trong bán kính với sai số dưới 0,00001 người.

Ví dụ từ [bảng so phương pháp](../03_Profile/results/step2_v2/baseline_method_comparison.csv): tỉnh mã `01`, tập `INSTALLED_CLEAN`, 1 km. B0 tăng 0; B1 chọn `cand-vietnam-06768`, tăng 0; P chọn `cand-vietnam-06810`, tăng khoảng **10.683 người**. Dashboard cần giữ nguyên nhãn tập trạm vì đây là kịch bản độ nhạy, không phải tập chính. Đây là kết quả khảo sát để sau này kiểm lại trong kho.

**Bước 4 nhận bàn giao:** cụ thể hóa khóa/kiểu dữ liệu, ràng buộc duy nhất theo grain, mapping của 7 nhóm nguồn, thứ tự nạp staging → chiều/bridge → fact → kết quả tổng hợp và chính sách công bố lần chạy. Khi triển khai, dùng các bảng đối chứng để kiểm tra lại K1–K9, cả khi lọc ô giao hai tỉnh, đổi bán kính, thiếu dân số/đường hoặc thiếu giờ quan sát. Việc chạy DDL, nạp dữ liệu và kiểm thử cube thuộc các bước sau.
