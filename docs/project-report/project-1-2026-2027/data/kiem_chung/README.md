# Báo cáo kiểm chứng số liệu

Ngày kiểm: 28/12/2026. Đối tượng: hai bản báo cáo trong [`word/`](../../word) và bảng tổng hợp `report_study/runs.json`.

> Mọi kết quả trong báo cáo đều đo **trong mô phỏng**. Chưa có lượt nào chạy trên cánh tay robot thật.

## 1. Kết quả

| Việc kiểm | Kết quả |
|---|---|
| Đối chiếu từng lượt với tệp gốc | 6.892/6.892 lượt khớp |
| So `runs.json` với `so-lieu.csv` | Giống nhau từng ô, trừ cột video |
| Tính lại đạt hay không từ dữ liệu thô | 6.282 lượt, không lượt nào khác |
| Con số trong bảng và lời văn Chương 4 | 221 phép so, khớp cả 221 |
| TN18, lệnh trong Phụ lục A.3 | 296/298 (khối 256/258, hai câu lệnh 40/40) |

Mỗi lượt được so theo cảnh, câu lệnh, kết quả, số lần thử, sai số đặt và thời gian.

610 lượt không tính lại được kết quả, vì tệp gốc không ghi đủ đại lượng thô: 460 lượt thất bại của nhóm so sánh phương pháp và SmolVLA, 120 lượt dừng và từ chối, 30 lượt người dùng đáp "không". Với các lượt này, kết quả ghi trong tệp gốc được giữ nguyên. Với 410 lượt đạt của nhóm so sánh và SmolVLA, phép kiểm chỉ xét vật đã được nhấc và nằm đủ gần đích.

## 2. Cách chạy lại

Trong thư mục `data/`:

```bash
python3 kiem_chung/doi_chieu_luot.py     # chỉ cần Python 3
python3 kiem_chung/so_lieu_bang.py       # cần thêm numpy
```

Lệnh đầu phải kết thúc bằng `khớp toàn bộ`, lệnh sau bằng `221 phép so khớp, 0 lệch`.

## 3. Từng nhóm trong 6.892 lượt

| Nhóm | Bảng tổng hợp | Tệp gốc | Khớp | Đạt | Tính lại kết quả |
|---|---:|---:|---:|---:|---:|
| So sánh phương pháp | 480 | 480 | 480 | 350 | 350 |
| SmolVLA | 390 | 390 | 390 | 60 | 60 |
| Bỏ từng thành phần | 480 | 480 | 480 | 256 | 480 |
| Camera lệch | 240 | 240 | 240 | 200 | 240 |
| Độ trơn của khối | 280 | 280 | 280 | 172 | 280 |
| Lệnh nhiều bước | 80 | 80 | 80 | 69 | 80 |
| Khối lượng | 180 | 180 | 180 | 91 | 180 |
| Từ chối lệnh | 60 | 60 | 60 | 60 | 0 |
| Lặp lại cùng cảnh | 90 | 90 | 90 | 90 | 90 |
| Dừng khi đang chạy | 60 | 60 | 60 | 57 | 0 |
| Vùng làm việc | 264 | 264 | 264 | 244 | 264 |
| Bàn chưa sẵn sàng: bản cũ và bản 3 | 368 | 368 | 368 | 275 | 338 |
| Bản 3 và bản 3.1 | 576 | 576 | 576 | 484 | 576 |
| Bản 3.1 và bản 3.2 | 1032 | 1032 | 1032 | 1000 | 1032 |
| Lon 150 g, bản 3.1 và 3.2 | 360 | 360 | 360 | 183 | 360 |
| Lon 150 g, bản đầu, đo thêm | 180 | 180 | 180 | 47 | 180 |
| Bản 3.2 và bản 3.3 | 716 | 716 | 716 | 692 | 716 |
| Vùng làm việc, bản 3 và bản 3.1 | 1056 | 1056 | 1056 | 870 | 1056 |
| **Tổng** | 6892 | 6892 | 6892 | 5200 | 6282 |

Cột cuối là số lượt được tính lại kết quả từ dữ liệu thô.

## 4. Phiên bản mã, mô hình và cấu hình

| Kịch bản | Phiên bản hệ thống | Nhận dạng | Mô hình ngón kẹp |
|---|---|---|---|
| TN01 | Phiên bản đầu, kịch bản cố định, SmolVLA v4 và v5 | `method_study/PROTOCOL.md` | Cũ |
| TN02 đến TN04, TN10 (phiên bản đầu), TN11, TN13 | Phiên bản đầu | Commit `0ff13df` của `control` cộng phần chưa commit; mã băm từng tệp ở `report_study/code_version.txt` | Cũ |
| TN06, TN07 | Tầng hiểu lệnh v6, v7 | `vlm_study/code_version*.txt` | Cũ |
| TN08 | Tầng hiểu lệnh v7, v8 | Không có mã băm riêng; kết quả ở `round3/l1` | Không dùng |
| TN09 | Tầng hiểu lệnh v8, v9 | `round3/l1_v9/LOCKED.sha256` | Không dùng |
| TN12 | Kiểm tra va chạm của phiên bản cũ | `vlm_study/code_version.txt`, `vlm_study/code_version_obstacles_v2.txt` | Cũ |
| TN14 | Phiên bản cũ và 3 | `round3/test/LOCKED.sha256` | Cũ |
| TN15 | Phiên bản 3 và 3.1 | `round3/test31/LOCKED.sha256` | Cũ |
| TN16 | Phiên bản 3.1 và 3.2 | `round3/test32/LOCKED.sha256` | Cũ và đệm đàn hồi |
| TN17 | Phiên bản đầu, 3.1 và 3.2 | `round3/testcan/LOCKED.sha256` | Cũ, đệm đàn hồi, đệm đàn hồi có sửa lon lắc |
| TN18 | Phiên bản 3.2 và 3.3 | `round3/test33/LOCKED.sha256` | Đệm đàn hồi |
| TN19 | SmolVLA v4 | `refusal_study/PROTOCOL*.md`; các bước huấn luyện ghi trong `smolvla/luot.jsonl` | Cũ |

