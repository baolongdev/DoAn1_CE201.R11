# Ghi chú cho buổi bảo vệ

Slide: `index.html`, 15 slide chính và 9 slide dự phòng. Phần nói ước khoảng 11 phút 10 giây, tính theo số chữ; cần đọc thử có bấm giờ.

- Chuyển slide: phím mũi tên, phím cách, bấm chuột hoặc vuốt. `Home` về đầu, `End` tới slide kết luận; slide dự phòng nằm ngay sau đó.
- `F` toàn màn hình (hoặc `F11`), `N` ghi chú, `O` xem tất cả slide.
- In: mỗi slide một trang. Bật ghi chú trước khi in thì mỗi trang có slide và lời nói.
- Video nằm trong `~/robotarm-vla/report_web/videos/`; mở sẵn trước khi trình bày.
- Số trong tệp này không tự đổi theo `index.html`. Khi sửa số trong khối `SO` của `index.html` thì sửa cả ở đây.

## Lời nói cho từng slide

### 1. Hệ thống điều khiển phân tầng đa phương thức cho cánh tay robot 6 bậc tự do dựa trên thị giác và ngôn ngữ (20 giây)

Kính chào thầy cô và các bạn. Chúng em xin trình bày Đồ án 1: hệ thống điều khiển phân tầng đa phương thức cho cánh tay robot sáu bậc tự do, dựa trên thị giác và ngôn ngữ. Nói ngắn gọn: người dùng nói một câu, robot tự nhìn bàn, tự gắp và tự đặt. Toàn bộ kết quả hôm nay được đo trong mô phỏng.

### 2. Bài toán: người nói một câu, robot tự gắp và đặt cho đúng (40 giây)

Bài toán nghe thì đơn giản: người dùng nói “gắp khối xanh lá rồi đặt sang bên trái”, robot làm theo. Nhưng câu nói không cho biết khối đang ở đâu, tay phải đi đường nào, và bàn đã sẵn sàng hay chưa. Ba ảnh này là ba cảnh lấy từ phần thử nghiệm. Ở ảnh thứ nhất, khối cần gắp bị khối đỏ đè lên. Ở ảnh thứ hai, một hộp mà robot không biết trước đứng chắn giữa đường. Ở ảnh thứ ba, chỗ cần đặt đang có vật khác. Nếu chỉ làm đúng từng chữ thì robot sẽ kẹt, hoặc làm đổ vật khác. Vì vậy robot phải hiểu câu lệnh, nhìn bàn, tìm đường, và biết dừng khi không an toàn.

### 3. Bảy mục tiêu của đề cương đều đã làm trong mô phỏng (40 giây)

Đề cương đặt ra bảy mục tiêu, từ dựng mô phỏng cho tới đánh giá bằng số. Mục tiêu nào cũng đã có phần làm tương ứng. Chúng em tự viết máy chủ mô phỏng và điều khiển bằng Rust. Camera cho ảnh màu và độ sâu, tìm được khối với độ lệch trung vị khoảng 1,1 mi-li-mét. Câu lệnh có thể là tiếng Việt hoặc tiếng Anh, trong một tập lệnh giới hạn. Phần làm thêm so với đề cương là các lệnh nhiều bước như đổi chỗ, xếp tháp, dọn chỗ, và khả năng tự tìm đường vòng. Điều cần nói rõ ngay: mọi thứ đều ở trong mô phỏng, đúng phạm vi của đề cương. Tay robot thật chưa được thử.

### 4. Năm tầng, mỗi tầng một việc, có lỗi thì báo lên trên (40 giây)

