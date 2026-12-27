# Thí nghiệm v3: bộ lọc có tính quãng đường phanh
Viết ngày 14/12/2026, sau khi chạy thử trên seed 7001-7012 và TRƯỚC khi chạy lượt nào của phần chính.

**Lý do.** Ghi chi tiết 12 lượt filter (5.078 lệnh): cả 30 lần bị chặn đều là "không kịp phanh", 0 lần do điểm đích. Filter chỉ kiểm tra điểm đích nên bỏ sót cả 30.

**Cách mới (brake).** Nâng lệnh sao cho cả điểm đích và điểm robot sẽ phanh tới (đích + v|v|/2a, v là tốc độ khớp đo được, ngoại suy 40 ms) đều cao hơn bàn 2 mm. Đây là quy tắc kiểm tra của máy chủ, đưa lên phía VLA để sửa lệnh trước khi gửi.

**Giả thuyết chính.** brake có ít cảnh bị chặn hơn filter.
**Các cách.** brake; filter (biên 2 mm); wide (như filter, biên 8 mm, để xem chỉ tăng biên có đủ không); hold.
**Biên của wide.** Thử 5 và 8 mm trên 12 cảnh: cùng 7/12 cảnh bị chặn, chọn 8 mm vì tổng số lần ít hơn (11 so với 18).
**Chạy thử, không tính vào kết quả.** Cảnh bị chặn: brake 3/12, filter 8/12, wide 7/12 ở cả hai biên. Thành công: brake 6, filter 9, wide8 7, wide5 1.

**Chạy chính.** Seed 9001-9150 (150 cảnh) x 4 = 600 lượt, bàn lệch 5 mm, trộn thứ tự; model, thời gian, giới hạn, quy tắc loại lượt như v2.
**Kiểm định.** brake so với từng cách kia trên cùng cảnh: McNemar chính xác hai phía, Holm cho 3 phép so sánh, mức 0,05. Làm cho (1) cảnh có bị chặn [chính] và (2) thành công [phụ]. Không thấy khác biệt về thành công KHÔNG có nghĩa là bằng nhau.
**Mô tả.** Tổng số lần bị chặn, lượt dừng sớm, độ cao thấp nhất, thời gian ngón kẹp dưới bàn. Biết trước: ngón kẹp vẫn có thể xuống dưới bàn vì khớp lệch 0,5-1 độ so với lệnh; không cách nào ở đây xử lý việc này.
