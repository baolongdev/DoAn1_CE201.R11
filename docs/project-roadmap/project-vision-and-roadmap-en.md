# Robot Arm VLA Project – Vision and Roadmap

## Project context

- **Courses:** CE201 / CE206
- **Supervisor:** ThS. Nguyễn Duy Xuân Bách
- **Long-term topic:** Control a 6-DoF robotic arm and robotic hand using natural-language commands and Vision-Language-Action (VLA) models.
- **Recommended strategy:** Build a reliable, hierarchical robot-control foundation first; introduce learned VLA policies incrementally.

## Proposed project titles

### Project 1

**Vietnamese:** Thiết kế hệ thống điều khiển phân tầng cánh tay robot 6 bậc tự do và bàn tay robot bằng lệnh ngôn ngữ tự nhiên kết hợp thông tin hình ảnh  
**English:** Design of a Hierarchical Control System for a 6-DoF Robotic Arm and Robotic Hand Using Natural-Language Commands and Visual Information

### Project 2

**Vietnamese:** Xây dựng và đánh giá mô hình Vision-Language-Action cho điều khiển cánh tay robot 6 bậc tự do và bàn tay robot  
**English:** Development and Evaluation of a Vision-Language-Action Model for 6-DoF Robotic Arm and Robotic Hand Control

### Graduation thesis direction

**Vietnamese:** Nghiên cứu phương pháp điều khiển phân tầng an toàn cho cánh tay và bàn tay robot bằng mô hình Vision-Language-Action  
**English:** A Study of Safe Hierarchical Vision-Language-Action Control for a Robotic Arm and Robotic Hand

## System concept

```text
Natural-language command
          ↓
VLA/VLM command understanding
          ↓
Structured task/action plan
          ↓
Perception and object localization
          ↓
Motion planning and inverse kinematics
          ↓
Arm and hand controllers
          ↓
Robot execution and camera feedback
```

The VLA should initially generate high-level actions such as `pick`, `place`, `move_to`, `open_gripper`, and `close_gripper`. ROS 2, MoveIt 2 and conventional controllers should handle trajectory generation, joint limits, collision checking and low-level execution.

## Project 1 scope

Project 1 should establish the complete baseline system and demonstrate a small number of reliable tasks.

### Objectives

1. Study the selected 6-DoF arm, robotic hand/gripper and camera.
2. Build the robot model in simulation.
3. Implement or integrate forward and inverse kinematics.
4. Control the end-effector position and orientation.
5. Detect a small set of objects using color/shape, ArUco markers or a lightweight detector.
6. Convert natural-language commands into structured robot actions.
7. Execute basic pick-and-place tasks.
8. Evaluate accuracy, success rate, latency and safety behavior.

### Recommended limits

- One robotic arm.
- One fixed RGB or RGB-D camera.
- Three to five object classes.
- Three to five task types.
- A simplified hand interface: open, close, grasp and release.
- Simulation first; real-robot deployment only after safe simulation results.
- Use a pretrained VLA/VLM or a structured language interface; do not train a VLA from scratch.

### Suggested Project 1 tasks

- “Pick up the red cube.”
- “Place the red cube in the blue box.”
- “Move the object to the marked position.”
- “Open the robotic hand.”
- “Close the robotic hand and release the object.”

## Technical stack candidates

- **Middleware:** ROS 2
- **Motion planning:** MoveIt 2
- **Simulation:** Gazebo, Isaac Sim or PyBullet
- **Programming:** Python and C++
- **Perception:** OpenCV, ArUco and optionally YOLO
- **Learning:** PyTorch; ACT, SmolVLA or OpenVLA can be evaluated later
- **Dataset workflow:** Teleoperate → record demonstrations → train/fine-tune → deploy
- **Hardware:** Selected 6-DoF arm, gripper/robotic hand, RGB/RGB-D camera and GPU computer

OpenVLA is an open-source 7B-parameter VLA pretrained on large-scale robot demonstrations and designed to be fine-tuned for new settings. LeRobot provides a practical workflow and standardized robot datasets for recording, training and deployment. These are candidates for later investigation, not mandatory Project 1 dependencies.