Đây là cấu trúc chính của hệ thống. Tầng một đọc câu lệnh. Tầng hai chia thành từng bước. Tầng ba lo việc gắp và đặt một vật. Tầng bốn tính góc của sáu khớp và tìm đường. Tầng năm là máy chủ an toàn: nó kiểm tra đường đi rồi mới cho động cơ chạy. Camera dùng chung cho các tầng. Mũi tên xanh là việc được giao xuống. Mũi tên xám là phần quan trọng nhất: khi một tầng không làm được, nó không làm liều, mà báo lên tầng trên kèm lý do. Nhờ chia tầng như vậy, mỗi phần có thể thử riêng, và khi hỏng chúng em biết hỏng ở tầng nào.

### 5. “Gắp khối đỏ rồi đặt sang bên trái”: xong sau 14,2 giây (45 giây)

Đây là một lượt chạy có thật của bản 3.2, không phải hình minh hoạ. Câu lệnh là “gắp khối đỏ rồi đặt sang bên trái”. Luật đọc xong câu gần như tức thì. Camera thấy khối đỏ cách chân robot 37 xăng-ti-mét. Tầng hai xem bàn, thấy không cần thêm bước nào. Tầng bốn tính tư thế khớp. Tầng năm kiểm tra rồi cho tay chạy, bắt đầu từ giây 0,7. Kẹp xong, tầng ba xem lại đã giữ chắc chưa. Sau khi đặt, camera đo lại lần nữa. Cả lượt mất 14,2 giây, trong đó nhìn và tính chỉ khoảng 1,5 giây. Khối nằm cách đích 5,7 mi-li-mét, tính theo vị trí thật trong mô phỏng. [Video cùng câu lệnh, ở một cảnh khác: videos/layers_cube_54000_0.mp4]

### 6. Tầng dưới không làm được thì tầng trên tìm cách khác (45 giây)

Phần này là lý do chúng em chọn cấu trúc phân tầng. Xin đọc hình từ dưới lên. Tầng năm từ chối một đường đi vì vướng vật, và nói rõ vướng vật nào. Tầng bốn thử hướng kẹp khác, nghiêng tay hoặc đi vòng. Nếu vật tuột khỏi tay, tầng ba nhìn lại rồi gắp lại. Vẫn không được thì tầng hai thêm bước dời vật cản. Nếu câu lệnh không nhắc tới vật đó, robot hỏi người dùng trước khi động vào. Trong 258 lượt của bản 3.2, 87 lượt gặp ít nhất một lỗi, và 86 lượt trong số đó vẫn xong. Số này được tính lại sau khi đo, không nằm trong kế hoạch viết trước, nên chúng em chỉ dùng để mô tả. [Video: videos/full_covered_82000.mp4]

### 7. Tầng an toàn kiểm tra đường đi trước khi tay chạy (50 giây)

Tầng năm là chốt chặn cuối cùng. Các tầng trên chỉ gửi đường đi mà chúng muốn. Máy chủ kiểm tra cả đường đó, thấy một chỗ không an toàn là từ chối toàn bộ, trước khi tay nhúc nhích. Nó xét năm thứ: giới hạn góc của khớp, tay tự chạm thân, mặt bàn, các vật camera thấy, và vật đang cầm. Chúng em thử gửi 300 đích khớp ngẫu nhiên, 94 đích bị chặn. Trong 358 lượt của bản hiện nay, không vật nào khác bị xê dịch quá một xăng-ti-mét khi kết thúc lượt. Lệnh dừng làm tay đứng yên sau trung vị 0,43 giây. Điểm yếu còn lại: khi dừng khẩn cấp lúc đang mang vật, vật vẫn có thể rơi. Chúng em sẽ nói ở phần sau.

### 8. Mô hình hình ảnh chỉ gọi tên vật, không điều khiển tay (50 giây)

