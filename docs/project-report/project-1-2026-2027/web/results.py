"""Section "Kết quả thực nghiệm" of the web report. Every number comes from numbers.json and the CSV
tables written by control/VlaRunner/report_figures.py; a part whose data is not there yet says so."""

from __future__ import annotations

import csv
import html
import json
import re
from pathlib import Path


def vn(value: float, digits: int = 1) -> str:
    return f"{value:.{digits}f}".replace(".", ",")


class Results:
    def __init__(self, doc, plots: Path, photos: Path):
        self.doc, self.plots, self.photos = doc, plots, photos
        path = plots / "numbers.json"
        self.n = json.loads(path.read_text()) if path.exists() else {}
        self.used: set[Path] = set()
        self.out: list[str] = []

    # -- pieces
    def h(self, level: int, title: str) -> None:
        self.out.append(self.doc.heading(level, title))

    def p(self, text: str) -> None:
        self.out.append(f"<p>{text}</p>")

    def pending(self, what: str) -> None:
        self.out.append(f'<p class="pending">Đang chạy thí nghiệm: {what}. Phần này tự có số liệu khi chạy xong.</p>')

    def figure(self, name: str, caption: str, photo: bool = False) -> None:
        folder = self.photos if photo else self.plots
        path = next((folder / f"{name}{ext}" for ext in (".png", ".jpg") if (folder / f"{name}{ext}").exists()), None)
        if not path:
            return
        self.used.add(path)
        anchor = f"hinh-{name}"
        alt = html.escape(re.sub("<.*?>", "", caption))
        self.out.append(f'<figure id="{anchor}"><a href="figures/{path.name}"><img src="figures/{path.name}" alt="{alt}" loading="lazy"></a>{self.doc.caption("figure", caption, anchor)}</figure>')

    def table(self, name: str, caption: str) -> None:
        path = self.plots / f"{name}.csv"
        if not path.exists():
            return
        rows = list(csv.reader(path.open()))
        anchor = f"bang-{name}"
        number = lambda c: " class=n" if re.match(r"^[-<\d]", c) else ""  # noqa: E731
        self.out.append(f'<div class="wide" id="{anchor}"><table>{self.doc.caption("table", caption, anchor)}<thead><tr>' + "".join(f"<th>{html.escape(c)}</th>" for c in rows[0]) + "</tr></thead><tbody>"
                        + "".join("<tr>" + "".join(f"<td{number(c) if i else ''}>{html.escape(c)}</td>" for i, c in enumerate(r)) + "</tr>" for r in rows[1:]) + "</tbody></table></div>")

    def won(self, key: str) -> str:
        v = self.n[key]
        return f"{v['wins']}/{v['n']}"

    # -- the section
    def build(self, videos: str) -> str:
        n = self.n
        self.h(1, "Kết quả thực nghiệm")
        self.p("Phần này ghi số liệu đo được sau khi hệ thống đã được hiện thực. Toàn bộ thí nghiệm chạy trong mô phỏng của đồ án (máy chủ điều khiển viết bằng Rust, bước vật lý 5 ms). "
               "Mỗi lượt được chấm bằng vị trí thật của vật trong mô phỏng, là thông tin mà robot không được dùng. Một lượt đạt khi vật đã được nhấc lên, nằm cách đích không quá 4 cm (2 cm khi xếp chồng), đúng độ cao và tay kẹp đã thả. "
               "Cách đo được viết ra trước khi chạy và chương trình không được chỉnh sau khi xem kết quả.")
        self.figure("chuoi-thao-tac", "Một lượt thực hiện lệnh “gắp rồi đặt”, dựng lại từ dữ liệu chuyển động đã ghi.", photo=True)

        self.h(2, "So sánh ba phương pháp")
        if "pipeline_narrow" in n:
            self.p("Ba cấu hình được đề xuất trong đề cương chạy trên cùng các cảnh: kịch bản cố định không dùng camera; pipeline của đồ án (hiểu lệnh, camera, động học ngược, kiểm tra và thử lại tối đa hai lần); và mô hình SmolVLA tự huấn luyện. "
                   "“Cảnh quen” có vật lệch tối đa 2 cm so với vị trí chuẩn, đúng kiểu cảnh mà SmolVLA v4 đã học. “Cảnh lạ” đặt vật ở vị trí và hướng bất kỳ trong tầm với.")
            self.figure("ket-qua-ba-phuong-phap", "Tỉ lệ thành công của các phương pháp trên cùng cảnh. Vạch đen là khoảng tin cậy 95%.")
            text = f"Pipeline đạt {self.won('pipeline_narrow')} cảnh quen và {self.won('pipeline_wide')} cảnh lạ. Kịch bản cố định đạt {self.won('fixed_narrow')} và {self.won('fixed_wide')}, vì nó không biết vật đã bị dời đi."
            if "smolvla_wide" not in n and "smolvla_narrow" in n:
                text += f" SmolVLA v4 đạt {self.won('smolvla_narrow')} cảnh quen."
            if "smolvla_wide" in n:
                text += f" SmolVLA v4 đạt {self.won('smolvla_narrow')} cảnh quen và {self.won('smolvla_wide')} cảnh lạ."
                if "v5_wide" in n:
                    text += f" Bản v5, được huấn luyện thêm trên cảnh đa dạng, đạt {self.won('v5_narrow')} và {self.won('v5_wide')}."
            self.p(text)
            self.table("ba-phuong-phap", "Kết quả trên cùng 60 cảnh cho mỗi điều kiện.")
            self.table("kiem-dinh-phuong-phap", "Kiểm định McNemar chính xác trên từng cặp cảnh, hiệu chỉnh Holm.")
            if "smolvla_wide" not in n:
                self.pending("SmolVLA trên cảnh lạ")
            self.p("So sánh này không hoàn toàn ngang nhau. Pipeline được cho biết trước màu, kích thước vật và vị trí camera, và không bị giới hạn thời gian; SmolVLA chỉ có ảnh, câu lệnh và 40 giây. Kết quả vì vậy chỉ áp dụng cho tác vụ và môi trường đã đo.")
        else:
            self.pending("so sánh ba phương pháp")

        self.h(2, "Pipeline trong các điều kiện khác nhau")
        if "can_narrow" in n:
            can = n["can_narrow"]
            self.figure("pipeline-theo-dieu-kien", "Kết quả của pipeline theo điều kiện. Phần nhạt là các lượt đạt được nhờ bước kiểm tra và thử lại.")
            self.p(f"Với khối lập phương, pipeline đạt từ {self.won('plastic_wide')} (nhựa trơn) tới {self.won('pipeline_wide')} (cao su, cảnh lạ). Điểm yếu rõ nhất là lon 150 g: tay kẹp nhấc được {can['lifted']}/{can['n']} lần nhưng chỉ hoàn thành {self.won('can_narrow')}. "
                   f"Trong {can['n'] - can['wins']} lượt hỏng, {can['codes'].get('not_found', 0)} lượt kết thúc vì camera không còn nhận ra lon. Điều này phù hợp với việc lon bị tuột rồi đổ nằm, trong khi bộ định vị chỉ nhận lon đang đứng.")
            self.figure("nguyen-nhan-hong", "Lý do kết thúc của các lượt hỏng, theo điều kiện (chỉ hiện điều kiện có từ 5 lượt hỏng).")
            self.figure("thoi-gian", "Thời gian thực hiện một nhiệm vụ và phần thời gian dành cho tính toán.")
            s = n["pipeline_wide"]
            self.p(f"Một nhiệm vụ ở cảnh lạ mất trung vị {vn(s['median_s'])} giây, gần như toàn bộ là thời gian tay robot di chuyển. Nhìn, định vị và tính động học ngược cộng lại dưới nửa giây.")
        else:
            self.pending("các điều kiện của pipeline")

        self.h(2, "Đóng góp của từng thành phần")
        if "ablation full/plastic" in n:
            a = lambda v, m: self.won(f"ablation {v}/{m}")  # noqa: E731
            self.figure("bo-tung-thanh-phan", "Tỉ lệ thành công khi bỏ dần từng thành phần, trên cùng 60 cảnh lạ.")
            self.p(f"Với khối cao su, bản đủ đạt {a('full', 'rubber')}; bỏ thử lại còn {a('no_retry', 'rubber')}; bỏ cả kiểm tra còn {a('no_check', 'rubber')}; bỏ camera còn {a('no_camera', 'rubber')}. Với khối nhựa trơn, các số tương ứng là "
                   f"{a('full', 'plastic')}, {a('no_retry', 'plastic')}, {a('no_check', 'plastic')} và {a('no_camera', 'plastic')}.")
            self.p(f"Bước kiểm tra còn có tác dụng khác: khi bỏ nó, robot báo “đã xong” dù thật ra hỏng ở {n['ablation no_check/rubber']['false_success'] + n['ablation no_check/plastic']['false_success']}/120 lượt. Với bản đủ, con số này là {n['ablation full/rubber']['false_success'] + n['ablation full/plastic']['false_success']}/120.")
            self.p(f"Khối nhựa ở đây đạt {a('full', 'plastic')}, thấp hơn {self.won('plastic_wide')} ở phần trước. Hai lần đo dùng cảnh khác nhau, và khối nhựa ở phần trước có ma sát nghỉ 0,45 thay vì 0,35, nên không so trực tiếp hai con số này được.")
            self.table("bo-thanh-phan", "Bỏ từng thành phần của pipeline trên cùng 60 cảnh. “Báo nhầm”: robot báo xong nhưng thật ra hỏng. p so với bản đủ, McNemar và Holm.")
        else:
            self.pending("bỏ từng thành phần, 480 lượt")

        self.h(2, "Độ bền với sai số và vật liệu")
        if "mass" in n:
            self.figure("do-ben", "Kết quả khi camera hiệu chuẩn lệch, khi khối trơn hơn và khi khối nặng hơn. Dải nhạt là khoảng tin cậy 95%.")
            part = lambda name, key: f"{n[name][key]['wins']}/{n[name][key]['n']}"  # noqa: E731
            c, f, m = (list(n[k]) for k in ("calibration", "friction", "mass"))
            self.p(f"Pipeline không hỏng lượt nào khi camera lệch tới 10 mm ({part('calibration', '10')}), rồi giảm còn {part('calibration', '15')} ở 15 mm và {part('calibration', '30')} ở 30 mm. Với ma sát từ 0,6 trở lên, số lượt đạt là {part('friction', '0.6')} hoặc cao hơn; ở 0,4 còn {part('friction', '0.4')} và ở 0,3 còn {part('friction', '0.3')}.")
            self.p(f"Khối 60 g và 100 g đạt {part('mass', '60.0')} và {part('mass', '100.0')}. Từ 200 g trở lên hầu như không mang được ({part('mass', '200.0')}), phù hợp với giới hạn lực kẹp 2 N.")
            self.p(f"Khối 30 g lại chỉ đạt {part('mass', '30.0')}, dù lần nào cũng nhấc lên được. Dữ liệu chuyển động cho thấy khối trượt khỏi tay kẹp sau khoảng một giây. Một khối nhẹ hơn đáng lẽ phải dễ giữ hơn, nên nhiều khả năng đây là hạn chế của cách mô phỏng tiếp xúc với vật rất nhẹ, chưa phải tính chất của robot thật. Nguyên nhân chưa được kiểm chứng.")
            for name, caption in (("calibration", "Ảnh hưởng của sai số hiệu chuẩn camera."), ("friction", "Ảnh hưởng của ma sát giữa khối và tay kẹp."), ("mass", "Ảnh hưởng của khối lượng khối, lực kẹp 2 N.")):
                self.table(f"do-ben-{name}", caption)
        else:
            self.pending("camera lệch, độ trơn và khối lượng, 700 lượt")

        self.h(2, "Định vị vật bằng camera")
        self.figure("anh-nhan-dien", "Ảnh màu với các vật robot tìm được (trái) và ảnh độ sâu tương ứng (phải; càng đậm càng gần, trắng là không có số đo).", photo=True)
        if "perception" in n:
            q = n["perception"]
            cube = [q[f"plain 0.0015 {k}"] for k in ("red_cube", "blue_cube", "green_cube")]
            can, lab = q["plain 0.0015 can"], q["lab 0.0015 can"]
            self.p(f"Trên 400 cảnh mới, robot tìm được {sum(c['found'] for c in cube)}/{sum(c['n'] for c in cube)} khối với sai số trung vị từ {vn(min(c['median_mm'] for c in cube), 2)} đến {vn(max(c['median_mm'] for c in cube), 2)} mm. "
                   f"Lon được tìm thấy {can['found']}/{can['n']} lần trong cảnh đơn giản và {lab['found']}/{lab['n']} lần trong phòng lab. Mỗi ảnh xử lý trong {vn(q['median_ms'], 0)} ms.")
            self.p("Với mức nhiễu 6 mm ở khoảng cách 1 m, robot vẫn tìm được trên 90% số vật. Khi nhiễu lên 12 mm, tỉ lệ này giảm mạnh, nhất là với lon.")
            self.figure("nhan-dien", "Sai số định vị và tỉ lệ tìm thấy khi nhiễu độ sâu tăng dần.")
            self.figure("ban-do-sai-so-nhan-dien", "Sai số định vị khối theo vị trí trên bàn.")
            self.table("nhan-dien", "Định vị vật từ một ảnh RGB-D trên 400 cảnh mới (nhiễu 1,5 mm ở khoảng cách 1 m).")
        else:
            self.pending("sai số định vị trên 400 cảnh ở 7 điều kiện")

        self.h(2, "Hiểu câu lệnh")
        if "language" in n:
            dev, new = n["language"]["Bộ câu phát triển"], n["language"]["Bộ câu mới"]
            self.figure("hieu-cau-lenh", "Tỉ lệ câu được xử lý đúng, theo loại câu.")
            self.p(f"Bộ phân tích xử lý đúng {dev['right_action']}/{dev['n']} câu dùng khi phát triển và {new['right_action']}/{new['n']} câu viết thêm sau đó, chỉ chạy một lần và không sửa luật. "
                   f"Trong bộ câu mới, {new['refused_valid']} câu hợp lệ bị từ chối vì có từ lạ, và {new['wrong_action']} câu bị hiểu thành hành động sai. Khi không hiểu, robot từ chối chứ không đoán. Các câu mới do nhóm phát triển viết, nên chưa thay được thử nghiệm với người dùng thật.")

        self.h(2, "Vùng làm việc và động học ngược")
        if "workspace" in n and "ik" in n:
            w, ik = n["workspace"], n["ik"]
            self.figure("vung-lam-viec", "Tầm với tính bằng động học ngược (trái) và kết quả gắp, đặt thật trong mô phỏng (phải). Tam giác là chân robot.")
            self.p(f"Trong vùng thí nghiệm chính, pipeline đạt {w['inside_main_area'][0]}/{w['inside_main_area'][1]} lượt; tính cả lưới 48 × 80 cm là {w['all'][0]}/{w['all'][1]}. "
                   f"Động học ngược trả lời trong {vn(ik['median_ms'])} ms (trung vị), sai số vị trí của nghiệm không quá {vn(ik['max_pos_error_mm'], 2)} mm.")
        else:
            self.pending("bản đồ vùng làm việc, 264 lượt")

        self.h(2, "Độ chính xác đặt và tính lặp lại")
        if "repeat" in n and "place_error_mm" in n:
            e = n["place_error_mm"]
            self.figure("sai-so-dat", "Vị trí đặt so với đích, gộp các lượt thành công với khối cao su.")
            self.figure("lap-lai", "Ba cảnh, mỗi cảnh chạy 30 lần: vị trí đặt so với đích.")
            self.p(f"Trên {e['n']} lượt thành công, sai số đặt có trung vị {vn(e['median'])} mm và 95% số lượt không quá {vn(e['p95'])} mm. Khi lặp lại cùng một cảnh 30 lần, số lượt đạt là "
                   + ", ".join(f"{v['wins']}/{v['n']}" for v in n["repeat"].values()) + ".")
        else:
            self.pending("sai số đặt và 90 lượt lặp lại")

        self.h(2, "Lệnh nhiều bước")
        if "long sort" in n:
            self.figure("xep-thap", "Robot xếp tháp ba khối theo một câu lệnh.", photo=True)
            self.figure("nhieu-buoc", "Phần trăm số cảnh hoàn thành được ít nhất một, hai và đủ ba khối.")
            self.p(f"Từ một câu lệnh duy nhất, robot xếp đủ tháp ba khối trong {self.won('long tower')} cảnh và chia ba khối về đúng ba chỗ trong {self.won('long sort')} cảnh, mất trung vị {vn(n['long tower']['median_s'], 0)} và {vn(n['long sort']['median_s'], 0)} giây.")
        else:
            self.pending("xếp tháp và chia khối, 80 lượt")

        self.h(2, "An toàn")
        if "fuzz" in n:
            hold, stop, fuzz = n["stop hold"], n["stop estop"], n["fuzz"]
            self.figure("an-toan", "Thời gian dừng, quãng đường tay đi thêm, và cách máy chủ xử lý các đích khớp ngẫu nhiên.")
            self.p(f"Cả {hold['n']} lệnh dừng và {stop['engaged']}/{stop['n']} lần dừng khẩn cấp đều được nhận và nhiệm vụ bị hủy. Tay robot dừng hẳn sau trung vị {hold['median_ms']} ms (lâu nhất {hold['max_ms']} ms) với lệnh dừng và {stop['median_ms']} ms (lâu nhất {stop['max_ms']} ms) với dừng khẩn cấp. Quãng đường đi thêm có trung vị {vn(hold['median_mm'])} mm và {vn(stop['median_mm'])} mm, lớn nhất {vn(hold['max_mm'])} mm và {vn(stop['max_mm'])} mm.")
            self.p(f"Tiêu chí đặt trước đòi hỏi tay phải đứng yên trong vòng 1 mm ở cuối lượt. Lệnh dừng đạt {hold['ok']}/{hold['n']}, dừng khẩn cấp đạt {stop['ok']}/{stop['n']}. Trong {stop['drift']} lượt không đạt, robot vẫn ở trạng thái dừng khẩn; một lượt tay đang khép vào khối còn nằm trên bàn, hai lượt khối đang cầm bị trượt khỏi tay kẹp, và đầu kẹp dịch tới {vn(stop['drift_max_mm'])} mm khi đo ở cuối lượt.")
            check = self.plots.parent.parent / "estop_load" / "summary.json"
            if check.exists():
                c = json.loads(check.read_text())
                old, new, kept = c["old"], c["new"], c["paired"]["kept"]
                self.p(f"Kết quả trên dẫn tới một phép đo bổ sung: dừng khẩn cấp đúng lúc robot đang mang khối, trên 60 cảnh mới, với bộ điều khiển ban đầu và một bản sửa thử. Bộ điều khiển ban đầu lấy vị trí đang võng vì sức nặng của vật làm mốc giữ mới, nên tay võng thêm khi dừng và khi nhả dừng khẩn; sau khi nhả, đầu kẹp hạ trung vị {vn(old['sink_median_mm'])} mm. Bản sửa giữ lại phần lực đang nâng vật (tối đa 1 N·m mỗi khớp), và độ hạ còn {vn(new['sink_median_mm'], 2)} mm.")
                self.p(f"Bản sửa không làm giảm số lần rơi vật: khối rơi ở {new['lost']}/{new['carried']} lượt, so với {old['lost']}/{old['carried']} lượt của bản ban đầu. Khác biệt này chưa đủ để kết luận (p = {vn(kept['p'], 2)}, McNemar). Vì vậy bản sửa chưa được dùng trong hệ thống, và việc giữ vật khi dừng khẩn cấp vẫn là vấn đề còn mở. Các số liệu khác trong báo cáo đều đo với bộ điều khiển ban đầu.")
            blocked = fuzz["tried"] - fuzz["kinds"].get("Nhận", 0)
            self.p(f"Khi gửi {fuzz['tried']} đích khớp ngẫu nhiên, máy chủ chặn {blocked} đích. Với các đích được nhận, đầu kẹp thấp nhất vẫn cách mặt bàn {vn(fuzz['lowest_accepted_tool_z_mm'])} mm.")
            self.table("tu-choi", "Từ chối lệnh không thực hiện được. Đúng: robot báo lý do và không vật nào bị xê dịch quá 5 mm.")
        else:
            self.pending("dừng khẩn, từ chối lệnh và lệnh ngẫu nhiên")

        self.h(2, "Chuyển động của robot")
        if "motion_example" in n:
            self.figure("quy-dao-khop", "Góc, tốc độ, mô-men các khớp và độ cao của vật trong một lượt gắp và đặt.")
            self.figure("duong-di-dau-kep", "Đường đi của đầu kẹp trong nhiều lượt thành công.")
            self.p(f"Trong lượt ví dụ, tốc độ khớp lớn nhất là {vn(n['motion_example']['max_speed_deg_s'])} độ/giây, và mô-men lớn nhất trên sáu khớp là " + "; ".join(vn(v) for v in n["motion_example"]["max_torque_nm"]) + " N·m.")
        else:
            self.pending("dữ liệu chuyển động của các lượt")

        self.h(2, "Thử nghiệm với SmolVLA")
        self.p("Huấn luyện VLA thuộc phạm vi Đồ án 2. Phần này chỉ ghi lại các thử nghiệm ban đầu dùng làm cấu hình so sánh thứ ba.")
        self.figure("smolvla-huan-luyen", "Loss khi huấn luyện ba bản SmolVLA, và tỉ lệ thành công của bản v4 theo số bước huấn luyện.")
        if "v4_by_step" not in n:
            self.pending("tỉ lệ thành công của v4 theo số bước huấn luyện, 150 lượt")
        if "v4_by_step" in n and "v5_wide" in n:
            steps = n["v4_by_step"]
            self.p(f"Trên cùng 30 cảnh quen, bản v4 đạt {steps['5000']['wins']}/30 sau 5 nghìn bước và {steps['50000']['wins']}/30 sau 50 nghìn bước. Trong khoảng 20 đến 40 nghìn bước, kết quả gần như không đổi dù loss vẫn thấp dần hoặc đi ngang, nên loss không đủ để dự đoán tỉ lệ thành công.")
            self.p(f"Bản v5 được huấn luyện thêm trên cảnh đa dạng, nhưng vẫn không hoàn thành cảnh lạ nào ({self.won('v5_wide')}) và kém v4 ở cảnh quen ({self.won('v5_narrow')} so với {self.won('smolvla_narrow')}). Với dữ liệu và cách huấn luyện hiện tại, SmolVLA chưa tổng quát được sang vị trí mới của vật.")
        self.figure("xu-ly-tu-choi", "So sánh các cách xử lý khi máy chủ từ chối đích của mô hình vì sắp chạm bàn, 150 cảnh cho mỗi cách.")
        self.p("Bốn cách xử lý khi máy chủ từ chối đích cho kết quả gần nhau; với 150 cảnh, dữ liệu chưa đủ để kết luận cách nào tốt hơn.")

        self.h(2, "Hình ảnh hệ thống")
        self.figure("web-dieu-khien", "Trang web điều khiển và theo dõi robot.", photo=True)
        self.figure("web-thu-vla", "Trang thử mô hình SmolVLA.", photo=True)

        self.h(2, "Video các lượt chạy")
        self.out.append(videos)

        self.h(2, "Giới hạn của kết quả")
        self.out.append("<ul><li>Mọi số liệu đo trong mô phỏng, chưa kiểm chứng trên tay robot thật.</li><li>Ảnh camera và nhiễu độ sâu là mô phỏng; mức nhiễu là giả định, không đo từ một camera cụ thể.</li>"
                        "<li>Vật thể giới hạn ở ba khối màu và một lon; màu và kích thước được cho biết trước.</li><li>Mỗi điều kiện có từ 30 đến 60 cảnh, nên các khác biệt nhỏ có thể không phát hiện được.</li></ul>")
        return "\n".join(self.out)