References:

- OpenVLA paper: https://arxiv.org/abs/2406.09246
- OpenVLA implementation: https://github.com/openvla/openvla
- LeRobot documentation: https://huggingface.co/docs/lerobot/index
- RT-2 paper: https://arxiv.org/abs/2307.15818

## Project 1 implementation roadmap

| Phase | Main work | Expected output |
|---|---|---|
| 1 | Requirements, hardware and literature review | System specification |
| 2 | Robot model and simulation setup | Simulated 6-DoF arm |
| 3 | Kinematics and motion planning | Target pose execution |
| 4 | Gripper/hand interface | Open, close, grasp and release |
| 5 | Object perception | Object pose or target location |
| 6 | Natural-language command parser | Structured action schema |
| 7 | ROS 2 integration | Command-to-motion pipeline |
| 8 | Pick-and-place demonstrations | Working prototype |
| 9 | Safety, error handling and evaluation | Test results |
| 10 | Report and presentation | LaTeX report, source code and demo video |

## Project 2 expansion

Project 2 should move from a hand-designed command pipeline toward robot learning from demonstrations.

- Collect synchronized camera, joint-state and action data.
- Define a consistent action space for the arm and hand.
- Build and document a robot dataset.
- Train an imitation-learning baseline.
- Fine-tune a suitable pretrained policy such as ACT, SmolVLA or OpenVLA.
- Support multiple objects, positions and multi-step commands.
- Compare classical planning, imitation learning and VLA-based control.
- Evaluate sim-to-real transfer if real hardware is available.

## Graduation thesis possibilities

The thesis should contain a clear research contribution rather than only system integration. Possible directions:

1. **Safe hierarchical VLA:** VLA proposes a plan, a verifier checks feasibility, and a motion planner executes it.
2. **VLA for a multi-DoF robotic hand:** Design an action representation for arm pose plus individual finger commands.
3. **Embodiment adaptation:** Transfer a pretrained VLA to the selected robot using a small local dataset.
4. **Sim-to-real transfer:** Study domain randomization and the gap between simulation and the real robot.
5. **Efficient inference:** Reduce latency and compute requirements through quantization, action chunking or lightweight policies.

## Evaluation metrics

- Task success rate.
- Pick/grasp success rate.
- End-effector position error.
- End-effector orientation error.
- Task completion time.
- Language-command interpretation accuracy.
- Inference latency.
- Collision count and safety violations.
- Recovery success after perception or planning failure.
- Generalization to unseen object positions, appearances and commands.

## Main risks and mitigation

### Scope risk

A 6-DoF arm plus a dexterous hand is substantially more difficult than an arm with a simple gripper. Start with a gripper or a simplified hand API, then add individual finger control only after the arm pipeline is stable.

### Hardware risk

The exact robot model, SDK, communication protocol, camera and GPU must be confirmed with the supervisor before selecting a VLA model.

### Data risk

VLA fine-tuning requires high-quality demonstrations. Record synchronized observations and actions, use consistent coordinate frames, and begin with a small set of repeatable tasks.

### Safety risk

Always enforce joint limits, velocity limits, workspace limits, emergency stop behavior and collision checking outside the VLA model.

## Questions to confirm with the supervisor

1. What are the exact arm and hand models?
2. Is real hardware available, or is simulation the primary target?
3. Which camera and GPU are available?
4. Should Project 1 prioritize embedded hardware, robot learning or VLA integration?
5. Is ROS 2/MoveIt 2 the preferred software stack?
6. How much pretrained-model reuse is acceptable?
7. What level of hand control is expected in Project 1?

## Recommended starting point

Start with a simulated 6-DoF arm and a simplified gripper. Implement a safe `language → structured action → perception → motion planning → robot control` pipeline, then validate it with pick-and-place. This creates a stable foundation that can later accept demonstration data, VLA fine-tuning and full robotic-hand control.

## Detailed project direction

### Overall progression

The three academic projects should be treated as one continuous development path:

```text
Project 1: Reliable robot-control foundation
        ↓
Project 2: Learning from demonstrations and VLA adaptation
        ↓
Graduation thesis: Research contribution in safe hierarchical VLA
```