Đề tài có chữ đa phương thức, nên cần nói rõ mô hình học máy làm gì. Luật luôn đọc câu trước. Câu gọi tên màu thì luật tự hiểu. Câu theo vị trí, như khối gần robot nhất, được tính bằng toạ độ camera đo. Khi luật không biết vật nào, hệ thống hỏi mô hình Qwen3-VL, hai tỉ tham số. Ví dụ trên hình lấy từ một lần đo trước. Ảnh được đánh số, và mô hình chỉ đáp một con số. Nó không đưa ra toạ độ hay góc khớp, nên dù nó chọn nhầm, đường đi vẫn phải qua tầng an toàn. Ở bản hiện nay, nếu chỉ có mô hình đoán thì robot hỏi lại. Trên 120 câu chưa thấy khi viết chương trình, bản này đúng ngay 61 câu, bản trước 24 câu.

### 9. Cách đo và dự đoán được viết ra trước khi chạy (50 giây)

Trước mỗi lần đo chính, chúng em viết ra câu hỏi, cách chấm và dự đoán. Các bản được so sánh chạy trên đúng những cảnh như nhau, là cảnh mới, chưa dùng khi phát triển. Mỗi cảnh chạy một lần, không chọn lượt đẹp, và không sửa chương trình sau khi xem kết quả. Điểm được chấm bằng vị trí thật của vật trong mô phỏng, thông tin mà robot không được dùng. Từ lần đo bản 3.3, tay còn phải đã thả vật thì mới tính là xong. Năm dự đoán cho bản 3.3 đều đúng, nhưng ba trong số đó chỉ kiểm tra lại điều chúng em đã thấy khi phát triển. Cũng có dự đoán sai: tầng hiểu lệnh được dự đoán đúng ngay ít nhất 75% số câu mới, và chỉ đạt 51%. Chúng em báo cáo đúng như vậy.

### 10. Xong 256/258 lượt với khối và 59/60 lượt với lon (50 giây)

Đây là kết quả của bản hiện nay, bản 3.3. Mỗi ô vuông là một lượt chạy trên một cảnh mới. Có mười tình huống, từ cảnh thường tới khối bị đè, khối ở xa, khối trơn và lon nặng 150 gam. Với khối, 256/258 lượt xong; với lon, 59/60. Ở cả ba lượt không xong, robot đều tự báo là không làm được. Bản 3.2 trên cùng cảnh đạt 257/258 và 58/60, nên bản 3.3 không làm đúng nhiều hơn. Cái được là nhanh hơn, và giữ được lon khi chờ câu lệnh tiếp theo. Có một điều kiện đi kèm: ngón kẹp được mô phỏng có đệm đàn hồi. Với mô hình ngón kẹp cũ, chúng em mới đo bản 3.2: 244/258 với khối và chỉ 7/60 với lon. Đệm của tay kẹp thật thì chưa đo.

### 11. Bản 3 làm được cả khi bàn chưa sẵn sàng cho câu lệnh (50 giây)

Hình này trả lời câu hỏi: chia tầng và báo lỗi lên trên có ích không. Cột xám là bản cũ: không thấy vật lạ, và gặp vướng thì báo lỗi rồi dừng. Cột xanh là bản 3, bản đầu tiên biết dời vật cản, hỏi người dùng và tìm đường vòng. Hai bản chạy trên cùng cảnh. Khi có hộp lạ chắn đường, số cảnh xong tăng từ 13/40 lên 36/40. Với ba tình huống tiếp theo, bản cũ không xong cảnh nào, bản 3 xong 42/45. Ở cảnh thường, hai bản gần như nhau. Bản cũ làm vật khác xê dịch hoặc đổ trong 26 lượt, bản 3 không lượt nào. Hai ảnh bên phải là cùng một cảnh: bản cũ kéo đổ hộp, bản 3 nâng tay qua hộp. [Video: videos/old_detour_80003.mp4, rồi videos/full_detour_80003.mp4]

### 12. Biết vật nặng bao nhiêu thì tay đi đúng đường hơn (45 giây)

