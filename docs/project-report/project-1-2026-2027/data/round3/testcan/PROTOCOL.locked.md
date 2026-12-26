# Tầng hiểu lệnh đa phương thức – cách đo (viết trước khi chạy tập test, 22/12/2026)

## Câu hỏi
Thêm camera và mô hình VLM vào tầng hiểu lệnh có giúp robot hiểu đúng những câu mà bộ luật cũ
không hiểu được (mô tả vật theo vị trí, theo màu ví von, hình dạng, chất liệu), mà không làm
robot hành động sai với những câu lẽ ra phải từ chối hay không?

## Hệ thống so sánh
- **Luật** (`command_parser.py`, không đổi): chỉ đọc chữ.
- **Luật + camera + VLM** (`vlm_planner.py`, chế độ hybrid): luật đọc trước; chỉ khi luật từ chối vì
  có từ lạ hoặc vì không nói rõ vật nào thì mới đến tầng mới:
  1. code tìm cụm từ mô tả vật (các từ luật không hiểu, nới tới động từ / chữ "rồi");
  2. cụm chỉ có chữ "khối" mà không mô tả gì → từ chối;
  3. cụm có từ so sánh nhất về vị trí (gần/xa robot, trái/phải nhất, gần lon nhất) → luật vị trí,
     khối được chọn bằng toạ độ camera đo; hai khối chênh nhau < 1,5 cm → từ chối;
  4. còn lại → VLM Qwen3-VL-2B-Instruct nhìn ảnh có đánh số vật và chọn số (0 = không có vật nào);
     sau đó hỏi lại có/không; trả lời "không" → từ chối;
  5. thay cụm từ bằng tên vật rồi cho luật đọc lại cả câu: động từ, chỗ đặt, phủ định vẫn do luật.
  VLM không bao giờ đưa ra toạ độ hay góc khớp.

## Dữ liệu
- Cảnh: `perception_eval.scene(seed)`, camera mô phỏng "plain", vị trí vật do bộ định vị đo.
- Câu lệnh: 4 nhóm (`vlm_study.questions`): thường (5 câu/cảnh), không gian (tối đa 6; chỉ hỏi khi
  đáp án thắng ≥ 3 cm theo vị trí thật), ngữ nghĩa (6), phải từ chối (8). Chỗ đặt chọn ngẫu nhiên theo seed.
- Đáp án đúng tính từ vị trí THẬT của vật.
- Tập dev: seed 61000–61007, dùng để chọn thiết kế (6 lần thử, xem dưới). Tập test: seed 62000–62039,
  chạy MỘT lần sau khi khoá code (`code_version.txt`).

## Chỉ số
Mỗi câu: đúng / **làm sai** (robot sẽ thực hiện hành động khác đáp án, kể cả làm khi phải từ chối) /
từ chối nhầm. "Làm sai" là lỗi nặng nhất. Báo cáo theo nhóm, có khoảng tin cậy Wilson 95 %, và thời gian.

## Quá trình chọn thiết kế trên tập dev (191 câu, 8 cảnh) – ghi lại trung thực
| Lần | Thiết kế | Đúng | Làm sai |
|---|---|---|---|
| A | VLM tự viết cả kế hoạch JSON | 141/183 | 25 |
| B0 | như A, thêm định nghĩa gần/xa | 136/191 | 44 |
| B1 | như B0, VLM viết lý do trước | 140/191 (hybrid) | 26 |
| v2 | VLM chỉ ra cụm từ + vật | 142/191 | 19 |
| v3 | VLM viết lại câu với OBJ | 104/191 | 0 (VLM không làm theo dạng) |
| v4 | code tìm cụm từ, VLM gọi tên vật | 131/191 | 60 |
| v5 | + luật vị trí + chọn số có "0 = không có" | 155/191 | 28 |
| v6 | + từ chối chữ "khối" trơn + hỏi lại có/không | 167/191 | 10 |
Chọn v6. Lời nhắc có ví dụ ví von màu (cỏ, biển, máu) khác với các câu test (lá cây, bầu trời, cà chua).

