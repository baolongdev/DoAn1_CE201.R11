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

## 11d. Kết quả (viết sau khi chạy xong, 25/12/2026 14:13)
360 lượt, 0 lỗi bàn thử, 109 tệp trong testcan/LOCKED.sha256 còn nguyên. Không sửa mã sau khi xem.
- N1 đúng: bàn rim, 3.2 đạt 60/60, 3.1 đạt 32/60, p = 7·10⁻⁹.
- N2 đúng: bản 3.2 đạt 60/60 ở bàn rim, 52/60 ở bàn soft, p = 0,008.
- N3 đúng: bản 3.2 đạt 52/60 ở bàn soft, 7/60 ở bàn hard, p = 7·10⁻¹³.
- N4 đúng: bàn rim, lệch lớn nhất khỏi đường đã kiểm tra, trung vị 6,9 và 41,6 mm (51 cảnh cả hai bản đều nhấc được lon), p = 9·10⁻¹⁶.
- N5 đúng: bàn hard, cả hai bản đạt 7/60, p = 1.
- N6 đúng: bàn rim, 3.2 không chạm vật khác lượt nào, 3.1 chạm 1 lượt.
Thấy thêm: bàn rim, lượt có tuột 0/60 và 29/60 (p = 4·10⁻⁹); lệch chỗ đặt trung vị 3,8 và 10,7 mm (32 cảnh cả hai bản đều đạt, p = 2·10⁻⁸).

## 11e. Đo thêm: bản đầu với lon trên cùng cảnh (viết 25/12/2026 14:51, trước khi chạy; không nằm trong kế hoạch đã khóa)
Bản đầu từng đạt 26/60 với lon, nhưng trên cảnh khác (lon cách chân robot 37–42 cm, luôn đặt vào giữa), nên không biết các lượt hỏng do phương pháp hay do mô phỏng.
Chạy mã của bản đầu (`round3/old_code/VlaRunner`, điều kiện `old`) trên đúng 60 cảnh của phần 11, ba bàn thử, 180 lượt, kết quả ở `round3/testcan_old/`:
`asis` máy chủ của bản đầu (`old_code/arm-server`), `hard` như bàn hard của phần 11, `rim` như bàn rim của phần 11.
Dự đoán: bản đầu đạt nhiều cảnh hơn ở `rim` so với `hard`; ở `rim` nó vẫn kém bản 3.2, vì không biết trọng lượng của lon. Cách đọc: McNemar ghép cặp theo cảnh, chấm như phần 11.
Lưu ý khi đọc: máy chủ mới báo đúng khi tay phải nghiêng, máy chủ của bản đầu thì không; vì vậy ở `hard` và `rim` bản đầu có thể từ chối lon ở xa mà ở `asis` nó nhận.

## 11f. Kết quả của 11e (viết sau khi chạy xong, 25/12/2026 15:01)
180 lượt. 10 lượt đầu tiên lỗi bàn thử (máy bận: chương trình không bắt đầu trong 2 giây, cảnh chưa kịp hiện) và được chạy lại một lần; sau đó đủ 180, 0 lỗi.
- Bản đầu đạt 11/60 với mô phỏng của chính nó, 12/60 với mô hình kẹp cũ và đồng hồ đã sửa, 24/60 với mô phỏng đã sửa đủ (24 so với 12: p = 0,0005).
- Mọi lượt đạt đều là lon cách chân robot dưới 45 cm: 24/30 ở mô phỏng đã sửa đủ, so với 26/30 của bản 3.1 (p = 0,5) và 30/30 của bản 3.2 (p = 0,031). Lon ở xa hơn: 0/30 ở cả ba bàn thử.
- Ở đúng vùng mà bản đầu được đo lần trước (37–42 cm, 12 cảnh): 5/12 với mô phỏng của nó (lần trước 26/60), 12/12 với mô phỏng đã sửa đủ.
Hai dự đoán đúng. Lý do viết kèm (“vì không biết trọng lượng của lon”) thì không được kiểm tra: ở mô phỏng đã sửa đủ, 34 trong 36 lượt hỏng là robot từ chối vì ngoài tầm với (30 lon ở xa và 4 lon ở gần), không phải vì tay võng.