Khi xem lại đường đi của tay, chúng em thấy một chỗ hở giữa hai tầng: tầng an toàn kiểm tra đường đi, nhưng bộ điều khiển không biết vật nặng bao nhiêu, nên tay bị kéo thấp xuống. Bản 3.2 gửi trọng lượng của vật xuống bộ điều khiển. Với khối 60 gam, chỗ lệch xa nhất giảm từ 14,4 còn 3,6 mi-li-mét, còn số lượt xong gần như không đổi. Với lon 150 gam, số lượt xong tăng từ 32/60 lên 60/60. Phần tăng chủ yếu nằm ở lon đặt xa chân robot hơn khoảng 45 xăng-ti-mét. Cách chia gần và xa này được chọn sau khi xem số liệu, nên chỉ là mô tả. [Video: videos/can_rim_v31_can_140001.mp4, rồi videos/can_rim_full_can_140001.mp4]

### 13. Những điều không như mong đợi hoặc chưa làm được (50 giây)

Phần này chúng em muốn nói thẳng. Thứ nhất, chúng em dự đoán kẹp thấp hơn thì khối ít tuột hơn. Số lượt có tuột giảm, 54 so với 70 trong 168 lượt, nhưng chưa đủ rõ, nên dự đoán không được xác nhận. Với khối trơn thì còn kém đi. Thứ hai, số lần tuột phụ thuộc rất mạnh vào cách mô phỏng đệm ngón, và chúng em chưa đo đệm thật. Thứ ba, bản sửa cho lúc dừng khẩn cấp không giữ được vật tốt hơn, nên chưa được dùng. Thứ tư, chúng em dự đoán tầng hiểu lệnh đúng ngay ít nhất 75% số câu chưa thấy, nhưng nó chỉ đúng 61/120 câu. Lỗi chủ yếu là từ chối nhầm những câu làm được.

### 14. Mọi số liệu đều đo trong mô phỏng, chưa có tay robot thật (45 giây)

Giới hạn lớn nhất là mọi số liệu đều đo trong mô phỏng. Chưa có lượt nào trên tay robot thật. Ảnh camera và mức nhiễu cũng là mô phỏng. Độ đàn hồi của đệm ngón là giá trị giả định. Robot chỉ làm việc với ba khối màu và một lon, và được cho biết trước màu, kích thước, trọng lượng của chúng. Các câu lệnh dùng để thử do nhóm và một trợ lý AI viết, chưa có người dùng khác. Về an toàn, máy chủ chỉ chừa 2 mi-li-mét quanh vật đang cầm, trong khi chỗ lệch xa nhất của mỗi lượt với khối có trung vị 3,5 mi-li-mét, nên khoảng chừa này còn nhỏ. Vì vậy chúng em không kết luận gì về robot thật hay về những vật chưa đo.

### 15. Kết luận (50 giây)

Chúng em rút ra ba điều. Một, chia tầng và báo lỗi lên trên giúp robot tự gỡ khi bàn chưa sẵn sàng: từ 0/45 lên 42/45 cảnh. Hai, các tầng phải đưa cho nhau đủ thông tin: khi bộ điều khiển biết trọng lượng, lon 150 gam đi từ 32/60 lên 60/60 lượt xong. Ba, mô hình học máy nên làm đúng phần của nó là gọi tên vật; đường đi vẫn do tầng an toàn kiểm tra. Việc tiếp theo là đo đệm ngón thật, để robot tự ước lượng trọng lượng vật lạ, rồi đo lại trên tay robot thật. Đồ án 2 sẽ thu dữ liệu và huấn luyện một mô hình nhỏ trên nền này. Chúng em xin cảm ơn thầy cô và mong nhận câu hỏi.

## Slide dự phòng

### Dự phòng 1. Tám chỉ số của đề cương, đo trên bản 3.3

Dùng khi hội đồng hỏi về các chỉ số đã hứa trong đề cương. Các số ở đây là của bản 3.3, với đệm ngón đàn hồi, trừ chỉ số cuối là của bản 3.2. Chỉ số cuối đó được tính lại từ các lượt đã chạy, không nằm trong kế hoạch viết trước. Lệnh dừng được đo riêng: tay đứng yên sau trung vị 0,43 giây. Nơi có số liệu: báo cáo, mục 16.1.