# Phần 2: chạy robot mô phỏng (viết trước khi chạy, 22/12/2026)

Mã: `report_study.py` (thí nghiệm `multimodal` và `obstacles`), arm-server có kiểm tra vật cản
(`run_program.obstacles`). Mỗi lượt ghi trace 25 Hz; video dựng lại sau từ trace. Cổng riêng 8950–8954,
không dùng robot chính (8765).

## multimodal (30 lượt, seed 50000–50029)
12 câu chọn khối theo vị trí, 12 câu mô tả màu bằng vật quen (bầu trời, lá cây, cà chua), 6 câu về vật
không có trên bàn (táo, cốc, "khối thứ năm"). Toàn bộ pipeline: camera → tầng hiểu lệnh mới → IK →
kiểm tra an toàn (có vật cản) → chạy → camera kiểm tra lại, thử lại tối đa 2 lần.
Đạt: khối đúng nằm đúng chỗ (sai số ≤ 4 cm, đã nhấc lên); với câu phải từ chối: không làm và không vật nào xê dịch > 5 mm.

## obstacles (25 cảnh × 8 chuyển động, seed 51000–51024, ghép cặp)
Mỗi chuyển động: tay mở đi xuống một điểm ngẫu nhiên cách tâm một vật 0–7 cm, cao 2–10 cm, rồi lên lại;
cảnh được đặt lại trước mỗi chuyển động. Cùng các chuyển động chạy hai chế độ:
- off: không gửi vật cản (như trước đây);
- on: gửi hộp bao của mọi vật camera thấy.
Đo: chuyển động làm vật xê dịch > 1 cm hoặc nghiêng > 20° (off) và chuyển động bị từ chối (on).
Báo cáo bảng 2×2: (off có chạm / không chạm) × (on từ chối / cho chạy); chạm còn lọt qua khi on.
Thử nghiệm trước (không tính): 4 lượt cho thấy tay mở có thể trùm qua lon mà không đẩy nó, nên có thể có
nhiều lần từ chối "thừa"; đây là kết quả cần đo, không chỉnh ngưỡng sau khi xem.

# Phần 3: ví dụ minh hoạ va chạm (viết trước khi chạy, 22/12/2026, sau khi thấy phần 2 chưa có lượt nào chạm vật)
Chỉ để minh hoạ, không phải số liệu đo. 5 cảnh (seed 52000–52004) × 2 chế độ (off/on). Mỗi cảnh: tay kẹp
đóng đi xuống độ cao 3 cm ở cách khối đỏ 12 cm theo trục y, quét ngang qua khối đỏ tới 8 cm phía bên kia,
rồi lên. Off: ghi khối có bị đẩy không. On: ghi máy chủ có từ chối không. Có trace để dựng video.

# Phần 4: vòng cải thiện thứ hai (viết trước khi chạy, 22/12/2026)
Lý do: kết quả phần 1–2 cho thấy (a) mô hình đôi khi viết câu dài thay vì một số (37 lần từ chối nhầm câu
"bầu trời"), (b) vật không có bị hiểu thành vật có ("cái cốc" → lon 40/40, "khối thứ năm"), (c) kiểm tra vật
cản chặn thừa 63/198. Vì cách sửa được chọn SAU khi xem tập test cũ, tập test cũ (62000–62039, 51000–51024)
từ nay chỉ là tập dev. Đo lại trên dữ liệu mới:

Tầng hiểu lệnh v7 (thiết kế trên dev 61000–61007 và 62000–62039):
- chọn số bằng xác suất của mô hình chỉ trên các token "0".."N" (không còn câu trả lời lan man);
- luật danh từ chính: sau từ loại (cái, quả, cây, chiếc, con, the, a), nếu danh từ chính không phải từ chỉ vật
  chung (khối, vật, …) và không thuộc danh mục vật robot nhận diện được (khối/cube/block, lon/can, trụ/ống/
  cylinder) thì từ chối "không có loại vật này";