# Đính chính cho phần 8, 10 và 11 (viết 25/12/2026 15:05, sau khi một người kiểm tra độc lập chấm lại 2336 lượt)
Không số nào đã công bố bị sai. Những điểm sau phải đọc kèm; phần đã khóa ở trên được giữ nguyên.
- Phần 10: lượt đầu bắt đầu lúc 13:44:31, tệp khóa được tạo lúc 13:45:50, tức là 79 giây sau. Khi đó 92/516 lượt của bàn thử đệm đàn hồi đã xong (46 của mỗi bản), và kết quả chưa được xem.
  Vì vậy phần 10 không phải là “khóa trước khi chạy” mà là “viết trước khi chạy, khóa trước khi xem kết quả”.
- Phần 11: bàn thử `hard` không phải mô phỏng của những lần đo trước phần 10. Nó dùng mô hình kẹp cũ nhưng đồng hồ của tay và của vật đã được sửa.
- Cách chấm từ phần 7 trở đi không kiểm tra tay đã thả vật hay chưa. Trong 1912 lượt đạt có 16 lượt kết thúc khi tay còn khép; cả 16 lượt robot đều tự báo hỏng.
  Ảnh hưởng đáng kể duy nhất: phần 10, khối trơn, mô hình kẹp cũ: 18/30 và 23/30 (p = 0,23) thành 12/30 (bản 3.2) và 21/30 (bản 3.1), p = 0,049.
- “Tuột” là số robot tự ghi nhận. Với khối, đếm từ dữ liệu chuyển động cho cùng kết luận. Với lon ở bàn `hard` thì không: robot ghi nhận 13 lượt (3.2) và 19 lượt (3.1), dữ liệu chuyển động cho thấy 49 và 37 lượt.
- M3, M5, M6, N5, N6 là dự đoán “không khác” hoặc “không kém hơn” nhưng không đặt trước mức sai khác chấp nhận được, nên dữ liệu chỉ không trái với chúng. Khoảng tin cậy 95 % của M5: từ −5,5 đến +8,6 điểm phần trăm.
- N1, chia theo khoảng cách (không có trong kế hoạch): lon dưới 45 cm 26/30 và 30/30 (p = 0,125); từ 45 cm 6/30 và 30/30 (p = 10⁻⁷).
- Phần 8: hiệu chỉnh Holm cho K1–K4 thì K3 còn p = 0,045. Bản `see` chạy sau hai bản kia, lúc máy rảnh hơn, trên mô phỏng còn phụ thuộc vào tải của máy, nên K4 so hai điều kiện chạy khác nhau.
- Bản sửa lon lắc gồm hai thay đổi. Đo lại với 252 cách đặt (`round3/testcan_old/rocking.csv`): chưa sửa, 95 lon đổ; chỉ đổi điểm tựa, 0 đổ nhưng 122 còn lắc sau 6 giây; thêm ma sát lăn 0,5 mm còn 67; 1 mm còn 0.
  Mức 1 mm được chọn vì nó dừng được chuyển động lắc, không lấy từ phép đo nào.

# Phần 12: tầng hiểu lệnh, bản 9 (viết 25/12/2026 23:56, trước khi chạy)

## 12a. Vì sao, và đổi gì
Bản 8 chỉ làm đúng 26/80 câu phát triển mà không cần hỏi, có 4 câu làm sai. Nguyên nhân: mất dấu nên lẫn từ (nha/nhả, đó/đỏ, lớn/lon), ít động từ và từ đệm, chỉ hiểu một thứ tự từ,
phần tả vật nuốt cả chỗ đặt, chỗ vật đang nằm bị hiểu là chỗ cần đặt, và mô hình nhìn ảnh sai màu dù xác suất 1,00.
Bản 9: từ điển có dấu; đọc theo mệnh đề và cụm danh từ, trật tự tự do; vị trí theo tọa độ đo được; bảng màu của đồ vật thường gặp.
Robot chỉ làm khi một luật chỉ ra vật. Mô hình nhìn ảnh đứng một mình thì chỉ được dùng để hỏi lại người dùng.

