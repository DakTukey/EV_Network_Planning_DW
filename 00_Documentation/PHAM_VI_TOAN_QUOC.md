# Quyết định phạm vi toàn quốc

Ngày ghi nhận: 16/11/2026. Người dùng chốt phạm vi cả nước sau khi xem đánh giá dữ liệu toàn quốc.

## Phạm vi hiện hành

Hệ thống hỗ trợ phân tích các địa phương Việt Nam trong bộ dữ liệu, xem tổng quan và lọc tỉnh/thành. Hiện địa giới nguồn gồm 34 tỉnh/thành; phép thử mới xác nhận cả 34 có trạm nền, dân số có dữ liệu/phân bổ được và ứng viên đem lại lợi ích tại 3 km. Vì vậy hiện chưa có căn cứ loại toàn bộ tỉnh nào chỉ vì không có đầu vào chính.

So sánh B0–B1–P theo từng tỉnh, cùng tập nguồn, bán kính và số trạm thêm bằng một. Tập trạm dùng tính khoảng cách vẫn giữ toàn quốc để tránh sai tại biên. Đà Nẵng là trường hợp đã kiểm tra sâu, không còn là giới hạn chức năng của hệ thống.

## Quy tắc cho phần thiếu dữ liệu

- Giữ danh mục địa phương đầy đủ theo phiên bản địa giới. Chỉ tiêu không tính được hiển thị “Chưa đủ dữ liệu”, không thay bằng 0 hoặc làm địa phương biến mất khỏi báo cáo.
- Không có trạm trong tỉnh: vẫn có thể tính bao phủ từ trạm lân cận ngoài tỉnh, nếu các nguồn còn lại đủ.
- Không có ứng viên hợp lệ: vẫn phân tích hiện trạng/bao phủ; phần so sánh bổ sung trạm ghi “Chưa có ứng viên hợp lệ”.
- Không có telemetry: vẫn phân tích hạ tầng/bao phủ; hoạt động sạc ghi thiếu quan sát.
- Thiếu dân số hoặc liên kết địa giới: chỉ tính trên phần hợp lệ, ghi rõ mẫu số và phần chưa xác định; nơi không có mẫu số hợp lệ không công bố tỷ lệ.
- Chỉ loại bản ghi hoặc phần phép tính không đáp ứng điều kiện, có lý do và số lượng đối soát. Không tự động loại cả tỉnh vì thiếu một lớp dữ liệu.

## Trạng thái triển khai

Quyết định này thay phạm vi Đà Nẵng trong hồ sơ nguồn v1. Hồ sơ v1 và cấu hình `source_decisions_v1.json` được giữ làm bằng chứng đã kiểm tra cho Đà Nẵng; không coi đó là cấu hình toàn quốc đã hoàn thiện.

Cập nhật 17/11/2026: bước 2 toàn quốc đã hoàn thành trong [hồ sơ nguồn](CHOT_NGUON_DU_LIEU.md). Đã có cấu hình v2, bằng chứng raster toàn quốc, quyết định ứng viên và các tập trạm so sánh. Việc tiếp theo là bước 3 — thiết kế mô hình kho.

Cơ sở: [đánh giá phạm vi thực nghiệm](DANH_GIA_PHAM_VI_THUC_NGHIEM.md).
