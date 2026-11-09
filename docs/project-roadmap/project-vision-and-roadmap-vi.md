# Định hướng và lộ trình dự án Robot Arm VLA

## Bối cảnh dự án

- **Học phần:** CE201 / CE206
- **Giảng viên hướng dẫn:** ThS. Nguyễn Duy Xuân Bách
- **Định hướng dài hạn:** Điều khiển cánh tay robot 6 bậc tự do và bàn tay robot bằng lệnh ngôn ngữ tự nhiên kết hợp mô hình Vision-Language-Action (VLA).
- **Chiến lược:** Xây dựng nền tảng điều khiển phân tầng và an toàn trước, sau đó từng bước đưa mô hình học và VLA vào hệ thống.

## Tên đề tài theo từng giai đoạn

### Đồ án 1

**Thiết kế hệ thống điều khiển phân tầng cánh tay robot 6 bậc tự do và bàn tay robot bằng lệnh ngôn ngữ tự nhiên kết hợp thông tin hình ảnh**

**English:** Design of a Hierarchical Control System for a 6-DoF Robotic Arm and Robotic Hand Using Natural-Language Commands and Visual Information

### Đồ án 2

**Xây dựng và đánh giá mô hình Vision-Language-Action cho điều khiển cánh tay robot 6 bậc tự do và bàn tay robot**

**English:** Development and Evaluation of a Vision-Language-Action Model for 6-DoF Robotic Arm and Robotic Hand Control

### Khóa luận tốt nghiệp

**Nghiên cứu phương pháp điều khiển phân tầng an toàn cho cánh tay và bàn tay robot bằng mô hình Vision-Language-Action**

**English:** A Study of Safe Hierarchical Vision-Language-Action Control for a Robotic Arm and Robotic Hand

## Kiến trúc hệ thống

```text
Lệnh ngôn ngữ tự nhiên
          ↓
Mô hình VLA/VLM hoặc bộ phân tích lệnh
          ↓
Chuỗi hành động có cấu trúc
          ↓
Nhận diện và định vị vật thể
          ↓
Động học ngược và lập kế hoạch chuyển động
          ↓
Bộ kiểm tra an toàn
          ↓
Bộ điều khiển cánh tay và bàn tay
          ↓
Robot thực thi và camera phản hồi
```

VLA không nên điều khiển trực tiếp các khớp robot trong Đồ án 1. Mô hình chỉ tạo ra hành động cấp cao như `pick`, `place`, `move_to`, `open_hand` và `close_hand`. Giới hạn khớp, giới hạn không gian, kiểm tra va chạm, dừng khẩn cấp và điều khiển cấp thấp phải nằm ngoài VLA.

## Bảng các tầng điều khiển

| Tầng | Chức năng | Đầu vào | Đầu ra | Công nghệ dự kiến |
|---|---|---|---|---|
| 1. Hiểu lệnh | Hiểu ngôn ngữ và hình ảnh | Câu lệnh, ảnh camera | Ý định và vật thể | VLA/VLM, parser |
| 2. Lập kế hoạch tác vụ | Chuyển ý định thành chuỗi hành động | Ý định, danh sách vật thể | `pick`, `place`, `move_to` | Action schema, task planner |
| 3. Nhận thức | Phát hiện và định vị vật thể | Ảnh RGB/RGB-D, marker | Tọa độ và pose | OpenCV, ArUco, detector |
| 4. Lập kế hoạch chuyển động | Tính tư thế khớp và đường đi | Pose, trạng thái robot | Quỹ đạo joint | IK, MoveIt 2 |
| 5. Kiểm tra an toàn | Kiểm tra trước và trong khi chạy | Quỹ đạo, giới hạn | Cho phép, từ chối hoặc dừng | Collision checking, safety verifier |
| 6. Thực thi | Điều khiển cánh tay và bàn tay | Quỹ đạo, lệnh bàn tay | Chuyển động robot | ROS 2, SDK, controller |
| 7. Phản hồi | Kiểm tra kết quả và phục hồi | Camera, joint state | Thành công hoặc retry | Feedback loop, recovery |