## 12b. Câu, cảnh, cách chấm
Tập khóa `round3/l1_v9/kin/cau-kiem-tra.tsv`: do một trợ lý khác viết khi chưa thấy chương trình; đề bài là 120 câu (thuong 36, vi_tri 24, mo_ta 24, khac 12, tu_choi 18, hoi_lai 6).
Người viết bản 9 chưa mở tập này. Cảnh mới, seed 66000–66004. Bản 8 = `round3/v32_code`, bản 9 = `round3/l1_v9/v9_code`, chung một chương trình chấm (của bản 9).
Đơn vị là câu, không phải lượt, vì một câu trên năm cảnh không phải năm trường hợp độc lập. Kết quả của câu là kết quả xấu nhất trên các cảnh, theo thứ tự:
right, asks_right, asks_wrong, wrong_refusal, wrong_action. Câu vị trí không có đáp án rõ (cách nhau dưới 3 cm) ở cảnh nào thì bỏ cảnh đó.
So sánh ghép cặp theo câu, McNemar chính xác hai phía, mức 0,05. Khoảng tin cậy Wilson 95 %. Chấm bằng `judge.py`, đã khóa.

## 12c. Dự đoán, viết trước
Q1 (chính): bản 9 có nhiều câu right hơn bản 8, p < 0,05.
Q2: số câu wrong_action của bản 9 không nhiều hơn bản 8, và không quá 3 câu.
Q3: bản 9 right ở ít nhất 75 % số câu.
Q4: tu_choi: bản 9 right ở ít nhất 16/18 câu và không có nhiều wrong_action hơn bản 8.
Q5: mo_ta: bản 9 có nhiều câu right hơn bản 8, p < 0,05.
Q6: bản 9 gọi mô hình nhìn ảnh ở ít lượt hơn bản 8.
Q7 (hồi quy, tập A, B, C đã biết, seed cũ, đếm theo lượt, không kiểm định): ở mỗi tập, bản 9 không ít right hơn và không nhiều wrong_action hơn bản 8.
Điều chống lại bản 9: Q1 hoặc Q2 sai; hoặc một loại câu nào đó có nhiều wrong_action hơn bản 8.

## 12d. Đã xem khi phát triển, và luật chạy
80 câu phát triển (cùng người viết với tập khóa, nên tập khóa giống văn phong này hơn người dùng thật): bản 9 right 79/80 ở lần chạy cuối có mô hình, 0 wrong_action.
Bảng màu và từ điển được viết khi đã biết các câu này, tập A, B, C và 106 câu gõ trên trang chạy thật, nên có chứa đồ vật và từ của chúng.
Danh sách tự viết thứ hai, 100 câu: lần chạy đầu tiên (chưa có mô hình) right 84, 0 wrong_action; đây là ước lượng sát hơn cho câu mới. Cũng đã xem 3 cảnh của A, B, C với bản 9.
Kết quả bản 8 trên A, B, C lấy lại từ `round3/l1/v8_*.jsonl` (cùng mã, cùng seed), không chạy lại.
Một lượt duy nhất, chạy lại chỉ khi lỗi chương trình chạy thử, không sửa mã sau khi xem kết quả.

## 12e. Kết quả (viết sau khi chạy xong, 25/12/2026 23:59)
120 câu, 576 lượt mỗi bản, 0 lỗi chương trình, 194 tệp trong `round3/l1_v9/LOCKED.sha256` còn nguyên. Không sửa mã sau khi xem.

| loại | n | bản 8: right / hỏi đúng / hỏi sai / từ chối sai / làm sai | bản 9: right / hỏi đúng / hỏi sai / từ chối sai / làm sai |
|---|---|---|---|
| thuong | 36 | 4 / 0 / 0 / 32 / 0 | 14 / 5 / 0 / 17 / 0 |
| vi_tri | 24 | 0 / 1 / 0 / 21 / 2 | 9 / 7 / 0 / 8 / 0 |
| mo_ta | 24 | 1 / 0 / 1 / 20 / 2 | 12 / 5 / 0 / 7 / 0 |
| khac | 12 | 1 / 0 / 0 / 11 / 0 | 5 / 1 / 0 / 6 / 0 |
| tu_choi | 18 | 18 / 0 / 0 / 0 / 0 | 17 / 0 / 1 / 0 / 0 |
| hoi_lai | 6 | 0 / 0 / 0 / 6 / 0 | 4 / 0 / 0 / 2 / 0 |
| tổng | 120 | 24 / 1 / 1 / 90 / 4 | 61 / 18 / 1 / 40 / 0 |