| Mô hình | Bản dùng |
|---|---|
| Qwen3-VL-2B-Instruct | Hugging Face, revision `89644892e4d85e24eaac8bacfd4f463576704203` |
| SmolVLM2-500M-Video-Instruct | Hugging Face, revision `4cde9d208e19519c36917aa170fffc7e381aa0ad` |
| SmolVLA v4 | Do nhóm huấn luyện, 50.000 bước |
| SmolVLA v5 | Do nhóm huấn luyện, học tiếp từ v4 thêm 90.000 bước |

Mã `control` đi kèm báo cáo là commit `5810fd1`. Mã này có thêm ba chỗ sửa sau khi đo TN18, nên không phải đúng mã đã khóa khi đo. Mã khóa của từng lần đo chỉ được lưu trên máy thí nghiệm; kho này giữ mã băm để đối chiếu.

## 5. Kiểm tra tự động

Chạy lại ngày 28/12/2026 trên `control` tại commit `5810fd1`:

| Phần | Kết quả |
|---|---|
| Máy chủ điều khiển (Rust) | 428 đạt, 0 lỗi, 1 bỏ qua |
| Hệ phân tầng (Python) | 242 bài, 0 lỗi, 1 bỏ qua |
| Giao diện web (Vitest) | 345 đạt, 0 lỗi |

Báo cáo ghi 238 bài Python vì đó là số của lần chạy ngày 26/12/2026; các bài thêm sau nằm trong commit ngày 27/12.

## 6. Thay đổi trong lần kiểm này

- Bổ sung `smolvla/luot.jsonl`: 471 lượt SmolVLA lấy từ tệp kết quả trên máy thí nghiệm. Trước đây ba số 0/35, 0/34 và 1/12 của mục 4.3.2 chưa có tệp dữ liệu trong kho.
- Mục 4.3.7 ghi thêm: độ hạ 19,2 mm và 0,04 mm là trung vị của các lượt còn giữ được khối (54 và 49 lượt). Nếu tính cả lượt rơi khối, hai số là 19,1 mm và 0,05 mm.

## 7. Phần chưa kiểm được chỉ bằng kho này

- Số cần dữ liệu chuyển động 25 Hz, chỉ có trên máy thí nghiệm. Đã tính lại trên máy đó và khớp: 16/1.912 lượt đạt khi tay còn khép; 242, 238, 255 và 257 lượt đạt đã thả ở TN16.
- Chưa tính lại độc lập: 91/91 và 78/78 câu của TN05; góc nghiêng trung vị 53, 64 và 19 độ; số lượt tuột "theo dữ liệu" của lon; độ lệch 40 và 46 mm; 5/9 và 0/9 lần rơi lon ở một cảnh; một số khoảng tin cậy tính bằng lấy mẫu lại.
- Bốn cách xử lý khi SmolVLA bị từ chối (77, 76, 83, 84 trên 150) chỉ đối chiếu với tệp tổng hợp.
- Biểu đồ được đối chiếu bằng mắt qua các nhãn số in trên hình, không đo lại từng cột.

## 8. Bảng đối chiếu từng con số