## Phạm vi Đồ án 1

- Một cánh tay robot 6 bậc tự do trong simulation.
- Một gripper hoặc giao diện bàn tay robot đơn giản.
- Một camera RGB hoặc RGB-D cố định.
- Ba đến năm loại vật thể.
- Ba đến năm loại tác vụ cơ bản.
- Dùng VLM/VLA có sẵn hoặc parser ngôn ngữ có cấu trúc; không huấn luyện VLA từ đầu.
- Ưu tiên simulation; chỉ triển khai robot thật sau khi kiểm thử an toàn.

Bàn tay robot ban đầu nên có các lệnh `open`, `close`, `grasp` và `release`. Điều khiển từng ngón tay sẽ là phần mở rộng cho Đồ án 2 hoặc khóa luận.

## Trọng tâm thực hiện Đồ án 1

Đồ án 1 cần tập trung vào việc xây dựng một hệ thống nền chạy ổn định, chưa cần huấn luyện một mô hình VLA mới. Mục tiêu cốt lõi là:

> **Lệnh ngôn ngữ tự nhiên → hành động có cấu trúc → nhận diện vật thể → lập kế hoạch chuyển động → robot thực thi an toàn**

### Sáu module bắt buộc

#### 1. Mô phỏng robot

- Chọn một robot arm 6 bậc tự do.
- Dựng robot và môi trường trong simulator.
- Điều khiển được joint và end-effector.
- Tích hợp gripper hoặc abstraction đơn giản của bàn tay robot.

#### 2. Động học và lập kế hoạch chuyển động

- Tích hợp forward kinematics và inverse kinematics.
- Di chuyển end-effector đến pose mục tiêu.
- Kiểm tra giới hạn joint.
- Tạo quỹ đạo không va chạm bằng MoveIt 2 hoặc motion planner tương đương.

Đây là phần kỹ thuật cốt lõi của Đồ án 1.

#### 3. Nhận diện và định vị vật thể

Ban đầu nên dùng camera cố định cùng ArUco marker, màu sắc hoặc hình dạng đơn giản. Mục tiêu là lấy được tọa độ vật thể chính xác trong hệ tọa độ robot trước khi sử dụng object detector phức tạp.

#### 4. Xử lý lệnh ngôn ngữ

Hệ thống chỉ cần hỗ trợ một tập lệnh giới hạn như:

```text
Gắp khối màu đỏ.
Đặt khối đỏ vào hộp xanh.
Mở bàn tay.
Đóng bàn tay.
Dừng robot.
```

Các lệnh được chuyển thành action schema, ví dụ:

```json
{
  "action": "pick",
  "object": "red_cube"
}
```

Có thể bắt đầu bằng parser hoặc VLM. Không cần tự huấn luyện VLA trong Đồ án 1.

#### 5. Tích hợp tác vụ pick-and-place

Đây là bài demo chính của Đồ án 1:

```text
Nhận lệnh
  ↓
Tìm vật thể
  ↓
Tính pose gắp
  ↓
Lập quỹ đạo
  ↓
Di chuyển đến vật thể
  ↓
Đóng gripper/bàn tay
  ↓
Di chuyển đến vị trí đích
  ↓
Mở gripper/bàn tay
```

#### 6. An toàn và xử lý lỗi

Hệ thống bắt buộc phải có giới hạn joint, giới hạn workspace, kiểm tra va chạm, dừng khẩn cấp, timeout, từ chối lệnh khi không tìm thấy vật thể, thông báo lỗi khi không lập được quỹ đạo và thử lại khi gắp thất bại.

### Các phần chưa làm trong Đồ án 1

Các nội dung sau nên để dành cho Đồ án 2 hoặc khóa luận:

