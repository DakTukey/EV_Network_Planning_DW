# Bước 6 · Nạp và kiểm kho toàn quốc

Ngày 23/11/2026, batch 2 đạt READY trên `(localdb)\MSSQLLocalDB`. Dữ liệu đến từ bảy nhóm tệp đã chốt của snapshot v2. Các CSV khảo sát được dùng làm đối chứng sau tính toán.

## Kiểm chứng lại F5 ngày 15/12/2026

**Đạt trên Visual Studio 2026 với SSIS 170.** Hai lượt chạy bằng lệnh Debug.Start (F5) đều hoàn tất cả 9 tác vụ, gồm 5 tác vụ gọi Python. Không có sự kiện OnError hay OnTaskFailed trong hai lượt. [Nhật ký SSIS](BUOC_6_PACKAGE.log) giữ cả lịch sử trước đó. Tìm theo mã lượt chạy để xem từng đoạn.

| Lượt chạy (giờ Việt Nam) | Mã thực thi | Kết quả |
|---|---|---|
| 04:20:11–04:20:56 | `4C875211-2768-4CF3-8062-F8C898C2BF2B` | PackageEnd, mã 0, 45 giây |
| 04:24:30–04:24:57 | `B8163C08-0901-4014-8FF4-1B270CFDE7A0` | Rebuild Solution thành công, PackageEnd mã 0, 27 giây |

Kết quả phù hợp với mục 4.2 của [báo cáo](../10_Report/BAO_CAO_TRAM_SAC_VIET_LAI.pdf). Package thử 128 ô rồi rollback, kiểm hash nguồn và tái sử dụng batch 2 READY. Data Flow đếm 234 ô dân số chưa có phân bổ xã, khớp truy vấn SQL độc lập. Chín RunKey 1–9 vẫn PUBLISHED. [Kết quả sau F5](BUOC_6_KET_QUA.json) khớp lần trước ở mọi trường trừ thời điểm kiểm tra, gồm số dòng sáu fact, 306 dòng bao phủ, 26.415 dòng ứng viên, 918 dòng phương án và kiểm thử ẩn run lỗi. Thời gian trên chỉ áp dụng khi chạy lại cùng snapshot.

**Vì sao lần kiểm trước báo lỗi?** DTExec 17 độc lập ở thư mục SQL Server trên máy thiếu `DTS\Tasks\Microsoft.SqlServer.ExecProcTask.dll` và trả 0xC001F02A khi nạp năm tác vụ. Phần mở rộng Visual Studio có thư viện này và chạy bằng `SSIS\170\Binn\DtsDebugHost.exe`. Lối mở mới kiểm tra môi trường này trước khi mở solution. Giữ nguyên package, mã Python và cấu hình SQL Server. Cách chạy độc lập bằng DTExec trên máy này vẫn chưa khả dụng.

Hai cảnh báo trong Data Flow liên quan đến bộ đếm hiệu năng không khả dụng và cột `h3_r8` không được dùng ở bước sau. Row Count đếm dòng và ghi vào `User::UnallocatedCells`. Tác vụ SQL tiếp theo sẽ báo lỗi nếu số đếm khác 234. Cả hai lượt đều qua bước này.

## Mở project và xem kết quả

Nhấp đúp [Mo_SSIS.cmd](../06_SSIS/Mo_SSIS.cmd) để kiểm tra đường dẫn dự án, thư viện Python, kết nối LocalDB và mở đúng Visual Studio. Chọn `Load_EVPlanning.dtsx` rồi nhấn **F5**. Khi chạy xong, dùng **Shift+F5** để rời chế độ debug. Nếu solution đã mở, dùng trực tiếp cửa sổ đó.

