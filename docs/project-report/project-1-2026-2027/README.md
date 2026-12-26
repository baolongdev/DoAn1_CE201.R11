# Report Đồ án 1 — Robot Arm VLA

Folder này là workspace report riêng cho Đồ án 1, học kỳ 1 năm học 2026–2027.

## Nội dung

- `main.tex`: mẫu đề cương/báo cáo tổng thể bằng tiếng Việt.
- `results.tex`, `Figures/results/`: phần kết quả thực nghiệm, sinh tự động bởi `web/refresh.sh`; không sửa tay.
- `web/`: mã nguồn bản web của báo cáo.
- `tikz-figures.tex`: các figure vector TikZ, có thể chỉnh trực tiếp trong LaTeX.
- `references.bib`: tài liệu tham khảo VLA và robot learning.
- `Figures/fig-system-architecture-standalone.png`: kiến trúc tổng thể hệ thống.
- `Figures/fig-vla-action-pipeline-standalone.png`: pipeline VLA và action chunk.
- `Figures/fig-safety-recovery-standalone.png`: vòng lặp safety và recovery.
- `Figures/fig-project-1-control-pipeline.png`: pipeline dọc đầy đủ của Đồ án 1.
- `Figures/fig-project-1-control-pipeline-horizontal.png`: phiên bản pipeline ngang.

## Sơ đồ chỉnh sửa trên FigJam

Các bản sơ đồ vector có thể chỉnh sửa tại:

- [Robot Arm VLA Architecture](https://www.figma.com/board/7wVLdnFWvONRSGTbe83wFn)
- [VLA Multimodal Action Pipeline](https://www.figma.com/board/5JvvMj9HjQCBMDe5vC5i7r)
- [Safe Hierarchical Control Loop](https://www.figma.com/board/eB2X2jxiNHdzwVPgg2cv5P)
- [Project 1 Control Pipeline](https://www.figma.com/board/nOeJQz5UWLjP9qjjMp1S60)
- [Project 1 Control Pipeline Horizontal](https://www.figma.com/board/EWVSkeuD37Ofm0xHA9rVbg)

## Thông tin cần thay trước khi nộp

- Họ tên, MSSV, lớp.
- Model cánh tay robot, bàn tay/gripper, camera và simulator.
- Các thông số kỹ thuật thực tế.
- Kế hoạch tuần theo lịch chính thức của giảng viên.
- Kết quả thực nghiệm, bảng số liệu và hình ảnh minh họa.

## Dựng lại hình và bản web

`web/refresh.sh` chỉ chạy được trên máy có thư mục `~/robotarm-vla` (dữ liệu gốc, dữ liệu chuyển động, ảnh và video). Chỉ có thư mục `data/` thì không đủ. Cách kiểm tra lại số liệu từ `data/` nằm trong `data/README.md`.

## Biên dịch

`main.pdf` trong thư mục này được tạo ngày 9/9/2026, trước khi có phần kết quả, nên đã cũ. Cần biên dịch lại trên Overleaf trước khi nộp.

Biên dịch từ thư mục này bằng LaTeX và BibTeX:

```text
pdflatex main.tex
bibtex main
pdflatex main.tex
pdflatex main.tex
```

Các file build như `.aux`, `.bbl`, `.blg`, `.log`, `.out` và `.pdf` nên được giữ trong thư mục build riêng hoặc thêm vào `.gitignore`.