### Recommended overall title

**Vietnamese:** Thiết kế hệ thống điều khiển phân tầng cánh tay robot 6 bậc tự do và bàn tay robot bằng lệnh ngôn ngữ tự nhiên kết hợp thông tin hình ảnh

**English:** Design of a Hierarchical Control System for a 6-DoF Robotic Arm and Robotic Hand Using Natural-Language Commands and Visual Information

## Project 1: Safe hierarchical control baseline

### Recommended scope

Project 1 should focus on a complete and reliable baseline rather than attempting to train a large VLA model from scratch. The minimum scope is:

- One 6-DoF robot arm in simulation.
- A simple gripper or an abstraction of the robotic hand.
- One fixed RGB or RGB-D camera.
- Three to five object classes.
- Three to five basic task types.
- A pretrained VLM/VLA or structured language parser.
- Simulation-first validation; real-robot deployment is optional and only follows safe simulation results.

The robotic hand should initially expose a small interface such as `open`, `close`, `grasp` and `release`. Individual finger control should be postponed until the arm pipeline is stable.

### Project 1 implementation focus

Project 1 should focus on building a stable baseline system. It does not need to train a new VLA model. The core target is:

> **Natural-language command → structured action → object perception → motion planning → safe robot execution**

#### Six required modules

1. **Robot simulation:** Select a 6-DoF arm, build the simulation scene, control joints and the end-effector, and integrate a gripper or simple robotic-hand abstraction.
2. **Kinematics and motion planning:** Integrate forward and inverse kinematics, reach target poses, enforce joint limits and generate collision-free trajectories.
3. **Object perception and localization:** Start with a fixed camera, ArUco markers, colors or simple shapes. The first goal is accurate object coordinates in the robot frame.
4. **Natural-language command processing:** Support a limited command set such as pick, place, open hand, close hand and stop. A parser or VLM is sufficient; training a VLA is not required.
5. **Pick-and-place integration:** Connect command understanding, perception, grasp pose generation, planning, hand control and placement into one end-to-end task.
6. **Safety and failure handling:** Implement joint/workspace limits, collision checking, emergency stop, timeout, rejection of unknown objects, planning-failure reporting and retry after grasp failure.

#### Main pick-and-place flow

```text
Receive command
  ↓
Find object
  ↓
Calculate grasp pose
  ↓
Plan trajectory
  ↓
Move to object
  ↓
Close gripper/hand
  ↓
Move to target location
  ↓
Open gripper/hand
```

#### Out of scope for Project 1

The following should be postponed to Project 2 or the graduation thesis:

- Training a VLA from scratch.
- Complex individual-finger control.
- Multi-robot control.
- Fine-tuning OpenVLA 7B or an equivalent large model.
- Complete sim-to-real transfer.
- Long-horizon tasks in highly complex environments.
- Comparing a large number of AI models.

#### Project 1 completion criteria

Project 1 should demonstrate:

1. A working 6-DoF robot arm in simulation.
2. Perception of three to five object types.
3. Understanding of a limited natural-language command set.
4. Successful pick-and-place execution.
5. Collision checking and safety limits.
6. Quantitative evaluation, not only a demonstration video.

#### Project 1 deliverables

- Modular source code.
- Robot model and simulation environment.
- Action schema and command parser.
- Perception and motion-planning modules.
- Safety and failure-handling module.
- Test cases and evaluation table.
- Technical report.
- End-to-end demonstration video.

#### Short definition of the Project 1 flow

> **Robot simulation + IK/motion planning + simple perception + command parser + safety + pick-and-place.**

In Project 1, the VLA should initially be treated as a command-understanding and experimentation module. VLA fine-tuning and model research belong in Project 2.

### System architecture

```text
Natural-language command
          ↓
VLA/VLM or command parser
          ↓
Structured action schema
          ↓
Object perception and localization
          ↓
Inverse kinematics and motion planning
          ↓
Safety verifier
          ↓
Arm and hand controllers
          ↓
Robot execution and camera feedback
```

The VLA must not directly control unrestricted joint commands in Project 1. It should produce high-level actions, for example:

```json
{
  "action": "pick",
  "object": "red_cube",
  "location": "table",
  "gripper": "close"
}
```

Joint limits, workspace limits, velocity limits, collision checking, emergency stop behavior and low-level execution must remain outside the VLA model.

### Bảng giải thích các tầng điều khiển

| Tầng | Chức năng chính | Đầu vào | Đầu ra | Công nghệ dự kiến |
|---|---|---|---|---|
| Tầng 1 – Hiểu lệnh | Phân tích yêu cầu của người dùng từ ngôn ngữ tự nhiên và hình ảnh | Câu lệnh, ảnh camera | Ý định và thông tin vật thể | VLA/VLM, parser ngôn ngữ |
| Tầng 2 – Lập kế hoạch tác vụ | Chuyển ý định thành chuỗi hành động có cấu trúc | Ý định, danh sách vật thể | `pick`, `place`, `move_to`, `open_hand`, `close_hand` | Action schema, task planner |
| Tầng 3 – Nhận thức và định vị | Xác định vật thể, vị trí và tư thế trong không gian | Ảnh RGB/RGB-D, marker | Tọa độ và pose của vật thể | OpenCV, ArUco, object detector |
| Tầng 4 – Lập kế hoạch chuyển động | Tính tư thế khớp và đường đi đến mục tiêu | Pose mục tiêu, trạng thái robot | Joint trajectory hợp lệ | IK, MoveIt 2, motion planner |
| Tầng 5 – Kiểm tra an toàn | Kiểm tra hành động trước và trong khi thực thi | Quỹ đạo, giới hạn robot, môi trường | Cho phép, từ chối hoặc dừng hành động | Collision checking, safety verifier |
| Tầng 6 – Điều khiển thực thi | Gửi lệnh điều khiển đến cánh tay và bàn tay robot | Joint trajectory, hand command | Chuyển động thực tế và trạng thái mới | ROS 2, robot SDK, controller |
| Tầng 7 – Phản hồi và phục hồi | Kiểm tra kết quả và xử lý khi thao tác thất bại | Camera, joint state, cảm biến lực nếu có | Xác nhận thành công hoặc hành động phục hồi | Feedback loop, retry, recovery policy |

Ví dụ với lệnh **“Gắp khối lập phương màu đỏ và đặt vào hộp màu xanh”**:

1. Tầng 1 hiểu được vật thể cần gắp là khối màu đỏ và đích đến là hộp màu xanh.
2. Tầng 2 tạo chuỗi hành động `detect → pick(red_cube) → place(blue_box)`.
3. Tầng 3 tìm tọa độ của khối đỏ và hộp xanh.
4. Tầng 4 tính quỹ đạo không va chạm.
5. Tầng 5 kiểm tra giới hạn và độ an toàn.
6. Tầng 6 điều khiển robot thực hiện thao tác.
7. Tầng 7 xác nhận vật thể đã được đặt đúng vị trí hoặc yêu cầu thử lại.

### Initial action schema

The interface between the language/VLA module and the robot-control module should be defined early and kept stable:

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

### Project 1 tasks

- “Pick up the red cube.”
- “Place the red cube in the blue box.”
- “Move the object to the marked position.”
- “Open the robotic hand.”
- “Close the robotic hand and release the object.”

### Project 1 implementation plan

The following plan is designed for the period from registration until the expected completion date of 27/12/2026.

| Phase | Main work | Expected output |
|---|---|---|
| Weeks 1–2 | Confirm robot, hand, camera, simulator and GPU; define requirements | System specification |
| Weeks 3–4 | Build robot model and simulation scene | Simulated 6-DoF arm |
| Weeks 5–6 | Implement or integrate forward/inverse kinematics | End-effector pose execution |
| Week 7 | Add motion planning, joint limits and collision checking | Safe trajectory execution |
| Week 8 | Implement gripper/hand abstraction | Open, close, grasp and release |
| Week 9 | Add marker-based or lightweight object perception | Object pose/target location |
| Week 10 | Define action schema and natural-language parser | Command-to-action conversion |
| Weeks 11–12 | Integrate language, perception, planning and robot control | End-to-end ROS 2 or equivalent pipeline |
| Week 13 | Run pick-and-place demonstrations | Working prototype |
| Week 14 | Add failure handling, stop behavior and safety tests | Robustness test results |
| Week 15 | Evaluate, document and record the demonstration | Report, source code and demo video |