### Dự phòng 2. So với kịch bản cố định và mô hình lái thẳng các khớp

Dùng khi được hỏi vì sao không để một mô hình học máy lái thẳng tay robot. Ba cách chạy trên cùng 60 cảnh cho mỗi điều kiện. Ở cảnh quen, hệ phân tầng xong 59/60, kịch bản cố định 31/60, SmolVLA 28/60. Ở cảnh lạ là 60/60, 0/60 và 0/60. Cần nói luôn là so sánh không ngang nhau hoàn toàn, và kết quả chỉ áp dụng cho dữ liệu và cách huấn luyện của nhóm. Nơi có số liệu: báo cáo, mục 16.2 và 16.21.

### Dự phòng 3. Bỏ dần từng thành phần thì số lượt xong giảm dần

Dùng khi được hỏi phần nào của hệ thống thật sự cần. Bỏ bước thử lại, khối cao su từ 59 xuống 49 trên 60. Bỏ thêm bước kiểm tra còn 44, và có 16 lượt robot báo xong dù thật ra hỏng. Bỏ cả camera chỉ còn 1. Đây là số của bản đầu, đo với mô hình ngón kẹp cũ. Nơi có số liệu: báo cáo, mục 16.4.

### Dự phòng 4. Hiểu câu lệnh: làm sai ít hơn, nhưng hỏi lại nhiều hơn

Dùng khi được hỏi sâu về phần ngôn ngữ. Bộ câu này khó hơn câu thường: mô tả vật bằng màu của thứ khác, chọn theo vị trí, hoặc nói về vật không có trên bàn. Số câu bị làm sai mà không hỏi giảm từ 182 xuống 50. Cái giá là số câu làm đúng ngay không cần hỏi cũng giảm, từ 420 xuống 297, vì robot hỏi lại nhiều hơn. Bản 9 đo trên 120 câu do một trợ lý AI khác viết khi chưa thấy chương trình: đúng ngay 61 câu, bản 8 là 24. Số câu làm sai là 0 và 4, chênh lệch này chưa đủ để kết luận (p = 0,125). Nơi có số liệu: báo cáo, mục 16.11 và 16.22.

### Dự phòng 5. Lon 150 g: tách riêng từng nguyên nhân

Dùng khi được hỏi có phải chỉnh mô phỏng cho đẹp số không. Có ba nguyên nhân được tách riêng. Với mô hình ngón kẹp cũ, cả hai bản đều chỉ xong 7/60. Thêm đệm đàn hồi, bản 3.2 xong 52/60, bản 3.1 xong 25/60. Sửa thêm lỗi lon lắc, là 60/60 và 32/60. Khi đổi mô phỏng thì đổi cho cả hai bản, nên so sánh giữa hai bản vẫn công bằng. Bản đầu được đo thêm sau trên đúng 60 cảnh này: 24/60 ở bàn thử cuối, và mọi lượt xong đều là lon cách chân robot dưới 45 xăng-ti-mét. Con số 26/60 trong lần đo cũ của bản đầu là trên những cảnh khác. Nơi có số liệu: báo cáo, mục 16.14.

### Dự phòng 6. Khi camera đặt lệch, khối trơn hơn hoặc nặng hơn

Dùng khi được hỏi hệ thống chịu được sai số tới đâu. Đây là số của bản đầu với mô hình ngón kẹp cũ. Camera lệch tới 10 mi-li-mét vẫn 40 trên 40; 15 mi-li-mét còn 32; 30 mi-li-mét còn 21. Khối trơn dưới 0,4 và khối nặng từ 200 gam trở lên thì hầu như không mang được, phù hợp với lực kẹp 2 niu-tơn. Nơi có số liệu: báo cáo, mục 16.5.

