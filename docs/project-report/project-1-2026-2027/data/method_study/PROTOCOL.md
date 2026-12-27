# So sánh 3 cách điều khiển (Đồ án 1) - ghi trước khi chạy, 20/12/2026
Cách: (1) `fixed` kịch bản cố định, không camera; (2) `pipeline` hiểu lệnh + camera + IK + kiểm tra + thử lại tối đa 2 lần; (3) SmolVLA v4 bước 50000, 40 s, cách xử lý từ chối `filter`.
Cảnh: seed 30000-30059, chưa dùng khi phát triển (phát triển: 10000-10099, 11000-11005, 700-705, 500-511).
 narrow = vị trí chuẩn ±2 cm (kiểu cảnh SmolVLA đã học); wide = bất kỳ chỗ nào trong tầm với.
Chỉ tiêu chính: tỉ lệ thành công theo vị trí thật trong mô phỏng (đã nhấc, cách đích <= 4 cm, đã thả). So sánh ghép cặp, McNemar chính xác, hiệu chỉnh Holm cho 4 phép so (pipeline với fixed, pipeline với SmolVLA; narrow, wide).
Phụ (chỉ pipeline): khối nhựa trơn, cảnh lab, xếp chồng (<= 2 cm), lon.
Không cân bằng: pipeline không bị giới hạn 40 s; báo cáo kèm thời gian. Pipeline biết trước màu, kích thước vật và vị trí camera.
