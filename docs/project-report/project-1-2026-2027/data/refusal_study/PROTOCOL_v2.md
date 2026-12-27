# Thí nghiệm v2 (thay cho lần chạy chính trong PROTOCOL.md)
Viết ngày 14/12/2026, SAU khi xem kết quả lần 1 và TRƯỚC khi chạy lượt nào của lần 2.

**Vì sao chạy lại.** Lần 1 (600 lượt, giữ nguyên trong v1_frozen_at_braked_pose/) có lỗi cài đặt: sau khi bị chặn, hold và filter giữ ở q_cmd, là điểm robot phanh tới, có thể nằm dưới mặt bàn. Lệnh giữ vì thế bị chặn lặp lại mãi. Đã sửa: giữ ở lệnh cuối cùng được chấp nhận. Kết quả lần 1 về hold và filter không dùng để so sánh các cách.

**Đã biết trước khi chạy lần 2.** Lần 1, mức 5 mm: hold 20/60, project 30/60, replan 15/60, retreat 37/60, filter 15/60. Sau khi sửa có chạy thử 6 lượt (hold, filter; seed 7001-7003), không tính vào kết quả.

**Thay đổi.** Cảnh mới: seed 8001-8120 (120 cảnh). Chỉ mức 5 mm, vì ở 0 mm chỉ khoảng 15/60 lượt bị chặn. 5 cách x 120 = 600 lượt, thứ tự trộn ngẫu nhiên. Giữ nguyên mức 5 mm dù nó được chọn bằng bản hold cũ.

**Giữ nguyên.** Model, thời gian, định nghĩa thành công, giới hạn 200 lần chặn, quy tắc loại lượt; mốc so sánh hold; McNemar chính xác hai phía, Holm cho 4 phép so sánh, mức 0,05; Wilson 95%.

**Phụ, mô tả.** Số lượt kẹt (từ 20 lần bị chặn trở lên), số lượt dừng sớm, độ cao thấp nhất. Cùng seed vẫn có thể cho kết quả khác nhau giữa các lần chạy vì suy luận bất đồng bộ.