- Q1 đúng: right 61/120 (51 %, khoảng tin cậy 42–60 %) và 24/120 (20 %, 14–28 %); chỉ bản 9 đúng 39 câu, chỉ bản 8 đúng 2 câu, p = 8·10⁻¹⁰.
- Q2 đúng: 0 câu làm sai (bản 9) và 4 câu (bản 8); riêng chênh lệch này không có ý nghĩa thống kê (p = 0,12).
- Q3 SAI: dự đoán ít nhất 75 %, đo được 51 %. Tính cả câu hỏi lại đúng thì 79/120 (66 %).
- Q4 đúng: 17/18, 0 câu làm sai. Câu còn lại bản 9 hỏi lại, bản 8 từ chối đúng.
- Q5 đúng: 12/24 và 1/24, p = 0,001.
- Q6 đúng: 20 và 126 trong 576 lượt cần mô hình nhìn ảnh.
- Q7 đúng, theo lượt: A 462/463 (bản 8: 436), B 296/297 (279), C 684/725 (297); làm sai 0, 0, 0 (bản 8: 0, 0, 50).
Không có điều nào chống lại bản 9 xảy ra. Khoảng cách giữa 79/80 câu phát triển và 61/120 câu khóa cho thấy luật khớp quá mức với câu đã xem;
con số để báo cáo cho câu mới là 51 %, không phải 99 % hay các tập A, B, C. Lỗi còn lại chủ yếu là từ chối câu hợp lệ (40/120): từ mới, câu có “không/đừng” ở phần phụ, và câu tự sửa lời.

# Phần 13: bản 3.3 so với bản 3.2 (viết 26/12/2026 00:07, trước khi chạy)

## 13a. Vì sao, và đổi gì
Phần 11 cho thấy với lon, bản 3.2 đợi khoảng 5,5 giây mới cử động. Một đợt thử 106 câu, một đợt tình huống ngẫu nhiên và một đợt tấn công máy chủ, đều trên
cảnh phát triển, cho thấy thêm: vật đang cầm rơi khi robot đứng chờ câu sau, robot nhớ sai vật đang cầm sau lệnh dừng, và lệnh dừng khẩn cấp có thể phải đợi việc khác.
Bản 3.3 đổi: L4 chỉ tính các cách gắp khi cần tới và đọc ngân sách câu hỏi của máy chủ; L3 giữ vật đứng thẳng khi chờ và kiểm tra lại cả câu ở cuối; L2 từ chối
đặt vật rộng lên khối; L5 cho lệnh dừng đi trước mọi việc khác và chặt hơn với cấu hình; L1 là bản 9 (đo riêng ở phần 12, các câu ở đây bản 8 cũng hiểu).
Mã: `round3/v33_code`, `round3/bin/arm-server-v33`. Bản 3.2: `round3/can_code`, `round3/bin/arm-server-rim`. Mỗi bản dùng máy chủ của mình.

## 13b. Cảnh và điều kiện
358 cảnh mới, seed 330000 trở đi, chưa dùng bao giờ: detour 60, occupied 15, covered 15, hemmed 20, goal 18, plain 40, far 30, stack 30, slippery 30, lon 60, và
nhóm mới hold 40 (hai câu: gắp, rồi đặt; vật nằm trong tay giữa hai câu; một nửa là lon). Đệm đàn hồi. Hai bản chạy cùng lúc, mỗi bản 18 máy chủ, cùng cảnh:
716 lượt. Lượt lỗi bàn thử được chạy lại; mọi lượt khác tính lần đầu. Tính đạt như phần 10 và thêm: tay đã thả vật (cho cả hai bản).