### Dự phòng 7. Gặp lỗi rồi tự xử lý: 86/87 lượt vẫn xong

Dùng khi được hỏi robot phục hồi sau lỗi thế nào. Đây là số của bản 3.2. Với đệm đàn hồi, 87 trong 258 lượt gặp ít nhất một lỗi do các tầng tự báo, và 86 lượt vẫn xong. Với mô hình ngón kẹp cũ, khối tuột nhiều hơn: 140 lượt gặp lỗi, 126 lượt vẫn xong. Cách chấm không xét tay đã thả hay chưa: với mô hình cũ, nếu tính cả việc đó thì tổng số lượt xong là 238/258 thay vì 244/258. Những lượt không tầng nào báo lỗi thì đều xong. Nơi có số liệu: báo cáo, mục 16.15.

### Dự phòng 8. Các bản của hệ thống: mỗi bản đổi điều gì, đo được gì

Dùng khi hội đồng hỏi bản 3, 3.1, 3.2, 3.3 khác nhau thế nào. Mỗi bản sửa một điểm yếu mà lần đo trước cho thấy. Chỉ so hai bản trong cùng một dòng, vì chúng chạy trên cùng cảnh. Số ở các dòng khác nhau đo trên cảnh khác nhau và có khi với mô hình ngón kẹp khác nhau. Nơi có số liệu: báo cáo, mục 16.2, 16.10 tới 16.14, và 16.23.

### Dự phòng 9. Bản 3.3: nhanh hơn và giữ được lon giữa hai câu lệnh

Dùng khi được hỏi bản 3.3 hơn bản 3.2 ở điểm nào. Với lon, robot bắt đầu cử động sau 0,17 giây, trước đây là 5,54 giây; cả lượt mất 13,7 giây thay cho 20,1. Với khối, cả lượt mất 14,4 giây thay cho 16,3. Khi có hai câu lệnh, gắp rồi đặt, và vật chờ trong tay giữa hai câu, bản 3.3 xong 40/40, bản 3.2 xong 22/40. Mọi lượt hỏng của bản 3.2 ở nhóm này đều là lon: lon rơi khi tay về tư thế chờ. Ở các tình huống cũ, hai bản như nhau: cùng 315/318. [Video: videos/v32_hold_341000.mp4, rồi videos/full_hold_341000.mp4] Nơi có số liệu: báo cáo, mục 16.23.

## 16 câu hỏi có thể gặp

Số mục là của báo cáo; phần kết quả là mục 16. Đường dẫn `data/` nằm trong thư mục báo cáo. `numbers.json` là `~/robotarm-vla/report_study/plots/numbers.json`.

**1. Vì sao chưa chạy trên robot thật?**
Đề cương giới hạn Đồ án 1 trong mô phỏng. Chúng em chưa có lượt nào trên tay thật nên không kết luận gì về robot thật. Việc cần làm trước là đo đệm ngón, độ lệch camera và độ võng của tay.
Bằng chứng: mục 5 và 16.26.

**2. Vì sao chia tầng, không dùng một mô hình đi thẳng từ ảnh ra góc khớp?**
Chia tầng thì thử được từng phần, biết hỏng ở đâu, và đường đi luôn được kiểm tra. Trên cùng cảnh, hệ phân tầng đạt 59/60 (cảnh quen) và 60/60 (cảnh lạ); SmolVLA do nhóm huấn luyện đạt 28/60 và 0/60. Kết quả này chỉ nói về dữ liệu và cách huấn luyện của nhóm.
Bằng chứng: mục 16.2 và 16.21; slide dự phòng 2.