| Nhóm | Nội dung | Tệp nguồn | Trong báo cáo | Tính lại | Kết quả |
|---|---|---|---|---|---|
| So sánh | pipeline_narrow: đạt, nhấc, sai số đặt cm, giây | method_study/pipeline_narrow | 59/60 60/60 0,7 13,4 | 59/60 60/60 0,7 13,4 | khớp |
| So sánh | pipeline_narrow: KTC 95% | method_study/pipeline_narrow | 91-100 | 91-100 | khớp |
| So sánh | pipeline_wide: đạt, nhấc, sai số đặt cm, giây | method_study/pipeline_wide | 60/60 60/60 0,6 13,6 | 60/60 60/60 0,6 13,6 | khớp |
| So sánh | pipeline_wide: KTC 95% | method_study/pipeline_wide | 94-100 | 94-100 | khớp |
| So sánh | fixed_narrow: đạt, nhấc, sai số đặt cm, giây | method_study/fixed_narrow | 31/60 47/60 0,5 11,1 | 31/60 47/60 0,5 11,1 | khớp |
| So sánh | fixed_narrow: KTC 95% | method_study/fixed_narrow | 39-64 | 39-64 | khớp |
| So sánh | fixed_wide: đạt, nhấc, sai số đặt cm, giây | method_study/fixed_wide | 0/60 0/60 - 10,9 | 0/60 0/60 - 10,9 | khớp |
| So sánh | fixed_wide: KTC 95% | method_study/fixed_wide | 0-6 | 0-6 | khớp |
| So sánh | plastic_wide: đạt, nhấc, sai số đặt cm, giây | method_study/plastic_wide | 56/60 60/60 0,5 21,7 | 56/60 60/60 0,5 21,7 | khớp |
| So sánh | plastic_wide: KTC 95% | method_study/plastic_wide | 84-97 | 84-97 | khớp |
| So sánh | lab_wide: đạt, nhấc, sai số đặt cm, giây | method_study/lab_wide | 59/60 60/60 0,7 13,6 | 59/60 60/60 0,7 13,6 | khớp |
| So sánh | lab_wide: KTC 95% | method_study/lab_wide | 91-100 | 91-100 | khớp |
| So sánh | stack_wide: đạt, nhấc, sai số đặt cm, giây | method_study/stack_wide | 59/60 60/60 0,5 12,6 | 59/60 60/60 0,5 12,6 | khớp |
| So sánh | stack_wide: KTC 95% | method_study/stack_wide | 91-100 | 91-100 | khớp |
| So sánh | can_narrow: đạt, nhấc, sai số đặt cm, giây | method_study/can_narrow | 26/60 58/60 1,3 13,0 | 26/60 58/60 1,3 13,0 | khớp |
| So sánh | can_narrow: KTC 95% | method_study/can_narrow | 32-56 | 32-56 | khớp |
| SmolVLA | SmolVLA v4, cảnh quen | report_study/runs.json | 28/60 | 28/60 | khớp |
| SmolVLA | SmolVLA v5, cảnh quen | report_study/runs.json | 11/60 | 11/60 | khớp |
| SmolVLA | SmolVLA v4, cảnh lạ | report_study/runs.json | 0/60 | 0/60 | khớp |
| SmolVLA | SmolVLA v5, cảnh lạ | report_study/runs.json | 0/60 | 0/60 | khớp |
| SmolVLA | SmolVLA v4, 5 nghìn bước, cảnh quen | report_study/runs.json | 1/30 | 1/30 | khớp |
| SmolVLA | SmolVLA v4, 40 nghìn bước, cảnh quen | report_study/runs.json | 6/30 | 6/30 | khớp |
| SmolVLA | v4 50 nghìn bước trên 30 cảnh đó | report_study/runs.json | 12/30 | 12/30 | khớp |
| So sánh | McNemar pipeline và fixed, narrow: chỉ pipeline, chỉ bên kia | method_study/ | 29 1 | 29 1 | khớp |
| So sánh | McNemar pipeline và v4, narrow: chỉ pipeline, chỉ bên kia | method_study/ | 31 0 | 31 0 | khớp |
| So sánh | McNemar pipeline và fixed, wide: chỉ pipeline, chỉ bên kia | method_study/ | 60 0 | 60 0 | khớp |
| So sánh | McNemar pipeline và v4, wide: chỉ pipeline, chỉ bên kia | method_study/ | 60 0 | 60 0 | khớp |
| So sánh | mọi p sau Holm < 0,001 | method_study/ | True | True | khớp |
| So sánh | lon: số lượt hỏng, trong đó không còn thấy lon | method_study/can_narrow | 34 33 | 34 33 | khớp |
| Thành phần | full/rubber: đạt, báo nhầm | report_study/results/ablation | 59/60 0 | 59/60 0 | khớp |
| Thành phần | no_retry/rubber: đạt, báo nhầm | report_study/results/ablation | 49/60 0 | 49/60 0 | khớp |
| Thành phần | no_check/rubber: đạt, báo nhầm | report_study/results/ablation | 44/60 16 | 44/60 16 | khớp |
| Thành phần | no_camera/rubber: đạt, báo nhầm | report_study/results/ablation | 1/60 59 | 1/60 59 | khớp |
| Thành phần | full/plastic: đạt, báo nhầm | report_study/results/ablation | 46/60 0 | 46/60 0 | khớp |
| Thành phần | no_retry/plastic: đạt, báo nhầm | report_study/results/ablation | 29/60 0 | 29/60 0 | khớp |
| Thành phần | no_check/plastic: đạt, báo nhầm | report_study/results/ablation | 28/60 32 | 28/60 32 | khớp |
| Thành phần | no_camera/plastic: đạt, báo nhầm | report_study/results/ablation | 0/60 60 | 0/60 60 | khớp |
| Thành phần | p Holm ('no_retry', 'rubber') | report_study/results/ablation | 0,007 | 0,007 | khớp |
| Thành phần | p Holm ('no_check', 'rubber') | report_study/results/ablation | <0,001 | <0,001 | khớp |
| Thành phần | p Holm ('no_camera', 'rubber') | report_study/results/ablation | <0,001 | <0,001 | khớp |
| Thành phần | p Holm ('no_retry', 'plastic') | report_study/results/ablation | 0,007 | 0,007 | khớp |
| Thành phần | p Holm ('no_check', 'plastic') | report_study/results/ablation | 0,006 | 0,006 | khớp |
| Thành phần | p Holm ('no_camera', 'plastic') | report_study/results/ablation | <0,001 | <0,001 | khớp |
| Độ bền | calibration 0: đạt, % nhấc được | report_study/results/calibration | 40/40 100 | 40/40 100 | khớp |
| Độ bền | calibration 5: đạt, % nhấc được | report_study/results/calibration | 40/40 100 | 40/40 100 | khớp |
| Độ bền | calibration 10: đạt, % nhấc được | report_study/results/calibration | 40/40 100 | 40/40 100 | khớp |
| Độ bền | calibration 15: đạt, % nhấc được | report_study/results/calibration | 32/40 92 | 32/40 92 | khớp |
| Độ bền | calibration 20: đạt, % nhấc được | report_study/results/calibration | 27/40 98 | 27/40 98 | khớp |
| Độ bền | calibration 30: đạt, % nhấc được | report_study/results/calibration | 21/40 60 | 21/40 60 | khớp |
| Độ bền | friction 0.1: đạt, % nhấc được | report_study/results/friction | 0/40 0 | 0/40 0 | khớp |
| Độ bền | friction 0.2: đạt, % nhấc được | report_study/results/friction | 9/40 75 | 9/40 75 | khớp |
| Độ bền | friction 0.3: đạt, % nhấc được | report_study/results/friction | 11/40 75 | 11/40 75 | khớp |
| Độ bền | friction 0.4: đạt, % nhấc được | report_study/results/friction | 33/40 100 | 33/40 100 | khớp |
| Độ bền | friction 0.6: đạt, % nhấc được | report_study/results/friction | 39/40 100 | 39/40 100 | khớp |
| Độ bền | friction 0.8: đạt, % nhấc được | report_study/results/friction | 40/40 100 | 40/40 100 | khớp |
| Độ bền | friction 1.0: đạt, % nhấc được | report_study/results/friction | 40/40 100 | 40/40 100 | khớp |
| Độ bền | mass 0.03: đạt, % nhấc được | report_study/results/mass | 6/30 100 | 6/30 100 | khớp |
| Độ bền | mass 0.06: đạt, % nhấc được | report_study/results/mass | 30/30 100 | 30/30 100 | khớp |
| Độ bền | mass 0.1: đạt, % nhấc được | report_study/results/mass | 29/30 100 | 29/30 100 | khớp |
| Độ bền | mass 0.15: đạt, % nhấc được | report_study/results/mass | 22/30 87 | 22/30 87 | khớp |
| Độ bền | mass 0.2: đạt, % nhấc được | report_study/results/mass | 2/30 33 | 2/30 33 | khớp |
| Độ bền | mass 0.3: đạt, % nhấc được | report_study/results/mass | 2/30 37 | 2/30 37 | khớp |
| Định vị | số phép đo | perception.jsonl | 11200 | 11200 | khớp |
| Định vị | plain red_cube: thấy, trung vị, P95, góc | perception.jsonl | 400/400 1,15 1,99 0,82 | 400/400 1,15 1,99 0,82 | khớp |
| Định vị | plain blue_cube: thấy, trung vị, P95, góc | perception.jsonl | 400/400 1,10 2,01 0,80 | 400/400 1,10 2,01 0,80 | khớp |
| Định vị | plain green_cube: thấy, trung vị, P95, góc | perception.jsonl | 400/400 1,10 2,19 0,83 | 400/400 1,10 2,19 0,83 | khớp |
| Định vị | plain can: thấy, trung vị, P95, góc | perception.jsonl | 400/400 1,91 3,56 | 400/400 1,91 3,56 | khớp |
| Định vị | lab red_cube: thấy, trung vị, P95, góc | perception.jsonl | 400/400 1,17 2,24 0,84 | 400/400 1,17 2,24 0,84 | khớp |
| Định vị | lab blue_cube: thấy, trung vị, P95, góc | perception.jsonl | 400/400 1,32 2,43 0,83 | 400/400 1,32 2,43 0,83 | khớp |
| Định vị | lab green_cube: thấy, trung vị, P95, góc | perception.jsonl | 400/400 1,32 2,40 0,80 | 400/400 1,32 2,40 0,80 | khớp |
| Định vị | lab can: thấy, trung vị, P95, góc | perception.jsonl | 377/400 1,61 3,22 | 377/400 1,61 3,22 | khớp |
| Hiểu lệnh v6 | thuong: n, luật, luật+camera+VLM | vlm_study/test.jsonl | 200 200 (0) 200 (0) | 200 200 (0) 200 (0) | khớp |
| Hiểu lệnh v6 | khong_gian: n, luật, luật+camera+VLM | vlm_study/test.jsonl | 201 0 (0) 201 (0) | 201 0 (0) 201 (0) | khớp |
| Hiểu lệnh v6 | ngu_nghia: n, luật, luật+camera+VLM | vlm_study/test.jsonl | 240 0 (0) 179 (1) | 240 0 (0) 179 (1) | khớp |
| Hiểu lệnh v6 | tu_choi: n, luật, luật+camera+VLM | vlm_study/test.jsonl | 320 320 (0) 266 (54) | 320 320 (0) 266 (54) | khớp |
| Hiểu lệnh v6 | tổng | vlm_study/test.jsonl | 961 520 (0) 846 (55) | 961 520 (0) 846 (55) | khớp |
| Hiểu lệnh v6 | giây trung vị khi tầng mới chạy | vlm_study/test.jsonl | 0,42 | 0,42 | khớp |
| Hiểu lệnh v7 | bộ A v6: tổng đúng (sai) | vlm_study/v7/v6_A.jsonl | 841 (53) | 841 (53) | khớp |
| Hiểu lệnh v7 | bộ A v7: tổng đúng (sai) | vlm_study/v7/v7_A.jsonl | 922 (5) | 922 (5) | khớp |
| Hiểu lệnh v7 | bộ B v6: tổng đúng (sai) | vlm_study/v7/v6_B.jsonl | 481 (72) | 481 (72) | khớp |
| Hiểu lệnh v7 | bộ B v7: tổng đúng (sai) | vlm_study/v7/v7_B.jsonl | 498 (10) | 498 (10) | khớp |
| Hiểu lệnh v7/v8 | bộ C khong_gian: n, v7 đúng, sai, v8 đúng, sai, hỏi | round3/l1/*_C | 125 54 33 125 0 0 | 125 54 33 125 0 0 | khớp |
| Hiểu lệnh v7/v8 | bộ C ngu_nghia: n, v7 đúng, sai, v8 đúng, sai, hỏi | round3/l1/*_C | 360 210 65 52 44 224 | 360 210 65 52 44 224 | khớp |
| Hiểu lệnh v7/v8 | bộ C tu_choi: n, v7 đúng, sai, v8 đúng, sai, hỏi | round3/l1/*_C | 240 156 84 120 6 114 | 240 156 84 120 6 114 | khớp |
| Hiểu lệnh v7/v8 | bộ C tổng: n, v7 đúng, sai, v8 đúng, sai, hỏi | round3/l1/*_C | 725 420 182 297 50 338 | 725 420 182 297 50 338 | khớp |
| Hiểu lệnh v7/v8 | bộ A thuong: n, v7 đúng, sai, v8 đúng, sai, hỏi | round3/l1/*_A | 100 100 0 100 0 0 | 100 100 0 100 0 0 | khớp |
| Hiểu lệnh v7/v8 | bộ A khong_gian: n, v7 đúng, sai, v8 đúng, sai, hỏi | round3/l1/*_A | 83 83 0 83 0 0 | 83 83 0 83 0 0 | khớp |
| Hiểu lệnh v7/v8 | bộ A ngu_nghia: n, v7 đúng, sai, v8 đúng, sai, hỏi | round3/l1/*_A | 120 105 0 93 0 27 | 120 105 0 93 0 27 | khớp |
| Hiểu lệnh v7/v8 | bộ A tu_choi: n, v7 đúng, sai, v8 đúng, sai, hỏi | round3/l1/*_A | 160 160 0 160 0 0 | 160 160 0 160 0 0 | khớp |
| Hiểu lệnh v7/v8 | bộ A tổng: n, v7 đúng, sai, v8 đúng, sai, hỏi | round3/l1/*_A | 463 448 0 436 0 27 | 463 448 0 436 0 27 | khớp |
| Hiểu lệnh v7/v8 | bộ B khong_gian: n, v7 đúng, sai, v8 đúng, sai, hỏi | round3/l1/*_B | 37 15 2 37 0 0 | 37 15 2 37 0 0 | khớp |
| Hiểu lệnh v7/v8 | bộ B ngu_nghia: n, v7 đúng, sai, v8 đúng, sai, hỏi | round3/l1/*_B | 100 73 0 82 0 18 | 100 73 0 82 0 18 | khớp |
| Hiểu lệnh v7/v8 | bộ B tu_choi: n, v7 đúng, sai, v8 đúng, sai, hỏi | round3/l1/*_B | 160 160 0 160 0 0 | 160 160 0 160 0 0 | khớp |
| Hiểu lệnh v7/v8 | bộ B tổng: n, v7 đúng, sai, v8 đúng, sai, hỏi | round3/l1/*_B | 297 248 2 279 0 18 | 297 248 2 279 0 18 | khớp |
| Hiểu lệnh v9 | câu kín thuong: n, v8 đúng, sai, v9 đúng, hỏi, từ chối nhầm, sai | round3/l1_v9/*_kin | 36 4 0 14 5 17 0 | 36 4 0 14 5 17 0 | khớp |
| Hiểu lệnh v9 | câu kín vi_tri: n, v8 đúng, sai, v9 đúng, hỏi, từ chối nhầm, sai | round3/l1_v9/*_kin | 24 0 2 9 7 8 0 | 24 0 2 9 7 8 0 | khớp |
| Hiểu lệnh v9 | câu kín mo_ta: n, v8 đúng, sai, v9 đúng, hỏi, từ chối nhầm, sai | round3/l1_v9/*_kin | 24 1 2 12 5 7 0 | 24 1 2 12 5 7 0 | khớp |
| Hiểu lệnh v9 | câu kín khac: n, v8 đúng, sai, v9 đúng, hỏi, từ chối nhầm, sai | round3/l1_v9/*_kin | 12 1 0 5 1 6 0 | 12 1 0 5 1 6 0 | khớp |
| Hiểu lệnh v9 | câu kín tu_choi: n, v8 đúng, sai, v9 đúng, hỏi, từ chối nhầm, sai | round3/l1_v9/*_kin | 18 18 0 17 1 0 0 | 18 18 0 17 1 0 0 | khớp |
| Hiểu lệnh v9 | câu kín hoi_lai: n, v8 đúng, sai, v9 đúng, hỏi, từ chối nhầm, sai | round3/l1_v9/*_kin | 6 0 0 4 0 2 0 | 6 0 0 4 0 2 0 | khớp |
| Hiểu lệnh v9 | câu kín tổng: n, v8 đúng, sai, v9 đúng, hỏi, từ chối nhầm, sai | round3/l1_v9/*_kin | 120 24 4 61 19 40 0 | 120 24 4 61 19 40 0 | khớp |
| Hiểu lệnh v9 | v9 hỏi lại với cách hiểu đúng | round3/l1_v9 | 18 | 18 | khớp |
| Hiểu lệnh v9 | p đúng ngay; p làm sai (bản cũ ghi 0,12) | round3/l1_v9 | <0,001 0,125 | <0,001 0,125 | khớp |
| Hiểu lệnh v9 | v9 bộ A | round3/l1_v9/v9_A | 462/463 | 462/463 | khớp |
| Hiểu lệnh v9 | v9 bộ B | round3/l1_v9/v9_B | 296/297 | 296/297 | khớp |
| Hiểu lệnh v9 | v9 bộ C | round3/l1_v9/v9_C | 684/725 | 684/725 | khớp |
| Hiểu lệnh v6 | chạy trọn: vị trí, mô tả, không có | layer_study/multimodal | ['12/12', '4/6', '9/12'] | ['12/12', '4/6', '9/12'] | khớp |
| Vật cản | kiểm tra cũ: chạm-chặn, chạm-lọt, thừa, cho chạy | layer_study/obstacles | 1 0 63 135 | 1 0 63 135 | khớp |
| Vật cản | kiểm tra mới, cảnh mới | obstacles_v2 | 2 0 50 146 | 2 0 50 146 | khớp |
| Bản 3 | detour: bản cũ, bản 3, p, va cũ, va 3, giây | round3/test | 13/40 36/40 <0,001 26 0 16 | 13/40 36/40 <0,001 26 0 16 | khớp |
| Bản 3 | occupied: bản cũ, bản 3, p, va cũ, va 3, giây | round3/test | 0/15 14/15 <0,001 0 0 38 | 0/15 14/15 <0,001 0 0 38 | khớp |
| Bản 3 | covered: bản cũ, bản 3, p, va cũ, va 3, giây | round3/test | 0/15 14/15 <0,001 0 0 36 | 0/15 14/15 <0,001 0 0 36 | khớp |
| Bản 3 | hemmed: bản cũ, bản 3, p, va cũ, va 3, giây | round3/test | 0/15 14/15 <0,001 0 0 30 | 0/15 14/15 <0,001 0 0 30 | khớp |
| Bản 3 | plain: bản cũ, bản 3, p, va cũ, va 3, giây | round3/test | 40/40 39/40 1,000 0 0 14 | 40/40 39/40 1,000 0 0 14 | khớp |
| Bản 3 | tắt xử lý khi bị chặn; chỉ đủ, chỉ tắt; p | round3/test | 29/40 9 2 0,065 | 29/40 9 2 0,065 | khớp |
| Bản 3 | đáp không; câu nêu mục tiêu; đổi một chữ | round3/test | 30/30 17/18 29/30 | 30/30 17/18 29/30 | khớp |
| Bản 3 | tổng lượt; bản 3 hỏng; hỏng sau tuột; rơi khi mang 3; cũ | round3/test | 368 10 7 43/173 21/125 | 368 10 7 43/173 21/125 | khớp |
| Bản 3 | báo xong sai: bản cũ, bản 3 | round3/test | 9 0 | 9 0 | khớp |
| Bản 3 | đường vòng; trung vị ms | round3/test | 71/71 12 | 71/71 12 | khớp |
| Bản 3 | cử động đầu ở 70 cảnh: trung bình, P95 | round3/test | 0,58 0,59 | 0,58 0,59 | khớp |
| An toàn | nút dừng khi rảnh, khi bận, lâu nhất (ms) | round3/stop_latency | 365 369 375 | 365 369 375 | khớp |
| Bản 3.1 | detour: đạt 3, 3.1, p, tuột 3, 3.1, p | round3/test31 | 53/60 56/60 0,508 26/60 18/60 0,152 | 53/60 56/60 0,508 26/60 18/60 0,152 | khớp |
| Bản 3.1 | occupied: đạt 3, 3.1, p, tuột 3, 3.1, p | round3/test31 | 13/15 14/15 1,000 6/15 6/15 1,000 | 13/15 14/15 1,000 6/15 6/15 1,000 | khớp |
| Bản 3.1 | covered: đạt 3, 3.1, p, tuột 3, 3.1, p | round3/test31 | 13/15 15/15 0,500 9/15 4/15 0,125 | 13/15 15/15 0,500 9/15 4/15 0,125 | khớp |
| Bản 3.1 | hemmed: đạt 3, 3.1, p, tuột 3, 3.1, p | round3/test31 | 15/20 19/20 0,219 8/20 9/20 1,000 | 15/20 19/20 0,219 8/20 9/20 1,000 | khớp |
| Bản 3.1 | plain: đạt 3, 3.1, p, tuột 3, 3.1, p | round3/test31 | 40/40 39/40 1,000 10/40 10/40 1,000 | 40/40 39/40 1,000 10/40 10/40 1,000 | khớp |
| Bản 3.1 | goal: đạt 3, 3.1, p, tuột 3, 3.1, p | round3/test31 | 15/18 18/18 0,250 11/18 7/18 0,289 | 15/18 18/18 0,250 11/18 7/18 0,289 | khớp |
| Bản 3.1 | far: đạt 3, 3.1, p, tuột 3, 3.1, p | round3/test31 | 0/30 30/30 <0,001 0/30 6/30 0,031 | 0/30 30/30 <0,001 0/30 6/30 0,031 | khớp |
| Bản 3.1 | stack: đạt 3, 3.1, p, tuột 3, 3.1, p | round3/test31 | 27/30 29/30 0,625 6/30 8/30 0,774 | 27/30 29/30 0,625 6/30 8/30 0,774 | khớp |
| Bản 3.1 | slippery: đạt 3, 3.1, p, tuột 3, 3.1, p | round3/test31 | 26/30 17/30 0,022 15/30 26/30 0,003 | 26/30 17/30 0,022 15/30 26/30 0,003 | khớp |
| Bản 3.1 | detour+occupied+covered+hemmed+plain+goal: đạt 3, 3.1, p, tuột 3, 3.1, p | round3/test31 | 149/168 161/168 0,023 70/168 54/168 0,072 | 149/168 161/168 0,023 70/168 54/168 0,072 | khớp |
| Bản 3.1 | detour+occupied+covered+hemmed+plain+goal+far+stack+slippery: đạt 3, 3.1, p, tuột 3, 3.1, p | round3/test31 | 202/258 237/258 <0,001 91/258 94/258 0,842 | 202/258 237/258 <0,001 91/258 94/258 0,842 | khớp |
| Bản 3.1 | tắt xử lý khi bị chặn; p | round3/test31 | 45/60 0,003 | 45/60 0,003 | khớp |
| Bản 3.1 | check_grasp: bản 3, 3.1 | round3/test31 | 36 17 0,004 | 36 17 0,004 | khớp |
| Bản 3.1 | check_carry: bản 3, 3.1 | round3/test31 | 52 48 | 52 48 | khớp |
| Bản 3.2 | hard v31: đạt, tuột, lệch trung vị/P90 mm, va | round3/test32, hand.json | 244/258 77/258 14,2 / 21,4 0 | 244/258 77/258 14,2 / 21,4 0 | khớp |
| Bản 3.2 | hard full: đạt, tuột, lệch trung vị/P90 mm, va | round3/test32, hand.json | 244/258 81/258 3,5 / 5,8 0 | 244/258 81/258 3,5 / 5,8 0 | khớp |
| Bản 3.2 | soft v31: đạt, tuột, lệch trung vị/P90 mm, va | round3/test32, hand.json | 255/258 4/258 14,4 / 21,6 0 | 255/258 4/258 14,4 / 21,6 0 | khớp |
| Bản 3.2 | soft full: đạt, tuột, lệch trung vị/P90 mm, va | round3/test32, hand.json | 257/258 9/258 3,6 / 5,5 0 | 257/258 9/258 3,6 / 5,5 0 | khớp |
| Bản 3.2 | p tuột hard | round3/test32 | 0,747 | 0,747 | khớp |
| Bản 3.2 | p tuột soft | round3/test32 | 0,125 | 0,125 | khớp |
| Bản 3.2 | khối trơn, mô hình cũ: 3.2, 3.1, p | round3/test32/hard | 18/30 23/30 0,227 | 18/30 23/30 0,227 | khớp |
| Phục hồi | soft: sạch, từ chối, hết đường, dời, gắp hụt, rơi, đặt lệch, có lỗi | round3/test32/soft | 171/171 79/80 2/3 20/21 9/9 0/0 1/1 86/87 | 171/171 79/80 2/3 20/21 9/9 0/0 1/1 86/87 | khớp |
| Phục hồi | hard: sạch, từ chối, hết đường, dời, gắp hụt, rơi, đặt lệch, có lỗi | round3/test32/hard | 118/118 77/79 5/7 20/22 29/42 53/62 7/8 126/140 | 118/118 77/79 5/7 20/22 29/42 53/62 7/8 126/140 | khớp |
| Lon | hard v31: đạt, tuột, lệch mm | round3/testcan, hand.json | 7/60 19/60 40,9 / 49,9 | 7/60 19/60 40,9 / 49,9 | khớp |
| Lon | hard full: đạt, tuột, lệch mm | round3/testcan, hand.json | 7/60 13/60 4,6 / 6,7 | 7/60 13/60 4,6 / 6,7 | khớp |
| Lon | soft v31: đạt, tuột, lệch mm | round3/testcan, hand.json | 25/60 31/60 41,3 / 56,2 | 25/60 31/60 41,3 / 56,2 | khớp |
| Lon | soft full: đạt, tuột, lệch mm | round3/testcan, hand.json | 52/60 0/60 6,8 / 9,2 | 52/60 0/60 6,8 / 9,2 | khớp |
| Lon | rim v31: đạt, tuột, lệch mm | round3/testcan, hand.json | 32/60 29/60 41,6 / 55,5 | 32/60 29/60 41,6 / 55,5 | khớp |
| Lon | rim full: đạt, tuột, lệch mm | round3/testcan, hand.json | 60/60 0/60 6,9 / 9,0 | 60/60 0/60 6,9 / 9,0 | khớp |
| Lon | bản đầu: asis, hard, rim | round3/testcan_old | 11/60 12/60 24/60 | 11/60 12/60 24/60 | khớp |
| Lon | bản đầu gần, xa: asis; hard; rim | round3/testcan_old | 11/30 0/30; 12/30 0/30; 24/30 0/30 | 11/30 0/30; 12/30 0/30; 24/30 0/30 | khớp |
| Lon | 3.1 gần, xa: hard; rim | round3/testcan | 7/30 0/30; 26/30 6/30 | 7/30 0/30; 26/30 6/30 | khớp |
| Lon | 3.2 gần, xa: hard; rim | round3/testcan | 1/30 6/30; 30/30 30/30 | 1/30 6/30; 30/30 30/30 | khớp |
| Bản 3.3 | khối v32: đạt, cử động đầu, cả lượt, va | round3/test33 | 257/258 0,84 16,3 0 | 257/258 0,84 16,3 0 | khớp |
| Bản 3.3 | khối full: đạt, cử động đầu, cả lượt, va | round3/test33 | 256/258 0,16 14,4 0 | 256/258 0,16 14,4 0 | khớp |
| Bản 3.3 | lon v32: đạt, cử động đầu, cả lượt, va | round3/test33 | 58/60 5,61 20,1 0 | 58/60 5,61 20,1 0 | khớp |
| Bản 3.3 | lon full: đạt, cử động đầu, cả lượt, va | round3/test33 | 59/60 0,17 13,7 0 | 59/60 0,17 13,7 0 | khớp |
| Bản 3.3 | hold v32: đạt, cử động đầu, cả lượt, va | round3/test33 | 22/40 2,99 18,6 1 | 22/40 2,99 18,6 1 | khớp |
| Bản 3.3 | hold full: đạt, cử động đầu, cả lượt, va | round3/test33 | 40/40 0,16 14,5 0 | 40/40 0,16 14,5 0 | khớp |
| Bản 3.3 | p ở nhóm giữ vật | round3/test33 | <0,001 | <0,001 | khớp |
| Bản 3.3 | lon first_motion_s: 3.3, 3.2, hiệu ghép cặp | round3/test33 | 0,17 5,54 -5,36 | 0,17 5,54 -5,36 | khớp |
| Bản 3.3 | lon seconds: 3.3, 3.2, hiệu ghép cặp | round3/test33 | 13,70 20,06 -6,61 | 13,70 20,06 -6,61 | khớp |
| Bản 3.3 | khối seconds: 3.3, 3.2, hiệu ghép cặp | round3/test33 | 14,37 16,32 -1,66 | 14,37 16,32 -1,66 | khớp |
| Tám chỉ số | khối: lần gắp, lệch mm, lệch độ, nhìn s, tính s | round3/test33, turn.json | 341/348 3,5 1,2 0,38 0,04 | 341/348 3,5 1,2 0,38 0,04 | khớp |
| Tám chỉ số | lon: lần gắp, lệch mm, lệch độ, nhìn s, tính s | round3/test33, turn.json | 59/60 6,9 2,0 0,52 0,06 | 59/60 6,9 2,0 0,52 0,06 | khớp |
| Vùng làm việc | bản đầu: tới 48, 48-62, trên 62 cm | round3/workspace*, report_study | 152/154 72/86 20/24 | 152/154 72/86 20/24 | khớp |
| Vùng làm việc | bản 3: tới 48, 48-62, trên 62 cm | round3/workspace*, report_study | 151/154 0/86 0/24 | 151/154 0/86 0/24 | khớp |
| Vùng làm việc | bản 3.1: tới 48, 48-62, trên 62 cm | round3/workspace*, report_study | 151/154 86/86 0/24 | 151/154 86/86 0/24 | khớp |
| Vùng làm việc | bản 3 tắt kiểm tra vật cản, trên 48 cm | round3/workspace_v3 | 88/110 | 88/110 | khớp |
| Vùng làm việc | tổng: bản đầu, bản 3.1, p | như trên | 244/264 237/264 0,34 | 244/264 237/264 0,34 | khớp |
| Vùng làm việc | động học ngược: trung vị ms, sai số lớn nhất mm | report_study/results/ik | 2,6 0,10 | 2,6 0,10 | khớp |
| Đặt | số lượt, trung vị, P95 mm | report_study/results/ | 606 7,0 23,9 | 606 7,0 23,9 | khớp |
| Lặp lại | ba cảnh | report_study/results/repeat | 30/30 30/30 30/30 | 30/30 30/30 30/30 | khớp |
| Nhiều bước | tháp, chia, giây | report_study/results/long | 31/40 38/40 47 49 | 31/40 38/40 47 49 | khớp |
| An toàn | hold: đạt, trung vị ms, max ms, trung vị mm, max mm, nhận lệnh | report_study/results/stop | 30/30 432 1204 19,0 73,1 30 | 30/30 432 1204 19,0 73,1 30 | khớp |
| An toàn | estop: đạt, trung vị ms, max ms, trung vị mm, max mm, nhận lệnh | report_study/results/stop | 27/30 592 1418 9,4 34,7 30 | 27/30 592 1418 9,4 34,7 30 | khớp |
| An toàn | đích bị chặn; đầu kẹp thấp nhất mm | report_study/results/fuzz | 94/300 37,7 | 94/300 37,7 | khớp |
| An toàn | từ chối missing | report_study/results/refuse | 15/15 0,31 | 15/15 0,31 | khớp |
| An toàn | từ chối occupied | report_study/results/refuse | 15/15 0,04 | 15/15 0,04 | khớp |
| An toàn | từ chối too_far | report_study/results/refuse | 15/15 0,16 | 15/15 0,16 | khớp |
| An toàn | từ chối not_understood | report_study/results/refuse | 15/15 0,00 | 15/15 0,00 | khớp |
| An toàn | dừng khẩn cấp khi mang vật, bản sửa: rơi; hạ thêm mm ở lượt còn giữ khối | estop_load/new | 10/59 0,04 | 10/59 0,04 | khớp |
| An toàn | bản ban đầu: rơi, hạ mm, p (từ tệp tổng hợp) | estop_load/summary.json | 5/59 19,2 0,23 | 5/59 19,2 0,23 | khớp |
| Tổng | số lượt trong bảng | report_study/runs.json | 6892 | 6892 | khớp |
| Tổng | lượt đạt ở phần 7, 8, 10, 11 (mẫu số của 16/1912) | round3 | 1912 | 1912 | khớp |
| Hiểu lệnh v7 | bộ A thuong: n, v6, v7 | vlm_study/v7 | 200 200 (0) 200 (0) | 200 200 (0) 200 (0) | khớp |
| Hiểu lệnh v7 | bộ A khong_gian: n, v6, v7 | vlm_study/v7 | 195 195 (0) 195 (0) | 195 195 (0) 195 (0) | khớp |
| Hiểu lệnh v7 | bộ A ngu_nghia: n, v6, v7 | vlm_study/v7 | 240 177 (2) 207 (5) | 240 177 (2) 207 (5) | khớp |
| Hiểu lệnh v7 | bộ A tu_choi: n, v6, v7 | vlm_study/v7 | 320 269 (51) 320 (0) | 320 269 (51) 320 (0) | khớp |
| Hiểu lệnh v7 | bộ B khong_gian: n, v6, v7 | vlm_study/v7 | 93 78 (9) 41 (9) | 93 78 (9) 41 (9) | khớp |
| Hiểu lệnh v7 | bộ B ngu_nghia: n, v6, v7 | vlm_study/v7 | 200 146 (0) 137 (1) | 200 146 (0) 137 (1) | khớp |
| Hiểu lệnh v7 | bộ B tu_choi: n, v6, v7 | vlm_study/v7 | 320 257 (63) 320 (0) | 320 257 (63) 320 (0) | khớp |
| Vật cản | cảnh cũ, kiểm tra mới | obstacles_v2/obstacles_dev | 1 0 49 149 | 1 0 49 149 | khớp |
| Bản 3 | cử động đầu, trung bình các nhóm khác: thấp nhất, cao nhất | round3/test | 0,61 2,09 | 0,61 2,09 | khớp |
| Bản 3 | định vị trước khi gắp: trung bình, P95 mm | round3/test | 1,0 1,8 | 1,0 1,8 | khớp |
| Lon | lắc: đổ, còn lắc, đứng yên theo 4 mô phỏng | testcan_old/rocking.csv | 95 0 157; 0 122 130; 0 67 185; 0 0 252 | 95 0 157; 0 122 130; 0 67 185; 0 0 252 | khớp |
| Bản 3.2 | lệch chỗ đặt soft v31 (lượt đạt) | round3/test32 | 5,7 / 10,0 | 5,7 / 10,0 | khớp |
| Bản 3.2 | lệch chỗ đặt soft full (lượt đạt) | round3/test32 | 3,2 / 8,4 | 3,2 / 8,4 | khớp |
| Bản 3.2 | lệch chỗ đặt hard v31 (lượt đạt) | round3/test32 | 6,7 / 16,4 | 6,7 / 16,4 | khớp |
| Bản 3.2 | lệch chỗ đặt hard full (lượt đạt) | round3/test32 | 4,6 / 13,8 | 4,6 / 13,8 | khớp |
| Lon | lệch chỗ đặt hard v31 | round3/testcan | 5,8 / 16,8 | 5,8 / 16,8 | khớp |
| Lon | lệch chỗ đặt hard full | round3/testcan | 3,5 / 4,2 | 3,5 / 4,2 | khớp |
| Lon | lệch chỗ đặt soft v31 | round3/testcan | 11,3 / 15,9 | 11,3 / 15,9 | khớp |
| Lon | lệch chỗ đặt soft full | round3/testcan | 3,8 / 5,6 | 3,8 / 5,6 | khớp |
| Lon | lệch chỗ đặt rim v31 | round3/testcan | 10,7 / 15,1 | 10,7 / 15,1 | khớp |
| Lon | lệch chỗ đặt rim full | round3/testcan | 3,8 / 5,4 | 3,8 / 5,4 | khớp |
| Bản 3.2 | đệm đàn hồi: số cảnh 3.2 lệch ít hơn | hand.json | 256/257 | 256/257 | khớp |
| Tổng | lượt đạt không tính nhóm đáp không | round3 | 1912 | 1912 | khớp |
| Báo nhầm | đủ thành phần; bỏ kiểm tra | report_study/results/ablation | 0/120 48/120 | 0/120 48/120 | khớp |
| Báo nhầm | camera lệch 15 mm; xếp tháp | report_study/results/ | 1/40 2/40 | 1/40 2/40 | khớp |
| Bản 3 | ba tình huống chỗ đặt, đè, kẹp: bản cũ, bản 3; bản cũ xê dịch vật khác, báo nhầm | round3/test | 0/45 42/45 26/125 9 | 0/45 42/45 26/125 9 | khớp |
| Bản 3.3 | 318 cảnh không có hai câu lệnh: 3.2, 3.3, xê dịch vật khác (3.3) | round3/test33 | 315/318 315/318 0/318 | 315/318 315/318 0/318 | khớp |
| Bản 3.3 | giữ giữa hai câu: lon 3.2, khối 3.2, khối 3.3 | round3/test33 | 2/20 20/20 20/20 | 2/20 20/20 20/20 | khớp |
| Hiểu lệnh v9 | câu yêu cầu hành động; câu phải từ chối hoặc hỏi lại; cả bộ; từ chối nhầm | round3/l1_v9 | 40/96 21/24 61/120 40/120 | 40/96 21/24 61/120 40/120 | khớp |
| Định vị | lon trong phòng lab bị sót | perception.jsonl | 23/400 | 23/400 | khớp |
| Bản 3.3 | bước thử lại do đường bị chặn; do gắp hụt hoặc rơi | round3/test33 | 33/43 8 | 33/43 8 | khớp |
| SmolVLA | v4 và v5, cảnh lạ, ảnh phòng lab; v5, ảnh đơn giản, lần thử nhỏ | smolvla/luot.jsonl | 0/35 0/34 1/12 | 0/35 0/34 1/12 | khớp |
| SmolVLA | nhấc được: v4 quen, v4 lạ, v5 quen, v5 lạ | smolvla/luot.jsonl | 44/60 1/60 17/60 0/60 | 44/60 1/60 17/60 0/60 | khớp |
| SmolVLA | bốn cách xử lý khi bị từ chối: chờ, lọc rộng, lọc theo quãng phanh, lọc theo bàn | refusal_study/v3_result.jsonl (tệp tổng hợp) | 77 76 83 84 | 77 76 83 84 | khớp |
| TN18 | lệnh trong Phụ lục A.3 | round3/test33/soft | 296/298 | 296/298 | khớp |