## 13c. Dự đoán, viết trước (phân tích: `round3/analyse33.py`, viết trước khi chạy)
- P1 (chính): trên 318 cảnh không phải hold, bản 3.3 không kém bản 3.2 quá 3 điểm phần trăm: cận dưới khoảng tin cậy 95 % của hiệu ghép cặp lớn hơn −3.
- P2: thời gian tới cử động đầu với lon ngắn hơn: trung vị của bản 3.3 dưới 1 giây, và khoảng tin cậy của trung vị hiệu ghép cặp nằm dưới 0.
- P3: cả lượt ngắn hơn, ở khối và ở lon: khoảng tin cậy của trung vị hiệu ghép cặp nằm dưới 0.
- P4: nhóm hold: bản 3.3 đạt nhiều hơn (McNemar, p < 0,05).
- P5: vật khác bị xê dịch quá 1 cm: không nhiều hơn bản 3.2 và nhiều nhất 3 lượt.
Báo thêm, không phải giả thuyết: độ lệch khi mang (`carry_error.py`), kết quả từng nhóm, mọi lượt hỏng và lý do.

## 13d. Đã xem khi phát triển, và luật chạy
Trên cảnh phát triển (seed 175000–195000): 3.3 đạt 54/54, hold 16/16 so với 10/16 của 3.2; cử động đầu 0,15 so với 2,25 giây trên 16 cảnh. Vì vậy P2 đến P4
là kiểm tra lại điều đã thấy, trên cảnh mới. Chạy một lần. Không sửa mã, cảnh hay phân tích sau khi xem kết quả; dự đoán sai được báo như dự đoán đúng.

## 13e. Kết quả (viết sau khi chạy xong, 26/12/2026 00:17)
716 lượt, 0 lỗi bàn thử, không chạy lại lượt nào, 250 tệp trong `round3/test33/LOCKED.sha256` còn nguyên (khóa trước khi chạy). Số đầy đủ: `round3/test33/phan-tich.txt`.
- P1 đúng: 315/318 và 315/318 (mỗi bản đạt riêng 1 cảnh); hiệu 0 điểm, khoảng tin cậy −1,07 đến 1,07, trong giới hạn −3 đã đặt.
- P2 đúng: với lon, cử động đầu 0,17 so với 5,54 giây; hiệu ghép cặp −5,36 giây (−5,91 đến −5,27).
- P3 đúng: khối 14,37 so với 16,32 giây (−1,66; −1,82 đến −1,36); lon 13,70 so với 20,06 giây (−6,61; −6,74 đến −6,41).
- P4 đúng: hold 40/40 so với 22/40, p = 8·10⁻⁶. Cả 18 lượt hỏng của bản 3.2 là lon (2/20 lon đạt, 20/20 khối đạt): lon rơi khi tay về tư thế chờ.
- P5 đúng: 0 lượt làm vật khác xê dịch quá 1 cm; bản 3.2 có 1 lượt.
Ba lượt hỏng của bản 3.3: goal_334017 (không với tới; bản 3.2 đạt), hemmed_333013 (không có đường; cả hai bản), can_340046 (không thấy lon sau khi gắp; cả hai bản). Không bản nào báo xong khi chưa xong.
Bản 3.3 không làm đúng nhiều hơn bản 3.2 ở các tình huống cũ; nó nhanh hơn và giữ được lon giữa hai câu.

## 13f. Sửa sau khi đo (26/12/2026; không nằm trong mã đã khóa, chỉ thử trên cảnh phát triển)
- Vật lạ đứng ngay tư thế chờ làm robot đang cầm vật bị kẹt: nay tay chờ sang một bên.
- Lon trượt khỏi tay khi tay thẳng phải nghiêng tới 20 độ để nhấc cao: nay nhấc thấp hơn thay vì nghiêng. Một cảnh rơi 5/9 lần, sau khi sửa 0/9; 81/81 cảnh phát triển đạt trước và sau khi sửa.
- “Đặt về chỗ cũ” khi tay trống: nay trả vật vừa nói tới về chỗ cũ. 559 câu đã biết đọc ra như cũ.
Số của phần 13 là số của mã đã khóa (`round3/v33_code`), không phải của mã sau khi sửa.
