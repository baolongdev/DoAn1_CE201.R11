const side = document.getElementById("side"), menu = document.getElementById("menu");
const open = (on) => { side.classList.toggle("open", on); menu.setAttribute("aria-expanded", on); };
menu.onclick = () => open(!side.classList.contains("open"));
side.onclick = (e) => { if (e.target.closest("a")) open(false); };
addEventListener("keydown", (e) => { if (e.key === "Escape") open(false); });
document.getElementById("print").onclick = () => { document.querySelectorAll("img").forEach((i) => (i.loading = "eager")); setTimeout(() => print(), 300); };

// Mark the section being read.
const links = new Map([...side.querySelectorAll("a")].map((a) => [a.hash.slice(1), a]));
const heads = [...document.querySelectorAll("article h2[id], article h3[id]")];
let now = null, queued = false;
function mark() {
  queued = false;
  let at = null;
  for (const h of heads) { if (h.getBoundingClientRect().top > 120) break; at = h; }
  if (at === now) return;
  if (now) links.get(now.id)?.classList.remove("here");
  now = at;
  const a = at && links.get(at.id);
  if (a) { a.classList.add("here"); side.scrollTo({ top: a.offsetTop - side.clientHeight / 2 }); }
}
addEventListener("scroll", () => { if (!queued) { queued = true; requestAnimationFrame(mark); } }, { passive: true });
mark();

// Videos: choose a group and a result, six at a time.
const box = document.getElementById("gallery");
const ready = !box ? Promise.resolve() : fetch("videos.json").then((r) => r.json()).then((all) => {
  const el = (tag, props = {}, ...kids) => { const e = Object.assign(document.createElement(tag), props); e.append(...kids); return e; };
  const pick = (label, values) => { const s = el("select", { ariaLabel: label }); for (const [v, t] of values) s.append(el("option", { value: v, textContent: t })); s.onchange = () => { page = 0; draw(); }; return s; };
  const groups = [...new Set(all.map((v) => v.group))];
  const group = pick("Nhóm thí nghiệm", [["", `Tất cả nhóm (${all.length})`], ...groups.map((g) => [g, `${g} (${all.filter((v) => v.group === g).length})`])]);
  const result = pick("Kết quả", [["", "Đạt và hỏng"], ["1", "Chỉ lượt đạt"], ["0", "Chỉ lượt hỏng"]]);
  const back = el("button", { type: "button", textContent: "Trước" }), next = el("button", { type: "button", textContent: "Sau" }), where = el("span"), clips = el("div", { className: "clips" });
  let page = 0;
  back.onclick = () => { page--; draw(); };
  next.onclick = () => { page++; draw(); };
  function draw() {
    const some = all.filter((v) => (!group.value || v.group === group.value) && (!result.value || String(+v.ok) === result.value)), pages = Math.max(1, Math.ceil(some.length / 6));
    where.textContent = `Trang ${page + 1}/${pages}, ${some.length} video`;
    back.disabled = page <= 0; next.disabled = page >= pages - 1;
    clips.replaceChildren(...some.slice(page * 6, page * 6 + 6).map((v) => el("figure", {}, el("video", { src: v.src, controls: true, preload: "metadata", playsInline: true }),
      el("figcaption", { title: v.title }, el("strong", { className: v.ok ? "ok" : "no", textContent: v.ok ? "Đạt. " : "Hỏng. " }), v.title))));
    if (!some.length) clips.textContent = "Không có video nào khớp lựa chọn.";
  }
  box.append(el("div", { className: "tools" }, group, result, back, next, where), clips);
  draw();
}).catch(() => {});

// Sheets (default) or one continuous text, as the reader prefers. The choice is remembered.
const mode = document.getElementById("mode"), flowing = localStorage.getItem("report.mode") === "flow";
mode.textContent = flowing ? "Xem từng trang" : "Xem liền";
mode.onclick = () => { localStorage.setItem("report.mode", flowing ? "page" : "flow"); location.reload(); };
Promise.all([ready, document.fonts.ready]).then(() => {
  if (!flowing) paginate();
  if (location.hash) document.getElementById(decodeURIComponent(location.hash.slice(1)))?.scrollIntoView({ behavior: "instant" });
  document.body.dataset.ready = "1";
  mark();
});
