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
│   ├── WebUI/        # Giao diện web (React/Vite)
│   ├── VlaRunner/    # Hệ điều khiển phân tầng L1–L4 (Python), bộ thí nghiệm
│   ├── robot/        # URDF/mesh mô phỏng
│   └── docs/         # Tài liệu kỹ thuật
│
├── firmware/         # Submodule: stm32-as5600-step-control (C/CMake)
│   ├── Core/         # STM32CubeMX generated + main.c (logic điều khiển)
│   ├── Drivers/      # HAL + CMSIS
│   ├── cmake/        # CMake build config
│   └── web-control/  # Web Serial UI
│
├── docs/             # Tài liệu chung đồ án
└── README.md         # File này
```

---

## Submodules

| Submodule | Repository | Mô tả |
|-----------|------------|-------|
| `control` | https://github.com/Unray12/RobotArm-VR-VLA | Hệ thống điều khiển robot cấp cao: Rust server (axum), kinematics, WebUI, VR, mô phỏng |
| `firmware` | https://github.com/baolongdev/stm32-as5600-step-control | Firmware STM32F446RE: điều khiển 2 động cơ bước TB6600 qua AS5600 encoder, profile tốc độ hình thang |

---

## Tải mã nguồn

`control` và `firmware` là kho riêng, cần được cấp quyền trước khi tải: xem [Quyền truy cập](docs/moi-truong-va-trien-khai.md#quyền-truy-cập).
Báo cáo, dữ liệu và slide nằm ngay trong kho này nên xem được mà không cần quyền.

### Đúng phiên bản đi kèm báo cáo

```bash
git clone --recurse-submodules https://github.com/baolongdev/DoAn1_CE201.R11.git
cd DoAn1_CE201.R11
git submodule status      # control 5810fd1, firmware 2d061e4
```

Nếu đã clone mà chưa có submodule: `git submodule update --init --recursive`.

### Bản phát triển mới nhất

Mã mới của phần điều khiển nằm ở nhánh `dev-long`. Bản này có thể cho kết quả khác với báo cáo.

```bash
cd control && git checkout dev-long && git pull origin dev-long && cd ..
```

Hướng dẫn cài từ đầu và cách xử lý lỗi: [docs/moi-truong-va-trien-khai.md](docs/moi-truong-va-trien-khai.md#8-cài-đặt-trên-máy-mới).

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
```

Xem chi tiết: [`firmware/README.md`](firmware/README.md)

### 2. Control Server (Rust)

```bash
# Dựng giao diện web trước (một lần, và sau mỗi lần sửa web)
cd control/WebUI && npm ci && npm run build

cd ../ArmServer

# Chạy simulator (mặc định)
cargo run --release

# Chạy với hardware thật
cargo run --release -- --backend hardware --port-device auto

# Web UI: http://localhost:8765 | WS: ws://localhost:8765/ws
```

Xem chi tiết: [`control/README.md`](control/README.md)

### 3. Thử hệ phân tầng bằng một câu lệnh

```bash
cd control
VlaRunner/scripts/try_layers.sh "gắp khối đỏ rồi đặt sang bên trái"
```

Lệnh này tự mở một cánh tay mô phỏng riêng, chạy câu lệnh qua năm tầng, in việc từng tầng làm rồi tắt.
Cần bản dựng release của arm-server (mục 2) và môi trường Python trong [`control/VlaRunner/README.md`](control/VlaRunner/README.md).

---

## Trang web, báo cáo và máy chạy hệ thống

| Nội dung | Liên kết |
|---|---|
| Trang web của đồ án | <https://doan1.blong.id.vn> |
| Trang chiếu thuyết trình | <https://doan1.blong.id.vn/thuyet-trinh/> |
| Báo cáo | [PDF](docs/project-report/project-1-2026-2027/word/Bao_cao_Do_an_1_Formatted.pdf), [Word](docs/project-report/project-1-2026-2027/word/Bao_cao_Do_an_1_Formatted.docx) |
| Báo cáo theo mẫu khóa luận UIT | [PDF](docs/project-report/project-1-2026-2027/word/Bao_cao_Do_an_1_mau_UIT.pdf), [Word](docs/project-report/project-1-2026-2027/word/Bao_cao_Do_an_1_mau_UIT.docx) |

Hệ thống chạy trên một máy HP Elite Tower 800 G9 (Intel Core i7-12700, 32 GB RAM, NVIDIA RTX 3070 8 GB, Ubuntu 24.04).
Kiểm chứng số liệu trong báo cáo với dữ liệu gốc: [báo cáo kiểm chứng](docs/project-report/project-1-2026-2027/data/kiem_chung/README.md).
Chi tiết thiết bị, phần mềm, dịch vụ và các trang web: [docs/moi-truong-va-trien-khai.md](docs/moi-truong-va-trien-khai.md).

---

## Tài liệu tham khảo

- `docs/` - Tài liệu chung đồ án
- `control/docs/` - Tài liệu kiến trúc; hệ phân tầng ở `control/docs/context/21-hierarchical-control.md`

---

## Phân công công việc (đề xuất)

| Thành viên | Nhiệm vụ |
|------------|----------|
| A | Firmware: điều khiển motor, encoder, UART protocol |
| B | Control: Rust server, kinematics, WebSocket API |
| C | WebUI: React components, 3D visualization, control panel |
| D | Integration: Firmware ↔ Control communication, test end-to-end |

---

## Ghi chú

- **Submodules** trỏ tới commit cụ thể trên GitHub. Khi cập nhật submodule:
  ```bash
  cd control && git checkout dev-long && git pull origin dev-long && cd ..
  git add control && git commit -m "chore: update control submodule"
  ```
- **Không commit** file build artifacts (`out/`, `target/`, `*.elf`, `*.map`)
- **WebUI** cần build riêng: `cd control/WebUI && npm ci && npm run build`

---

*Cập nhật: 2026-12-28*