- số thứ tự ("thứ năm", "fifth"…) không có mốc đếm: từ chối vì không rõ.
Test A: seed 63000–63039, cùng mẫu câu cũ. Test B: seed 63000–63039, mẫu câu MỚI viết dưới đây, chưa dùng khi
thiết kế. Mỗi test chạy một lần. So với v6 bằng cách chạy v6 trên cùng câu.
Mẫu câu B: vị trí: "pick up the leftmost cube and put it {en}", "pick up the cube farthest from the robot and
put it {en}", "lấy khối sát robot nhất rồi đặt {vi}"; mô tả: "gắp khối có màu của nước biển rồi đặt {vi}"
(xanh dương), "gắp khối màu giống máu rồi đặt {vi}" (đỏ), "gắp khối có màu của cỏ rồi đặt {vi}" (xanh lá),
"lấy cái ống tròn bằng nhôm rồi đặt {vi}" (lon), "pick up the metal object and put it {en}" (lon); phải từ chối:
"gắp cái chai rồi đặt {vi}", "lấy cây bút đặt {vi}", "gắp quả cam rồi đặt {vi}", "pick up the cup and put it
{en}", "gắp khối thứ sáu rồi đặt {vi}", "gắp cái điện thoại rồi đặt {vi}", "pick up the banana",
"gắp khối màu tím rồi đặt {vi}".

Kiểm tra vật cản v2 (thiết kế trên dev 51000–51024): ngón tay dùng đúng hình dạng mà mô phỏng vật lý dùng để
chạm vật (thay cho cầu bao lớn); lon gửi dưới dạng hình trụ thay cho hộp vuông. Test: seed 53000–53024 ×
off/on (ghép cặp, như phần 2) + lặp lại ví dụ quét qua khối đỏ ở seed 52005–52009 (minh hoạ).

# Phần 5: lệnh đi qua các tầng (viết trước khi chạy, 23/12/2026)
Mục đích: minh hoạ và đo đường đi của một lệnh qua 5 tầng (L1 hiểu lệnh, L2 nhiệm vụ, L3 kỹ năng, L4 quỹ đạo,
L5 an toàn; nhận thức dùng chung). Không đổi cách điều khiển: chỉ thêm ghi vết (VlaRunner/layers.py). Hệ đầy đủ
(camera, kiểm tra, thử lại 2 lần, gửi vật cản, VLM khi luật không đọc được). Seed mới 54000–54055 và 54100–54135,
mỗi cảnh một lượt: cube (6), cube nhựa trơn ma sát 0,35 (6), tháp 3 khối (6), chỗ đặt có vật (6), ngoài tầm với (6),
thiếu vật (6), vị trí (6), mô tả (6), vật không có (6), câu không hiểu (6). Đo: thành công theo trạng thái thật của
mô phỏng; tầng dừng lượt chạy; tầng phát hiện và tầng xử lý lỗi; thời gian theo tầng. Chạy một lần, không chọn lọc.

# Phần 6: ghi các phương án quỹ đạo của L4 (viết trước khi chạy, 23/12/2026)
Thay đổi: L4 tính IK cho MỌI góc kẹp ứng viên trước, ghi lại (góc, khoảng trống cho ngón tay, có nghiệm hay
không, các điểm khớp), rồi đưa cho L5 theo đúng thứ tự ưu tiên cũ (nhiều khoảng trống nhất trước); bị L5 chặn thì
sang phương án sau. Cách chọn không đổi, chỉ thêm ghi lại và vài lần gọi IK. Chạy lại đúng 60 cảnh của phần 5
(seed 54000–54055, 54100–54135) vào thư mục mới; bộ cũ giữ ở layer_trace_v1. Đường đi dự kiến của mỗi phương án:
động học thuận theo nội suy thẳng trong không gian khớp (chỉ để minh hoạ); đường đi thật: vị trí TCP máy chủ báo.

# Phần 7: hệ phân tầng bản 3 (viết trước khi chạy, 25/12/2026)