1. Trong Visual Studio có phần mở rộng Integration Services, mở [EVPlanning_ETL.slnx](../06_SSIS/EVPlanning_ETL.slnx), rồi mở [Load_EVPlanning.dtsx](../06_SSIS/Load_EVPlanning.dtsx). Control Flow thể hiện thứ tự tiếp nhận, nạp fact, tính kịch bản và kiểm báo cáo. Nhấp đúp **Count population cells outside commune allocation** để xem Data Flow gồm ADO NET Source và Row Count. Tác vụ kế tiếp kiểm kết quả bằng 234.
2. Để chạy lại trên máy đã triển khai, chọn package và nhấn F5. Hai biến User::ProjectDir và User::PythonExe chỉ đến thư mục dự án và Python 3.12. Dùng tài khoản Windows sở hữu LocalDB. SSIS dùng ADO.NET cho các tác vụ SQL và Data Flow. Execute Process Task gọi [bộ đọc nguồn](../04_ETL/load.py), [xử lý các fact nền](../04_ETL/warehouse.py) và [tính bao phủ, đối soát](../04_ETL/scenarios.py). Python dùng ODBC Driver 17 và các thư viện của workspace trong tmp/step2_libs và tmp/hf_audit_libs. Khi chuyển máy cần cấu hình lại các đường dẫn và thư viện.
3. Trong SSMS mở EVPlanning_DW → Views → dbo.vMethodComparison để xem 918 kết quả. Dùng DimProvince và DimScenario qua AnalysisRun để đọc tên tỉnh, tập trạm nền và bán kính.

## Dữ liệu đã ghi

| Fact | Dòng trong kho |
|---|---:|
| FactStationSnapshot | 19.017 |
| FactStationHour | 6.633.126 |
| FactCellPopulation | 303.319 |
| FactCellRoad | 2.295.468 |
| FactCellCoverage | 3.557.484 |
| FactCandidateCellGain | 1.498.998 |

FactStationHour có 2.211.042 dòng cho mỗi ngưỡng giữ mẫu 300, 900 và 1.800 giây. Chọn ngưỡng 900 giây khi tính chỉ tiêu chính. Mỗi profile đối soát được 18.038.335 quan sát của 18.818 trạm.

## Bằng chứng nghiệm thu

- Nạp thử 128 ô dân số, tra lại mã và giá trị ngay trong staging, sau đó rollback lô thử. Batch chính ghi đủ 7 bảng staging, trong đó Observation có 18.630.532 dòng. Đã kiểm từng quyết định địa bàn ứng viên, từng số đo đường và tổng xe-giây, giây quan sát cho cả ba profile. [Đối soát nền](BUOC_6_DOI_SOAT_NEN.json).
- 9 lần phân tích đã công bố. Đối chiếu khóa và số đo của 306 dòng bao phủ tỉnh, 26.415 dòng lợi ích ứng viên và 918 dòng B0/B1/P. Ngưỡng sai số tuyệt đối là 0,00001 người và 0,000000001 cho tỷ lệ. Ứng viên chọn khớp theo mã. Phép thử lỗi tạo một run với một dòng bao phủ, đánh FAILED, kiểm bốn view ẩn run đó và bản công bố trước còn đọc được, rồi rollback dữ liệu thử. [Kết quả trên LocalDB](BUOC_6_KET_QUA.json).
- Visual Studio 18.10.3 build project thành công. Lần nạp đầu thực thi các pha Python trực tiếp trên LocalDB. Sau đó chạy lại toàn bộ package bằng debugger của Visual Studio trên cùng snapshot. Package kiểm manifest, dùng lại batch và fact đã hoàn thành, thực thi Data Flow, đối soát lại và kết thúc thành công với cùng chín RunKey. [Nhật ký sự kiện SSIS](BUOC_6_PACKAGE.log).
- DTExec 13 độc lập trên máy xác thực được package nhưng khi thực thi báo cần cài thêm Integration Services Standard hoặc cao hơn. Cách chạy đã kiểm thành công trên máy này là Visual Studio F5. Chạy định kỳ bằng dịch vụ và kết nối SSAS thực tế cần môi trường triển khai tương ứng.

Các tổng đối chứng và quy tắc tái sử dụng trong đợt này áp dụng cho snapshot đã đóng băng. Nguồn hoặc quy tắc mới cần cập nhật phiên bản, mapping và đối chứng trước khi nạp lại. Xem [kết quả kiểm tra trước bảo vệ](KIEM_TRA_BAO_VE_2026-12-15.md).
