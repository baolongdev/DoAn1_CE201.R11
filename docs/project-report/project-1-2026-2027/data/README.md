# Số liệu thí nghiệm (mô phỏng)

Bản sao các file kết quả từ `~/robotarm-vla/` trên máy chạy thí nghiệm. Mọi số liệu đều đo trong mô phỏng.

| Thư mục | Nội dung |
|---|---|
| `kiem_chung/` | Báo cáo kiểm chứng số liệu và hai chương trình tính lại từ tệp gốc |
| `smolvla/luot.jsonl` | 471 lượt chạy SmolVLA: 390 lượt trong bảng tổng hợp và 81 lượt thử phụ |
| `report_study/so-lieu.csv` | 6892 lượt chạy có chấm điểm, mỗi dòng một lượt (UTF-8, mở được bằng Excel) |
| `report_study/runs.json` | Cùng dữ liệu, dùng cho trang web `so-lieu.html` |
| `report_study/results/` | Kết quả từng lượt theo nhóm thí nghiệm (`*.wN.jsonl`, N = tiến trình chạy) |
| `report_study/perception.jsonl` | 11.200 phép đo nhận diện vật bằng camera |
| `report_study/PROTOCOL.md` | Cách làm thí nghiệm, viết trước khi chạy |
| `method_study/` | So sánh pipeline, kịch bản cố định và SmolVLA |
| `refusal_study/` | Thí nghiệm dừng và từ chối lệnh (chỉ giữ file tổng hợp) |
| `estop_load/`, `estop_check/` | Thí nghiệm dừng khẩn cấp khi đang cầm vật |

Không đưa lên git (quá nặng, chỉ có trên máy chạy): video (1,3 GB), dữ liệu chuyển động 25 Hz (`traces/`, 71 MB), video và dữ liệu chuyển động của SmolVLA, log từng lượt của `refusal_study` (1,2 GB).

## Tầng hiểu lệnh đa phương thức và kiểm tra vật cản (22/12/2026)
- `vlm_study/`: PROTOCOL.md (viết trước khi chạy), `dev/` (8 lần thử thiết kế trên 8 cảnh phát triển), `test.jsonl` (961 câu, 40 cảnh mới, chạy một lần), code_version.txt (sha256 của mã).
- `layer_study/results/`: `multimodal` (30 lượt chạy trọn với tầng hiểu lệnh mới), `obstacles` (25 cảnh × 8 chuyển động, có và không gửi vật cản).
- `push_demo/results/`: ví dụ minh họa tay kẹp quét qua khối đỏ (5 cảnh × 2 chế độ), không phải số liệu đo.
Video và trace chỉ lưu trên máy chạy thí nghiệm.
- Vòng hai (PROTOCOL phần 4): `vlm_study/v7/` (v6 và v7 trên cảnh 63000–63039; A = mẫu câu cũ, B = mẫu câu mới), `vlm_study/dev/v7*.jsonl`, `obstacles_v2/results/` (kiểm tra vật cản v2: cảnh cũ, 25 cảnh mới ghép cặp, 5 cảnh minh họa mới), mã băm trong `vlm_study/code_version_*.txt`.

## Hệ phân tầng bản 3, 3.1, 3.2 và 3.3 (25–26/12/2026)
Kế hoạch viết trước khi chạy: `vlm_study/PROTOCOL.md`, phần 7 (bản 3), phần 8 (bản 3.1), phần 9 (lưới vùng làm việc), phần 10 (bản 3.2), phần 11 (lon 150 g), phần 12 (tầng hiểu lệnh v9) và phần 13 (bản 3.3). Kết quả nén bằng gzip, mỗi điều kiện một file,
xem bằng `zcat round3/test31/results/full.jsonl.gz | head -1`. Sao chép lại bằng `data/collect_round3.sh`.
- `round3/test/`: phần 7, 173 cảnh, 368 lượt. `scenes.json.gz` là các cảnh đã khóa, `LOCKED.sha256` là mã băm của cảnh, kế hoạch và mã trước khi chạy.
  Điều kiện: `old` bản cũ, `see` bản 3 tắt phần tìm đường vòng và dời vật, `full` bản 3, `no` người dùng đáp “không”.
- `round3/test31/`: phần 8, 258 cảnh mới, 576 lượt. `v3` bản 3, `full` bản 3.1, `see` bản 3.1 tắt cả ba cách xử lý khi bị chặn.
- `round3/test32/`: phần 10, 258 cảnh mới, 1032 lượt. `soft` là đệm ngón đàn hồi, `hard` là mô hình kẹp cũ; trong mỗi thư mục, `v31` là bản 3.1 và `full` là bản 3.2.
  Kế hoạch viết trước khi chạy, nhưng `LOCKED.sha256` được tạo 79 giây sau khi bắt đầu, lúc 92 lượt đã xong và kết quả chưa được mở ra xem.
  `hand.json`: chỗ tay lệch xa nhất khỏi đường đã kiểm tra trong từng lượt, tính bằng `hand_error.py`. `lines.json`: độ cao của tay so với đường đó theo thời gian, 6 cảnh.
