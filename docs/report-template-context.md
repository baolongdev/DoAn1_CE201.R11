# Context mẫu report – UIT_HCM_SVNCKH

## File nguồn

- **Đường dẫn:** `docs/report-template/UIT_HCM_SVNCKH.zip`
- **Loại:** Mẫu LaTeX dạng ZIP
- **Không chỉnh sửa:** File ZIP gốc được giữ nguyên.

## Cấu trúc bên trong ZIP

```text
main.tex
ref.bib
asset/Figure/image1.png
Figures/vit_arch.png
Figures/transformer_arch.png
Figures/res_block.png
```

## Cấu trúc nội dung `main.tex`

Mẫu hiện tại là **Thuyết minh đề tài khoa học và công nghệ cấp sinh viên 2023**, có thể dùng làm khung tham khảo để viết report/đề cương đồ án. Các phần chính:

1. **Trang đầu:** thông tin Đại học Quốc gia TP.HCM, Trường Đại học Công nghệ Thông tin, ngày nhận hồ sơ.
2. **Tiêu đề:** `THUYẾT MINH – ĐỀ TÀI KHOA HỌC VÀ CÔNG NGHỆ CẤP SINH VIÊN 2023`.
3. **A. THÔNG TIN CHUNG**
   - A1. Tên đề tài: tiếng Việt và tiếng Anh, viết IN HOA.
   - A2. Thời gian thực hiện.
   - A3. Tổng kinh phí.
   - A4. Chủ nhiệm: họ tên, ngày sinh, giới tính, CMND, MSSV, điện thoại, khoa, tài khoản ngân hàng.
   - A5. Thành viên đề tài: họ tên, MSSV, khoa.
4. **B. MÔ TẢ NGHIÊN CỨU**
   - B1. Giới thiệu về đề tài.
   - B2. Mục tiêu, nội dung, kế hoạch nghiên cứu.
   - B2.1. Mục tiêu.
   - B2.2. Nội dung và phương pháp nghiên cứu.
   - Các nội dung nghiên cứu; mỗi nội dung có phương pháp thực hiện và kết quả dự kiến.
   - B2.3. Kế hoạch nghiên cứu.
   - B3. Kết quả dự kiến.
   - B4. Tài liệu tham khảo.
5. **Cuối tài liệu:** khu vực ký tên của giảng viên hướng dẫn và chủ nhiệm đề tài.

## Công nghệ và quy ước LaTeX

- Biên dịch bằng LaTeX; mã nguồn tiếng Việt dùng `vietnam`, `inputenc` tương thích UTF-8 và `fontenc` T1.
- Khổ giấy `letterpaper`, lề: trên/dưới 15 mm, trái/phải 30 mm.
- Có sử dụng `amsmath`, `amssymb`, `graphicx`, `longtable`, `booktabs`, `tabularx`, `multirow`, `biblatex`, `hyperref`, `titlesec` và các gói hỗ trợ định dạng.
- Tài liệu tham khảo dùng `biblatex` với backend `bibtex`, kiểu trích dẫn số (`numeric`), nguồn là `ref.bib`.
- Hình ảnh được chèn bằng `\includegraphics`; có ví dụ tham chiếu hình bằng `\label` và `\ref`.
- Mục và tiểu mục hiện được tùy biến màu xanh; đánh số section đang bị tắt bằng `\setcounter{secnumdepth}{-\maxdimen}`.

## Hình ảnh mẫu

- `asset/Figure/image1.png`: logo/ảnh đầu trang.
- `Figures/vit_arch.png`: hình kiến trúc ViT.
- `Figures/transformer_arch.png`: hình kiến trúc Transformer, được minh họa trong `main.tex`.
- `Figures/res_block.png`: hình residual block.

## Tài liệu tham khảo mẫu

`ref.bib` chứa các tài liệu về computer vision, face recognition, object detection, CNN/Transformer, dataset và language model. Một số khóa trích dẫn mẫu trong `main.tex`:

- `vaswani2017attention`
- `dosovitskiy2020image`
- `he2016deep`
- `deng2019arcface`
- `schroff2015facenet`
- `deng2020retinaface`

## Việc cần chỉnh khi dùng cho đồ án CE201/CE206

- Đổi tiêu đề năm 2023 thành học kỳ/năm học hiện hành nếu cần.
- Thay toàn bộ thông tin mẫu như `Khoa Nguyen`, `Nguyễn Văn A`, MSSV và thông tin cá nhân bằng thông tin thật.
- Chọn và điền tên đề tài đúng theo danh sách đề tài CE201/CE206 hoặc đề tài mới đã được GV đồng ý.
- Cập nhật GVHD, thành viên nhóm, thời gian thực hiện và mục tiêu phù hợp với đề tài.
- Viết lại B1–B3 theo phạm vi thực tế của đồ án; lập kế hoạch theo các mốc hướng dẫn/báo cáo của GV.
- Kiểm tra lại tất cả đường dẫn hình ảnh và khóa trích dẫn trong `ref.bib` trước khi biên dịch.
- Lưu ý: mẫu hiện có một số dòng rời `1` trong `ref.bib` và có khả năng cần làm sạch/sửa khi biên dịch hoặc bổ sung tài liệu tham khảo.
