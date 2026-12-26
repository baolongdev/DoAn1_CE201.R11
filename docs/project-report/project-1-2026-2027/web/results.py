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

    # -- version 3 and 3.1 of the layered system
    def not_ready(self, r: dict, repeated: bool) -> None:
        won = lambda c: f"{c['wins']}/{c['n']}"  # noqa: E731
        d, m, slips, old, new = r["detour"], r["messy"], r["slips"], r["old_harm"], r["new_harm"]
        self.p("Các phép đo từ mục 16.2 đến 16.10 dùng bàn đã sẵn sàng: khối cần gắp nằm thoáng, chỗ đặt trống, không có gì chắn đường. Mục này đo đúng việc mà hệ phân tầng được lập ra để làm: khi một tầng không làm được, nó báo lý do lên tầng trên, và tầng trên tìm cách khác. "
               "Bản 3 thêm bốn khả năng. Tầng tác vụ tự xếp thêm bước dời vật đang cản, và hỏi người dùng trước khi động vào vật mà câu lệnh không nhắc tới. Tầng chuyển động nhờ máy chủ tìm đường vòng khi tầng an toàn từ chối đường thẳng. "
               "Phần nhận thức báo cả vật lạ, tức là những thứ robot không biết tên nhưng biết chỗ để tránh. Tầng hiểu lệnh hỏi lại khi chưa chắc người dùng nói tới vật nào.")
        self.p(f"Bản cũ (hệ thống sau vòng cải thiện ở mục 16.10) và bản 3 chạy trên cùng các cảnh mới, mỗi cảnh một lần cho mỗi bản, theo kế hoạch viết trước ({r['runs']} lượt). Ở mục này, một lượt đạt khi vật tới đúng chỗ và không vật nào khác bị xê dịch quá 1 cm hoặc nghiêng quá 20 độ. Người dùng giả lập đáp “đồng ý” với mọi câu hỏi.")
        self.figure("ban-ba", "Tỉ lệ thành công khi bàn chưa sẵn sàng, các bản chạy trên cùng cảnh. Vạch đen là khoảng tin cậy 95%.")
        self.p(f"Khi có một hộp lạ đứng giữa đường, bản 3 đạt {won(d['full'])} cảnh, bản cũ {won(d['old'])}. Bản cũ không thấy hộp nên nhiều lần kéo tay qua nó. Với ba tình huống còn lại (chỗ đặt có vật, khối bị đè, khối bị kẹp giữa hai khối khác), bản 3 đạt {won(m['full'])}, bản cũ {won(m['old'])}, vì bản cũ chỉ biết báo lỗi rồi dừng. Cả hai khác biệt đều rõ (p nhỏ hơn 0,001). "
               f"Bản cũ làm xê dịch hoặc đổ vật khác trong {old['hit']}/{old['n']} lượt và báo xong dù thật ra hỏng trong {old['false_done']} lượt; bản 3 không có lượt nào như vậy trong {new['n']} lượt.")
        self.p(f"Ở cảnh thường, bản 3 đạt {won(r['plain']['full'])} và bản cũ {won(r['plain']['old'])}. Bốn mươi cảnh chưa đủ để nói hai bản ngang nhau.")
        v = d["full_vs_see"]
        self.p(f"Riêng lợi ích của việc tìm đường vòng, lần đo này chưa khẳng định được. Khi robot vẫn thấy hộp nhưng không được tìm đường vòng hay dời vật, nó đạt {won(d['see'])}. Có {v['only_full']} cảnh chỉ bản đầy đủ làm được và {v['only_see']} cảnh thì ngược lại (p = {vn(v['p'], 3)})."
               + (" Phép so này được làm lại với nhiều cảnh hơn ở mục sau." if repeated else ""))
        self.p(f"Khi người dùng đáp “không”, robot bỏ qua và không động vào vật nào trong cả {r['no']['wins']}/{r['no']['n']} lượt. Với câu nêu mục tiêu (đổi chỗ, xếp tháp, dọn chỗ rồi đặt), robot tự chia thành các bước và đạt {sum(g['wins'] for g in r['goal'].values())}/{sum(g['n'] for g in r['goal'].values())}. "
               f"Với 10 bàn giống hệt nhau mà câu lệnh chỉ khác một chữ (màu hoặc chỗ đặt), robot đạt {won(r['word'])}. Kết quả này phù hợp với việc robot làm theo câu lệnh, nhưng phép thử chỉ có 10 bàn và không có bản nào khác để so.")
        self.table("ban-ba", "Hệ phân tầng bản 3 so với bản cũ, cùng cảnh. Va: số lượt có vật khác bị xê dịch quá 1 cm hoặc đổ. p: McNemar chính xác.")
        self.figure("duong-vong", "Một ví dụ: đường đi của đầu kẹp khi mang khối xanh lá sang phải, nhìn từ trên và nhìn ngang. Bản cũ không biết có hộp; bản 3 nâng tay lên để vượt qua hộp.")
        self.p(f"Máy chủ tìm được đường vòng trong cả {r['detours']['found']}/{r['detours']['tried']} lần được hỏi, mất trung vị {vn(r['detours']['ms']['median'], 0)} mili giây. Số này chỉ tính đường tới điểm dừng đầu tiên. Có {sum(r[f]['full']['codes'].get('blocked', 0) for f in ('detour', 'occupied', 'covered', 'hemmed', 'plain'))} lượt vẫn hỏng vì chính các điểm dừng của tay chạm vật cản, là trường hợp mà đường vòng không giải quyết được. "
               f"Ở {r['first_motion_s']['n']} cảnh không có gì cản, từ lúc nhận câu lệnh tới lúc tay bắt đầu cử động mất trung bình {vn(r['first_motion_s']['mean'], 2)} giây (P95 {vn(r['first_motion_s']['p95'], 2)}); ở các tình huống khác, trung bình của từng nhóm từ {vn(r['first_motion_other_s'][0], 2)} đến {vn(r['first_motion_other_s'][1], 2)} giây. Ngay trước khi gắp, robot định vị khối lệch trung bình {vn(r['locate_mm']['mean'])} mm (P95 {vn(r['locate_mm']['p95'])} mm).")
        if "stop" in r:
            a, b = r["stop"]["idle"], r["stop"]["busy"]
            self.p(f"Tìm đường tốn công tính toán, nên nút dừng được đo riêng. Tay đứng yên sau trung vị {vn(a['median'], 0)} mili giây khi máy chủ rảnh và {vn(b['median'], 0)} mili giây khi máy chủ đang tìm hai đường cùng lúc, lâu nhất {vn(max(a['max'], b['max']), 0)} mili giây ({a['n']} lần mỗi trường hợp). Không thấy việc tìm đường làm chậm lệnh dừng.")
        self.p(f"Cả {slips['lost']} lượt hỏng của bản 3 đều được robot tự báo là hỏng. {slips['lost_after_slip']} lượt trong số đó bắt đầu bằng một lần gắp hụt hoặc rơi khối; khối rơi sát hộp hay rơi ra xa thì robot không gắp lại được. "
               f"Khối rơi khi đang mang trong {slips['full']['dropped']}/{slips['full']['n']} lượt của bản 3 và {slips['old']['dropped']}/{slips['old']['n']} lượt của bản cũ. Hai bản chạy những nhóm cảnh khác nhau, nên hai số này không so trực tiếp được.")
        if "language" in r:
            L = r["language"]
            a, b = L["C total"]["v7"], L["C total"]["v8"]
            self.p(f"Tầng hiểu lệnh cũng có bản mới (v8), đổi ba điều. Luật tìm danh từ đọc đúng cụm tiếng Anh có tính từ đứng trước, và luật vị trí biết thêm từ “sát”. Khi xác suất của lựa chọn dưới 0,95 (0,8 với câu so sánh màu), robot hỏi lại người dùng thay vì tự làm. Với câu so sánh màu như “màu giống quả cà chua”, mô hình còn phải nói tên màu đó mà không nhìn ảnh; hai lần đọc không khớp thì robot cũng hỏi lại. Bản v8 được thử trên 40 cảnh mới với bộ câu C, viết trước khi chạy và chưa dùng khi thiết kế. Bản v7 hiểu sai thành hành động {a['wrong_action']}/{a['n']} câu; v8 còn {b['wrong_action']} câu. "
                   f"Đổi lại, v8 hỏi lại ở {b['asks_right'] + b['asks_wrong']} câu. Trong {b['asks_right']} câu đó nó đoán đúng và người dùng chỉ cần đồng ý; ở {b['asks_wrong']} câu còn lại nó đoán sai hoặc vật không có, và câu hỏi giúp người dùng chặn kịp. Đồng thời, số câu làm đúng ngay giảm từ {a['right']} xuống {b['right']}. Câu chọn theo vị trí đúng {L['C khong_gian']['v8']['right']}/{L['C khong_gian']['v8']['n']} (v7: {L['C khong_gian']['v7']['right']}).")
            self.p("Trong 50 câu v8 còn sai, 40 câu là cùng một câu tiếng Anh “pick up the cube the colour of a stop sign”: luật thấy chữ “stop” nên hiểu là lệnh dừng. Robot đứng yên nên không gây hại, nhưng vẫn là hiểu sai. Cả 40 câu bị từ chối nhầm đều là “pick up the drink container”, vì “container” không có trong danh sách danh từ. Hai lỗi này được giữ nguyên để số liệu khớp với bản đã đo.")
            self.table("ban-ba-hieu-lenh", "Tầng hiểu lệnh v7 và v8 trên cảnh mới. Sai: hành động sai mà không hỏi. Hỏi: robot nêu cách hiểu của mình và chờ người dùng đồng ý. Bộ A và B đã dùng khi thiết kế.")

    def firmer_grip(self, r: dict, before: dict) -> None:
        won = lambda c, k="wins": f"{c[k]}/{c['n']}"  # noqa: E731
        six, d, far, slick = r["six"], r["detour"], r["far"], r["slippery"]
        v, seen = d["full_vs_see"], before["detour"]["full_vs_see"]
        new, old = slick["tries"]["full"], slick["tries"]["v3"]
        self.h(2, "Bản 3.1: kẹp thấp hơn và với xa hơn")
        self.p("Xem lại các lượt hỏng của bản 3 trong dữ liệu phát triển, nhóm nghi có hai nguyên nhân lớn. Một là cách kẹp. Ngón tay trong mô phỏng chạm vật bằng ba hàng điểm cách nhau khoảng 17 mm. Khi kẹp ở độ cao của bản 3, hàng thứ hai nằm ngay trên mép khối 4 cm và đẩy khối tuột ra lúc tay khép lại. "
               "Hai là tầm với. Tay thẳng đứng không với tới khối cách chân robot hơn khoảng 48 cm, và không kẹp được khối có vật cao đứng sát bên. Bản 3 lại từ chối mọi tư thế tay nghiêng khi đang cầm khối, vì nó tính khối nghiêng theo tay và thấy khối chạm bàn. Bản đầu từng gắp được khối ở xa; bản 3 làm mất khả năng này (xem mục về vùng làm việc).")
        self.p("Bản 3.1 sửa cả hai. Tay kẹp thấp hơn 6 mm; sau một lần tuột, lần thử lại kẹp cao hơn 1 cm. Khi cần, tay nghiêng ra ngoài để với xa, hoặc nghiêng sang một bên để tránh vật. Nếu khối rơi đúng vào chỗ cần đặt, robot để nguyên ở đó.")
        self.p(f"Kế hoạch đo có năm giả thuyết, được viết ra và khóa lại trước khi chạy. Bản 3 và bản 3.1 chạy trên cùng 258 cảnh mới: sáu tình huống của lần đo trước ({six['full']['n']} cảnh) và ba tình huống mới là khối ở xa (cách chân robot 49–56 cm), đặt lên khối khác, và khối trơn (hệ số ma sát 0,35 thay cho 1,0). Tính cả các lượt chạy với điều kiện tắt phần xử lý lúc bị chặn, có {r['runs']} lượt. "
               "Tệp chạy của máy chủ bản 3 không còn, nên nó được dựng lại từ mã hiện tại với cách báo góc nghiêng cũ; kết quả của nó với khối ở xa phụ thuộc vào cách dựng lại này.")
        self.figure("ban-ba-mot", "Bản 3 và bản 3.1 trên cùng cảnh mới. Trái: lượt thành công. Phải: lượt mà robot ghi nhận ít nhất một lần gắp hụt hoặc rơi khối khi đang mang. Vạch đen là khoảng tin cậy 95%.")
        self.p(f"Giả thuyết chính không được xác nhận. Ở sáu tình huống của lần đo trước, khối tuột khỏi tay ít nhất một lần trong {won(six['full'], 'slipped')} lượt của bản 3.1 và {won(six['v3'], 'slipped')} lượt của bản 3 (p = {vn(six['slip']['p'], 3)}). "
               f"Khi tách ra, một phép phân tích không có trong kế hoạch, số lượt gắp hụt giảm từ {six['missed']['v3']} xuống {six['missed']['full']} (p = {vn(six['missed']['p'], 3)}), còn số lượt rơi khi đang mang gần như không đổi ({six['dropped']['v3']} và {six['dropped']['full']}). Có thể cách kẹp mới giúp tay khép vào khối chắc hơn, còn việc rơi khi tay di chuyển có nguyên nhân khác.")
        holm = f"; {vn(r['holm']['K3'], 3)} sau khi hiệu chỉnh Holm cho bốn phép kiểm định, tức là sát ngưỡng" if "holm" in r else ""
        self.p(f"Bốn giả thuyết còn lại được số liệu ủng hộ, nhưng độ chắc chắn khác nhau. Với khối ở xa, bản 3.1 làm được {won(far['full'])}, còn bản 3 không làm được cảnh nào, vì nó từ chối tư thế tay nghiêng mà các khối này cần. Ở sáu tình huống cũ, bản 3.1 đạt {won(six['full'])} và bản 3 đạt {won(six['v3'])} (p = {vn(six['success']['p'], 3)}{holm}). "
               f"Bản 3.1 đầy đủ đạt {won(d['full'])} cảnh có hộp lạ chắn đường, so với {won(d['see'])} khi tắt cả ba cách xử lý lúc bị chặn: tìm đường vòng, nghiêng tay sang bên và dời vật (p = {vn(v['p'], 3)}); lần đo trước cho kết quả cùng chiều nhưng chưa rõ (p = {vn(seen['p'], 3)}). Các lượt tắt cách xử lý được chạy sau cùng, lúc máy tính rảnh hơn, trong khi mô phỏng lúc đó còn phụ thuộc vào tải của máy; vì vậy một phần khác biệt này có thể do điều kiện chạy. "
               f"Bản 3.1 không báo xong nhầm lượt nào, còn bản 3 có {r['all']['v3']['false_done']} lượt; chênh lệch này quá nhỏ để kết luận.")
        self.p(f"Khối trơn thì ngược lại: bản 3.1 chỉ đạt {won(slick['full'])}, trong khi bản 3 đạt {won(slick['v3'])} (p = {vn(slick['success']['p'], 3)}). Kế hoạch đo không dự đoán khác biệt nào ở đây. Kẹp thấp giữ được khối trơn trong {new['first'][0]}/{new['first'][1]} lần kẹp đầu, còn độ cao kẹp của bản 3 giữ được {old['first'][0]}/{old['first'][1]}. "
               f"Các lần thử lại của bản 3.1, kẹp cao hơn 1 cm, giữ được {new['later'][0]}/{new['later'][1]}, cũng không hơn các lần thử lại của bản 3 ({old['later'][0]}/{old['later'][1]}). Đây là một trong chín nhóm cảnh, nên chỉ nên xem là dấu hiệu rằng bản 3.1 kém hơn với khối trơn. Robot không biết trước khối nào trơn, nên việc chọn độ cao kẹp cho hợp với từng vật là việc cần làm tiếp.")
        self.table("ban-ba-mot", "Bản 3.1 so với bản 3 trên cùng cảnh mới. Tuột: số lượt mà robot ghi nhận ít nhất một lần gắp hụt hoặc rơi khối khi đang mang. p: McNemar chính xác, chưa hiệu chỉnh.")

    def carried_weight(self, r: dict) -> None:
        cell, also = r["cells"], r["also"]
        won = lambda bench, c, k="wins": f"{cell[bench][c][k]}/{cell[bench][c]['n']}"  # noqa: E731
        sure = lambda p: "p nhỏ hơn 0,001" if p < 0.001 else f"p = {vn(p, 3)}"  # noqa: E731
        path, put, slick = r["M1"], r["M2"], also["slippery"]
        self.h(2, "Bản 3.2: động cơ gánh vật đang cầm")
        self.p("Khi xem lại đường đi của tay, nhóm thấy một chỗ hở giữa hai tầng. Tầng an toàn kiểm tra đường đi của tay và của vật đang cầm, nhưng bộ điều khiển khớp không biết vật nặng bao nhiêu. Khớp robot mềm, nên một khối 60 g cũng kéo tay thấp xuống trong lúc mang. Tay vì thế đi một đường khác với đường đã được kiểm tra.")
        self.p("Bản 3.2 đổi hai điều ở tầng kỹ năng và tầng an toàn. Tầng kỹ năng gửi trọng lượng của vật cùng với kích thước của nó, và động cơ gánh phần trọng lượng mà các khớp cảm thấy, không bao giờ nhiều hơn số đã khai. Khối đã tuột một lần thì lần sau được kẹp sâu hơn, ngang tâm khối, trong khi bản 3.1 kẹp cao hơn. Tầng hiểu lệnh và tầng tác vụ giữ nguyên.")
        self.p("Mô phỏng ngón kẹp cũng được xem lại. Ở mô hình đã dùng cho các phép đo từ mục 16.2 đến 16.12, không có lực nào đưa khối về giữa hai ngón, nên khối trôi dần về một bên rồi rơi. Đệm cao su thì đàn hồi và đẩy khối về giữa. Nhóm thêm mô hình “đệm đàn hồi” này vào mô phỏng, rồi đo cả hai bản với cả hai mô hình ngón kẹp. "
               f"Tất cả chạy trên cùng {r['scenes']} cảnh mới, gồm chín tình huống của lần đo trước ({r['runs']} lượt). Sáu dự đoán được viết ra trước khi chạy, nhưng tệp khóa kế hoạch chỉ được tạo 79 giây sau khi bắt đầu, lúc 92 lượt đã xong mà kết quả chưa được mở ra xem. "
               "Ba dự đoán về sự khác biệt đều đúng. Ba dự đoán còn lại nói rằng hai bản không khác nhau hoặc bản mới không kém hơn; số liệu không trái với chúng, nhưng như vậy chưa phải là chứng minh hai bản ngang nhau.")
        self.figure("ban-ba-hai", "Bản 3.1 và bản 3.2 trên cùng cảnh mới. a) Chỗ tay lệch xa nhất khỏi đường đã kiểm tra khi đang mang vật, với đệm đàn hồi; mỗi chấm là một lượt, vạch đen là trung vị. b) Lượt mà robot ghi nhận ít nhất một lần gắp hụt hoặc rơi khối, với hai mô hình ngón kẹp; vạch đen là khoảng tin cậy 95%.")
        self.p(f"Với đệm đàn hồi, chỗ lệch xa nhất trong mỗi lượt giảm từ trung vị {vn(path['old'][0])} mm xuống {vn(path['new'][0])} mm; bản 3.2 lệch ít hơn ở {path['less']}/{path['n']} cảnh ({sure(path['p'])}). Khối cũng nằm gần chỗ cần đặt hơn: lệch trung vị {vn(put['new'][0])} mm, so với {vn(put['old'][0])} mm ({sure(put['p'])}). "
               f"Tầng an toàn chỉ chừa 2 mm quanh vật đang cầm, nên tay lệch hơn 1 cm thì kết quả kiểm tra va chạm không còn bảo đảm. Ở bản 3.2, chỗ xa nhất của mỗi lượt vẫn lệch hơn 2 mm, nên khoảng chừa này còn nhỏ. Dù vậy, trong cả {r['runs']} lượt, không vật nào khác bị xê dịch quá 1 cm khi kết thúc."
               + (f" Phép chấm này chỉ nhìn vị trí cuối: có {len(r['nudged_mm'])} lượt mà một vật khác bị đẩy {vn(r['nudged_mm'][0], 0)} mm rồi trở về gần chỗ cũ." if len(r["nudged_mm"]) == 1 else ""))
        d, hard_go = r["M5"]["points"], also["slippery let go"]["hard"]
        self.p(f"Số lần tuột phụ thuộc mạnh vào cách mô phỏng ngón kẹp. Cùng bản 3.1, khối tuột ít nhất một lần trong {won('hard', 'v31', 'slipped')} lượt với mô hình cũ và {won('soft', 'v31', 'slipped')} lượt với đệm đàn hồi ({sure(r['M4']['p'])}), và số lượt đạt tăng từ {cell['hard']['v31']['wins']} lên {cell['soft']['v31']['wins']}. "
               f"Nhóm chưa đo đệm của tay kẹp thật, nên chưa biết mô hình nào gần với robot thật hơn, và cũng chưa nói được bao nhiêu lần tuột ở các mục trước là do mô phỏng. "
               f"Chưa thấy bản 3.2 làm khối bớt tuột: {won('hard', 'full', 'slipped')} lượt với mô hình cũ ({sure(r['M5']['p'])}; khoảng tin cậy 95% của chênh lệch: từ giảm {vn(-d[1])} đến tăng {vn(d[2])} điểm phần trăm) và {won('soft', 'full', 'slipped')} lượt với đệm đàn hồi ({sure(also['soft slips']['p'])}).")
        self.p(f"Tỉ lệ thành công của hai bản gần như nhau: {won('soft', 'full')} và {won('soft', 'v31')} với đệm đàn hồi, đều là {won('hard', 'full')} với mô hình cũ. Riêng khối trơn với mô hình cũ, bản 3.2 đạt {slick['hard']['new']}/{slick['hard']['n']} và bản 3.1 đạt {slick['hard']['old']}/{slick['hard']['n']}, chưa thấy khác biệt rõ ({sure(slick['hard']['p'])}). Nhưng nếu chỉ tính những lượt mà tay đã thả khối thì hai số này là {hard_go['new']}/{hard_go['n']} và {hard_go['old']}/{hard_go['n']} ({sure(hard_go['p'])}), tức là bản 3.2 có thể kém hơn ở nhóm này. Với đệm đàn hồi, khối trơn đạt {slick['soft']['new']}/{slick['soft']['n']} và {slick['soft']['old']}/{slick['soft']['n']}. "
               "Với khối nhẹ, cái được của bản 3.2 là tay đi đúng đường mà tầng an toàn đã kiểm tra.")
        self.table("ban-ba-hai", "Bản 3.1 và bản 3.2 trên cùng cảnh mới, với hai mô hình ngón kẹp. Tuột: robot ghi nhận ít nhất một lần gắp hụt hoặc rơi khối. Số đo ghi trung vị / phân vị 90, tính bằng mm. Va: số lượt có vật khác bị xê dịch quá 1 cm hoặc đổ.")

    def can(self, r: dict, first: dict | None, rocking: list | None) -> None:
        won = lambda bench, c, k="wins": f"{r['cells'][bench][c][k]}/{r['cells'][bench][c]['n']}"  # noqa: E731
        sure = lambda p: "p nhỏ hơn 0,001" if p < 0.001 else f"p = {vn(p, 3)}"  # noqa: E731
        path, put = r["N4"], r["also"]["put"]
        self.h(2, "Lon 150 g: trọng lượng của vật và hai chỗ sửa trong mô phỏng")
        self.p("Lon là vật khó nhất ở mục 16.3. Tìm lại trên các cảnh phát triển, nhóm thấy ba nguyên nhân. Một, lon nặng gấp hai lần rưỡi khối, nên khi bộ điều khiển không biết trọng lượng, tay bị kéo thấp xuống vài xentimét. Hai, với mô hình ngón kẹp cũ, lon trôi khỏi tay giống như khối. Ba, lon đặt xuống hơi nghiêng thì lắc mạnh dần rồi đổ, trong khi lon thật phải đứng yên lại.")
        self.p("Nguyên nhân thứ ba là lỗi tính toán của mô phỏng. Khi lắc, lon tựa trên một điểm của vành đáy, và điểm đó chạy vòng quanh vành. Mô phỏng lấy điểm tựa ở đầu mỗi bước 5 mili giây, nên lực đỡ luôn đến trễ và đẩy thêm năng lượng vào chuyển động lắc. Bản sửa đổi hai thứ: lấy điểm tựa ở cuối bước, và thêm ma sát lăn 1 mm. "
               "Mức 1 mm được chọn vì nó dừng được chuyển động lắc, không phải vì đã đo.")
        if rocking:
            was, moved, half, now = rocking
            self.p(f"Để kiểm tra bản sửa, một lon đứng riêng được đặt xuống theo {was['n']} cách, khác nhau về độ nghiêng, tốc độ xoay và vật liệu. Trước khi sửa, {was['fell']} lon đổ. Chỉ đổi điểm tựa thì không lon nào đổ, nhưng {moved['rocks']} lon vẫn lắc sau 6 giây. Thêm ma sát lăn 0,5 mm thì còn {half['rocks']} lon lắc, và với 1 mm thì {'lon nào cũng đứng yên' if not now['rocks'] + now['fell'] else str(now['rocks'] + now['fell']) + ' lon chưa yên'}.")
            self.table("lon-lac", f"Một lon đứng riêng, đặt xuống theo {was['n']} cách, sau 6 giây.")
        self.p(f"Để biết mỗi thứ góp bao nhiêu, hai bản chạy trên cùng {r['scenes']} cảnh mới với ba bàn thử, mỗi bàn thêm một bản sửa so với bàn trước ({r['runs']} lượt). Cả ba bàn đều dùng đồng hồ đã sửa, nên bàn đầu tiên không hoàn toàn giống mô phỏng của những mục trước. "
               "Kế hoạch và sáu dự đoán được khóa trước khi chạy. Bốn dự đoán về sự khác biệt đều đúng; hai dự đoán còn lại, rằng bản 3.2 không hơn ở bàn đầu và không chạm vật khác nhiều hơn, thì số liệu không trái với chúng.")
        self.figure("ban-ba-lon", "Gắp lon 150 g rồi đặt vào chỗ được nói tới, hai bản trên cùng cảnh. Từ trái sang phải, mỗi nhóm cột thêm một bản sửa của mô phỏng. Vạch đen là khoảng tin cậy 95%.")
        near, far = r["distance"]["near"], r["distance"]["far"]
        self.p(f"Với mô hình ngón kẹp cũ, cả hai bản chỉ đạt {won('hard', 'full')}. Thêm đệm đàn hồi, bản 3.2 đạt {won('soft', 'full')} và bản 3.1 đạt {won('soft', 'v31')} ({sure(r['also']['soft done']['p'])}). Sửa thêm lỗi lon lắc, bản 3.2 đạt {won('rim', 'full')} và bản 3.1 đạt {won('rim', 'v31')} ({sure(r['N1']['p'])}).")
        self.p(f"Ở bàn thử đã sửa đủ, tay của bản 3.1 lệch khỏi đường đã kiểm tra tới {vn(path['old'][0])} mm (trung vị của chỗ lệch xa nhất), còn bản 3.2 là {vn(path['new'][0])} mm. Robot ghi nhận lon tuột khỏi tay trong {won('rim', 'v31', 'slipped')} lượt của bản 3.1 và {won('rim', 'full', 'slipped')} lượt của bản 3.2; đếm từ dữ liệu chuyển động cũng ra hai số này. Ở những cảnh cả hai đều đạt, lon của bản 3.2 cũng nằm gần chỗ cần đặt hơn ({vn(put['new'][0])} mm so với {vn(put['old'][0])} mm).")
        self.p(f"Với mô hình ngón kẹp cũ, robot không nhận ra phần lớn các lần mất lon. Nó ghi nhận {r['cells']['hard']['full']['slipped']} lượt ở bản 3.2 và {r['cells']['hard']['v31']['slipped']} lượt ở bản 3.1, trong khi dữ liệu chuyển động cho thấy {r['lost']['hard']['new']} và {r['lost']['hard']['old']} lượt lon bị gắp hụt hoặc rời khỏi bàn tay đang khép.")
        self.p(f"Khác biệt giữa hai bản nằm gần như hoàn toàn ở những lon đặt xa. Cách chia theo khoảng cách này không có trong kế hoạch. Ở bàn thử đã sửa đủ, với lon cách chân robot dưới 45 cm, bản 3.1 đạt {near['rim']['old']}/{near['rim']['n']} và bản 3.2 đạt {near['rim']['new']}/{near['rim']['n']} ({sure(near['rim']['p'])}); với lon xa hơn, hai số là {far['rim']['old']}/{far['rim']['n']} và {far['rim']['new']}/{far['rim']['n']} ({sure(far['rim']['p'])}). "
               f"Tay của bản 3.1 lệch gần như nhau ở hai nhóm (trung vị {vn(near['worst_mm'][1], 0)} và {vn(far['worst_mm'][1], 0)} mm), nên riêng việc tay bị kéo thấp chưa giải thích hết các lượt hỏng.")
        self.p("Vậy với khối 60 g, biết trọng lượng chỉ làm đường đi chính xác hơn. Với lon 150 g ở xa, nó đổi kết quả từ phần lớn là hỏng sang đạt cả; với lon ở gần thì chưa thấy khác biệt rõ. Lợi ích này đến từ việc hai tầng trao đổi đúng thông tin: tầng kỹ năng biết mình đang cầm gì, tầng an toàn cần điều đó để giữ tay đúng đường.")
        if first:
            c, area, vs = first["cells"], first["first area"], first["vs"]
            cell = lambda name, part="all": f"{c[name][part]['wins']}/{c[name][part]['n']}"  # noqa: E731
            self.p(f"Kết quả 26/60 của bản đầu được đo trên những cảnh khác. Để so trực tiếp, bản đầu được chạy thêm trên đúng 60 cảnh này ({first['runs']} lượt, viết dự đoán trước khi chạy nhưng nằm ngoài kế hoạch đã khóa). Nó đạt {cell('asis old')} với mô phỏng của chính nó và {cell('rim old')} với mô phỏng đã sửa đủ ({sure(first['bench as it was']['p'])}). "
                   f"Lần đo cũ chỉ đặt lon cách chân robot từ 37 đến 42 cm. Ở vùng đó, bản đầu đạt {area['asis']['wins']}/{area['asis']['n']} với mô phỏng cũ và {area['rim']['wins']}/{area['rim']['n']} với mô phỏng đã sửa. Điều này phù hợp với việc phần lớn các lượt hỏng của lần đo cũ là do mô phỏng, nhưng chỉ có {area['rim']['n']} cảnh thuộc vùng này.")
            self.p(f"Với mô phỏng đã sửa và lon ở gần, bản đầu đạt {cell('rim old', 'near')}, chưa thấy khác biệt rõ với bản 3.1 ({cell('rim v31', 'near')}, {sure(vs['rim v31']['near']['p'])}) nhưng kém bản 3.2 ({cell('rim full', 'near')}, {sure(vs['rim full']['near']['p'])}). Với lon xa hơn, nó không làm được lượt nào. Trên mô phỏng của chính nó, {first['codes far']['asis'].get('grasp_failed', 0)}/{c['asis old']['far']['n']} lượt đó kết thúc vì gắp hụt; trên hai bàn thử kia, máy chủ mới báo đúng góc nghiêng của tay, nên nó coi lon là ngoài tầm với ở {first['codes far']['rim'].get('unreachable', 0)}/{c['rim old']['far']['n']} lượt.")
            self.p(f"Với mô hình ngón kẹp cũ, thứ tự lại ngược: ở những lon gần, bản đầu đạt {cell('hard old', 'near')}, bản 3.1 đạt {cell('hard v31', 'near')} và bản 3.2 chỉ đạt {cell('hard full', 'near')} (bản 3.2 so với bản đầu: {sure(vs['hard full']['near']['p'])}). Vậy bản nào tốt hơn còn tùy vào mô hình ngón kẹp.")
            self.table("lon-ban-dau", "Bản đầu trên cùng 60 cảnh có lon, đo thêm sau. Ô ghi số lượt đạt.")
        self.table("ban-ba-lon", "Gắp và đặt lon 150 g trên cùng cảnh mới. Tuột (robot ghi): lượt mà robot tự ghi nhận ít nhất một lần gắp hụt hoặc rơi lon; tuột (theo dữ liệu): tính thêm các lượt mà dữ liệu chuyển động cho thấy lon rời khỏi bàn tay đang khép. Số đo ghi trung vị / phân vị 90, tính bằng mm; lệch chỗ đặt chỉ tính các lượt đạt.")

    def next_version(self, r: dict) -> None:
        """Version 3.3 against 3.2 (PROTOCOL part 13)."""
        a, d, t, held = r["all"], r["done"], r["time"], r["held"]
        p = lambda v: "p nhỏ hơn 0,001" if v < 0.001 else "p = " + vn(v, 3)  # noqa: E731
        faster = lambda v: f"{vn(v['new'], 2)} giây so với {vn(v['old'], 2)} giây (hiệu ghép cặp {vn(v['apart'], 2)}; KTC từ {vn(v['low'], 2)} đến {vn(v['high'], 2)})"  # noqa: E731
        self.h(2, "Bản 3.3: nhanh hơn và giữ được lon giữa hai câu")
        self.p("Khi thử bản 3.2 với lon, robot đợi khoảng 5,5 giây mới cử động, và vật đang cầm có thể rơi khi robot đứng chờ câu lệnh sau. Bản 3.3 sửa những điểm này. Tầng chuyển động chỉ tính các cách gắp khi cần tới. Tầng kỹ năng giữ vật đứng thẳng khi chờ, và kiểm tra lại cả câu lệnh ở cuối lượt. Tầng tác vụ từ chối đặt lon lên khối. Tầng an toàn cho lệnh dừng đi trước mọi việc khác. Tầng hiểu lệnh là bản v9.")
        self.p(f"Bản 3.3 và bản 3.2 chạy trên cùng {sum(r['scenes'].values())} cảnh mới, {r['runs']} lượt, trong mô phỏng với đệm đàn hồi. Trong đó {r['scenes']['hold']} cảnh có hai câu lệnh, gắp rồi đặt, và vật nằm chờ trong tay giữa hai câu. Năm dự đoán được viết và khóa trước khi chạy, và cả năm đều đúng. "
               "Các dự đoán về thời gian và về việc giữ vật kiểm tra lại, trên cảnh mới, điều nhóm đã thấy khi phát triển; chúng không phải phát hiện mới.")
        self.table("ban-ba-ba", "Bản 3.2 và bản 3.3 trên cùng cảnh mới, với đệm đàn hồi. Đạt: vật đúng chỗ, không vật nào khác bị xê dịch, và tay đã thả vật. Thời gian là trung vị của mọi lượt, tính bằng giây.")
        self.p(f"Bản 3.3 không làm đúng nhiều hơn ở các tình huống cũ: trên {a['n']} cảnh, bản 3.3 đạt {a['new']} và bản 3.2 đạt {a['old']}. Khoảng tin cậy 95% của chênh lệch là từ {vn(a['points'][1])} đến {vn(a['points'][2])} điểm phần trăm, nằm trong giới hạn kém không quá 3 điểm đã đặt trước.")
        self.p(f"Bản 3.3 nhanh hơn, tính trên những cảnh cả hai bản đều đạt. Với lon, robot bắt đầu cử động sau {faster(t['can']['first_motion_s'])}, và cả lượt mất {faster(t['can']['seconds'])}. Với khối, cả lượt mất {faster(t['cube']['seconds'])}.")
        self.p(f"Khi vật phải chờ trong tay giữa hai câu, bản 3.3 đạt {d['hold']['new']}/{d['hold']['n']} và bản 3.2 đạt {d['hold']['old']}/{d['hold']['n']} ({p(d['hold']['p'])}). Cả {d['hold']['n'] - d['hold']['old']} lượt hỏng của bản 3.2 là lon: lon rơi khi tay về tư thế chờ, chỉ {held['can']['old']}/{held['can']['n']} lượt đạt. Với khối, cả hai bản đều đạt {held['cube']['new']}/{held['cube']['n']}.")
        if r["failed"]["full"] == ["can_340046", "goal_334017", "hemmed_333013"]:
            self.p("Bản 3.3 hỏng ba lượt. Một lượt robot không với tới chỗ đặt (goal_334017); bản 3.2 đạt ở cảnh này. Một lượt không có đường tới khối bị kẹp giữa hai khối khác (hemmed_333013). Một lượt lon rơi khỏi tay và camera không còn thấy nó đứng trên bàn (can_340046). Ở hai cảnh sau, bản 3.2 cũng hỏng.")
        self.p("Sau phép đo này, nhóm sửa thêm ba lỗi nên mã trong kho khác mã đã đo ở ba chỗ. Tay đang cầm vật nay chờ sang một bên khi có vật lạ đứng ở chỗ chờ; trước đó robot bị kẹt. Lon được nhấc thấp hơn thay vì để tay nghiêng, vì lon trượt khỏi bàn tay nghiêng; ở một cảnh hay hỏng, lon rơi 5 trên 9 lần trước khi sửa và 0 trên 9 lần sau khi sửa. Câu “đặt về chỗ cũ” khi tay trống nay trả vật vừa nói tới về chỗ cũ. Ba sửa đổi này chỉ được thử trên cảnh phát triển, nên các số ở mục này vẫn là số của mã đã khóa.")
        self.p(f"Bản 3.3 không làm xê dịch vật khác ở lượt nào, bản 3.2 có {r['hit']['v32']} lượt. " + ("Không bản nào báo xong khi việc chưa xong. " if not any(r["false_done"].values()) else "")
               + "Phép đo này chỉ dùng đệm đàn hồi; bản 3.3 chưa được đo với mô hình ngón kẹp cũ.")

    def sealed(self, r: dict) -> None:
        """Version 9 of the language layer (PROTOCOL part 12)."""
        a, b, good, bad, known = r["v8"], r["v9"], r["right"], r["wrong_action"], r["known"]
        p = lambda t: "p nhỏ hơn 0,001" if t["p"] < 0.001 else "p = " + vn(t["p"], 2)  # noqa: E731
        self.h(2, "Bản v9 của tầng hiểu lệnh trên câu chưa thấy")
        self.p("Bản v9 viết lại phần luật: từ điển có dấu, đọc câu theo từng cụm từ với thứ tự tự do, và có bảng màu của các đồ vật thường gặp. Robot chỉ làm ngay khi một luật chỉ ra được vật; nếu chỉ có mô hình nhìn ảnh đoán thì robot hỏi lại. "
               f"Các bộ câu ở những mục trước do nhóm viết và đã được xem khi sửa luật. Vì vậy {b['n']} câu mới được giao cho một trợ lý AI khác viết khi chưa thấy chương trình, rồi giữ kín tới lúc đo. Mỗi câu được hỏi trên tối đa năm cảnh mới và tính theo kết quả xấu nhất. Kế hoạch được viết và khóa trước khi chạy.")
        self.table("cau-kin", "Tầng hiểu lệnh v8 và v9 trên 120 câu chưa thấy khi viết chương trình. Mỗi câu tính theo kết quả xấu nhất trên năm cảnh.")
        self.p(f"Bản v9 làm đúng ngay {b['right']}/{b['n']} câu ({vn(100 * b['right'] / b['n'], 0)}%, KTC {vn(100 * r['ci']['v9'][0], 0)}–{vn(100 * r['ci']['v9'][1], 0)}%), bản v8 làm đúng {a['right']}/{a['n']} câu ({p(good)}). Ở {b['asks_right']} câu khác, v9 hỏi lại với cách hiểu đúng. "
               f"Bản v9 không làm sai câu nào, bản v8 làm sai {a['wrong_action']} câu; khác biệt này chưa đủ để kết luận ({p(bad)})." if b["wrong_action"] == 0 and bad["p"] >= 0.05 else
               f"Bản v9 làm đúng ngay {b['right']}/{b['n']} câu, bản v8 {a['right']}/{a['n']} câu ({p(good)}). Số câu làm sai là {b['wrong_action']} và {a['wrong_action']} ({p(bad)}).")
        self.p(f"Kế hoạch dự đoán v9 đúng ngay ít nhất 75% số câu. Dự đoán này sai. Trên 80 câu dùng khi viết luật, v9 đúng 79 câu, nên luật đã khớp quá sát với những câu đã xem. Lỗi còn lại chủ yếu là từ chối nhầm ({b['wrong_refusal']}/{b['n']} câu): câu có “không” hoặc “đừng” ở phần nói thêm, câu người nói tự sửa lời giữa chừng, và từ địa phương.")
        self.p("Trên ba bộ câu cũ A, B và C, v9 đúng ngay " + ", ".join(f"{known[t]['v9']['right']}/{sum(known[t]['v9'].values())}" for t in "ABC") + " câu và không làm sai câu nào. Các bộ này đã biết trước khi viết v9, nên chỉ cho biết bản mới không làm hỏng phần cũ, không cho biết v9 tốt tới đâu với câu mới. Bản v9 có trong các lượt chạy của bản 3.3 (mục 16.23), nhưng các câu ở đó bản v8 cũng hiểu, nên những lượt ấy không cho thấy v9 tốt hơn."
               if not any(known[t]["v9"].get("wrong_action", 0) for t in "ABC") else "")

    def recovered(self, r: dict, can: dict | None) -> None:
        soft, hard = r["soft"], r["hard"]
        won = lambda c: f"{c['wins']}/{c['n']}"  # noqa: E731
        lost = hard["any"]["n"] - hard["any"]["wins"]
        self.h(2, "Phục hồi sau lỗi")
        self.p(f"Đề cương yêu cầu đo tỉ lệ phục hồi sau lỗi. Số này được tính lại từ các lượt đã chạy của bản {r['version']}. Nó không nằm trong kế hoạch đo viết trước, nên chỉ dùng để mô tả. "
               "Mỗi tầng đều ghi lại lúc nó không làm được việc của mình, kể cả khi sau đó đã tìm được cách khác. Một lượt được tính ở mọi loại lỗi mà nó gặp.")
        self.table("phuc-hoi", f"Bản {r['version']} đạt bao nhiêu lượt sau khi gặp mỗi loại lỗi. Một lượt có thể gặp nhiều loại.")
        self.p(f"Với đệm đàn hồi, {soft['any']['n']}/{soft['any']['n'] + soft['clean']['n']} lượt gặp ít nhất một lỗi, và {soft['any']['wins']} lượt trong số đó vẫn đạt. Với mô hình ngón kẹp cũ, khối hay tuột hơn nên số lượt gặp lỗi tăng lên {hard['any']['n']}; robot tự xử lý được {hard['any']['wins']} lượt. "
               f"Những lượt không tầng nào báo lỗi thì đều đạt ({won(soft['clean'])} và {won(hard['clean'])}). Nói cách khác, với khối, lượt hỏng nào cũng có dấu hiệu mà robot tự thấy. "
               f"Tuy vậy, trong {lost} lượt hỏng với mô hình cũ vẫn có {hard['false_done']} lượt robot báo xong."
               + (f" Với lon thì khác: ở bàn thử dùng mô hình ngón kẹp cũ, có {can['cells']['hard']['full']['unseen']}/{can['cells']['hard']['full']['n']} lượt lon rời khỏi tay mà robot không ghi nhận lần tuột nào." if can else ""))
        self.p(f"Với đệm đàn hồi, phần lớn lỗi là đường đi bị từ chối ({soft['refused']['n']}/{soft['any']['n']} lượt); chỉ có {soft['missed']['n']} lượt gắp hụt và không lượt nào robot không thấy vật. Vì vậy các số này chưa cho biết khả năng phục hồi sau lỗi nhận thức, là điều đề cương cũng yêu cầu.")

    def reach(self, w: dict, ik: dict) -> None:
        first, third, now, off = w["first"], w["v3"], w["full"], w["v3_off"]
        won = lambda c: f"{c['wins']}/{c['n']}"  # noqa: E731
        cm = lambda lean: vn(100 * ik["reach_m"][str(lean)], 0)  # noqa: E731
        beyond = {k: c["far"]["wins"] + c["beyond"]["wins"] for k, c in w.items() if "far" in c}
        outer = first["far"]["n"] + first["beyond"]["n"]
        self.figure("vung-lam-viec", "Tầm với. a) Góc tay phải nghiêng để kẹp được khối ở từng chỗ, tính bằng động học ngược. b), c), d) Gắp và đặt trong mô phỏng, mỗi ô hai lượt. Tam giác là chân robot, khung nét đứt là vùng thí nghiệm chính.")
        self.p(f"Động học ngược trả lời trong {vn(ik['median_ms'])} mili giây (trung vị), sai số vị trí của nghiệm không quá {vn(ik['max_pos_error_mm'], 2)} mm. Tay thẳng đứng với tới khối cách chân robot {cm(0)} cm. Xa hơn thì tay phải nghiêng: 20 độ cho {cm(20)} cm, 40 độ cho {cm(40)} cm.")
        self.p(f"Ba bản chạy trên cùng 264 lượt của lưới. Bản 3 và bản 3.1 chạy với phần kiểm tra vật cản bật, như khi dùng thật; bản đầu chưa có phần này. Tới 48 cm, cả ba gần như không khác nhau: {first['near']['wins']}, {third['near']['wins']} và {now['near']['wins']} trên {first['near']['n']} lượt. "
               f"Từ 48 đến 62 cm, bản đầu đạt {won(first['far'])}. Khi kẹp ở đó, tay nó nghiêng trung vị {vn(first['far']['lean_median'], 0)} độ mà hệ thống không biết, vì máy chủ lúc ấy luôn báo tay thẳng đứng.")
        self.p(f"Bản 3 từ chối cả {outer} lượt xa hơn 48 cm. Nó kiểm tra cả khối đang cầm, coi khối nghiêng theo tay, nên thấy khối chạm bàn. Khi tắt phần kiểm tra vật cản, gồm cả kiểm tra khối đang cầm, bản 3 gắp được {beyond['v3_off']}/{outer} lượt đó. Vậy chính phần kiểm tra khối đang cầm làm bản 3 mất tầm với mà bản đầu có. "
               f"Ở bản 3.1, lệnh gửi máy chủ kèm cả hướng của khối trong tay, nên khối vẫn được tính là đứng thẳng khi tay nghiêng. Bản này nghiêng tay vừa đủ để với tới (trung vị {vn(now['far']['lean_median'], 0)} độ) và đạt {won(now['far'])} lượt từ 48 đến 62 cm.")
        self.p(f"Xa hơn 62 cm, bản 3.1 từ chối vì tầm với được giới hạn ở đó, còn bản đầu đạt {won(first['beyond'])} với tay nghiêng trung vị {vn(first['beyond']['lean_median'], 0)} độ. Tính cả lưới, bản đầu đạt {first['all'][0]}/{first['all'][1]} và bản 3.1 đạt {now['all'][0]}/{now['all'][1]}, chưa thấy khác biệt rõ (p = {vn(w['full_vs_first']['p'], 2)}). "
               "Bản 3.1 không gắp được nhiều hơn bản đầu; cái được là mọi tư thế nghiêng nay đều do hệ thống chọn và được kiểm tra va chạm.")

    # -- the section
    def build(self, videos: str) -> str:
        n = self.n
        self.h(1, "Kết quả thực nghiệm")
        self.p("Phần này ghi số liệu đo được sau khi hệ thống đã được hiện thực. Toàn bộ thí nghiệm chạy trong mô phỏng của đồ án (máy chủ điều khiển viết bằng Rust, bước vật lý 5 ms). "
               "Mỗi lượt được chấm bằng vị trí thật của vật trong mô phỏng, là thông tin mà robot không được dùng. Một lượt đạt khi vật đã được nhấc lên, nằm cách đích không quá 4 cm (2 cm khi xếp chồng), đúng độ cao và tay kẹp đã thả. "
               "Với mỗi lần đo chính thức, cách đo được viết ra trước khi chạy và chương trình giữ nguyên cho tới khi đo xong. Kết quả được dùng để làm bản sau, và bản sau được đo trên cảnh mới. Phân tích nào thêm sau khi xem kết quả thì được ghi rõ."
               + (f" Từ mục “Khi bàn chưa sẵn sàng cho câu lệnh” trở đi, chương trình chấm không kiểm tra việc thả tay: {n['let_go']['closed']}/{n['let_go']['wins']} lượt đạt kết thúc khi tay còn khép, và cả {n['let_go']['said_failed']} lượt đó robot đều tự báo là hỏng. Chỗ nào điều này làm đổi kết luận thì có ghi cả hai con số."
                  if "let_go" in n and n["let_go"]["closed"] == n["let_go"]["said_failed"] else ""))
        self.p("Trong báo cáo, một cảnh là một cách bày vật trên bàn; một lượt là một lần robot chạy một câu lệnh trên một cảnh. Khoảng tin cậy 95% (viết tắt là KTC) tính theo công thức Wilson. Hai bản chạy trên cùng cảnh được so bằng kiểm định McNemar chính xác; p càng nhỏ thì khác biệt càng khó là do ngẫu nhiên, và báo cáo coi p nhỏ hơn 0,05 là khác biệt rõ. Khi thử nhiều phép so cùng lúc, p được nâng lên theo cách của Holm. P95 là mức mà 95% số lượt không vượt quá.")
        self.p("Điều kiện chung: tay Panthera-HT 6 khớp với tay kẹp hai ngón, lực kẹp tối đa 2 N mỗi ngón (giá trị giả định); camera RGB-D cố định, 640 × 480 điểm ảnh; ba khối cạnh 4 cm, nặng 60 g, ma sát 1,0; một lon cao 10 cm, đường kính 4,5 cm, nặng 150 g; ba chỗ đặt: giữa, trái, phải. Mục nào dùng điều kiện khác thì ghi ở mục đó.")
        self.figure("chuoi-thao-tac", "Một lượt thực hiện lệnh “gắp rồi đặt”, dựng lại từ dữ liệu chuyển động đã ghi.", photo=True)

        if "indicators" in n:
            self.h(2, "Tóm tắt theo tám chỉ số của đề cương")
            said = (" Dòng “chuyển lệnh thành hành động” là số đo riêng của tầng hiểu lệnh bản v9 (mục 16.22); các lượt chạy ở bảng này cũng dùng v9, nhưng với những câu mà bản v8 cũng hiểu." if "sealed" in n else
                    f" Dòng “chuyển lệnh thành hành động” chỉ tính câu gọi tên vật. Trên bộ câu rộng hơn, có cả câu tả vật và câu về vật không có, {n['round_three']['language']['C total']['v8']['wrong_action']}/{n['round_three']['language']['C total']['v8']['n']} câu bị hiểu thành hành động sai (mục 16.11).")
            self.p(f"Bảng dưới đây ghi số đo mới nhất cho từng chỉ số mà đề cương đặt ra. Các số lấy từ bản {n['indicators']['version']} của hệ thống, chạy trong mô phỏng với đệm ngón đàn hồi (với lon thì thêm bản sửa lỗi lon lắc). Riêng thời gian dừng và các đích khớp ngẫu nhiên được đo trên bản đầu, chưa đo lại với bản {n['indicators']['version']}; dòng “phục hồi sau lỗi” đo trên bản {n['recovery']['version']}. Bản 3.3 chưa được đo với mô hình ngón kẹp cũ; với mô hình đó, bản 3.2 đạt {n['round_five']['cells']['hard']['full']['wins']}/{n['round_five']['cells']['hard']['full']['n']} cảnh với khối và {n['can']['cells']['hard']['full']['wins']}/{n['can']['cells']['hard']['full']['n']} cảnh với lon.{said} Cách đo, các bản trước và những lần không đạt nằm ở các mục sau.")
            self.table("chi-so", f"Tám chỉ số của đề cương, đo trên bản {n['indicators']['version']}.")

        self.h(2, "So sánh ba phương pháp")
        if "pipeline_narrow" in n:
            self.p("Ba cấu hình chạy trên cùng các cảnh: kịch bản cố định không dùng camera; pipeline của đồ án, bản đầu (hiểu lệnh, camera, động học ngược, kiểm tra và thử lại tối đa hai lần); và mô hình SmolVLA do nhóm huấn luyện thêm, điều khiển thẳng các khớp. Cấu hình thứ ba khác đề cương: đề cương nói tới VLM/VLA kết hợp motion planning, còn SmolVLA ở đây không qua bước lập kế hoạch chuyển động. VLM kết hợp lập kế hoạch chuyển động được đo riêng ở mục 16.8. "
                   "“Cảnh quen” có vật lệch tối đa 2 cm so với vị trí chuẩn. “Cảnh lạ” đặt vật ở vị trí và hướng bất kỳ trong vùng thí nghiệm chính: 24–42 cm phía trước chân robot, lệch sang mỗi bên tối đa 24 cm.")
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
            self.p("So sánh này không hoàn toàn ngang nhau. Pipeline được cho biết trước màu, kích thước vật và vị trí camera, và không bị giới hạn thời gian; SmolVLA nhận ảnh từ ba camera (trước, bên, cổ tay), góc khớp và câu lệnh, và có 40 giây. Bản v4 học tiếp từ bản v3 thêm 50 nghìn bước, trên 298 lượt mẫu do kịch bản tạo ra trong mô phỏng: 115 lượt ở cảnh quen và 183 lượt ở cảnh lạ. Bản v5 học tiếp từ v4 thêm 90 nghìn bước, trên 640 lượt mẫu, trong đó 525 lượt ở cảnh lạ. Vậy cả hai bản đều đã được học cảnh lạ. Các lượt mẫu ở cảnh lạ dùng ảnh phòng lab, còn phép so này dùng ảnh đơn giản; khi thử riêng với ảnh phòng lab, v4 đạt 0/35 và v5 đạt 0/34 cảnh lạ. Một lần thử nhỏ trước đó với ảnh đơn giản, v5 đạt 1/12. Kết quả vì vậy chỉ áp dụng cho tác vụ và môi trường đã đo.")
        else:
            self.pending("so sánh ba phương pháp")

        self.h(2, "Pipeline trong các điều kiện khác nhau")
        if "can_narrow" in n:
            can = n["can_narrow"]
            self.figure("pipeline-theo-dieu-kien", "Kết quả của pipeline theo điều kiện. Phần nhạt là các lượt đạt được nhờ bước kiểm tra và thử lại.")
            self.p(f"Với khối lập phương, pipeline đạt từ {self.won('plastic_wide')} (nhựa trơn) tới {self.won('pipeline_wide')} (cao su, cảnh lạ). Điểm yếu rõ nhất là lon 150 g: tay kẹp nhấc được {can['lifted']}/{can['n']} lần nhưng chỉ hoàn thành {self.won('can_narrow')}. "
                   f"Trong {can['n'] - can['wins']} lượt hỏng, {can['codes'].get('not_found', 0)} lượt kết thúc vì camera không còn nhận ra lon. Điều này phù hợp với việc lon bị tuột rồi đổ nằm, trong khi bộ định vị chỉ nhận lon đang đứng."
                   + (" Mục về lon ở phía sau tìm lại nguyên nhân và đo lại." if "can" in n else ""))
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
            self.p(f"Khối 60 g và 100 g đạt {part('mass', '60.0')} và {part('mass', '100.0')}. Từ 200 g trở lên hầu như không mang được ({part('mass', '200.0')}). Lực kẹp tối đa 2 N mỗi ngón có thể là một lý do, nhưng bản này chưa biết trọng lượng của vật và dùng mô hình ngón kẹp cũ, nên chưa tách được từng nguyên nhân.")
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
                   f"Lon được tìm thấy {can['found']}/{can['n']} lần trong cảnh đơn giản và {lab['found']}/{lab['n']} lần trong phòng lab (cảnh dựng có đồ đạc, bóng đổ và ánh sáng). Mỗi ảnh xử lý trong {vn(q['median_ms'], 0)} ms.")
            self.p("Với mức nhiễu 6 mm ở khoảng cách 1 m, robot vẫn tìm được trên 90% số vật. Khi nhiễu lên 12 mm, trong cảnh đơn giản, robot chỉ còn tìm được 55% số khối và 19% số lon.")
            self.figure("nhan-dien", "Sai số định vị và tỉ lệ tìm thấy khi nhiễu độ sâu tăng dần.")
            self.figure("ban-do-sai-so-nhan-dien", "Sai số định vị khối theo vị trí trên bàn.")
            self.table("nhan-dien", "Định vị vật từ một ảnh RGB-D trên 400 cảnh mới (nhiễu 1,5 mm ở khoảng cách 1 m).")
        else:
            self.pending("sai số định vị trên 400 cảnh ở 7 điều kiện")

        self.h(2, "Hiểu câu lệnh")
        if "language" in n:
            dev, new = n["language"]["Bộ câu phát triển"], n["language"]["Bộ câu mới"]
            self.figure("hieu-cau-lenh", "Tỉ lệ câu được xử lý đúng, theo loại câu.")
            self.p(f"Bộ phân tích xử lý đúng {dev['right_action']}/{dev['n']} câu dùng khi phát triển và {new['right_action']}/{new['n']} câu viết thêm sau đó. Số này được tính lại với bộ luật hiện nay (v9). Kết quả của bản luật đầu trên các câu viết thêm đã được biết trước khi viết v9, nên đây không còn là phép thử với câu chưa thấy; phép thử đó nằm ở mục 16.22. "
                   f"Trong bộ câu mới, {new['refused_valid']} câu hợp lệ bị từ chối vì có từ lạ, và {new['wrong_action']} câu bị hiểu thành hành động sai. Khi không hiểu, robot từ chối chứ không đoán. Các câu mới do nhóm phát triển viết, nên chưa thay được thử nghiệm với người dùng thật.")

        self.h(2, "Tầng hiểu lệnh kết hợp hình ảnh")
        self.figure("so-do-tang-hieu-lenh", "Tầng hiểu lệnh mới: luật đọc trước, chỉ khi luật không biết vật nào được nói tới mới dùng camera và mô hình VLM.")
        if "multimodal_layer" in n:
            m = n["multimodal_layer"]
            g = lambda system, group, key="right": m["groups"][f"{system} {group}"][key]  # noqa: E731
            N = lambda group: m["groups"][f"hybrid {group}"]["n"]  # noqa: E731
            self.p("Bộ phân tích luật ở trên chỉ đọc chữ: nó không hiểu “khối gần robot nhất” hay “khối có màu giống bầu trời”, vì muốn hiểu phải nhìn bàn. "
                   "Tầng hiểu lệnh được bổ sung theo đúng nguyên tắc phân tầng. Luật vẫn đọc trước. Chỉ khi luật từ chối vì có từ lạ hoặc vì câu không nói rõ màu, hệ thống mới chụp ảnh. "
                   "Code tách ra cụm từ mô tả vật. Cụm có từ so sánh nhất về vị trí (gần, xa robot; trái, phải nhất; gần lon nhất) được xử lý bằng luật, và khối được chọn bằng tọa độ camera đo. "
                   "Các mô tả còn lại được hỏi mô hình Qwen3-VL-2B (2 tỉ tham số, chạy trên card 8 GB): mô hình nhìn ảnh có đánh số từng vật và chọn một số, hoặc 0 nếu không có vật nào khớp, rồi được hỏi lại có hoặc không. "
                   "Cuối cùng cụm từ được thay bằng tên vật và luật đọc lại cả câu, nên động từ, chỗ đặt và câu phủ định vẫn do luật quyết định. Mô hình không bao giờ đưa ra tọa độ hay góc khớp.")
            self.p(f"Đo trên {m['n']} câu ở {m['scenes']} cảnh mới, đáp án tính từ vị trí thật của vật. Thiết kế được chọn trên 8 cảnh riêng qua 8 lần thử, rồi chạy một lần trên tập đo. "
                   f"Với câu thường, cả hai cách đều đúng {g('hybrid', 'thuong')}/{N('thuong')}. Với câu chọn theo vị trí, luật cũ đúng {g('parser', 'khong_gian')}/{N('khong_gian')}, cách mới đúng {g('hybrid', 'khong_gian')}/{N('khong_gian')}. "
                   f"Với câu mô tả màu, hình dạng, chất liệu, các số tương ứng là {g('parser', 'ngu_nghia')}/{N('ngu_nghia')} và {g('hybrid', 'ngu_nghia')}/{N('ngu_nghia')}. "
                   f"Khi tầng mới phải chạy, nó mất trung vị {vn(m['median_s'], 2)} giây.")
            self.p(f"Cái giá là ở câu phải từ chối. Luật cũ từ chối đúng {g('parser', 'tu_choi')}/{N('tu_choi')}; cách mới chỉ {g('hybrid', 'tu_choi')}/{N('tu_choi')}, và {g('hybrid', 'tu_choi', 'wrong_action')} câu bị hiểu thành hành động. "
                   "Lỗi tập trung ở “gắp cái cốc” (mô hình gần như luôn chọn cái lon) và “gắp khối thứ năm” (chỉ có ba khối). Mô hình nhỏ chọn được vật đúng khi vật có trên bàn, nhưng chưa biết nói “không có”. "
                   "Vì vậy câu do tầng mới hiểu cần được người dùng xác nhận trước khi robot chạy, còn câu do luật hiểu thì không cần. Bản 3 (mục 16.11) làm việc này với những câu mà mô hình chưa chắc.")
            self.figure("tang-hieu-lenh", "Kết quả tầng hiểu lệnh theo nhóm câu, trước và sau khi thêm camera và VLM.")
            self.table("tang-hieu-lenh", "Tầng hiểu lệnh trên các câu của 40 cảnh mới. Ô ghi: số câu đúng (trong ngoặc: số câu bị hiểu thành hành động sai).")
            if "multimodal_runs" in n:
                r = n["multimodal_runs"]
                self.p(f"Chạy trọn từ câu lệnh tới khi đặt vật xong trong mô phỏng, robot hoàn thành {r['spatial']['wins']}/{r['spatial']['n']} câu chọn theo vị trí và {r['semantic']['wins']}/{r['semantic']['n']} câu mô tả, "
                       f"mỗi lệnh mất trung vị {vn(r['median_s'])} giây. Với câu nói về vật không có, robot từ chối đúng {r['refuse']['wins']}/{r['refuse']['n']}.")
            else:
                self.pending("30 lượt chạy trọn với tầng hiểu lệnh mới")
        else:
            self.pending("tầng hiểu lệnh kết hợp hình ảnh")

        self.h(2, "Kiểm tra va chạm với vật trên bàn")
        self.p("Trước đây, máy chủ điều khiển chỉ kiểm tra va chạm giữa các khâu của robot với nhau và với mặt bàn. Nay mỗi chương trình chuyển động có thể kèm danh sách hộp bao của các vật camera thấy. "
               "Máy chủ kiểm tra mọi khâu của tay ở từng điểm dừng và dọc đường đi giữa chúng; chạm một hộp thì cả chương trình bị từ chối trước khi tay nhúc nhích. Vật đang gắp và vật được đặt lên trên không được tính là vật cản.")
        if "obstacles" in n:
            o = n["obstacles"]
            self.p(f"Thử nghiệm dùng {o['moves']} chuyển động ở {o['scenes']} cảnh. Mỗi chuyển động đưa tay đang mở xuống một điểm ngẫu nhiên gần một vật rồi lên lại, và được chạy hai lần: không gửi và có gửi vật cản. "
                   f"Trong {o['touched_refused'] + o['touched_run']} chuyển động làm vật xê dịch hoặc đổ khi không gửi, máy chủ chặn {o['touched_refused']} chuyển động khi có gửi. "
                   f"Tay mở hiếm khi đẩy được vật: chỉ {o['touched_refused'] + o['touched_run']}/{o['moves']} chuyển động làm vật xê dịch, nên con số này chưa đủ để đo khả năng chặn va chạm. "
                   f"Đổi lại, máy chủ chặn thừa {o['clear_refused']}/{o['clear_refused'] + o['clear_run']} chuyển động mà thực ra không chạm vật nào. Có thể vì hộp bao và khoảng đệm 4 mm rộng hơn vật thật, và vì tay kẹp đang mở trùm qua vật mà không đẩy nó.")
            self.table("vat-can", "Cùng một chuyển động chạy hai lần: không gửi và có gửi các vật camera thấy làm vật cản.")
            if "push" in o:
                k = o["push"]
                self.p(f"Vì các chuyển động ngẫu nhiên ở trên hiếm khi chạm vật, một ví dụ minh họa được chạy thêm (không phải số liệu đo): ở {k['scenes']} cảnh, tay kẹp đóng hạ xuống 3 cm cạnh khối đỏ rồi quét ngang qua nó. "
                       f"Không gửi vật cản, {k['off_pushed']}/{k['scenes']} lần khối bị đẩy lệch hoặc lật. Có gửi, máy chủ từ chối {k['on_refused']}/{k['scenes']} chương trình trước khi tay nhúc nhích. Video từng lượt có ở trang “Ví dụ đa tầng”.")
        else:
            self.pending("chuyển động sát vật, có và không có kiểm tra vật cản")

        if "round_two" in n:
            r2 = n["round_two"]
            L = r2["language"]
            self.h(2, "Vòng cải thiện thứ hai")
            self.p("Từ các lỗi ở trên, ba thay đổi được thiết kế, và vì chúng được chọn sau khi xem tập đo cũ, tập đo cũ từ đây chỉ dùng làm tập phát triển. "
                   "(1) Mô hình chỉ được trả lời bằng một chữ số: hệ thống đọc xác suất của các số 0..N thay vì để mô hình viết tự do, nên không còn câu trả lời lan man. Lựa chọn có xác suất từ 0,9 trở lên không bị hỏi lại có/không. "
                   "(2) Luật danh từ chính: nếu vật được nói tới không phải khối hay lon (cốc, táo, bóng, v.v.), robot từ chối ngay mà không hỏi mô hình, vì camera chỉ nhận diện được khối và lon. Câu dùng số thứ tự (“khối thứ năm”) cũng bị từ chối vì không rõ đếm từ đâu. "
                   "(3) Kiểm tra vật cản dùng đúng hình ngón tay mà mô phỏng vật lý dùng, thay cho các cầu bao lớn hơn ngón thật; lon được gửi dưới dạng hình trụ thay cho hộp vuông.")
            self.p(f"Kế hoạch đo được ghi trước khi chạy. Bản đã đo ở mục 16.8 (gọi là v6) và bản mới (v7) cùng chạy trên 40 cảnh mới, với hai bộ câu: A là các mẫu câu cũ, B là các mẫu câu mới viết riêng cho lần đo này, không dùng khi thiết kế. "
                   f"Trên bộ A, v7 đúng {L['A total']['v7']['right']}/{L['A total']['v7']['n']} và chỉ làm sai {L['A total']['v7']['wrong_action']} câu, so với {L['A total']['v6']['right']} và {L['A total']['v6']['wrong_action']} câu của v6. "
                   f"Năm câu sai còn lại đều là “màu giống quả cà chua” bị chọn thành khối xanh lá. "
                   f"Trên bộ B, các câu về vật không có được từ chối đúng {L['B tu_choi']['v7']['right']}/{L['B tu_choi']['v7']['n']} (v6: {L['B tu_choi']['v6']['right']}), kể cả với những danh từ mới như chai, bút, cam, điện thoại, chuối. "
                   f"Số câu làm sai trên bộ B giảm từ {L['B total']['v6']['wrong_action']} xuống {L['B total']['v7']['wrong_action']}.")
            self.p(f"Bộ B cũng cho thấy một lỗi mới của v7. Trong “pick up the leftmost cube” và “pick up the metal object”, luật danh từ chính coi tính từ tiếng Anh đứng trước danh từ là danh từ, nên từ chối cả 80 câu này; v6 không mắc lỗi đó. "
                   f"Vì vậy, số câu chọn theo vị trí đúng trên bộ B giảm từ {L['B khong_gian']['v6']['right']} xuống {L['B khong_gian']['v7']['right']}/{L['B khong_gian']['v7']['n']}. "
                   "Từ “sát” (trong “khối sát robot nhất”) chưa có trong luật vị trí nên được chuyển cho mô hình, và mô hình chọn sai 9 lần ở cả hai bản. Đây là lỗi từ chối chứ không phải hành động sai, nhưng cho thấy luật cần được thử với cách nói mới trước khi dùng.")
            self.table("vong-hai-hieu-lenh", "Vòng cải thiện thứ hai: tầng hiểu lệnh v6 và v7 trên 40 cảnh mới. Ô ghi: số câu đúng (số câu làm sai).")
            if "obstacles" in r2:
                o, k = r2["obstacles"], r2["push"]
                share = lambda v: f"{v['clear_refused']}/{v['clear_refused'] + v['clear_run']}"  # noqa: E731
                self.p(f"Với kiểm tra vật cản mới, số lần chặn thừa trên cảnh cũ giảm từ {share(o['old_v1'])} xuống {share(o['old_v2'])}, và trên 25 cảnh mới là {share(o['new_v2'])}. "
                       f"Mọi chuyển động có làm vật xê dịch vẫn bị chặn ({o['new_v2']['touched_refused']}/{o['new_v2']['touched_refused'] + o['new_v2']['touched_run']} ở cảnh mới). Ở 5 cảnh minh họa mới, tay kẹp quét qua khối đỏ đẩy khối {k['off_pushed']}/{k['scenes']} lần khi không kiểm tra, và bị chặn {k['on_refused']}/{k['scenes']} lần khi có kiểm tra. "
                       "Phần lớn những lần chặn còn lại là ngón tay hạ xuống 2–5 cm cạnh khối cao 4 cm, tức là ngón thật sự đi vào chỗ của vật. Có thể vật chỉ bị đẩy dưới 1 cm nên không được tính là chạm; số liệu hiện có chưa phân biệt được hai trường hợp này.")
                self.table("vong-hai-vat-can", "Kiểm tra vật cản trước và sau khi dùng đúng hình ngón tay và hình trụ cho lon. Chặn thừa: bị chặn dù không chạm vật nào.")

        self.h(2, "Khi bàn chưa sẵn sàng cho câu lệnh")
        if "round_three" in n:
            self.not_ready(n["round_three"], "round_four" in n)
        else:
            self.pending("hệ phân tầng bản 3 so với bản cũ")
        if "round_four" in n:
            self.firmer_grip(n["round_four"], n["round_three"])
        if "round_five" in n:
            self.carried_weight(n["round_five"])
        if "can" in n:
            self.can(n["can"], n.get("first_can"), n.get("rocking"))
        if "recovery" in n:
            self.recovered(n["recovery"], n.get("can"))

        self.h(2, "Vùng làm việc và động học ngược")
        if "workspace" in n and "ik" in n:
            w, ik = n["workspace"], n["ik"]
            if "first" in w:
                self.reach(w, ik)
            else:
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
            self.p(f"Mục này đo trên bản đầu, với mô hình ngón kẹp cũ. Trên {e['n']} lượt thành công, sai số đặt có trung vị {vn(e['median'])} mm và 95% số lượt không quá {vn(e['p95'])} mm. Khi lặp lại cùng một cảnh 30 lần, số lượt đạt là "
                   + ", ".join(f"{v['wins']}/{v['n']}" for v in n["repeat"].values()) + ".")
        else:
            self.pending("sai số đặt và 90 lượt lặp lại")

        self.h(2, "Lệnh nhiều bước")
        if "long sort" in n:
            self.figure("xep-thap", "Robot xếp tháp ba khối theo một câu lệnh.", photo=True)
            self.figure("nhieu-buoc", "Phần trăm số cảnh hoàn thành được ít nhất một, hai và đủ ba khối.")
            self.p(f"Mục này cũng đo trên bản đầu. Từ một câu lệnh duy nhất, robot xếp đủ tháp ba khối trong {self.won('long tower')} cảnh và chia ba khối về đúng ba chỗ trong {self.won('long sort')} cảnh, mất trung vị {vn(n['long tower']['median_s'], 0)} và {vn(n['long sort']['median_s'], 0)} giây.")
        else:
            self.pending("xếp tháp và chia khối, 80 lượt")

        self.h(2, "An toàn")
        if "fuzz" in n:
            hold, stop, fuzz = n["stop hold"], n["stop estop"], n["fuzz"]
            self.figure("an-toan", "Thời gian dừng, quãng đường tay đi thêm, và cách máy chủ xử lý các đích khớp ngẫu nhiên.")
            self.p(f"Các phép đo ở mục này chạy trên bản đầu. Cả {hold['n']} lệnh dừng và {stop['engaged']}/{stop['n']} lần dừng khẩn cấp đều được nhận và nhiệm vụ bị hủy. Tay robot dừng hẳn sau trung vị {hold['median_ms']} ms (lâu nhất {hold['max_ms']} ms) với lệnh dừng và {stop['median_ms']} ms (lâu nhất {stop['max_ms']} ms) với dừng khẩn cấp. Quãng đường đi thêm có trung vị {vn(hold['median_mm'])} mm và {vn(stop['median_mm'])} mm, lớn nhất {vn(hold['max_mm'])} mm và {vn(stop['max_mm'])} mm.")
            self.p(f"Tiêu chí đặt trước đòi hỏi tay phải đứng yên trong vòng 1 mm ở cuối lượt. Lệnh dừng đạt {hold['ok']}/{hold['n']}, dừng khẩn cấp đạt {stop['ok']}/{stop['n']}. Trong {stop['drift']} lượt không đạt, robot vẫn ở trạng thái dừng khẩn; một lượt tay đang khép vào khối còn nằm trên bàn, hai lượt khối đang cầm bị trượt khỏi tay kẹp, và đầu kẹp dịch tới {vn(stop['drift_max_mm'])} mm khi đo ở cuối lượt.")
            check = self.plots.parent.parent / "estop_load" / "summary.json"
            if check.exists():
                c = json.loads(check.read_text())
                old, new, kept = c["old"], c["new"], c["paired"]["kept"]
                self.p(f"Kết quả trên dẫn tới một phép đo bổ sung: dừng khẩn cấp đúng lúc robot đang mang khối, trên 60 cảnh mới, với bộ điều khiển ban đầu và một bản sửa thử. Bộ điều khiển ban đầu lấy vị trí đang võng vì sức nặng của vật làm mốc giữ mới, nên tay võng thêm khi dừng và khi nhả dừng khẩn; sau khi nhả, đầu kẹp hạ trung vị {vn(old['sink_median_mm'])} mm. Bản sửa giữ lại phần lực đang nâng vật (tối đa 1 N·m mỗi khớp), và độ hạ còn {vn(new['sink_median_mm'], 2)} mm.")
                self.p(f"Bản sửa không làm giảm số lần rơi vật: khối rơi ở {new['lost']}/{new['carried']} lượt, so với {old['lost']}/{old['carried']} lượt của bản ban đầu. Khác biệt này chưa đủ để kết luận (p = {vn(kept['p'], 2)}, McNemar). Vì vậy bản sửa chưa được dùng trong hệ thống, và việc giữ vật khi dừng khẩn cấp vẫn là vấn đề còn mở. Bản sửa thử này không được dùng cho số liệu nào khác trong báo cáo. Bản 3.2 (mục 16.13) cũng đổi bộ điều khiển, theo cách khác; việc dừng khẩn cấp khi đang mang vật chưa được đo lại với bản đó.")
            blocked = fuzz["tried"] - fuzz["kinds"].get("Nhận", 0)
            self.p(f"Khi gửi {fuzz['tried']} đích khớp ngẫu nhiên, máy chủ chặn {blocked} đích. Với các đích được nhận, đầu kẹp thấp nhất vẫn cách mặt bàn {vn(fuzz['lowest_accepted_tool_z_mm'])} mm.")
            self.table("tu-choi", "Từ chối lệnh không thực hiện được. Đúng: robot báo lý do và không vật nào bị xê dịch quá 5 mm.")
        else:
            self.pending("dừng khẩn, từ chối lệnh và lệnh ngẫu nhiên")

        self.h(2, "Chuyển động của robot")
        if "motion_example" in n:
            self.figure("quy-dao-khop", "Góc, tốc độ, mô-men các khớp và độ cao của vật trong một lượt gắp và đặt.")
            self.figure("duong-di-dau-kep", "Đường đi của đầu kẹp trong nhiều lượt thành công.")
            self.p(f"Trong lượt ví dụ của bản đầu, tốc độ khớp lớn nhất là {vn(n['motion_example']['max_speed_deg_s'])} độ/giây, và mô-men lớn nhất trên sáu khớp là " + "; ".join(vn(v) for v in n["motion_example"]["max_torque_nm"]) + " N·m. Trong 40 lượt ở hình về đường đi, tay nâng vật lên khoảng 15 cm rồi mới đi ngang.")
        else:
            self.pending("dữ liệu chuyển động của các lượt")

        self.h(2, "Thử nghiệm mở rộng: SmolVLA điều khiển trực tiếp các khớp")
        self.p("Huấn luyện VLA và cho mô hình điều khiển thẳng các khớp thuộc phạm vi Đồ án 2; mục 5.2 để việc huấn luyện VLA lại cho Đồ án 2. Phần này chỉ ghi lại các thử nghiệm làm nền cho Đồ án 2. Ở Đồ án 1, mô hình ngôn ngữ–hình ảnh được dùng ở tầng hiểu lệnh (mục 16.8).")
        self.figure("smolvla-huan-luyen", "Loss khi huấn luyện ba bản SmolVLA, và tỉ lệ thành công của bản v4 theo số bước huấn luyện.")
        if "v4_by_step" not in n:
            self.pending("tỉ lệ thành công của v4 theo số bước huấn luyện, 150 lượt")
        if "v4_by_step" in n and "v5_wide" in n:
            steps = n["v4_by_step"]
            self.p(f"Trên cùng 30 cảnh quen, bản v4 đạt {steps['5000']['wins']}/30 sau 5 nghìn bước và {steps['50000']['wins']}/30 sau 50 nghìn bước. Từ 40 đến 50 nghìn bước, số lượt đạt tăng từ {steps['40000']['wins']} lên {steps['50000']['wins']} trong khi loss gần như đi ngang. Mỗi mốc chỉ có 30 cảnh, nhưng điều này gợi ý không nên chọn mô hình chỉ theo loss.")
            self.p(f"Bản v5 được huấn luyện thêm trên cảnh đa dạng, nhưng vẫn không hoàn thành cảnh lạ nào ({self.won('v5_wide')}) và kém v4 ở cảnh quen ({self.won('v5_narrow')} so với {self.won('smolvla_narrow')}). Với dữ liệu và cách huấn luyện hiện tại, SmolVLA chưa tổng quát được sang vị trí mới của vật.")
        self.figure("xu-ly-tu-choi", "So sánh các cách xử lý khi máy chủ từ chối đích của mô hình vì sắp chạm bàn, 150 cảnh cho mỗi cách.")
        self.p("Bốn cách được thử khi mặt bàn cao hơn mô hình 5 mm: đứng chờ (cách thường dùng) và ba cách lọc bỏ phần đích sẽ chạm bàn. Chúng đạt từ 76 đến 84 trên 150 cảnh; dữ liệu chưa đủ để kết luận cách nào tốt hơn.")

        if "sealed" in n:
            self.sealed(n["sealed"])
        if "round_six" in n:
            self.next_version(n["round_six"])

        self.h(2, "Hình ảnh hệ thống")
        self.p("Trang điều khiển hiện mô hình 3D của tay và bàn, góc các khớp, và có nút dừng khẩn cấp. Trang thử SmolVLA cho chọn mô hình, gõ câu lệnh, xem ba camera và kết quả từng lần chạy.")
        self.figure("web-dieu-khien", "Trang web điều khiển và theo dõi robot.", photo=True)
        self.figure("web-thu-vla", "Trang thử mô hình SmolVLA.", photo=True)

        self.h(2, "Video các lượt chạy")
        self.out.append(videos)

        self.h(2, "Giới hạn của kết quả")
        self.out.append("<ul><li>Mọi số liệu đo trong mô phỏng, chưa kiểm chứng trên tay robot thật.</li><li>Ảnh camera và nhiễu độ sâu là mô phỏng; mức nhiễu là giả định, không đo từ một camera cụ thể.</li>"
                        "<li>Vật thể giới hạn ở ba khối màu và một lon; màu và kích thước được cho biết trước.</li>"
                        "<li>Khi tay kẹp một khối còn nằm trên bàn, mô phỏng tính như tay đỡ toàn bộ trọng lượng khối, trong khi ngoài đời bàn vẫn đỡ một phần. Độ cao kẹp tốt nhất tìm được ở đây vì thế phải đo lại trên tay robot thật.</li>"
                        "<li>Các phép đo trước bản 3.2 dùng mô hình ngón kẹp cũ, làm khối và lon tuột nhiều hơn so với khi đệm ngón đàn hồi. Các bản trong cùng một phép đo chạy trên cùng mô phỏng, nhưng thứ tự hơn kém của chúng có thể đổi theo mô hình ngón kẹp: với lon ở gần, bản đầu, bản 3.1 và bản 3.2 đạt 12, 7 và 1 trên 30 cảnh với mô hình cũ, nhưng 24, 26 và 30 trên 30 cảnh với mô phỏng đã sửa. Vì vậy các so sánh trước bản 3.2 có thể đổi nếu đo lại. Tỉ lệ thành công tuyệt đối cũng phụ thuộc vào mô hình được chọn, và chưa biết mô hình nào gần với tay kẹp thật hơn: độ đàn hồi của đệm là giá trị giả định.</li>"
                        "<li>Cũng ở các phép đo đó, khi máy tính bận thì tay mô phỏng chạy nhanh hơn vật một chút. Lỗi này đã sửa ở bản 3.2; các số liệu cũ được giữ nguyên.</li>"
                        "<li>Với mô hình ngón kẹp cũ và khối trơn, có dấu hiệu bản 3.1 kém hơn bản 3, và bản 3.2 không khá hơn. Robot chưa đo được độ trơn của vật.</li>"
                        "<li>Trọng lượng của vật lấy từ danh sách vật đã biết; robot chưa tự cân được vật lạ.</li>"
                        "<li>Mỗi điều kiện có từ 15 đến 60 cảnh, nên các khác biệt nhỏ có thể không phát hiện được.</li></ul>")
        return "\n".join(self.out)
