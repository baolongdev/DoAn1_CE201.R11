# Số liệu thí nghiệm (mô phỏng)

Bản sao các file kết quả từ `~/robotarm-vla/` trên máy chạy thí nghiệm. Mọi số liệu đều đo trong mô phỏng.

| Thư mục | Nội dung |
|---|---|
| `report_study/so-lieu.csv` | 2604 lượt chạy có chấm điểm, mỗi dòng một lượt (UTF-8, mở được bằng Excel) |
| `report_study/runs.json` | Cùng dữ liệu, dùng cho trang web `so-lieu.html` |
| `report_study/results/` | Kết quả từng lượt theo nhóm thí nghiệm (`*.wN.jsonl`, N = tiến trình chạy) |
| `report_study/perception.jsonl` | 11.200 phép đo nhận diện vật bằng camera |
| `report_study/PROTOCOL.md` | Cách làm thí nghiệm, viết trước khi chạy |
| `method_study/` | So sánh pipeline, kịch bản cố định và SmolVLA |
| `refusal_study/` | Thí nghiệm dừng và từ chối lệnh (chỉ giữ file tổng hợp) |
| `estop_load/`, `estop_check/` | Thí nghiệm dừng khẩn cấp khi đang cầm vật |

Không đưa lên git (quá nặng, chỉ có trên máy chạy): video (1,3 GB), dữ liệu chuyển động 25 Hz (`traces/`, 71 MB), dữ liệu SmolVLA, log từng lượt của `refusal_study` (1,2 GB).