### Required software interfaces

The implementation should use robot-independent interfaces where possible:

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

This separation will make it easier to replace the simulated robot, simple gripper or hand controller in Project 2 and the graduation thesis.

### Coordinate-frame convention

The coordinate transforms should be documented and tested explicitly:

```text
world → camera → robot_base → end_effector → object
```

Many sim-to-real failures come from inconsistent coordinate frames, camera calibration or unit conventions. Each transform should have a small reproducible test.

### Safety requirements

The baseline must include:

- Joint, velocity and workspace limits.
- Collision checking before execution.
- Command timeout and emergency stop.
- Confidence threshold for perception and language interpretation.
- Rejection of unknown objects or invalid target poses.
- Safe recovery after perception, planning or grasp failure.
- A manual override for stopping the robot.

### Project 1 evaluation

At minimum, report:

- Overall task success rate.
- Pick/grasp success rate.
- End-effector position and orientation error.
- Task completion time.
- Language-command interpretation accuracy.
- Inference and planning latency.
- Collision count and safety violations.
- Recovery success after perception or planning failure.

The recommended baselines are:

1. Fixed scripted commands.
2. Natural-language parser plus conventional motion planning.
3. VLM/VLA plus conventional motion planning.

## Project 2: Learning and VLA adaptation

Project 2 should extend the stable Project 1 pipeline toward robot learning:

- Record synchronized camera frames, joint states and executed actions.
- Define a consistent action space for the arm and hand.
- Build a documented demonstration dataset.
- Train an imitation-learning baseline.
- Evaluate a suitable pretrained policy such as ACT, SmolVLA or OpenVLA.
- Support more object appearances, positions and multi-step commands.
- Compare classical planning, imitation learning and VLA-based control.
- Evaluate generalization to unseen positions and appearances.
- Study simulation-to-real transfer if hardware is available.

Possible Project 2 title:

> Building and Evaluating a Vision-Language-Action Policy for 6-DoF Robotic Arm Control from Demonstrations

## Graduation thesis: research directions

The graduation thesis should contain a clear research contribution, not only system integration. The recommended direction is **Safe Hierarchical VLA**:

```text
VLA proposes a plan
        ↓
Verifier checks semantic and geometric validity
        ↓
Motion planner checks reachability and collision
        ↓
Controller executes the approved action
        ↓
Camera feedback evaluates the result and triggers recovery
```

Possible research questions include:

- How often does the VLA produce invalid or unsafe actions?
- How much does a safety verifier reduce task failures?
- How does hierarchical control compare with direct policy execution?
- Can the system recover from perception or grasp failures?
- How much demonstration data is required for a new robot or task?
- Can arm pose and individual finger commands be represented in one action space?

Other possible thesis directions are sim-to-real transfer, efficient VLA inference, few-shot embodiment adaptation and multi-finger robotic-hand control.

## Decisions to confirm with the supervisor

Before implementation, confirm the following with ThS. Nguyễn Duy Xuân Bách:

1. Exact arm and robotic-hand models.
2. Whether the main target is simulation, real hardware or both.
3. Camera type and calibration availability.
4. Available GPU and deployment computer.
5. Whether ROS 2 and MoveIt 2 are required.
6. Whether Project 1 must use a full VLA or may begin with a parser/VLM.
7. Required level of hand control: open/close or individual fingers.
8. Minimum acceptance criteria for Project 1.
9. Existing code, robot model or dataset that can be reused.
10. How the Project 1 result will be continued into Project 2 and the thesis.

## Recommended Project 1 definition

> Build a safe hierarchical control system for a simulated 6-DoF robotic arm that receives natural-language commands, detects objects, plans collision-free motion and performs pick-and-place tasks through a gripper or simplified robotic-hand interface.

This scope is achievable for Project 1 and provides a direct technical foundation for imitation learning in Project 2 and safe hierarchical VLA research in the graduation thesis.