**3. So sánh với SmolVLA có công bằng không?**
Không hoàn toàn. Hệ phân tầng được cho biết trước màu, kích thước vật và vị trí camera. SmolVLA chỉ có ảnh, câu lệnh và 40 giây. Hai bên chạy trên cùng 60 cảnh cho mỗi điều kiện. Bản SmolVLA học thêm cảnh đa dạng cũng chưa làm được cảnh lạ: 11/60 và 0/60.
Bằng chứng: mục 16.2 và 16.21.

**4. Mô hình hình ảnh có thật sự cần không?**
Chỉ cần cho câu mô tả vật. Trong lần đo 961 câu, chỉ dùng luật thì đúng 0/240 câu mô tả, có mô hình thì đúng 179/240. Câu chọn theo vị trí tăng từ 0/201 lên 201/201 là nhờ luật và toạ độ, không phải nhờ mô hình. Cái giá lúc đó là 55 câu bị làm sai, phần lớn là câu nói về vật không có trên bàn.
Bằng chứng: mục 16.8; khóa `multimodal_layer`.

**5. Mô hình chọn nhầm vật thì sao?**
Nếu chỉ có mô hình đoán, robot hỏi lại rồi mới làm. Trên 120 câu chưa thấy khi viết chương trình, bản hiện nay đúng ngay 61 câu, hỏi lại 19, từ chối nhầm 40 và không làm sai câu nào; bản trước đúng 24 và làm sai 4 (chênh lệch về số câu làm sai chưa đủ để kết luận, p = 0,125). Tầng an toàn chặn được đường đi nguy hiểm, nhưng không biết robot đang gắp nhầm vật.
Bằng chứng: mục 16.22; slide dự phòng 4.

**6. 256/258 có phải do chọn cảnh dễ không?**
Các cảnh là cảnh mới, gồm chín tình huống, mỗi cảnh chạy một lần cho mỗi bản. Kế hoạch và chương trình của bản 3.3 được khóa trước khi chạy. Con số này gắn với mô hình đệm ngón đàn hồi; với mô hình cũ mới đo bản 3.2, được 244/258. Ở lần đo của bản 3.2, tệp khóa chỉ được tạo 79 giây sau khi bắt đầu; lúc đó 92 lượt đã xong và kết quả chưa được mở ra xem.
Bằng chứng: mục 16.13 và 16.23; `data/vlm_study/PROTOCOL.md`, phần 10 và 13; `data/round3`.

**7. Vì sao đổi mô hình ngón kẹp mà kết quả đổi nhiều?**
Ở mô hình cũ, không có lực nào đưa khối về giữa hai ngón nên khối trôi dần rồi rơi. Cùng bản 3.1, robot ghi nhận tuột ở 77/258 lượt với mô hình cũ và 4/258 lượt với đệm đàn hồi. Chúng em chưa đo đệm thật, nên chưa biết mô hình nào gần thực tế hơn. Với mô hình cũ và khối trơn, bản 3.2 có thể kém hơn bản 3.1: 12/30 so với 21/30 nếu tính cả việc tay đã thả (p = 0,049).
Bằng chứng: mục 16.13.

**8. Có chỉnh mô phỏng cho đẹp số không?**
Mô phỏng có được sửa, và phần của từng bản sửa được đo riêng. Hai bản luôn chạy trên cùng 60 cảnh có lon:

| Bàn thử | Bản 3.1 | Bản 3.2 |
|---|---|---|
| Mô hình ngón kẹp cũ | 7/60 | 7/60 |
| Thêm đệm đàn hồi | 25/60 | 52/60 |
| Sửa thêm lỗi lon lắc | 32/60 | 60/60 |

Lỗi lon lắc thử riêng với 252 cách đặt: trước khi sửa 95 lon đổ, sau khi sửa lon nào cũng đứng yên. Mức ma sát lăn 1 mm được chọn vì đủ để dừng chuyển động lắc, không phải số đo.
Bằng chứng: mục 16.14; khóa `can`, `first_can`, `rocking`; slide dự phòng 5.