- Huấn luyện VLA từ đầu.
- Điều khiển phức tạp từng ngón tay.
- Điều khiển nhiều robot.
- Fine-tune OpenVLA 7B hoặc mô hình lớn tương đương.
- Sim-to-real hoàn chỉnh.
- Tác vụ dài nhiều bước và môi trường quá phức tạp.
- So sánh quá nhiều mô hình AI.

### Tiêu chí hoàn thành Đồ án 1

Đồ án 1 cần chứng minh được:

1. Robot arm 6-DoF chạy được trong simulation.
2. Hệ thống nhận diện được ba đến năm vật thể.
3. Hệ thống hiểu được một tập lệnh tự nhiên giới hạn.
4. Robot thực hiện thành công pick-and-place.
5. Có kiểm tra va chạm và giới hạn an toàn.
6. Có số liệu đánh giá, không chỉ có video demo.

### Sản phẩm bàn giao

- Mã nguồn có cấu trúc module.
- Model robot và môi trường mô phỏng.
- Action schema và command parser.
- Module perception và motion planning.
- Module safety và xử lý lỗi.
- Bộ test và bảng kết quả đánh giá.
- Báo cáo kỹ thuật.
- Video trình diễn end-to-end.

### Định nghĩa ngắn gọn về flow Đồ án 1

> **Robot simulation + IK/motion planning + perception đơn giản + parser lệnh + safety + pick-and-place.**

VLA trong Đồ án 1 chỉ đóng vai trò module hiểu lệnh/thử nghiệm ban đầu. Fine-tuning VLA và nghiên cứu mô hình được chuyển sang Đồ án 2.

## Các tác vụ mẫu

- “Gắp khối lập phương màu đỏ.”
- “Đặt khối màu đỏ vào hộp màu xanh.”
- “Di chuyển vật thể đến vị trí được đánh dấu.”
- “Mở bàn tay robot.”
- “Đóng bàn tay robot và thả vật thể.”

## Lộ trình Đồ án 1

| Giai đoạn | Công việc | Kết quả dự kiến |
|---|---|---|
| Tuần 1–2 | Chốt robot, bàn tay, camera, simulator và GPU | Đặc tả hệ thống |
| Tuần 3–4 | Dựng model robot và môi trường mô phỏng | Cánh tay 6 bậc tự do chạy được |
| Tuần 5–6 | Tích hợp động học thuận/ngược | Điều khiển được pose đầu công tác |
| Tuần 7 | Lập kế hoạch chuyển động và kiểm tra va chạm | Quỹ đạo an toàn |
| Tuần 8 | Xây dựng abstraction cho gripper/bàn tay | Open, close, grasp, release |
| Tuần 9 | Nhận diện vật thể bằng marker hoặc detector nhẹ | Có tọa độ vật thể |
| Tuần 10 | Thiết kế action schema và parser | Lệnh thành hành động có cấu trúc |
| Tuần 11–12 | Tích hợp các module | Pipeline end-to-end |
| Tuần 13 | Thực hiện các bài toán pick-and-place | Prototype hoạt động |
| Tuần 14 | Xử lý lỗi và kiểm thử an toàn | Kết quả kiểm thử độ ổn định |
| Tuần 15 | Đánh giá, viết báo cáo và quay demo | Báo cáo, mã nguồn, video |

## Action schema ban đầu

```text
move_to(target_pose)
pick(object_id)
place(object_id, location_id)
open_hand()
close_hand()
grasp()
release()
stop()
```

Nên thiết kế interface độc lập với robot:

```text
RobotArm
- move_to_pose()
- move_to_joint()
- stop()
- get_joint_state()

RobotHand
- open()
- close()
- grasp()
- release()
```

## An toàn và hệ tọa độ

Hệ thống phải có giới hạn khớp, vận tốc, gia tốc, workspace, kiểm tra va chạm, timeout, emergency stop, ngưỡng confidence và cơ chế phục hồi khi nhận diện hoặc gắp thất bại.

Các hệ tọa độ cần được thống nhất và kiểm thử:

```text
world → camera → robot_base → end_effector → object
```

## Đánh giá Đồ án 1

- Tỷ lệ hoàn thành tác vụ.
- Tỷ lệ gắp thành công.
- Sai số vị trí và hướng của end-effector.
- Thời gian hoàn thành tác vụ.
- Độ chính xác hiểu lệnh.
- Độ trễ suy luận và lập kế hoạch.
- Số lần va chạm và vi phạm an toàn.
- Tỷ lệ phục hồi sau lỗi.

Nên so sánh ba baseline: code cố định; parser ngôn ngữ kết hợp motion planning; VLM/VLA kết hợp motion planning.

## Hướng phát triển Đồ án 2

Đồ án 2 chuyển từ pipeline dựa trên luật sang robot learning:

- Thu thập đồng bộ ảnh camera, joint state và action.
- Xây dựng dataset demonstration có tài liệu mô tả rõ ràng.
- Huấn luyện imitation-learning baseline.
- Thử nghiệm mô hình phù hợp như ACT, SmolVLA hoặc OpenVLA.
- Hỗ trợ nhiều vật thể, vị trí và lệnh nhiều bước.
- So sánh motion planning truyền thống, imitation learning và VLA.
- Đánh giá khả năng tổng quát hóa và sim-to-real.

## Hướng nghiên cứu khóa luận

Hướng khuyến nghị là **Safe Hierarchical VLA**:

```text
VLA đề xuất kế hoạch
        ↓
Bộ kiểm tra ngữ nghĩa và hình học
        ↓
Motion planner kiểm tra khả năng thực hiện và va chạm
        ↓
Controller thực thi
        ↓
Camera đánh giá kết quả và kích hoạt phục hồi
```

Các câu hỏi nghiên cứu có thể gồm:

- VLA tạo hành động sai hoặc không an toàn với tần suất bao nhiêu?
- Bộ kiểm tra an toàn giảm tỷ lệ thất bại bao nhiêu?
- Điều khiển phân tầng khác gì so với điều khiển trực tiếp bằng policy?
- Hệ thống có thể tự phục hồi sau lỗi nhận diện hoặc gắp không?
- Cần bao nhiêu dữ liệu để thích nghi sang robot hoặc tác vụ mới?
- Có thể biểu diễn pose cánh tay và lệnh từng ngón tay trong cùng một action space không?

Các hướng thay thế gồm sim-to-real, few-shot adaptation, tối ưu độ trễ suy luận và điều khiển bàn tay nhiều ngón.

## Câu hỏi cần chốt với giảng viên

1. Model cánh tay và bàn tay robot cụ thể là gì?
2. Mục tiêu chính là simulation, robot thật hay cả hai?
3. Camera và GPU nào có sẵn?
4. Có bắt buộc dùng ROS 2 và MoveIt 2 không?
5. Đồ án 1 có cần full VLA hay có thể bắt đầu bằng parser/VLM?
6. Mức độ điều khiển bàn tay là open/close hay từng ngón?
7. Tiêu chí tối thiểu để nghiệm thu Đồ án 1 là gì?
8. Có model robot, code hoặc dataset cũ để tái sử dụng không?
9. Kết quả Đồ án 1 sẽ được nối sang Đồ án 2 và khóa luận như thế nào?

## Định nghĩa chính thức đề xuất cho Đồ án 1

> Xây dựng hệ thống điều khiển phân tầng an toàn cho cánh tay robot 6 bậc tự do trong môi trường mô phỏng, nhận lệnh ngôn ngữ tự nhiên, nhận diện vật thể, lập kế hoạch chuyển động không va chạm và thực hiện tác vụ gắp–đặt thông qua gripper hoặc giao diện bàn tay robot đơn giản.

Phạm vi này đủ khả thi cho Đồ án 1, đồng thời tạo nền tảng trực tiếp cho imitation learning ở Đồ án 2 và nghiên cứu Safe Hierarchical VLA ở khóa luận tốt nghiệp.
