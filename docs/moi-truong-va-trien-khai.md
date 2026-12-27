# Thiết bị, phần mềm và các trang web của hệ thống

Tài liệu này ghi lại máy đang chạy hệ thống, phần mềm đã dùng, các dịch vụ và trang web, cùng cách chạy lại trên máy khác.
Thông số được đọc trực tiếp trên máy ngày 27 và 28/12/2026.

> Toàn bộ kết quả của đồ án được đo trong mô phỏng, chưa đo trên cánh tay robot thật.

## 1. Tóm tắt

| Hạng mục | Nội dung |
|---|---|
| Máy chủ | Một máy bàn HP Elite Tower 800 G9, chạy cả mô phỏng, huấn luyện, đo đạc và trang web |
| Bộ xử lý, bộ nhớ, card đồ họa | Intel Core i7-12700, 32 GB RAM, NVIDIA GeForce RTX 3070 8 GB |
| Hệ điều hành | Ubuntu 24.04.4 LTS |
| Robot | Panthera-HT sáu bậc tự do, tay kẹp hai ngón (mô phỏng) |
| Trang web công khai | <https://doan1.blong.id.vn> |
| Trang chiếu thuyết trình | <https://doan1.blong.id.vn/thuyet-trinh/> |
| Báo cáo dạng web | <https://doan1.blong.id.vn/bao-cao/> |

## 2. Thiết bị

| Bộ phận | Thông số |
|---|---|
| Máy | HP Elite Tower 800 G9 Desktop PC, bo mạch chủ HP 894D |
| CPU | Intel Core i7-12700 thế hệ 12, 12 nhân 20 luồng, tối đa 4,9 GHz, bộ đệm L3 25 MB |
| RAM | 32 GB |
| GPU | NVIDIA GeForce RTX 3070, 8 GB, giới hạn công suất 220 W |
| Ổ hệ thống và dữ liệu | HDD Toshiba DT01ACA100, 1 TB |
| Ổ thứ hai | SSD NVMe Samsung MZVL2256HCHQ, 256 GB |

Dung lượng đĩa các phần chính đang dùng:

| Phần | Dung lượng |
|---|---:|
| Các lần huấn luyện SmolVLA (checkpoint, video kiểm tra) | 67 GB |
| Bộ dữ liệu lượt mẫu và lượt thử | 36 GB |
| Mô hình tải về | 6,4 GB |
| Báo cáo dạng web, ảnh và video | 4,3 GB |
| Trang web chính và trang chiếu | 36 MB |

## 3. Phần mềm

### Nền tảng

| Phần mềm | Phiên bản | Dùng để |
|---|---|---|
| Ubuntu, nhân Linux | 24.04.4 LTS, 7.0.0-44 | Hệ điều hành |
| Trình điều khiển NVIDIA | 595.112.07 (hỗ trợ tới CUDA 13.2) | Chạy GPU |
| CUDA, cuDNN đi kèm PyTorch | 13.2, 9.26 | Chạy mô hình. Không cần cài CUDA riêng |
| Python | 3.12.3 | Tầng L1 đến L4, nhận thức, đo đạc, dịch vụ web |
| Rust, Cargo | 1.100.1 | Máy chủ điều khiển và tầng an toàn L5 |
| Node.js, npm | 24.23.0, 11.21.3 | Dựng giao diện web |
| FFmpeg | 6.1.1 | Xử lý video |
| Docker | 29.10.1 | Cách chạy thay thế cho máy chủ điều khiển |
| Tailscale | 1.106.4 | Mạng riêng của nhóm |
| cloudflared | 2026.12.2 | Đưa trang web ra Internet |

### Máy chủ điều khiển (Rust, phiên bản 0.2.0)

| Thư viện | Phiên bản | Dùng để |
|---|---|---|
| axum | 0.8.9 | HTTP và WebSocket |
| tokio | 1.53.1 | Xử lý đồng thời |
| rapier3d-f64 | 0.36.1 | Vật lý của vật trên bàn |
| serde, serde_json | 1.0.229, 1.0.151 | Tin nhắn JSON |

### Học máy và xử lý dữ liệu (Python)