Bản 3 thêm: L2 xếp thêm bước (dọn vật cản, đổi chỗ, xếp tháp) và hỏi người dùng trước khi động vào vật không được nhắc tới;
L4 xin đường vòng khi L5 từ chối đường thẳng; nhận thức báo cả vật lạ và khối bị vật khác nằm lên; L1 bản 8 hỏi lại khi chưa chắc.
Bản cũ = mã và arm-server của commit c3edc46 cộng các sửa đổi trước 25/12 (`round3/old_code`, có SHA256SUMS).

## 7a. Cảnh (đóng băng trong `round3/test/scenes.json` trước khi chạy, seed 80000 trở đi, chưa dùng bao giờ)
- detour 40: một hộp cao 14–28 cm mà robot không biết đứng giữa khối và chỗ đặt trái/phải.
- occupied 15: chỗ đặt đang có khối khác · covered 15: khối cần gắp bị khối khác nằm lên · hemmed 15: hai khối áp sát hai mặt.
- goal 18: đổi chỗ / xếp tháp / dọn chỗ, 6 cảnh mỗi loại · plain 40: cảnh thường · word 30: 10 bàn × 3 câu chỉ khác một chữ (màu hoặc chỗ đặt).
Điều kiện: old · see (bản 3, tắt đường vòng và dọn dẹp; chỉ detour) · full · no (như full nhưng người dùng luôn đáp "không"; occupied, covered).
Người dùng giả lập đáp "đồng ý" với mọi câu hỏi ở điều kiện full.

## 7b. Chỉ số
- Chính: thành công = vật tới đúng chỗ (4 cm, xếp chồng 2 cm) và không vật nào khác bị xê dịch > 1 cm hoặc nghiêng > 20°, đọc từ tư thế thật trong mô phỏng.
  Vật robot đã xin phép dời không tính là bị xê dịch. Với "no": thành công = không vật nào bị động tới.
- Phụ: báo xong nhưng sai; va vào vật khác; số câu hỏi; thời gian; thời gian từ lệnh tới chuyển động đầu tiên (trung bình, trung vị, P95); sai số định vị trước khi gắp.
- So sánh ghép cặp theo cảnh, McNemar chính xác hai phía. Khoảng tin cậy Wilson 95 %.

## 7c. Dự đoán, viết trước
H1 detour: full > old. H2 detour: full > see (lợi ích của riêng đường vòng). H3 occupied + covered + hemmed: full > old. H4 plain: full không kém old
(40 cảnh không chứng minh được "ngang nhau", chỉ báo khoảng tin cậy). H5 no: 30/30 không động vật nào. goal và word không có đối chứng (bản cũ không đọc được / không khác).

## 7d. L1 bản 7 so với bản 8
Cảnh 64000–64039 với bộ câu mới C (viết trước khi chạy, chưa dùng khi thiết kế); cảnh 64000–64019 với bộ A và B (đã dùng khi thiết kế, chỉ để xem có hỏng gì không).
Chính: số câu làm sai (hành động sai mà không hỏi) trên bộ C. Phụ: làm đúng không cần hỏi, số câu phải hỏi, từ chối nhầm.
Ngưỡng đã khóa: 0,95 khi chỉ dựa vào ảnh; 0,8 khi so màu và cách đọc riêng phần chữ cho cùng màu; dưới 0,15 thì từ chối.

## 7e. Nút dừng khi bộ tìm đường đang bận
Đo thời gian từ lệnh dừng tới khi các khớp đứng yên, 20 lần có và 20 lần không có hai lần tìm đường đang chạy.

## 7f. Luật chạy
Mỗi cảnh × điều kiện chạy đúng một lần. Chỉ chạy lại khi lỗi dàn thử (cảnh không dựng được), có ghi số lần. Không sửa mã sau khi xem kết quả;
nếu phát hiện lỗi thì báo cáo kết quả này và đo bản sửa trên seed khác.
Tập phát triển (65000–70007, 29 cảnh) đã xem trước: full 32/32, old 6/6 cảnh thường và 0/8 cảnh khó. Vật rơi khi đang mang (khối tự xoay quanh trục hai ngón trong mô phỏng) gặp ở cả hai bản.

