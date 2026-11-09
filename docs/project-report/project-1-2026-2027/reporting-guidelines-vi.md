# Nguyên tắc biên tập report Robot Arm/VLA

Tài liệu này chuyển các nguyên tắc viết report kỹ thuật thành quy tắc phù hợp với Đồ án 1 về điều khiển cánh tay robot 6 bậc tự do và bàn tay robot bằng lệnh ngôn ngữ tự nhiên kết hợp hình ảnh.

## Cấu trúc lập luận

Mỗi phần nên trả lời theo chuỗi:

```text
Câu hỏi kỹ thuật
→ Phương pháp và điều kiện
→ Bằng chứng đo được
→ Diễn giải có giới hạn
→ Hệ quả hoặc quyết định kỹ thuật
```

Không viết report như nhật ký phát triển theo tuần. Lịch sử thay đổi, lỗi debug và các lần tuning chỉ đưa vào phụ lục hoặc changelog nếu cần truy xuất.

## Phân loại thông tin

Mỗi nội dung đưa vào report phải thuộc ít nhất một nhóm:

- Định nghĩa phương pháp.
- Điều kiện thực nghiệm.
- Kết quả định lượng.
- Quan sát định tính.
- Diễn giải được hỗ trợ bởi dữ liệu.
- Quyết định kỹ thuật.
- Tài liệu nền hoặc tài liệu tham khảo.
- Giới hạn, thông tin cũ hoặc nội dung ngoài phạm vi.

File, hình ảnh, log hoặc bảng số liệu không tự động trở thành nội dung report. Chỉ giữ lại khi chúng giúp mô tả phương pháp, tái lập thí nghiệm, đánh giá bằng chứng hoặc giải thích quyết định kỹ thuật.

## Kỷ luật đối với tuyên bố

Phải phân biệt rõ:

- **Đo được:** success rate, pose error, latency, collision count, planning status.
- **Diễn giải:** hệ thống có dấu hiệu nhạy với camera, pose estimation hoặc workspace.
- **Nguyên nhân đã chứng minh:** chỉ dùng khi thiết kế thí nghiệm cô lập được biến gây ra hiện tượng.

Ưu tiên các cụm từ: “trong điều kiện được đánh giá”, “kết quả cho thấy”, “phù hợp với”, “gợi ý rằng”, “có thể liên quan đến” và “bằng chứng hiện có chưa đủ để kết luận”. Tránh các khẳng định tuyệt đối như “VLA tốt nhất”, “controller luôn ổn định” hoặc “nguyên nhân chắc chắn là...”.

## Quy tắc so sánh

So sánh parser, VLM/VLA, motion planner hoặc hand controller chỉ có giá trị trực tiếp khi giữ nguyên:

- robot model;
- scene và vật thể;
- camera và calibration;
- initial state;
- simulator timestep;
- số episode và evaluator;
- cửa sổ phân tích;
- các module không thuộc đối tượng so sánh.

Nếu điều kiện không tương đương, phải gọi đó là “bằng chứng độ nhạy” hoặc “quan sát độc lập”, không xếp hạng trực tiếp.

## Cách thảo luận hình và bảng

Mỗi hình cần trả lời ba câu hỏi:

1. Hình được tạo ra để kiểm tra điều gì?
2. Hành vi quan trọng nào được quan sát?
3. Hành vi đó có ý nghĩa gì đối với thiết kế robot?

Không chép lại toàn bộ số trong bảng vào đoạn văn. Chỉ nêu số liệu khi nó định nghĩa điều kiện, chứng minh khác biệt quan trọng, chỉ ra giới hạn hoặc hỗ trợ quyết định.

## Quy tắc cho Đồ án 1

Vì Đồ án 1 là baseline kỹ thuật, không được viết như đã huấn luyện hoặc đánh giá VLA nếu chưa có dataset và kết quả tương ứng. Các mục chưa đo phải ghi là “kết quả cần xác nhận”, “tiêu chí nghiệm thu” hoặc “giới hạn hiện tại”.

Kết luận phải giới hạn trong robot, simulator, camera, vật thể, tác vụ và controller đã đánh giá. Việc phát triển VLA, imitation learning, sim-to-real và điều khiển từng ngón tay thuộc phạm vi mở rộng của Đồ án 2 hoặc khóa luận.

## Kiểm tra trước khi nộp

- Công thức có khớp với implementation không?
- Cấu hình có khớp với lần chạy không?
- Bảng và hình có dùng cùng dataset không?
- Các run được so sánh có matched condition không?
- Đơn vị, frame tọa độ và thuật ngữ có nhất quán không?
- Câu đang là observation, interpretation hay causal claim?
- Kết luận có mạnh hơn bằng chứng không?
- Nội dung có đóng góp cho mục tiêu kỹ thuật không?