| Thư viện | Phiên bản | Dùng để |
|---|---|---|
| PyTorch, torchvision | 2.15.0, 0.29.2 | Chạy và huấn luyện mô hình |
| Transformers | 5.22.2 | Nạp mô hình ngôn ngữ–hình ảnh |
| LeRobot | 0.7.0 | Ghi dữ liệu và huấn luyện SmolVLA |
| Accelerate, Datasets | 1.16.0, 5.2.0 | Huấn luyện, đọc dữ liệu |
| NumPy | 2.2.6 | Tính toán |
| OpenCV | 4.13.0 | Xử lý ảnh |
| aiohttp, websockets | 3.14.5, 17.4 | Dịch vụ web, kết nối tới máy chủ điều khiển |
| moderngl | 5.13.0 | Dựng ảnh camera mô phỏng bằng GPU, không cần màn hình (EGL) |
| python-docx | 1.2.0 | Dựng báo cáo Word |

### Giao diện web

| Thư viện | Phiên bản | Dùng để |
|---|---|---|
| React | 19.3.0 | Giao diện |
| TypeScript | 6.0.3 | Ngôn ngữ |
| Vite | 8.3.1 | Dựng trang |
| Tailwind CSS | 4.3.3 | Trình bày |
| [Arc UI](https://uiarc.dev) (thành phần miễn phí, giấy phép MIT), Radix UI | – | Nút, bảng, hộp thoại, thẻ |
| three.js, React Three Fiber, drei | 0.186.1, 9.8.1, 10.7.9 | Cánh tay robot 3D |
| Motion | 15.0.3 | Hiệu ứng chuyển động |
| Zustand | 5.0.15 | Trạng thái giao diện |
| Vitest | 5.0.2 | Kiểm tra tự động |

### Mô hình

| Mô hình | Vai trò |
|---|---|
| [Qwen3-VL-2B-Instruct](https://huggingface.co/Qwen/Qwen3-VL-2B-Instruct) | Tầng hiểu lệnh (L1) dùng để chọn vật khi luật chưa xác định được. Chỉ nạp khi được bật |
| [SmolVLA base](https://huggingface.co/lerobot/smolvla_base) | Mô hình gốc để tinh chỉnh, làm mốc so sánh. Không thuộc hệ phân tầng |
| [SmolVLM2-500M-Video-Instruct](https://huggingface.co/HuggingFaceTB/SmolVLM2-500M-Video-Instruct) | Phần thị giác–ngôn ngữ bên trong SmolVLA |

Bản đã tải: Qwen3-VL-2B-Instruct revision `89644892e4d8`, SmolVLM2-500M-Video-Instruct revision `4cde9d208e19`.

Cấu hình huấn luyện SmolVLA v5 trên RTX 3070: học tiếp từ v4 thêm 90.000 bước, mỗi bước 8 mẫu (batch 8), tốc độ học 0,0001, chuỗi 50 hành động, giữ cố định phần thị giác và chỉ huấn luyện phần sinh hành động.

## 4. Các thành phần kết nối thế nào

```mermaid
flowchart LR
  khach["Người xem trên Internet"] -->|HTTPS| cf["Cloudflare Tunnel"]
  nhom["Thành viên nhóm"] -->|Tailscale| ts["Mạng riêng"]
  subgraph may["Máy HP Elite Tower 800 G9"]
    hub["Trang web chính (chỉ đọc)"]
    bc["Báo cáo dạng web, theo dõi huấn luyện"]
    live["Ra lệnh trực tiếp: L1–L4 (Python)"]
    vla["Thử SmolVLA"]
    arm["Máy chủ điều khiển, L5 và mô phỏng (Rust)"]
    cam["Camera mô phỏng (GPU)"]
  end
  cf --> hub
  hub --> bc
  ts --> hub
  ts --> live
  ts --> vla
  live -->|"WebSocket, JSON"| arm
  vla -->|"WebSocket, JSON"| arm
  cam --> vla
```

- Người ngoài chỉ vào được trang web chính và báo cáo. Các trang này chỉ cho xem, không gửi được lệnh tới robot.
- Các trang điều khiển robot mô phỏng chỉ mở trong mạng riêng của nhóm.
- Mọi dịch vụ chỉ lắng nghe trên chính máy chủ (`127.0.0.1`). Việc truy cập từ ngoài luôn đi qua Cloudflare Tunnel hoặc Tailscale, không mở cổng trên bộ định tuyến.

## 5. Các trang web

### Trang công khai: <https://doan1.blong.id.vn>

| Trang | Nội dung |
|---|---|
| [Tổng quan](https://doan1.blong.id.vn/#/tong-quan) | Đề tài, robot và kết quả chính |
| [Kiến trúc phân tầng](https://doan1.blong.id.vn/#/kien-truc) | Năm tầng xử lý một câu lệnh, kèm video |
| [So sánh phiên bản](https://doan1.blong.id.vn/#/so-sanh) | Mỗi phiên bản cải thiện gì, còn thiếu gì |
| [Khả năng hiểu lệnh](https://doan1.blong.id.vn/#/vi-du) | 120 câu chưa gặp và kết quả từng câu |
| [Phân tích số liệu](https://doan1.blong.id.vn/#/so-lieu) | Các lượt chạy, có lọc và tải về |
| [Báo cáo và tài nguyên](https://doan1.blong.id.vn/#/bao-cao) | Báo cáo, slide, dữ liệu, video |
| [Môi trường mô phỏng](https://doan1.blong.id.vn/#/mo-phong) | Giới thiệu các trang điều khiển của nhóm |
| [Trang chiếu](https://doan1.blong.id.vn/thuyet-trinh/) | Slide thuyết trình |
| [Báo cáo dạng web](https://doan1.blong.id.vn/bao-cao/) | Báo cáo, hình, video và số liệu |

### Trang nội bộ của nhóm

| Trang | Chức năng |
|---|---|
| Ra lệnh trực tiếp | Gõ câu lệnh, xem từng tầng xử lý, trả lời khi robot hỏi |
| Robot mô phỏng chính | Cánh tay 3D, điều khiển khớp, dừng khẩn cấp |
| Robot mô phỏng để thử | Bản riêng, không ảnh hưởng robot chính |
| Thử SmolVLA | Cho mô hình điều khiển robot thử |
| Theo dõi huấn luyện | Biểu đồ và video kiểm tra khi huấn luyện |

## 6. Các dịch vụ trên máy

Các dịch vụ chạy bằng systemd ở mức người dùng và tự chạy lại khi gặp lỗi.

| Dịch vụ | Cổng trong máy | Công nghệ | Vai trò |
|---|---:|---|---|
| Robot mô phỏng chính | 8765 | Rust | Tầng an toàn L5, mô phỏng, giao diện 3D |
| Robot mô phỏng để đo | 8780 | Rust | Ghi dữ liệu và chạy thử, tách khỏi robot chính |
| Robot mô phỏng để thử | 8783 | Rust | Dùng cho trang thử SmolVLA |
| Robot của trang ra lệnh | 8784 | Rust | Dùng riêng cho trang ra lệnh trực tiếp |
| Nhận ảnh và trạng thái robot | 8771, 8774, 8776 | Python | Ghép ảnh camera với trạng thái, ghi dữ liệu |
| Camera mô phỏng | – | Python, EGL | Ba góc nhìn 640 × 480, 15 ảnh mỗi giây |
| Theo dõi huấn luyện, báo cáo dạng web | 8790 | Python | Biểu đồ, video, báo cáo |
| Thử SmolVLA | 8795 | Python | Trang thử mô hình |
| Trang web chính | 8796 | Python | Phục vụ trang công khai, chỉ nhận yêu cầu đọc |
| Ra lệnh trực tiếp | 8797 | Python | Tầng L1 đến L4 và trang ra lệnh |
| Cloudflare Tunnel | – | cloudflared | Nối trang web chính ra Internet |

Bộ nhớ đo lúc hệ thống đang chờ lệnh: trang ra lệnh trực tiếp dùng khoảng 2 GB RAM, mỗi dịch vụ còn lại có cổng ở bảng trên dùng dưới 60 MB.

## 7. Tài nguyên cần dùng

Số đo ngày 28/12/2026 trên máy ở mục 2, mỗi mô hình chạy riêng, 60 lần sau 5 lần làm nóng.

| Mô hình | VRAM của tiến trình | Nạp mô hình | Suy luận trung bình | P95 |
|---|---:|---:|---:|---:|
| Qwen3-VL-2B-Instruct, chọn một trong bốn vật | 4.498 MiB | 6,6 giây | 120 ms | 123 ms |
| SmolVLA v5, sinh một chuỗi 50 hành động | 1.226 MiB | 19,6 giây | 147 ms | 153 ms |

Khi chạy thật trong thí nghiệm, SmolVLA chậm hơn vì GPU còn dựng ảnh camera: trên 390 lượt, trung vị theo lượt là 209 ms và P95 theo lượt có trung vị 262 ms.

Chạy hệ phân tầng bằng `try_layers.sh`, không nạp mô hình ngôn ngữ–hình ảnh:

| Tài nguyên | Mức dùng |
|---|---|
| CPU | Trung bình 14%, cao nhất 43% của một luồng |
| RAM | Cao nhất 253 MB cho cả tầng L1–L4 và máy chủ điều khiển |
| VRAM | Thêm khoảng 21 MB để dựng ảnh camera |
| Ổ đĩa | Rust 880 MB, thư viện web 430 MB, môi trường Python 275 MB |

Nếu bật mô hình ngôn ngữ–hình ảnh, cần thêm 4,0 GB ổ đĩa cho Qwen3-VL-2B-Instruct. Chưa đo mức dùng khi huấn luyện lại trong lần này.

## 8. Cài đặt trên máy mới

Các bước dưới đây đã được chạy thử từ một bản tải mới, với môi trường Python tạo mới, trên máy ở mục 2 (đã có sẵn trình điều khiển, Rust, Node.js và Python). Chưa thử trên máy vừa cài hệ điều hành.

### Quyền truy cập

Kho này công khai, nhưng **hai submodule `control` và `firmware` là kho riêng**. Người chưa được cấp quyền vẫn đọc được báo cáo, dữ liệu và slide, nhưng không tải được mã.

| Submodule | Kho | Người cấp quyền |
|---|---|---|
| `control` | `Unray12/RobotArm-VR-VLA` | Chủ kho `Unray12` |
| `firmware` | `baolongdev/stm32-as5600-step-control` | Chủ kho `baolongdev` |

1. Người cần xem gửi tên tài khoản GitHub cho nhóm.
2. Chủ kho mở **Settings → Collaborators → Add people** ở từng kho và thêm tài khoản đó.
3. Người được mời chấp nhận lời mời trong email hoặc trang thông báo của GitHub, rồi đăng nhập GitHub trên máy (ví dụ `gh auth login`).

### Chuẩn bị

```bash
sudo apt install git curl build-essential pkg-config python3-venv libegl1
curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh      # Rust
```

Cài thêm Node.js 24 và trình điều khiển NVIDIA, rồi kiểm tra bằng `nvidia-smi`.

### Chạy đúng phiên bản đi kèm báo cáo

Mỗi submodule được ghim ở một commit. Tải như sau sẽ lấy đúng các commit đó:

```bash
git clone --recurse-submodules https://github.com/baolongdev/DoAn1_CE201.R11.git
cd DoAn1_CE201.R11
git submodule status      # control 5810fd1, firmware 2d061e4
```

```bash
cd control

# 1. Dựng giao diện web
(cd WebUI && npm ci && npm run build)

# 2. Dựng máy chủ điều khiển
(cd ArmServer && cargo build --release)

# 3. Môi trường Python cho tầng L1 đến L4
export VLA_ROOT="$HOME/robotarm-vla"
python3 -m venv "$VLA_ROOT/venv"
"$VLA_ROOT/venv/bin/pip" install -r VlaRunner/requirements-camera.txt numpy opencv-python-headless

# 4. Thử một câu lệnh qua đủ năm tầng, trên robot mô phỏng riêng
VlaRunner/scripts/try_layers.sh "gắp khối đỏ rồi đặt sang bên trái"
```

Kết quả đúng: từng tầng in ra việc đã làm, dòng cuối ghi khối đỏ cách chỗ cần đặt vài mm.

Để mở giao diện 3D: `(cd ArmServer && cargo run --release)`, rồi vào <http://localhost:8765>.

Mô hình ngôn ngữ–hình ảnh là phần tùy chọn. Cần cài thêm `torch`, `transformers` và `pillow` theo phiên bản ở mục 3; mô hình tự tải ở lần chạy đầu.

Commit `5810fd1` có ba chỗ sửa sau lần đo cuối, nên kết quả có thể khác đôi chút so với báo cáo. Mã nhận dạng của từng lần đo nằm trong [báo cáo kiểm chứng](project-report/project-1-2026-2027/data/kiem_chung/README.md).

### Cập nhật lên bản phát triển mới nhất

Chỉ làm khi muốn thử mã mới. Bản này **không phải** bản đã dùng cho báo cáo.

```bash
cd control && git checkout dev-long && git pull origin dev-long && cd ..
```

Quay lại đúng bản của báo cáo: `git submodule update --init --recursive`.

### Biến môi trường mẫu

Tất cả đều có giá trị mặc định. Không ghi token hay mật khẩu vào kho.

```bash
# Phần Python
export VLA_ROOT="$HOME/robotarm-vla"       # nơi chứa môi trường Python, mô hình và dữ liệu
export HF_HOME="$VLA_ROOT/hf"              # nơi lưu mô hình tải từ Hugging Face
export EGL_PLATFORM=surfaceless            # dựng ảnh camera khi không có màn hình
export HF_HUB_OFFLINE=1                    # chỉ đặt sau khi đã tải đủ mô hình

# Máy chủ điều khiển
export ARM_BIND=127.0.0.1                  # chỉ nhận kết nối từ chính máy này
export ARM_PORT=8765
export ARM_BACKEND=sim                     # sim: mô phỏng; hardware: robot thật
export ARM_CONTROL_HZ=200                  # tần số vòng điều khiển
export RUST_LOG=info
```

Máy chủ điều khiển **chưa có xác thực**. Không đặt `ARM_BIND=0.0.0.0` trên mạng không tin cậy. Danh sách đầy đủ cho Docker nằm ở `control/.env.example`.

### Lỗi thường gặp

| Hiện tượng | Cách xử lý |
|---|---|
| `git clone` báo `Repository not found` ở `control` hoặc `firmware` | Tài khoản chưa có quyền, hoặc chưa đăng nhập GitHub. Xem phần Quyền truy cập |
| Thư mục `control` trống | Chạy `git submodule update --init --recursive` |
| `try_layers.sh` báo thiếu gói Python | Làm lại bước 3 và kiểm tra `VLA_ROOT` |
| `try_layers.sh` báo bản dựng cũ | Chạy lại `cargo build --release` trong `control/ArmServer` |
| Cổng 8765 đã được dùng | Tắt chương trình đang dùng cổng đó, hoặc đặt `ARM_PORT` khác |
| Lỗi EGL khi dựng ảnh camera | Kiểm tra `nvidia-smi`, gói `libegl1` và `EGL_PLATFORM=surfaceless`. Nhóm chưa thử trên máy không có GPU NVIDIA |
| Hết VRAM khi bật mô hình ngôn ngữ–hình ảnh | Cần khoảng 4,5 GB còn trống. Đóng các chương trình khác đang dùng GPU |
| Trang web hiện **NO LINK** hoặc **STALE** | Máy chủ chưa chạy, sai địa chỉ, hoặc đang bật lỗi giả lập (Inspector → Faults → Clear all) |
| `rejected: you do not have control` | Trang hoặc chương trình khác đang giữ quyền điều khiển |
| `npm ci` báo `ECONNRESET` | Mạng ngắt tạm thời, chạy lại lệnh |

Kết quả trong báo cáo được đo trên đúng máy ở mục 2. Thời gian xử lý trên máy khác sẽ khác.

## 9. Tài liệu và dữ liệu trong kho này

| Nội dung | Vị trí |
|---|---|
| Báo cáo Word và PDF, bản Đồ án | [Word](project-report/project-1-2026-2027/word/Bao_cao_Do_an_1_Formatted.docx), [PDF](project-report/project-1-2026-2027/word/Bao_cao_Do_an_1_Formatted.pdf) |
| Báo cáo Word và PDF, theo mẫu khóa luận UIT | [Word](project-report/project-1-2026-2027/word/Bao_cao_Do_an_1_mau_UIT.docx), [PDF](project-report/project-1-2026-2027/word/Bao_cao_Do_an_1_mau_UIT.pdf) |
| Mã dựng báo cáo Word | [word/v8](project-report/project-1-2026-2027/word/v8) |
| Trang chiếu và ghi chú người nói | [slides](project-report/project-1-2026-2027/slides) |
| Mã dựng báo cáo dạng web | [web](project-report/project-1-2026-2027/web) |
| Dữ liệu gốc của các lần đo | [data](project-report/project-1-2026-2027/data) |
| Báo cáo kiểm chứng số liệu | [kiem_chung](project-report/project-1-2026-2027/data/kiem_chung/README.md) |
