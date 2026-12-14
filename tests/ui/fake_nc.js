// A stand-in for NC Lottery's number picker, built from the real page's structure as
// recorded on 2026-12-13 (class names, ticket rows, add-ons step, cart). It also copies
// two quirks of the real page: closeAllGames() hides the picker but leaves it in the
// page, and the "Clear All" button does not clear the first ticket.
(function () {
  const GAME = location.pathname.toLowerCase().startsWith("/mega") ? "megamillions" : "powerball";
  const W = GAME === "megamillions" ? 70 : 69, B = GAME === "megamillions" ? 24 : 26;
  const PRICE = GAME === "megamillions" ? 5 : 2;
  const CODE = GAME === "megamillions" ? "MegaMillions" : "Powerball";
  const next = () => window.__fakeNextDraw || (GAME === "megamillions" ? "Tue, Dec 15, 2026" : "Mon, Dec 14, 2026");
  const cart = (window.__fakeCart = window.__fakeCart || []);
  let state = null, root = null;

  function h(tag, cls, text) { const e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; }
  function hideAll() { document.querySelectorAll(".fake-widget").forEach((w) => (w.style.display = "none")); }

  function chooser() {
    hideAll();
    const w = h("div", "fake-widget mwc-widget");
    w.appendChild(h("div", "", "QUICK PICK"));
    const b = h("span", "", "Build My Numbers");
    b.onclick = picker;
    w.appendChild(b);
    document.body.appendChild(w);
  }

  function picker() {
    hideAll();
    state = { lines: [[]], bonus: [null], active: 0 };
    const w = h("div", "fake-widget mwc-widget mwc-widget__body");
    root = h("div", "mwc-dbg-game-container");
    root.appendChild(h("div", "", `NEXT DRAW: ${next()}`));
    const draws = h("select"); draws.setAttribute("ng-model", "futureDraws");
    ["Next Draw", "Next 2 drawings", "Next 3 drawings"].forEach((t, i) => { const o = h("option", "", t); o.value = String(i + 1); draws.appendChild(o); });
    const tickets = h("select"); tickets.setAttribute("ng-model", "numberOfLine");
    ["1 Ticket", "2 Tickets", "3 Tickets", "4 Tickets", "5 Tickets", "8 Tickets", "10 Tickets", "───", "20 Tickets"].forEach((t, i) => { const o = h("option", "", t); o.value = String(i); tickets.appendChild(o); });
    tickets.value = "4";
    tickets.onchange = () => { const n = parseInt(tickets.options[tickets.selectedIndex].text, 10); state.lines = Array.from({ length: n }, () => []); state.bonus = Array(n).fill(null); state.active = 0; render(); };
    root.appendChild(draws); root.appendChild(tickets);
    const clear = h("button", "mwc-btn mwc-autofill-btn", "CLEAR ALL");
    clear.onclick = () => { for (let k = 1; k < state.lines.length; k++) { state.lines[k] = []; state.bonus[k] = null; } render(); }; // quirk
    root.appendChild(clear);
    root.appendChild(h("div", "mwc-tickets-inner-container"));
    const open = h("div", "mwc-ticket-editor-container");
    const wg = h("div", "mwc-line-open-web mwc-slots"); const bg = h("div", "mwc-line-open-web mwc-eslots");
    for (let n = 1; n <= W; n++) { const td = h("td", "", String(n)); td.setAttribute("n", n); td.onclick = () => pickWhite(n); wg.appendChild(td); }
    for (let n = 1; n <= B; n++) { const td = h("td", "", String(n)); td.setAttribute("n", n); td.onclick = () => pickBonus(n); bg.appendChild(td); }
    open.appendChild(wg); open.appendChild(bg); root.appendChild(open);
    const foot = h("div", "mwc-dbg-game-footer-web");
    foot.appendChild(h("span", "fake-price", ""));
    const add = h("button", "mwc-add-to-cart mwc-btn", "Add To Cart"); add.onclick = upsell;
    foot.appendChild(add); root.appendChild(foot);
    tickets.onchange();
    w.appendChild(root); document.body.appendChild(w);
  }

  function pickWhite(n) {
    const l = state.lines[state.active];
    const i = l.indexOf(n);
    if (i >= 0) l.splice(i, 1); else if (l.length < 5) l.push(n);
    render();
  }
  function pickBonus(n) { state.bonus[state.active] = state.bonus[state.active] === n ? null : n; render(); }

  function render() {
    const box = root.querySelector(".mwc-tickets-inner-container");
    box.innerHTML = "";
    state.lines.forEach((l, k) => {
      const row = document.createElement("mwc-dbg-game-line-closed-web");
      const inner = h("div", "mwc-line-closed-web" + (k === state.active ? " mwc-selected" : ""));
      inner.onclick = () => { state.active = k; render(); };
      const vals = [...l].sort((a, b) => a - b).concat([state.bonus[k]]);
      for (let i = 0; i < 6; i++) { const inp = h("input"); inp.value = i < 5 ? (vals[i] ?? "") : (state.bonus[k] ?? ""); inner.appendChild(inp); }
      row.appendChild(inner); box.appendChild(row);
    });
    root.querySelectorAll(".mwc-slots td").forEach((td) => td.classList.toggle("mwc-active", state.lines[state.active].includes(+td.getAttribute("n"))));
    root.querySelectorAll(".mwc-eslots td").forEach((td) => td.classList.toggle("mwc-active", state.bonus[state.active] === +td.getAttribute("n")));
    const complete = state.lines.filter((l, k) => l.length === 5 && state.bonus[k]).length;
    root.querySelector(".fake-price").textContent = `Price: $${complete * PRICE}.00`;
  }

  function upsell() {
    const ready = state.lines.every((l, k) => l.length === 5 && state.bonus[k]);
    if (!ready) return;
    const lines = state.lines.map((l, k) => ({ playerSelection: { Base: [...l].sort((a, b) => a - b), Extra: [state.bonus[k]] } }));
    root.style.display = "none";
    const w = h("div", "fake-widget mwc-widget mwc-dbg-game-upsell-widget");
    let pp = false;
    if (GAME === "powerball") {
      const a = h("div", "mwc-dbg-game-upsell-addon mwc-addon-powerplay");
      const t = h("div", "toggle-switch"); t.setAttribute("aria-checked", "false");
      t.onclick = () => { pp = !pp; t.setAttribute("aria-checked", String(pp)); };
      a.appendChild(t); w.appendChild(a);
      const d = h("div", "mwc-dbg-game-upsell-addon mwc-addon-doubleplay");
      const t2 = h("div", "toggle-switch"); t2.setAttribute("aria-checked", "false");
      t2.onclick = () => t2.setAttribute("aria-checked", String(t2.getAttribute("aria-checked") !== "true"));
      d.appendChild(t2); w.appendChild(d);
    }
    const c = h("button", "mwc-btn mwc-primary-button", "Continue");
    c.onclick = () => {
      cart.unshift({ amount: lines.length * (PRICE + (pp ? 1 : 0)), isAddonEnabled: false, games: [{ CSGameCode: CODE, lines }] });
      hideAll();
      const cw = h("div", "fake-widget mwc-widget"); cw.appendChild(h("div", "", "SHOPPING CART")); document.body.appendChild(cw);
    };
    w.appendChild(c);
    document.body.appendChild(w);
  }

  window.ng_fw = {
    loadGame: () => setTimeout(chooser, 300),
    closeAllGames: () => { if (root) root.parentElement.style.display = "none"; }, // hides, keeps in page
    closeAllWidgets: hideAll,
    closeAllPopups: () => {},
    getShoppingCart: () => ({ items: cart }),
    showShoppingCart: () => {},
  };
})();