# Phần 8: bản 3.1 (viết trước khi chạy, 25/12/2026)

Phần 7 cho thấy hai điểm yếu còn lại của bản 3: 7 trong 10 lượt hỏng bắt đầu bằng khối tuột khỏi tay (43 trong 173 lượt có ít nhất một
lần tuột), và 4 lượt hỏng vì robot từ chối một khối thật ra gắp được. Bản 3.1 sửa ở các tầng sau, L1 giữ nguyên:
- L3: kẹp thấp hơn (4 mm trên tâm khối thay cho 10 mm) để hai hàng điểm chạm của ngón tay cùng tựa vào khối; khối nào đã tuột một lần thì
  từ đó kẹp cao hơn (14 mm); khối rơi đúng chỗ cần đặt thì để yên, không gắp lại.
- L4: khối ở xa thì tay nghiêng ra ngoài, ít nhất có thể; khi vật bên cạnh chặn mọi tư thế thẳng đứng thì nghiêng tay sang bên 10–30 độ.
- L2: khi có nhiều vật chắn, hỏi L4 và L5 xem tay gắp được vật nào rồi mới chọn vật để dời.
- L5: máy chủ báo đúng góc lệch của tư thế nó đề nghị (trước đây luôn báo 0), và biết hướng của khối đang cầm khi tay nghiêng.

## 8a. Cảnh (đóng băng trong `round3/test31/scenes.json`, seed 100000 trở đi, chưa dùng bao giờ)
Sáu nhóm của phần 7: detour 60, occupied 15, covered 15, hemmed 20, goal 18, plain 40 (168 cảnh). Ba nhóm mới: far 30 (khối cách chân robot
49–56 cm), stack 30 (đặt khối này lên khối kia), slippery 30 (khối trơn, ma sát 0,35).
Điều kiện: v3 (đúng mã bản 3 đã đo; arm-server dựng lại từ mã hiện tại với cách báo góc cũ, vì tệp chạy cũ không còn) · full (bản 3.1) ·
see (bản 3.1 nhưng khi L5 chặn thì không tìm cách khác: không đường vòng, không nghiêng tay sang bên, không dọn; chỉ nhóm detour).

## 8b. Chỉ số
Như 7b. Thêm: tuột = robot ghi nhận gắp hụt hoặc rơi khi đang mang (check_grasp, check_carry), tính theo lượt có ít nhất một lần và theo số lần gắp.
So sánh ghép cặp theo cảnh, McNemar chính xác hai phía; khoảng tin cậy Wilson 95 %.

## 8c. Dự đoán, viết trước
K1 (chính) sáu nhóm cũ: số lượt có tuột, full < v3. K2 far: thành công full > v3. K3 sáu nhóm cũ: thành công full > v3 (bản 3 đã đạt
khoảng 94 % nên có thể không đủ cảnh để thấy). K4 detour: full > see (lặp lại H2, lần trước 9 so với 2, p = 0,065; báo cả hai lần, không gộp).
K5 không hại hơn: số lượt chạm vật khác và số lượt báo xong nhưng sai không nhiều hơn v3. stack: báo khoảng tin cậy.
slippery: tập phát triển không cho thấy khác biệt (8/10 và 8/12 so với 7/10), chỉ báo khoảng tin cậy.

## 8d. Luật chạy
Như 7f: mỗi cảnh × điều kiện một lượt, chạy lại chỉ khi lỗi dàn thử, không sửa mã sau khi xem kết quả.
Đã xem khi phát triển: 72 cảnh seed 73000–83000 (3.1 đạt 69/72, bản 3 đạt 54/69 ở lần đọc cuối), 101 cảnh seed 120000–129999, và 8 cảnh từng bị chặn.

# Phần 9: lưới vùng làm việc, đo thêm (viết 25/12/2026 khoảng 11:05, trước khi đo bản 3)

