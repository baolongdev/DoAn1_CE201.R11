# Đồ án 1 - CE201.R11 (HK1 2026-2027)

**Môn học:** CE201.R11 - Đồ án 1–2 HK1 2026–2027 (ĐH Công nghệ Thông tin - UIT)  
**Nhóm:** N07 - Hệ thống điều khiển phân tầng đa phương thức cho cánh tay robot 6 bậc tự do dựa trên thị giác và ngôn ngữ  
**Thành viên:** Lê Bảo Long (24520998) – Phạm Duy Hưng (24520619)  
**GVHD:** Nguyễn Duy Xuân Bách

---

## Cấu trúc repository

Đây là **parent repository** chứa 2 submodule chính:

```
DoAn1_CE201.R11/
├── control/          # Submodule: RobotArm-VR-VLA (Rust + WebUI)
│   ├── ArmServer/    # Rust workspace (axum, kinematics, hardware driver)
│   ├── WebUI/        # Vue/Vite web interface
│   ├── robot/        # URDF/mesh mô phỏng
│   └── docs/         # Tài liệu kỹ thuật
│
├── firmware/         # Submodule: stm32-as5600-step-control (C/CMake)
│   ├── Core/         # STM32CubeMX generated + main.c (logic điều khiển)
│   ├── Drivers/      # HAL + CMSIS
│   ├── cmake/        # CMake build config
│   ├── tools/hw-test/# Python test scripts
│   └── web-control/  # Web Serial UI
│
├── docs/             # Tài liệu chung đồ án
├── MoTa_DeTai_DoAn_HK1_2026-2027.pdf
└── README.md         # File này
```

---

## Submodules

| Submodule | Repository | Mô tả |
|-----------|------------|-------|
| `control` | https://github.com/Unray12/RobotArm-VR-VLA | Hệ thống điều khiển robot cấp cao: Rust server (axum), kinematics, WebUI, VR, mô phỏng |
| `firmware` | https://github.com/baolongdev/stm32-as5600-step-control | Firmware STM32F446RE: điều khiển 2 động cơ bước TB6600 qua AS5600 encoder, profile tốc độ hình thang |

---

## Clone repository (kèm submodules)

```bash
# Clone với submodules
git clone --recurse-submodules https://github.com/baolongdev/DoAn1_CE201.R11.git

# Hoặc clone rồi init submodules
git clone https://github.com/baolongdev/DoAn1_CE201.R11.git
cd DoAn1_CE201.R11
git submodule update --init --recursive
```

---

## Build & Run

### 1. Firmware (STM32)

```bash
cd firmware

# Build với CMake (yêu cầu arm-none-eabi-gcc)
cmake --preset=Debug
cmake --build --preset=Debug

# Flash qua ST-Link
STM32_Programmer_CLI -c port=SWD -w out/build/Debug/test_step.elf -v -rst

# Chạy test tự động
cd tools/hw-test
$env:STEP_PORT = "COM8"
python run_test.py test.log
```

Xem chi tiết: [`firmware/README.md`](firmware/README.md) | [`firmware/docs/TESTING.md`](firmware/docs/TESTING.md)

### 2. Control Server (Rust)

```bash
cd control/ArmServer

# Chạy simulator (mặc định)
cargo run --release

# Chạy với hardware thật
cargo run --release -- --backend hardware --port-device auto

# Web UI: http://localhost:8765 | WS: ws://localhost:8765/ws
```

Xem chi tiết: [`control/README.md`](control/README.md)

---

## Tài liệu tham khảo

- `docs/` - Tài liệu chung đồ án
- `firmware/docs/TESTING.md` - Báo cáo test phần cứng chi tiết (358 dòng)
- `firmware/REPO_SUMMARY.md` - Phân tích codebase firmware
- `control/docs/` - Tài liệu kiến trúc Rust server

---

## Phân công công việc (đề xuất)

| Thành viên | Nhiệm vụ |
|------------|----------|
| A | Firmware: điều khiển motor, encoder, UART protocol |
| B | Control: Rust server, kinematics, WebSocket API |
| C | WebUI: Vue components, 3D visualization, control panel |
| D | Integration: Firmware ↔ Control communication, test end-to-end |

---

## Ghi chú

- **Submodules** trỏ tới commit cụ thể trên GitHub. Khi cập nhật submodule:
  ```bash
  cd control && git pull origin main && cd ..
  git add control && git commit -m "chore: update control submodule"
  ```
- **Không commit** file build artifacts (`out/`, `target/`, `*.elf`, `*.map`)
- **WebUI** cần build riêng: `cd control/WebUI && npm install && npm run build`

---

*Cập nhật: 2026-11-09*