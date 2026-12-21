# Thí nghiệm: VLA nên phản ứng thế nào khi lớp an toàn chặn lệnh?
Viết ngày 13/12/2026, trước khi chạy bất kỳ lượt nào của thí nghiệm này.

**Câu hỏi.** Khi SmolVLA suy luận bất đồng bộ và máy chủ chặn một lệnh vì ngón kẹp chạm mặt bàn, cách phản ứng nào giữ được tỉ lệ hoàn thành?

**Năm cách** (cùng model v4 bước 50.000, cùng máy chủ, cùng cảnh):
- hold: giữ khớp 10 nhịp, kẹp vẫn theo model.
- project: 10 nhịp tiếp theo gửi lệnh đã nâng lên sát trên mặt bàn.
- replan: bỏ các lệnh đang chờ, đợi model suy luận lại từ trạng thái thật.
- retreat: lùi 15 nhịp theo đường vừa đi rồi suy luận lại.
- filter: nâng mọi lệnh ngay trước khi gửi (bộ lọc an toàn thường dùng, làm mốc so sánh).

**Sai lệch độ cao.** Mọi lệnh của model bị hạ thấp b mm, mô phỏng lỗi đo độ cao bàn. Hai mức: 0 mm (tự nhiên) và b*.
Chọn b* trên 12 cảnh riêng (seed 6001-6012), chỉ dùng hold, thử 5, 10, 15 mm: lấy mức nhỏ nhất có ít nhất 9/12 lượt bị chặn; không mức nào đạt thì lấy 15 mm. Không nhìn kết quả của cách khác khi chọn.

**Chạy chính.** 60 cảnh (seed 7001-7060, ba màu luân phiên) x 5 cách x 2 mức = 600 lượt, thứ tự trộn ngẫu nhiên, mỗi lượt 40 giây. Bị chặn vì va chạm không làm dừng lượt (tối đa 200 lần); lệnh bị từ chối vì lý do khác vẫn dừng và tính là thất bại.

**Thước đo chính.** Tỉ lệ thành công ở mức b* (nhấc khối, đặt cách đích không quá 4 cm, đã nhả). **Phụ:** nhấc được, số lần bị chặn, số lượt dừng sớm, độ cao thấp nhất của ngón kẹp.

**So sánh.** Từng cách với hold trên cùng cảnh: McNemar chính xác hai phía, chỉnh Holm cho 4 phép so sánh, mức 0,05. Kèm khoảng Wilson 95%. "Dừng ngay khi bị chặn" tính từ chính các lượt hold: thành công và không bị chặn lần nào.

**Loại bỏ.** Chỉ loại lượt mà hệ thống không gửi được lệnh nào (sent = 0); chạy lại một lần, vẫn hỏng thì loại cảnh đó khỏi phép so sánh liên quan.

**Giới hạn biết trước.** Chỉ mô phỏng, một model, một loại việc, sai lệch là hằng số, và chỉ xét chặn do mặt bàn.