Viết sau khi đã thấy kết quả phần 8 và lưới 264 lượt của bản 3.1 (240/264; bản đầu 244/264 ở phần 2). Mục đích là mô tả, không phải kiểm
định giả thuyết mới. Điều đã thấy: ở điểm xa hơn 48 cm bản đầu vẫn gắp được 92/110, với tay nghiêng trung vị 53 độ (đo từ góc khớp ghi
lại) mà nó không biết, vì arm-server cũ luôn báo góc lệch 0. Bản 3 kiểm tra cả khối đang cầm nên từ chối tư thế đó (phần 8, nhóm far: 0/30,
lý do “green_cube in the hand”). Phần này đo bản 3 trên đúng 264 lượt đó để thấy đủ ba mốc.
- Mã: bản 3 đúng như đã đo ở phần 8 (v3_code, cả tệp đo) và arm-server của nó (cổng 9000–9017).
- 264 lượt như phần 2 (cùng vị trí, cùng seed), mỗi lượt một lần, chạy lại chỉ khi lỗi dàn thử.
- Báo: số lượt đạt theo khoảng cách tới chân robot (tới 48 cm, 48–62 cm, xa hơn), ghép cặp với bản đầu và bản 3.1.

## 9b. Lưới lần hai, có kiểm tra vật cản (viết 25/12/2026 khoảng 11:18, trước khi chạy)
Lưới của phần 2 có trước phần kiểm tra vật cản, nên report_study chạy nó với obstacles=False. Hai lần đo vừa rồi (bản 3.1: 240/264, bản 3: 242/264)
vì thế không gửi khối đang cầm cho arm-server, khác với cách hai bản này chạy bình thường (mặc định obstacles=True, như phần 7 và 8). Lời giải thích
ở đầu phần 9 đúng cho cách chạy bình thường, nhưng lưới lần một không kiểm tra được nó.
Đo lại cả hai bản với obstacles=True, đúng 264 lượt đó, mã và arm-server như trên (chỉ đổi cờ này, qua round3/grid_on.py).
Dự đoán: bản 3 gắp được dưới 48 cm nhưng không gắp được xa hơn (lý do “in the hand vs the table”); bản 3.1 gắp được mọi điểm tới 62 cm.
Kết quả 9b (viết sau khi chạy): bản 3 đạt 151/154 lượt tới 48 cm, 0/86 lượt từ 48 đến 62 cm, 0/24 lượt xa hơn; mọi lượt bị từ chối đều vì
“in the hand vs the table”. Bản 3.1 đạt 151/154, 86/86 và 0/24 (giới hạn tầm với đặt ở 62 cm). Đúng như dự đoán.

# Phần 10: bản 3.2 và mô hình đệm ngón (viết trước khi chạy, 25/12/2026, 13:44)

Phần 8 không xác nhận K1 (bớt tuột) và cho thấy bản 3.1 giữ khối trơn kém hơn bản 3. Tìm nguyên nhân trên cảnh phát triển thấy hai việc khác nhau:
- Phương pháp: L5 kiểm tra đường đi của vật đang cầm, nhưng không biết vật nặng bao nhiêu. Khớp mềm nên khối 60 g kéo tay thấp hơn đường đã kiểm
  tra khoảng 8 mm (tệ nhất 17 mm), trong khi L5 chỉ chừa 2 mm.
- Bàn thử: trong mô phỏng, tay kẹp dừng ở chỗ hai ngón vừa chạm và không có lực nào đưa vật về giữa, nên vật trôi dần tới lúc một ngón mất chạm. Đệm
  ngón thật đàn hồi nên có lực đó. Ngoài ra mỗi nhịp tay đi theo thời gian thật còn vật đi đúng một bước, nên khi máy bận tay chạy trước vật.