- `round3/testcan/`: phần 11, 60 cảnh mới có lon là vật cần gắp, 360 lượt. `hard` là mô hình kẹp cũ với đồng hồ đã sửa, `soft` thêm đệm đàn hồi, `rim` thêm bản sửa lỗi lon lắc.
  `PROTOCOL.locked.md` ở hai thư mục này là bản kế hoạch đúng như lúc khóa, trước khi thêm phần kết quả.
- `round3/testcan_old/`: phần 11e, đo thêm sau, 180 lượt của bản đầu tiên trên đúng 60 cảnh của phần 11. `asis` là máy chủ và mô phỏng của bản đầu; `hard` và `rim` như ở phần 11.
  `rocking.csv`: một lon đứng riêng được đặt xuống theo 252 cách, với bốn phiên bản của mô phỏng (chưa sửa, và ba mức ma sát lăn 0; 0,5; 1 mm sau khi sửa điểm tựa).
- Cột “Kết quả” của các lượt từ phần 7 trở đi không kiểm tra tay đã thả vật hay chưa; 16 lượt đạt kết thúc khi tay còn khép, và robot tự báo hỏng ở cả 16 lượt.
- `round3/workspace*/`: phần 9, 264 lượt trên lưới vùng làm việc cho mỗi điều kiện. `workspace_on` (3.1) và `workspace_on_v3` (3) chạy với kiểm tra vật cản bật, như khi dùng thật;
  `workspace` (3.1) và `workspace_v3` (3) chạy với phần đó tắt, như lưới của phần 2.
- `round3/l1/`: tầng hiểu lệnh v7 và v8 trên các bộ câu A, B, C.
- `round3/test33/`: phần 13, 358 cảnh mới, 716 lượt, đệm đàn hồi. `full` là bản 3.3, `v32` là bản 3.2; `can` là các cảnh lon, `soft` là các cảnh còn lại, trong đó họ `hold` có hai câu lệnh. `phan-tich.txt` là kết quả của `analyse33.py`, viết trước khi chạy.
- `round3/l1_v9/`: phần 12, tầng hiểu lệnh v8 và v9 trên 120 câu giữ kín (`v8_kin`, `v9_kin`), và v9 trên các bộ câu cũ A, B, C. `judge.txt` là kết quả chấm; mỗi câu tính theo kết quả xấu nhất trên các cảnh.
- `round3/turn.json` (bản 3.2) và `round3/test33/turn.json` (bản 3.3): chỗ lệch xa nhất về vị trí và về góc của tay trong từng lượt, dùng cho bảng tám chỉ số.
- `round3/reach.json`: góc nghiêng nhỏ nhất để với tới từng ô trên bàn, hỏi trực tiếp máy chủ.
- `round3/stop_latency.jsonl`: thời gian dừng khi máy chủ rảnh và khi đang tìm đường. Lần đo đầu bị bỏ vì đường quá dễ, tìm xong trong 1–2 ms nên máy chủ không thật sự bận;
  lần đo dùng ở đây có tường và mái để việc tìm đường kéo dài.
Video và dữ liệu chuyển động 25 Hz chỉ lưu trên máy chạy thí nghiệm.

## Kiểm tra lại một con số
Chạy trong thư mục `data/`. Lệnh này đếm số lượt đạt của bản 3.2 với đệm đàn hồi, và phải in ra `257 / 258`:

```bash
zcat round3/test32/soft/results/full.jsonl.gz | python3 -c "import json,sys; r=[json.loads(l) for l in sys.stdin]; print(sum(x['success'] for x in r), '/', len(r))"
```

## Chạy lại một thí nghiệm
1. Lấy các cảnh ra (chạy trong `data/`): `mkdir -p /tmp/lap-lai && zcat round3/test32/soft/scenes.json.gz > /tmp/lap-lai/scenes.json`
2. Mở một máy chủ mô phỏng riêng ở cổng 8780, theo `control/VlaRunner/README.md`. Không dùng máy chủ đang có người dùng hoặc đang nối với robot thật.
3. Mở trang web của máy chủ đó, vào bảng Inspector và bật “Đệm ngón đàn hồi”. Nếu không bật, mô phỏng dùng mô hình ngón kẹp cũ.
4. Chạy 12 cảnh, từ thư mục `control/`:

```bash
EGL_PLATFORM=surfaceless python VlaRunner/hierarchy_study.py run --out /tmp/lap-lai --url ws://127.0.0.1:8780/ws --conditions full --limit 12
```

Lệnh này chạy bản đang có trong kho mã. Mã của các bản cũ không có trong kho, nên chỉ với kho này thì chưa chạy lại được phần so sánh giữa các bản.