**9. p = 0,072 nghĩa là gì?**
Nếu hai bản thật ra không khác nhau, một chênh lệch lớn cỡ này trở lên vẫn xuất hiện khoảng 7 lần trong 100. Như vậy chưa đủ để xác nhận rằng kẹp thấp hơn làm khối ít tuột hơn. Nó cũng không chứng minh là hai bản như nhau.
Bằng chứng: mục 16.12.

**10. Robot tìm đường vòng thế nào, và việc đó có ích không?**
Máy chủ tìm ngẫu nhiên trong không gian góc khớp (RRT-Connect), rút ngắn đường, rồi kiểm tra như mọi đường khác. Nó tìm được 71/71 lần được hỏi, trung vị 12 mili giây; cách này không bảo đảm luôn tìm ra. Về lợi ích: 56/60 cảnh khi có đủ ba cách xử lý, 45/60 khi tắt cả ba (đi vòng, nghiêng tay, dời vật; p = 0,003). Các lượt tắt chạy lúc máy rảnh hơn, nên một phần khác biệt có thể do điều kiện chạy. Chúng em chưa tách riêng được phần của đường vòng.
Bằng chứng: mục 16.11 và 16.12.

**11. Dừng khẩn cấp khi đang cầm vật thì sao?**
Cả 30/30 lần dừng khẩn cấp đều được nhận, tay đứng yên sau trung vị 0,59 giây, lâu nhất 1,4 giây. Khi đang mang vật, khối rơi ở 5/59 lượt. Bản sửa thử rơi 10/59 lượt (p = 0,23) nên chưa dùng. Đây là vấn đề còn mở.
Bằng chứng: mục 16.19; `data/estop_load`.

**12. Kiểm tra va chạm có chặn thừa không?**
Có. Ở lần đo đầu, máy chủ chặn 63/198 chuyển động thật ra không chạm vật nào, vì hộp bao và khoảng đệm rộng hơn vật thật. Chặn thừa làm robot phải tìm cách khác hoặc báo không làm được.
Bằng chứng: mục 16.9; phần sửa ở mục 16.10.

**13. Camera đặt lệch thì sao?**
Lệch tới 10 mm vẫn đạt 40/40, 15 mm còn 32/40, 30 mm còn 21/40. Đây là số của bản đầu với mô hình ngón kẹp cũ, chưa đo lại với bản 3.3.
Bằng chứng: mục 16.5; slide dự phòng 6.

**14. Gặp vật lạ thì robot làm gì?**
Camera thấy vật lạ như một cái hộp từ ảnh độ sâu, và robot tìm đường tránh. Khi có hộp lạ chắn đường, bản 3 đạt 36/40, bản cũ 13/40. Robot không gắp hay dời vật lạ vì chưa biết tên và trọng lượng của nó.
Bằng chứng: mục 16.11.

**15. Phần nào nhóm tự làm, phần nào dùng sẵn?**
Tự làm: máy chủ điều khiển và an toàn bằng Rust, các tầng bằng Python, trang web, các chương trình đo. Dùng sẵn: thư viện vật lý Rapier, mô hình Qwen3-VL-2B (không huấn luyện thêm), mô hình gốc SmolVLA (nhóm huấn luyện tiếp), mô hình tay Panthera-HT.
Bằng chứng: mục 7 và mã nguồn trong `control/`.

**16. Bản 3.3 hơn bản 3.2 ở điểm nào?**
Nó nhanh hơn và giữ được lon khi chờ câu lệnh sau; nó không làm đúng nhiều hơn ở các tình huống cũ. Trên 318 cảnh một câu lệnh, mỗi bản xong 315 cảnh. Một lượt với lon mất 13,7 giây thay cho 20,1 giây. Với hai câu lệnh, bản 3.3 xong 40/40 lượt, bản 3.2 xong 22/40; mọi lượt hỏng đều là lon.
Bằng chứng: mục 16.23; khóa `round_six`; slide dự phòng 9.