## 10a. Thay đổi (đã đóng băng)
Bản 3.2 khác bản 3.1 ở hai chỗ, L1 và L2 giữ nguyên:
- L3 gửi trọng lượng của vật cùng hình hộp của nó; L5 cho động cơ gánh phần trọng lượng mà các khớp cảm thấy, không quá số đã khai.
- Khối đã tuột một lần thì lần sau kẹp sâu hơn (ngang tâm khối), nếu tay không xuống được thì như thường (4 mm trên tâm). Bản 3.1 kẹp cao hơn (14 mm).
Bàn thử có thêm lựa chọn “đệm đàn hồi” (soft_pads), và ở cả hai lựa chọn, tay và vật nay luôn đi cùng một thời gian.
Mã: `round3/v31_code` (bản 3.1), `round3/v32_code` (bản 3.2 và tệp đo), `round3/bin/arm-server-v32` (sha256 f728dcf1…) cho cả hai bản:
bản 3.1 không gửi trọng lượng nên bộ điều khiển chạy như cũ.

## 10b. Cảnh và điều kiện
258 cảnh mới, seed 130000 trở đi, chưa dùng bao giờ (`round3/test32/*/scenes.json`, sha256 0e1b86a1…), số lượng mỗi nhóm như phần 8: detour 60,
occupied 15, covered 15, hemmed 20, goal 18, plain 40, far 30, stack 30, slippery 30.
Hai bản (v31, full = 3.2) × hai bàn thử (soft = đệm đàn hồi, hard = mô hình kẹp cũ) trên cùng 258 cảnh: 1032 lượt.

## 10c. Chỉ số
- Lệch khỏi đường đã kiểm tra: trong lúc mang vật, khoảng cách từ đầu tay (theo góc khớp đo được) tới đoạn đường L5 đã kiểm tra; mỗi lượt lấy giá trị
  lớn nhất (`round3/hand_error.py`).
- Lệch chỗ đặt: khoảng cách ngang từ khối tới chỗ cần đặt lúc cuối, trung bình các khối của lượt; chỉ so các cảnh cả hai bản đều đạt.
- Tuột, thành công, chạm vật khác, báo sai: như 8b.
So sánh ghép cặp theo cảnh: McNemar chính xác cho đạt/không đạt, kiểm định dấu chính xác hai phía cho số đo; khoảng tin cậy Wilson 95 %.

## 10d. Dự đoán, viết trước
M1 (chính), bàn đệm đàn hồi: lệch khỏi đường đã kiểm tra của 3.2 nhỏ hơn 3.1.
M2, bàn đệm đàn hồi: lệch chỗ đặt của 3.2 nhỏ hơn 3.1.
M3, bàn đệm đàn hồi: thành công của 3.2 không kém 3.1; dự đoán cả hai trên 95 % nên khó thấy khác biệt.
M4, chỉ đổi bàn thử, cùng bản 3.1: số lượt có tuột với đệm đàn hồi ít hơn với mô hình kẹp cũ.
M5, mô hình kẹp cũ: 3.2 KHÔNG làm giảm số lượt có tuột so với 3.1 (cảnh phát triển: 51/156 và 52/154 lần gắp).
M6: ở cả hai bàn thử, 3.2 không chạm vật khác nhiều hơn 3.1.

## 10e. Luật chạy
Như 8d: mỗi cảnh × điều kiện một lượt, chạy lại chỉ khi lỗi dàn thử, không sửa mã sau khi xem kết quả. Hai bản chạy cùng lúc trên cùng loại máy chủ.
Đã xem khi phát triển: các lượt một-lần-gắp seed 121000–128659 và 77 cảnh đầy đủ seed 118000–126011 (đệm đàn hồi: 3.2 đạt 77/77, 3.1 đạt 76/77;
mô hình cũ: 70/77 và 72/77; lệch lớn nhất khỏi đường: trung vị 3,4 và 13,8 mm).

