# Thí nghiệm bổ sung cho báo cáo (viết trước khi chạy, 20/12/2026)
Toàn bộ trong mô phỏng. Thành công đọc từ vị trí thật của vật: đã nhấc, cách đích <= 4 cm (xếp chồng <= 2 cm), nằm đúng độ cao, đã thả tay.
Seed mới (40000 trở lên), chưa dùng lúc phát triển. Thứ tự chạy xáo trộn. Không sửa phương pháp sau khi xem kết quả. Lượt hỏng do máy chủ chạy lại, không tính là kết quả.

| Nhóm | Câu hỏi | Điều kiện | Lượt |
|---|---|---|---|
| ablation | Mỗi thành phần đóng góp bao nhiêu? | đủ / bỏ thử lại / bỏ kiểm tra / bỏ camera, x cao su (ma sát 1,0) và nhựa (0,35); cùng 60 cảnh | 480 |
| calibration | Chịu được camera lệch bao nhiêu? | lệch 0, 5, 10, 15, 20, 30 mm, hướng ngẫu nhiên; cùng 40 cảnh | 240 |
| friction | Vật trơn tới đâu thì rơi? | ma sát 0,1 ... 1,0; cùng 40 cảnh | 280 |
| mass | Nặng tới đâu thì rơi (kẹp 2 N)? | 30 ... 300 g; cùng 30 cảnh | 180 |
| workspace | Gắp được ở đâu trên bàn? | lưới 12 x 11 vị trí x 2 | 264 |
| repeat | Cùng một cảnh, kết quả có lặp lại? | 3 cảnh x 30 | 90 |
| long | Lệnh nhiều bước | xếp tháp 3 khối; chia 3 khối về 3 chỗ; 40 cảnh | 80 |
| stop | Dừng nhanh tới đâu? | lệnh dừng / E-stop lúc đang chuyển động | 60 |
| refuse | Có từ chối đúng lúc? | thiếu vật / chỗ đặt có vật / ngoài tầm / câu không hiểu | 60 |
| fuzz | Máy chủ có chặn lệnh nguy hiểm? | 20 x 15 đích khớp ngẫu nhiên | 300 đích |
| ik | Tầm với và sai số IK | lưới 784 điểm ở độ cao gắp + 200 điểm ngẫu nhiên | 984 điểm |
| perception | Sai số camera theo nhiễu | 400 cảnh x 7 điều kiện | 11200 vật |
| smolvla | v5 trên cùng cảnh; tiến bộ theo số bước train của v4 | v5: 120; v4 ở 5k/10k/20k/30k/40k: 150 | 270 |

Chỉ tiêu chính của ablation: so "đủ" với từng biến thể bằng McNemar ghép cặp, hiệu chỉnh Holm cho 6 phép so. Các nhóm khác là mô tả, kèm khoảng tin cậy Wilson 95%.
`verify` và `retries` trong code ứng với "kiểm tra" và "thử lại"; "bỏ kiểm tra" cũng bỏ thử lại vì không biết mình hỏng; "bỏ camera" dùng vị trí chuẩn cố định.
