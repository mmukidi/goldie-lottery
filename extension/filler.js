/*
 * Goldie picks → NC Lottery cart  (logic version 2)
 *
 * Runs on nclottery.com's Powerball and Mega Millions pages. A panel shows the next
 * draw's lines from the Goldie site (picks.json) and the spending plan the site's code
 * chose (how many lines to play, which ones, and why). The planned lines start ticked.
 *
 * "Add to cart" puts all ticked lines on ONE NC Lottery ticket set: it opens NC
 * Lottery's picker, checks the draw date, sets the number of tickets, fills each ticket
 * row, checks every row, presses Add To Cart, answers the Power Play / Double Play step,
 * presses Continue, and waits until the cart shows the new item. It never checks out.
 *
 * Loading: the installed extension first tries the latest copy of this file from the
 * Goldie site (goldie-cart.js), so fixes arrive without reinstalling. If that fails it
 * runs its own built-in copy.
 *
 * Built against NC Lottery's picker as it was on 2026-12-13 (AngularJS, classes "mwc-").
 */
(function () {
  "use strict";

  const SITE = "https://mmukidi.github.io/goldie-lottery";
  const LOGIC_VERSION = 2;

  // ---------------------------------------------------------------- page check + loader
  const PATH = location.pathname.toLowerCase();
  if (!/^\/(powerball|mega-?millions)\/?$/.test(PATH)) return;
  if (window.__goldieStarted) return;               // only one copy runs per page

  if (!window.__goldieRemote) {
    // Built-in copy: try the site's latest logic first.
    window.__goldieRemote = "trying";
    fetch(`${SITE}/goldie-cart.js?t=${Date.now()}`, { cache: "no-store" })
      .then((r) => (r.ok ? r.text() : Promise.reject(new Error(`HTTP ${r.status}`))))
      .then((code) => {
        if (!/LOGIC_VERSION/.test(code)) throw new Error("not the Goldie script");
        window.__goldieRemote = "site";
        (0, eval)(code);                            // runs the site copy (it skips this block)
        if (!window.__goldieStarted) throw new Error("site copy did not start");
      })
      .catch(() => { window.__goldieRemote = "built-in"; start(); });
    return;
  }
  start();

  function start() {
  if (window.__goldieStarted) return;
  window.__goldieStarted = true;

  const PICKS_URL = `${SITE}/picks.json`;
  const GAME = PATH.startsWith("/mega") ? "megamillions" : "powerball";
  const LABEL = GAME === "megamillions" ? "Mega Millions" : "Powerball";
  const BONUS = GAME === "megamillions" ? "Mega Ball" : "Powerball";
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
  const pad = (n) => String(n).padStart(2, "0");
  const lineText = (l) => `${l.whites.map(pad).join(" ")} + ${pad(l.bonus)}`;
  const visible = (e) => !!(e && e.offsetParent !== null);

  // ---------------------------------------------------------------- helpers
  async function waitFor(fn, what, timeout = 15000) {
    const start = Date.now();
    while (Date.now() - start < timeout) {
      let value = null;
      try { value = fn(); } catch (e) { value = null; }
      if (value) return value;
      await sleep(200);
    }
    throw new Error(`Timed out waiting for ${what}.`);
  }

  // Only the visible picker counts: NC Lottery leaves hidden copies in the page.
  const container = () => [...document.querySelectorAll(".mwc-dbg-game-container")].find(visible) || null;
  const whitesGrid = () => { const c = container(); return c && c.querySelector(".mwc-line-open-web.mwc-slots"); };
  const bonusGrid = () => { const c = container(); return c && c.querySelector(".mwc-line-open-web.mwc-eslots"); };
  const rows = () => [...container().querySelectorAll("mwc-dbg-game-line-closed-web")];
  const rowValues = (row) => [...row.querySelectorAll("input")].map((i) => i.value.trim()).filter(Boolean);
  const activeRow = () => rows().findIndex((r) => r.querySelector(".mwc-line-closed-web.mwc-selected"));
  const cartItems = () => {
    try { return window.ng_fw.getShoppingCart().items || []; } catch (e) { return null; }
  };
  const cartLines = () => (cartItems() || []).flatMap((item) =>
    (item.games || []).filter((g) => (g.CSGameCode || "").toLowerCase().replace(/\s/g, "") === GAME)
      .flatMap((g) => (g.lines || []).map((l) => (l.playerSelection || {}))))
    .map((sel) => `${(sel.Base || []).join("-")}+${(sel.Extra || []).join("-")}`);
  const lineKey = (l) => `${l.whites.join("-")}+${l.bonus}`;

  function closeEverything() {
    for (const fn of ["closeAllWidgets", "closeAllGames", "closeAllPopups"]) {
      try { window.ng_fw[fn] && window.ng_fw[fn](); } catch (e) { /* ignore */ }
    }
  }

  // ---------------------------------------------------------------- the picker
  function gameId() {
    const link = [...document.querySelectorAll("a")].find((a) => /loadGame\(\d+\)/.test(a.href || ""));
    const match = link && link.href.match(/loadGame\((\d+)\)/);
    if (!match) throw new Error("Could not find the Buy Online link on this page.");
    return Number(match[1]);
  }

  async function openPicker() {
    closeEverything();
    await sleep(600);
    await waitFor(() => window.ng_fw && window.ng_fw.loadGame, "NC Lottery's game loader");
    window.ng_fw.loadGame(gameId());
    // A Quick Pick chooser opens first; "Build My Numbers" opens the number picker.
    const found = await waitFor(() => whitesGrid() ||
      [...document.querySelectorAll("span,button,a")].find((e) => visible(e) && /^\s*Build My Numbers\s*$/i.test(e.textContent)),
      "the Build My Numbers button");
    if (!whitesGrid()) found.click();
    await waitFor(() => whitesGrid() && bonusGrid(), "the number picker");
    await sleep(400);
  }

  function pickerDrawDate() {
    const text = container() ? (container().closest(".mwc-widget__body, body") || document.body).innerText : "";
    const m = (text || document.body.innerText).match(/NEXT DRAW:\s*\w{3},\s*(\w{3})\s+(\d{1,2}),\s*(\d{4})/i);
    if (!m) return null;
    const month = "JanFebMarAprMayJunJulAugSepOctNovDec".indexOf(m[1].slice(0, 3)) / 3 + 1;
    return `${m[3]}-${pad(month)}-${pad(m[2])}`;
  }

  function ticketOptions() {
    const sel = container().querySelector("select[ng-model=numberOfLine]");
    if (!sel) throw new Error("The picker has no Number Of Tickets menu.");
    return [...sel.options].map((o) => ({ o, n: parseInt(o.text, 10) })).filter((x) => x.n > 0);
  }

  function setSelect(model, matcher, label) {
    const sel = container().querySelector(`select[ng-model=${model}]`);
    if (!sel) throw new Error(`The picker has no ${label} menu.`);
    const opt = [...sel.options].find(matcher);
    if (!opt) throw new Error(`The ${label} menu has no option for this.`);
    if (sel.value !== opt.value) { sel.value = opt.value; sel.dispatchEvent(new Event("change", { bubbles: true })); }
  }

  async function activate(k) {
    const target = rows()[k] && rows()[k].querySelector(".mwc-line-closed-web");
    if (!target) throw new Error(`Ticket ${k + 1} is missing in the picker.`);
    target.click();
    await waitFor(() => activeRow() === k, `ticket ${k + 1} to become active`, 4000);
  }

  async function wipeActive() {
    for (const td of [...container().querySelectorAll(".mwc-line-open-web td.mwc-active")]) {
      td.click(); await sleep(60);
    }
  }

  async function fillBatch(lines) {
    setSelect("futureDraws", (o) => o.text.trim() === "Next Draw", "Number Of Draws");
    setSelect("numberOfLine", (o) => parseInt(o.text, 10) === lines.length, "Number Of Tickets");
    await waitFor(() => rows().length === lines.length, `${lines.length} ticket rows`, 5000);
    for (let k = 0; k < lines.length; k++) {
      const line = lines[k];
      await activate(k);
      await wipeActive();
      for (const n of line.whites) {
        const cell = whitesGrid().querySelector(`td[n="${n}"]`);
        if (!cell) throw new Error(`No white ball ${n} in the picker.`);
        cell.click(); await sleep(90);
      }
      const b = bonusGrid().querySelector(`td[n="${line.bonus}"]`);
      if (!b) throw new Error(`No ${BONUS} ${line.bonus} in the picker.`);
      b.click(); await sleep(250);
    }
    await sleep(300);
    const got = rows().map((r) => rowValues(r).join(" "));
    const want = lines.map((l) => [...l.whites, l.bonus].join(" "));
    for (let k = 0; k < lines.length; k++) {
      if (got[k] !== want[k]) throw new Error(`Ticket ${k + 1} shows "${got[k]}" instead of ${want[k]}. Nothing was added.`);
    }
  }

  // ---------------------------------------------------------------- add-ons + cart
  const upsellContinue = () => [...document.querySelectorAll(
    ".mwc-dbg-game-upsell-widget button, .mwc-dbg-game-upsell-container button")]
    .find((b) => visible(b) && /^\s*continue\s*$/i.test(b.textContent));

  async function setAddon(cls, wanted) {
    const box = [...document.querySelectorAll(`.mwc-dbg-game-upsell-addon.${cls}`)].find(visible);
    const toggle = box && box.querySelector("[aria-checked]");
    if (!toggle) return null;
    if ((toggle.getAttribute("aria-checked") === "true") !== wanted) { toggle.click(); await sleep(300); }
    return (toggle.getAttribute("aria-checked") === "true") === wanted;
  }

  async function addBatch(lines, powerPlay) {
    const before = (cartItems() || []).length;
    const button = [...container().querySelectorAll("button.mwc-add-to-cart")].find(visible);
    if (!button || button.disabled) throw new Error("The Add To Cart button is not available.");
    button.click();
    const step = await waitFor(() => {
      const items = cartItems();
      if (items && items.length > before) return "added";
      return upsellContinue() ? "addons" : null;
    }, "NC Lottery's add-ons step or the cart (if NC Lottery asked you to sign in, sign in and run again)");
    if (step === "addons") {
      const pp = await setAddon("mwc-addon-powerplay", powerPlay);
      if (powerPlay && pp === null) log("Power Play option not shown; left as is.");
      await setAddon("mwc-addon-doubleplay", false);
      upsellContinue().click();
      await waitFor(() => { const items = cartItems(); return items && items.length > before; },
        "the cart to update after Continue");
    }
    await sleep(700);
    const inCart = cartLines();
    const missing = lines.filter((l) => !inCart.includes(lineKey(l)));
    if (missing.length) throw new Error(`The cart is missing ${missing.map(lineText).join(", ")}.`);
  }

  function batches(n, sizes) {
    // Split n lines into ticket counts NC Lottery offers (1-5, 8, 10, ...), largest first.
    const out = [];
    let left = n;
    const usable = sizes.filter((s) => s <= 10).sort((a, b) => b - a);
    while (left > 0) {
      const size = usable.find((s) => s <= left) || 1;
      out.push(size); left -= size;
    }
    return out;
  }

  // ---------------------------------------------------------------- the run
  async function run(draw, lines, { dryRun = false, powerPlay = false } = {}) {
    const already = cartLines();
    const todo = lines.filter((l) => !already.includes(lineKey(l)));
    for (const l of lines) if (already.includes(lineKey(l))) log(`Already in your cart: ${lineText(l)} (skipped).`);
    if (!todo.length) { log("Nothing to add."); return; }

    log(`Opening the ${LABEL} picker…`);
    await openPicker();
    const shown = pickerDrawDate();
    if (shown && shown !== draw.date) {
      closeEverything();
      await sleep(800);
      throw new Error(`NC Lottery's next draw is ${shown}, but these picks are for ${draw.date}. Nothing added.`);
    }
    const sizes = batches(todo.length, ticketOptions().map((x) => x.n));
    let i = 0;
    for (const size of sizes) {
      const part = todo.slice(i, i + size);
      i += size;
      if (!whitesGrid()) await openPicker();
      await fillBatch(part);
      if (dryRun) {
        log(`Dry run: filled and checked ${part.map(lineText).join(", ")}. Not added.`);
        await wipeAll(part.length);
        continue;
      }
      await addBatch(part, powerPlay);
      log(`Added ${part.length === 1 ? "1 line" : `${part.length} lines`}: ${part.map(lineText).join(", ")}.`);
      closeEverything();
      await sleep(600);
    }
    closeEverything();
    if (dryRun) { log("Dry run finished. Your cart was not changed."); return; }
    log(`Done. ${todo.length === 1 ? "1 line" : `${todo.length} lines`} added. Review the cart and buy before the cutoff.`);
    try { window.ng_fw.showShoppingCart && window.ng_fw.showShoppingCart(); } catch (e) { /* ignore */ }
  }

  async function wipeAll(count) {
    for (let k = 0; k < count; k++) { await activate(k); await wipeActive(); }
  }

  // ---------------------------------------------------------------- the panel
  let logBox;
  function log(text) {
    if (!logBox) return;
    const p = document.createElement("div");
    p.textContent = text;
    logBox.appendChild(p);
    logBox.scrollTop = logBox.scrollHeight;
  }
  function el(tag, style, text) {
    const e = document.createElement(tag);
    if (style) e.style.cssText = style;
    if (text !== undefined) e.textContent = text;
    return e;
  }

  async function buildPanel() {
    const panel = el("div", "position:fixed;left:12px;bottom:12px;z-index:2147483647;width:320px;" +
      "background:#fff;color:#1c1917;border:2px solid #1c1917;border-radius:14px;padding:12px;" +
      "font:13px/1.4 system-ui,sans-serif;box-shadow:0 8px 30px rgba(0,0,0,.25)");
    panel.id = "goldie-panel";
    const head = el("div", "display:flex;justify-content:space-between;align-items:center;margin-bottom:4px");
    head.appendChild(el("strong", "font-size:14px", `Goldie picks · ${LABEL}`));
    const hide = el("button", "border:0;background:none;font-size:18px;cursor:pointer", "×");
    hide.title = "Hide";
    hide.onclick = () => panel.remove();
    head.appendChild(hide);
    panel.appendChild(head);
    const body = el("div");
    panel.appendChild(body);
    logBox = el("div", "max-height:120px;overflow:auto;font-size:12px;color:#44403c;margin-top:8px");
    panel.appendChild(logBox);
    panel.appendChild(el("div", "font-size:10px;color:#a8a29e;margin-top:4px",
      `logic v${LOGIC_VERSION} · ${window.__goldieRemote === "site" ? "from the site" : "built-in copy"}`));
    document.body.appendChild(panel);

    let feed;
    try {
      const res = await fetch(`${PICKS_URL}?t=${Date.now()}`, { cache: "no-store" });
      feed = await res.json();
    } catch (e) {
      body.textContent = "Could not load picks.json from the Goldie site.";
      return;
    }
    const draw = (feed.draws || []).find((d) => d.game === GAME);
    if (!draw || !(draw.lines || []).length) { body.textContent = "No logged picks for the next draw yet."; return; }
    const plan = draw.plan || {};
    const planned = (draw.lines || []).filter((l) => l.played).sort((a, b) => (a.rank || 99) - (b.rank || 99));
    const price = plan.price || (GAME === "megamillions" ? 5 : 2);

    const info = el("div", "background:#f5f5f4;border-radius:10px;padding:8px;margin-bottom:6px;font-size:12px");
    info.appendChild(el("div", "font-weight:700;font-size:13px",
      `Plan: play ${planned.length} line${planned.length === 1 ? "" : "s"} on ${draw.date} ($${planned.length * price})`));
    info.appendChild(el("div", "", `${plan.jackpot ? `Jackpot ${plan.jackpot}` : "Jackpot unknown"}${plan.cash ? ` (cash ${plan.cash})` : ""}. ${plan.rule || ""}`));
    if ((plan.drawings || 1) > 1 && (plan.dates || []).length > 1) {
      info.appendChild(el("div", "color:#92400e", `The plan also covers ${plan.dates.slice(1).join(", ")}. Those picks are logged on their own day; run this again then.`));
    }
    info.appendChild(el("div", "color:#57534e", `Order of play: ${(plan.order || []).join(" → ") || "—"}. Sales close ${draw.cutoff || "10:00 PM ET"}.`));
    body.appendChild(info);

    const boxes = [];
    const status = el("div", "font-size:12px;margin-top:4px");
    let pp = null;
    const refresh = () => {
      const n = boxes.filter(([cb]) => cb.checked).length;
      const off = n !== planned.length;
      const each = price + (pp && pp.checked ? 1 : 0);
      status.textContent = `${n} ticked · $${n * each}${pp && pp.checked ? " with Power Play" : ""}` +
        `${off ? ` · plan says ${planned.length}` : " · matches the plan"}`;
      status.style.color = off ? "#b45309" : "#15803d";
    };
    for (const line of draw.lines) {
      const row = el("label", "display:flex;gap:8px;align-items:center;padding:2px 0;cursor:pointer");
      const cb = el("input"); cb.type = "checkbox"; cb.checked = !!line.played; cb.onchange = refresh;
      row.appendChild(cb);
      const t = el("span", "font-variant-numeric:tabular-nums");
      t.appendChild(el("b", "", lineText(line)));
      t.appendChild(el("span", "color:#78716c;font-size:11px", ` ${line.strategy}${line.played ? ` · plan #${line.rank}` : ""}`));
      row.appendChild(t);
      body.appendChild(row);
      boxes.push([cb, line]);
    }
    body.appendChild(status);
    refresh();

    if (GAME === "powerball") {
      const ppRow = el("label", "display:flex;gap:6px;align-items:center;font-size:12px;color:#57534e;margin-top:4px");
      pp = el("input"); pp.type = "checkbox"; pp.onchange = refresh;
      ppRow.appendChild(pp);
      ppRow.appendChild(el("span", "", "Add Power Play (+$1 per line)"));
      body.appendChild(ppRow);
    }
    const buttons = el("div", "display:flex;gap:8px;margin-top:8px");
    const go = el("button", "flex:1;padding:8px;border-radius:999px;border:0;background:#1c1917;color:#fff;font-weight:700;cursor:pointer", "Add ticked lines to cart");
    const dry = el("button", "padding:8px 10px;border-radius:999px;border:1px solid #1c1917;background:#fff;color:#1c1917;cursor:pointer", "Dry run");
    buttons.appendChild(go); buttons.appendChild(dry);
    body.appendChild(buttons);
    body.appendChild(el("div", "font-size:11px;color:#78716c;margin-top:6px",
      "Adds to the cart only. It never checks out; review the cart and buy yourself."));

    async function startRun(dryRun) {
      const chosen = boxes.filter(([cb]) => cb.checked).map(([, line]) => line)
        .sort((a, b) => (a.rank || 99) - (b.rank || 99));      // plan order first
      if (!chosen.length) { log("Tick at least one line."); return; }
      go.disabled = dry.disabled = true;
      body.style.display = "none";                  // keep NC Lottery's buttons clear
      try { await run(draw, chosen, { dryRun, powerPlay: !!(pp && pp.checked) }); }
      catch (e) { log(`Stopped: ${e.message}`); closeEverything(); await sleep(800); }
      finally { go.disabled = dry.disabled = false; body.style.display = ""; }
    }
    go.onclick = () => startRun(false);
    dry.onclick = () => startRun(true);
  }

  window.goldieFill = { run, openPicker, fillBatch, addBatch, cartLines, batches, closeEverything, LOGIC_VERSION };
  buildPanel();
  }
})();