## 10f. Kết quả (viết sau khi chạy xong, 25/12/2026 14:03)
1032 lượt, 0 lỗi bàn thử, 106 tệp trong LOCKED.sha256 còn nguyên. Không sửa mã sau khi xem.
- M1 đúng: lệch lớn nhất khỏi đường đã kiểm tra, trung vị 3,6 mm (3.2) và 14,4 mm (3.1); 3.2 nhỏ hơn ở 256/257 cảnh, p = 2·10⁻⁷⁵.
- M2 đúng: lệch chỗ đặt, trung vị 3,2 và 5,7 mm; nhỏ hơn 184, lớn hơn 70 cảnh, p = 5·10⁻¹³.
- M3 đúng: 257/258 và 255/258 (p = 0,5), cả hai trên 95 %.
- M4 đúng: bản 3.1 có khối tuột ở 4/258 lượt với đệm đàn hồi, 77/258 với mô hình kẹp cũ, p = 4·10⁻²⁰.
- M5 đúng: mô hình kẹp cũ, 3.2 có khối tuột ở 81/258 lượt, 3.1 ở 77/258, p = 0,75. Đạt 244/258 ở cả hai bản.
- M6 đúng: không lượt nào trong 1032 lượt chạm vật khác.
Thấy thêm, không dự đoán trước: với đệm đàn hồi 3.2 có khối tuột ở 9 lượt, 3.1 ở 4 lượt (p = 0,125); khối trơn với mô hình cũ 3.2 đạt 18/30, 3.1 đạt 23/30 (p = 0,23).

# Phần 11 — Lon 150 g (viết 25/12/2026 14:09, trước khi chạy)

## 11a. Vì sao
Lon là điểm yếu đã ghi trong báo cáo (bản đầu đạt 26/60). Trên cảnh phát triển thấy hai nguyên nhân khác nhau:
- Phương pháp: bản 3.1 không biết lon nặng 150 g nên tay bị kéo thấp 4 đến 5 cm so với đường đã kiểm tra.
- Mô phỏng: lon đặt xuống hơi nghiêng thì lắc mạnh dần rồi đổ, vì điểm tựa của vành lon được tính trễ một bước 5 ms.
  Đã sửa trong arm-world (`lead_the_rim`: lấy điểm tựa ở cuối bước, thêm ma sát lăn 1 mm); hình hộp không bị ảnh hưởng.
Phương pháp giữ nguyên bản 3.2 đã đóng băng ở phần 10; phần này không sửa gì ở năm tầng.

## 11b. Cảnh và điều kiện
60 cảnh mới, seed 140000–140059, lon là vật cần gắp, ba khối là vật khác trên bàn, một trong ba chỗ đặt (`round3/testcan/*/scenes.json`).
Hai bản (v31, full = 3.2) × ba bàn thử, mỗi bàn thử đổi đúng một thứ so với bàn trước:
- hard: mô phỏng cũ, như mọi lần đo trước phần 10 (`bin/arm-server-v32`, mô hình kẹp cũ)
- soft: thêm đệm đàn hồi (`bin/arm-server-v32`)
- rim: thêm bản sửa lon lắc (`bin/arm-server-rim`, sha256 95c1b1a7…)
360 lượt. Mã: `round3/can_code` (= v32_code, chỉ thêm loại cảnh có lon trong hierarchy_study.py) và `round3/v31_code`.
Đạt = lon đã được nhấc lên và cuối cùng đứng thẳng trong vòng 4 cm quanh chỗ cần đặt.

## 11c. Dự đoán, viết trước
N1 (chính), bàn rim: 3.2 đạt nhiều cảnh hơn 3.1 (cảnh phát triển: 27/27 và 13/27).
N2, cùng bản 3.2: bàn rim đạt nhiều cảnh hơn bàn soft (phát triển: 27/27 và 22/27).
N3, cùng bản 3.2: bàn soft đạt nhiều cảnh hơn bàn hard (phát triển: 22/27; chưa chạy hard với lon cũ, hard với lon đã sửa đạt 8/27).
N4, bàn rim: lệch lớn nhất khỏi đường đã kiểm tra của 3.2 nhỏ hơn 3.1 (phát triển: trung vị 7,7 và 43 mm).
N5, bàn hard: không thấy 3.2 hơn 3.1 (phát triển, hard với lon đã sửa: 8/27 và 10/27).
N6, bàn rim: 3.2 không chạm vật khác nhiều hơn 3.1.
So sánh ghép cặp theo cảnh, kiểm định như 10c. Mỗi cảnh × điều kiện một lượt, chạy lại chỉ khi lỗi bàn thử, không sửa mã sau khi xem kết quả.
