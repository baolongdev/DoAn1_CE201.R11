// Cut the report into A4 sheets in the browser, as a word processor would: a paragraph splits between
// lines (at least two on each side), a table between rows with its header repeated, a list between
// items; a heading never stays alone at the bottom. The nodes are moved, not copied: no text changes.
function paginate() {
  const root = document.querySelector("main.sheet");
  const el = (tag, name) => { const e = document.createElement(tag); if (name) e.className = name; return e; };
  const book = el("main", "book");
  root.before(book);
  const pages = [];
  let body, part;

  function newPage() {
    const page = el("section", "page"), foot = el("div", "foot");
    body = el("div", "body");
    page.append(body, foot);
    book.append(page);
    pages.push({ page, foot, part });
  }
  const limit = () => body.getBoundingClientRect().bottom + 0.5;
  const fits = (node) => node.getBoundingClientRect().bottom <= limit();
  const isHeading = (node) => node && /^H[2-6]$/.test(node.tagName);

  /** Put `node` at the top of a new page, with the headings that led to it. */
  function carry(node) {
    const lead = [];
    let before = node.previousElementSibling;
    while (isHeading(before)) { lead.unshift(before); before = before.previousElementSibling; }
    if (!before) return false; // already at the top of a page: it is simply too tall
    newPage();
    body.append(...lead, node);
    return true;
  }

  function splitParagraph(p) {
    const line = parseFloat(getComputedStyle(p).lineHeight), box = p.getBoundingClientRect();
    const total = Math.round(box.height / line), room = Math.floor((limit() - box.top) / line);
    const keep = total - room === 1 ? room - 1 : room; // no single line on the next page
    if (keep < 2 || total - keep < 2) return null;
    const texts = [], walk = document.createTreeWalker(p, NodeFilter.SHOW_TEXT), edge = box.top + keep * line + 2;
    while (walk.nextNode()) texts.push(walk.currentNode);
    const range = document.createRange();
    for (const text of texts) {
      for (const word of text.data.matchAll(/\S+/g)) {
        range.setStart(text, word.index);
        range.setEnd(text, word.index + word[0].length);
        if (range.getBoundingClientRect().bottom <= edge) continue;
        range.setStart(text, word.index);
        range.setEndAfter(p.lastChild);
        const rest = p.cloneNode(false);
        rest.removeAttribute("id");
        rest.classList.add("rest");
        rest.append(range.extractContents());
        p.classList.add("cut");
        return rest;
      }
    }
    return null;
  }

  /** Move the rows or items that do not fit into a second copy of the frame. */
  function splitRows(node) {
    const table = node.querySelector(":scope > table"), holder = table ? table.tBodies[0] : node, rows = [...holder.children];
    let first = rows.findIndex((row) => !fits(row));
    if (first < 0) first = rows.length - 1;
    if (first < (table ? 2 : 1)) return null;
    const rest = node.cloneNode(false);
    rest.removeAttribute("id");
    if (table) {
      const copy = table.cloneNode(false), tbody = el("tbody");
      copy.append(table.tHead.cloneNode(true), tbody);
      tbody.append(...rows.slice(first));
      rest.append(copy);
    } else {
      if (node.tagName === "OL") rest.start = (node.start || 1) + first;
      rest.append(...rows.slice(first));
    }
    return rest;
  }

  function place(node) {
    body.append(node);
    while (!fits(node)) {
      let rest = null;
      if (node.tagName === "P" && !node.classList.contains("pending")) rest = splitParagraph(node);
      else if (/^[OU]L$/.test(node.tagName) || node.querySelector(":scope > table")) rest = splitRows(node);
      else if (node.tagName === "FIGURE") {
        // A picture a little too tall is drawn smaller (down to 70 %) instead of leaving a hole.
        const image = node.querySelector("img"), box = image.getBoundingClientRect(), room = box.height - (node.getBoundingClientRect().bottom - limit());
        if (room >= 0.7 * box.height) { image.style.width = `${Math.floor(box.width * room / box.height) - 2}px`; return; }
      }
      if (rest) { newPage(); body.append(rest); node = rest; continue; }
      if (!carry(node)) return;
    }
  }

  part = "cover";
  newPage();
  body.append(root.querySelector(".cover"));
  part = "front";
  for (const list of root.querySelectorAll(".front")) {
    if (!list.classList.contains("follow")) newPage();
    for (const a of list.querySelectorAll("a")) a.append(el("i", "dots"), Object.assign(el("b", "no"), { textContent: "00" }));
    [...list.children].forEach(place);
  }
  part = "text";
  newPage();
  [...root.querySelector("article").children].forEach(place);
  root.remove();

  // Page numbers: none on the cover, i, ii, iii for the lists, 1, 2, 3 for the text (as in main.tex).
  const roman = (n) => { let out = ""; for (const [v, s] of [[10, "x"], [9, "ix"], [5, "v"], [4, "iv"], [1, "i"]]) while (n >= v) { out += s; n -= v; } return out; };
  const count = { cover: 0, front: 0, text: 0 };
  for (const p of pages) { const n = ++count[p.part]; p.page.dataset.no = p.foot.textContent = p.part === "cover" ? "" : p.part === "front" ? roman(n) : n; }
  for (const a of book.querySelectorAll(".toc a")) a.querySelector(".no").textContent = document.getElementById(decodeURIComponent(a.hash.slice(1)))?.closest(".page").dataset.no ?? "";

  const fit = () => { book.style.zoom = Math.min(1, (document.documentElement.clientWidth - 12) / book.firstElementChild.offsetWidth); };
  fit();
  addEventListener("resize", fit);
  return count.text;
}
