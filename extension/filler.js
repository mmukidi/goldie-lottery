/*
 * Goldie picks → NC Lottery cart: the page script.
 *
 * Runs on nclottery.com's Powerball and Mega Millions pages. A panel shows the next
 * draw's Goldie lines and the spending plan from the site's code (how many lines,
 * which ones, why), plus a "My numbers" box for your own lines. "Add ticked lines to
 * cart" puts every ticked line on one NC Lottery ticket set, answers the Power Play /
 * Double Play step, and checks the cart. It never checks out.
 *
 * Data comes through the extension (bridge.js → background.js), never by fetching from
 * the page. If the site's logic (goldie-cart.js) is newer than this copy, it is used.
 *
 * Built against NC Lottery's picker as it was on 2026-12-13 (AngularJS, classes "mwc-").
 */
(function () {
  "use strict";

  const SITE = "https://mmukidi.github.io/goldie-lottery";
  const LOGIC_VERSION = 5;

  // ---------------------------------------------------------------- page check + loader
  const PATH = location.pathname.toLowerCase();
  if (!/^\/(powerball|mega-?millions)\/?$/.test(PATH)) return;
  if (window.__goldieStarted) return;               // only one copy runs per page

  // Ask the extension (bridge.js → background.js) to load "picks" or "logic".
  // The bridge may start a moment after this script, so the request is repeated.
  function request(what, timeout = 12000) {
    return new Promise((resolve) => {
      const id = `${what}-${Date.now()}-${Math.random().toString(36).slice(2)}`;
      let done = false;
      const finish = (result) => {
        if (done) return;
        done = true;
        window.removeEventListener("message", onReply);
        clearInterval(again); clearTimeout(giveUp);
        resolve(result);
      };
      const onReply = (ev) => {
        if (ev.source === window && ev.data && ev.data.goldieReply && ev.data.id === id) finish(ev.data.result);
      };
      window.addEventListener("message", onReply);
      const send = () => window.postMessage({ goldieRequest: true, id, what }, "*");
      send();
      const again = setInterval(send, 1500);
      const giveUp = setTimeout(() => finish({ ok: false, errors: [
        "the extension did not answer (open chrome://extensions, reload Goldie, then reload this page)"] }), timeout);
    });
  }

  if (!window.__goldieRemote) {
    // Built-in copy: use the site's logic only when it is newer than this one.
    window.__goldieRemote = "checking";
    request("logic", 8000).then((res) => {
      if (res && res.ok && res.data && res.data.version > LOGIC_VERSION) {
        try {
          window.__goldieRemote = "site";
          (0, eval)(res.data.code);                 // the site copy skips this block
          if (window.__goldieStarted) return;
        } catch (e) { /* fall through to the built-in copy */ }
      }
      window.__goldieRemote = "built-in";
      start();
    });
    return;
  }
  start();

  function start() {
  if (window.__goldieStarted) return;
  window.__goldieStarted = true;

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
    if (!draw.date) log(`Using NC Lottery's next draw${shown ? ` (${shown})` : ""}.`);
    if (draw.date && shown && shown !== draw.date) {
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

  // ---------------------------------------------------------------- my numbers
  // Range for each game (current matrix): Powerball 5 of 1-69 + 1 of 1-26;
  // Mega Millions 5 of 1-70 + 1 of 1-24.
  const RANGE = GAME === "megamillions" ? { white: 70, bonus: 24 } : { white: 69, bonus: 26 };

  /**
   * Read one line typed by a person. Accepts "3 21 42 44 58 + 23", "3,21,42,44,58 PB 23",
   * "03-21-42-44-58 mb 7" or just six numbers (the last is the bonus ball).
   * Returns { line } or { error }.
   */
  function parseLine(text, range = RANGE) {
    const raw = String(text || "").trim();
    if (!raw) return { error: "Empty line." };
    const split = raw.split(/\+|\b(?:pb|powerball|mb|mega\s*ball|mega|bonus)\b/i);
    let whites, bonus;
    const nums = (s) => (s.match(/\d+/g) || []).map(Number);
    if (split.length > 1) {
      whites = nums(split.slice(0, -1).join(" "));
      const b = nums(split[split.length - 1]);
      if (b.length !== 1) return { error: `Put exactly one ${BONUS} after "+" (found ${b.length}).` };
      bonus = b[0];
    } else {
      const all = nums(raw);
      if (all.length !== 6) return { error: `Enter 5 numbers and 1 ${BONUS} (found ${all.length} number${all.length === 1 ? "" : "s"}).` };
      whites = all.slice(0, 5); bonus = all[5];
    }
    if (whites.length !== 5) return { error: `Enter exactly 5 white balls (found ${whites.length}).` };
    const bad = whites.filter((n) => n < 1 || n > range.white);
    if (bad.length) return { error: `White balls must be 1-${range.white} (${bad.join(", ")} is out of range).` };
    if (new Set(whites).size !== 5) return { error: "The 5 white balls must all be different." };
    if (bonus < 1 || bonus > range.bonus) return { error: `${BONUS} must be 1-${range.bonus} (${bonus} is out of range).` };
    return { line: { whites: [...whites].sort((a, b) => a - b), bonus, strategy: "My numbers", mine: true } };
  }

  /** Several lines at once: new lines or ";" separate them. */
  function parseMany(text, range = RANGE) {
    return String(text || "").split(/[\n;]+/).map((s) => s.trim()).filter(Boolean)
      .map((s) => ({ text: s, ...parseLine(s, range) }));
  }

  const SAVE_KEY = `goldie-my-numbers-${GAME}`;
  function loadSaved() {
    try { return (JSON.parse(localStorage.getItem(SAVE_KEY) || "[]") || []).filter((l) => parseLine(lineText(l)).line); }
    catch (e) { return []; }
  }
  function storeSaved(lines) {
    try { localStorage.setItem(SAVE_KEY, JSON.stringify(lines.map((l) => ({ whites: l.whites, bonus: l.bonus })))); }
    catch (e) { /* ignore */ }
  }

  /**
   * How a line would have done on every draw of the past year, using the site's
   * prize table. Returns null when there is no history.
   */
  function pastYear(line, draw) {
    const hist = (draw && draw.past_year) || [];
    const prizes = (draw && draw.prizes) || [];
    if (!hist.length || !prizes.length) return null;
    const mine = new Set(line.whites);
    let won = 0, wins = 0, jackpots = 0, best = null, twoPlus = 0;
    for (const [date, whites, bonus] of hist) {
      const w = whites.filter((n) => mine.has(n)).length;
      const b = bonus === line.bonus;
      if (w >= 2) twoPlus++;
      const tier = prizes.find((p) => p.whites === w && p.bonus === b);
      if (tier) { wins++; if (tier.amount == null) jackpots++; else won += tier.amount; }
      const rank = w * 2 + (b ? 1 : 0);
      if (!best || rank > best.rank || (rank === best.rank && date > best.date)) best = { rank, w, b, date };
    }
    const price = (draw.plan && draw.plan.price) || (GAME === "megamillions" ? 5 : 2);
    return { draws: hist.length, wins, won, jackpots, twoPlus, best, cost: hist.length * price };
  }
  function pastYearText(r) {
    if (!r) return "";
    const best = r.best && (r.best.w || r.best.b)
      ? `best ${r.best.w} white${r.best.w === 1 ? "" : "s"}${r.best.b ? ` + ${BONUS}` : ""} on ${r.best.date}`
      : "never matched a number";
    const money = r.jackpots ? `a JACKPOT plus $${r.won}` : `$${r.won.toLocaleString()}`;
    return `Past year (${r.draws} draws): ${best}; 2+ whites ${r.twoPlus}×; ` +
      `would have won ${money} on $${r.cost.toLocaleString()} of tickets.`;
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
  function el(tag, cls, text) {
    const e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text !== undefined) e.textContent = text;
    return e;
  }
  function balls(line) {
    const wrap = el("span", "gp-balls");
    for (const n of line.whites) wrap.appendChild(el("span", "gp-ball", pad(n)));
    wrap.appendChild(el("span", "gp-ball gp-bonus", pad(line.bonus)));
    return wrap;
  }

  const ACCENT = GAME === "megamillions" ? "#d4a017" : "#d6202f";
  const CSS = `
  #goldie-panel{position:fixed;left:12px;bottom:12px;z-index:2147483647;width:350px;max-height:calc(100vh - 24px);
    display:flex;flex-direction:column;background:#fff;color:#1c1917;border-radius:16px;
    box-shadow:0 12px 40px rgba(0,0,0,.28);font:13px/1.4 system-ui,-apple-system,sans-serif;overflow:hidden}
  #goldie-panel *{box-sizing:border-box}
  #goldie-panel .gp-head{display:flex;align-items:center;gap:8px;padding:10px 12px;background:${ACCENT};color:#fff}
  #goldie-panel .gp-head strong{flex:1;font-size:14px}
  #goldie-panel .gp-icon{border:0;background:rgba(255,255,255,.2);color:#fff;width:26px;height:26px;border-radius:8px;cursor:pointer;font-size:15px;line-height:1}
  #goldie-panel .gp-body{padding:10px 12px;overflow:auto}
  #goldie-panel .gp-plan{background:#f5f5f4;border-radius:12px;padding:8px 10px;font-size:12px;margin-bottom:8px}
  #goldie-panel .gp-plan b{font-size:13px}
  #goldie-panel .gp-plan.gp-error{background:#fef2f2}
  #goldie-panel .gp-wheel{color:#065f46;margin:2px 0}
  #goldie-panel .gp-past{display:block;font-size:11px;color:#57534e;margin-top:1px}
  #goldie-panel .gp-muted{color:#78716c;font-size:11px}
  #goldie-panel .gp-warn{color:#92400e}
  #goldie-panel h4{margin:10px 0 4px;font-size:11px;letter-spacing:.06em;text-transform:uppercase;color:#57534e}
  #goldie-panel .gp-row{display:flex;align-items:center;gap:8px;padding:5px 6px;border-radius:10px;cursor:pointer}
  #goldie-panel .gp-row:hover{background:#fafaf9}
  #goldie-panel .gp-row input{width:16px;height:16px;accent-color:${ACCENT};flex:none}
  #goldie-panel .gp-row .gp-name{display:block;font-size:11px;color:#78716c}
  #goldie-panel .gp-row .gp-x{margin-left:auto;border:0;background:none;color:#a8a29e;cursor:pointer;font-size:16px}
  #goldie-panel .gp-balls{display:inline-flex;gap:3px}
  #goldie-panel .gp-ball{display:inline-grid;place-items:center;width:23px;height:23px;border-radius:50%;
    border:1.5px solid #d6d3d1;font-size:11px;font-weight:700;font-variant-numeric:tabular-nums}
  #goldie-panel .gp-bonus{background:${ACCENT};border-color:${ACCENT};color:#fff}
  #goldie-panel .gp-entry{display:flex;gap:6px}
  #goldie-panel .gp-entry textarea{flex:1;resize:vertical;min-height:34px;max-height:90px;border:1.5px solid #d6d3d1;border-radius:10px;
    padding:7px 9px;font:13px/1.3 ui-monospace,Menlo,monospace}
  #goldie-panel .gp-entry textarea:focus{outline:none;border-color:#1c1917}
  #goldie-panel .gp-entry textarea.gp-bad{border-color:#dc2626}
  #goldie-panel .gp-help{font-size:11px;color:#78716c;margin-top:3px}
  #goldie-panel .gp-feedback{font-size:12px;margin-top:4px;min-height:16px}
  #goldie-panel .gp-feedback .gp-ok{color:#15803d}
  #goldie-panel .gp-feedback .gp-err{color:#dc2626}
  #goldie-panel .gp-small{display:flex;align-items:center;gap:6px;font-size:12px;color:#57534e;margin-top:4px;cursor:pointer}
  #goldie-panel .gp-btn{border:0;border-radius:999px;padding:9px 12px;font-weight:700;cursor:pointer}
  #goldie-panel .gp-primary{background:#1c1917;color:#fff;flex:1}
  #goldie-panel .gp-secondary{background:#fff;color:#1c1917;border:1.5px solid #1c1917}
  #goldie-panel .gp-add{background:${ACCENT};color:#fff;padding:0 14px}
  #goldie-panel .gp-btn:disabled{opacity:.45;cursor:default}
  #goldie-panel .gp-foot{border-top:1px solid #e7e5e4;padding:10px 12px;background:#fff}
  #goldie-panel .gp-total{font-size:12px;margin-bottom:8px}
  #goldie-panel .gp-log{max-height:110px;overflow:auto;font-size:12px;color:#44403c;margin-top:8px}
  #goldie-panel .gp-log:empty{display:none}
  #goldie-panel .gp-more{border:0;background:none;color:#57534e;font-size:12px;cursor:pointer;padding:4px 6px;text-decoration:underline}
  #goldie-panel.gp-min .gp-body,#goldie-panel.gp-min .gp-foot{display:none}
  `;

  async function buildPanel() {
    const style = el("style"); style.textContent = CSS; document.head.appendChild(style);
    const panel = el("div"); panel.id = "goldie-panel";
    const head = el("div", "gp-head");
    head.appendChild(el("strong", "", `Goldie picks · ${LABEL}`));
    const min = el("button", "gp-icon", "–"); min.title = "Minimise";
    min.onclick = () => { panel.classList.toggle("gp-min"); min.textContent = panel.classList.contains("gp-min") ? "+" : "–"; };
    const close = el("button", "gp-icon", "×"); close.title = "Hide until the page reloads";
    close.onclick = () => panel.remove();
    head.appendChild(min); head.appendChild(close);
    const body = el("div", "gp-body");
    const foot = el("div", "gp-foot");
    panel.appendChild(head); panel.appendChild(body); panel.appendChild(foot);
    document.body.appendChild(panel);

    const loaded = await request("picks");
    const feed = loaded && loaded.ok ? loaded.data : null;
    const draw = feed && (feed.draws || []).find((d) => d.game === GAME);
    const plan = (draw && draw.plan) || {};
    const price = plan.price || (GAME === "megamillions" ? 5 : 2);
    const picks = (draw && draw.lines) || [];
    const planned = picks.filter((l) => l.played).sort((a, b) => (a.rank || 99) - (b.rank || 99));

    // ---- plan card
    const card = el("div", "gp-plan");
    if (!draw) {
      card.classList.add("gp-error");
      card.appendChild(el("b", "", feed ? `No Goldie picks for the next ${LABEL} draw yet.` : "Couldn't load today's Goldie picks."));
      if (!feed) {
        const why = (loaded && loaded.errors || []).join("; ");
        card.appendChild(el("div", "gp-muted", why ? `Tried: ${why}.` : ""));
      }
      card.appendChild(el("div", "", "You can still add your own numbers below; they go on NC Lottery's next draw."));
      const retry = el("button", "gp-btn gp-secondary", "Retry");
      retry.style.marginTop = "6px";
      retry.onclick = () => { panel.remove(); style.remove(); buildPanel(); };
      card.appendChild(retry);
    } else {
      card.appendChild(el("b", "", `Plan: ${planned.length} line${planned.length === 1 ? "" : "s"} on ${draw.date} · $${planned.length * price}`));
      card.appendChild(el("div", "", `${plan.jackpot ? `Jackpot ${plan.jackpot}` : "Jackpot not known"}${plan.cash ? ` (cash ${plan.cash})` : ""}. ${plan.rule || ""}`));
      if ((plan.drawings || 1) > 1 && (plan.dates || []).length > 1) {
        card.appendChild(el("div", "gp-warn", `The plan also covers ${plan.dates.slice(1).join(", ")}. Those picks are logged on their own day; run this again then.`));
      }
      if (plan.wheel) card.appendChild(el("div", "gp-wheel", `Wheel: ${plan.wheel}`));
      if ((plan.order || []).length) card.appendChild(el("div", "gp-muted", `Order: ${plan.order.join(" → ")}`));
      card.appendChild(el("div", "gp-muted", `Sales close ${draw.cutoff || "10:00 PM ET"}.`));
    }
    body.appendChild(card);

    // ---- logged picks
    const rows = [];                // [checkbox, line, kind]
    const pickList = el("div");
    if (picks.length) {
      body.appendChild(el("h4", "", `Goldie picks for ${draw.date}`));
      // Planned lines first; the other logged lines sit behind a toggle to keep the panel short.
      for (const line of planned) pickList.appendChild(makeRow(line, true, "pick"));
      const others = picks.filter((l) => !l.played);
      if (others.length) {
        const more = el("div"); more.style.display = "none";
        for (const line of others) more.appendChild(makeRow(line, false, "pick"));
        const toggle = el("button", "gp-more", `Show ${others.length} other pick${others.length === 1 ? "" : "s"}`);
        toggle.onclick = () => {
          const open = more.style.display === "none";
          more.style.display = open ? "" : "none";
          toggle.textContent = open ? "Hide other picks" : `Show ${others.length} other pick${others.length === 1 ? "" : "s"}`;
        };
        pickList.appendChild(toggle); pickList.appendChild(more);
      }
      body.appendChild(pickList);
    }

    // ---- my numbers
    body.appendChild(el("h4", "", "My numbers"));
    const entry = el("div", "gp-entry");
    const input = el("textarea");
    input.rows = 1;
    input.placeholder = GAME === "megamillions" ? "e.g. 7 14 21 35 62 + 9" : "e.g. 7 14 21 35 62 + 9";
    input.setAttribute("aria-label", `Your numbers: 5 white balls and a ${BONUS}`);
    const addBtn = el("button", "gp-btn gp-add", "Add");
    entry.appendChild(input); entry.appendChild(addBtn);
    body.appendChild(entry);
    body.appendChild(el("div", "gp-help",
      `5 numbers 1-${RANGE.white}, then + and the ${BONUS} 1-${RANGE.bonus}. Spaces or commas are fine; one line per row, or paste several.`));
    const feedback = el("div", "gp-feedback");
    body.appendChild(feedback);
    const mineList = el("div");
    body.appendChild(mineList);
    const keepRow = el("label", "gp-small");
    const keep = el("input"); keep.type = "checkbox";
    keep.checked = localStorage.getItem(`${SAVE_KEY}-keep`) !== "0";
    keepRow.appendChild(keep); keepRow.appendChild(el("span", "", "Remember my numbers for future draws"));
    body.appendChild(keepRow);

    function mineLines() { return rows.filter((r) => r[2] === "mine").map((r) => r[1]); }
    function persist() {
      try { localStorage.setItem(`${SAVE_KEY}-keep`, keep.checked ? "1" : "0"); } catch (e) { /* ignore */ }
      storeSaved(keep.checked ? mineLines() : []);
    }
    keep.onchange = persist;

    function makeRow(line, checked, kind) {
      const row = el("label", "gp-row");
      const cb = el("input"); cb.type = "checkbox"; cb.checked = checked; cb.onchange = refresh;
      row.appendChild(cb);
      const text = el("span");
      text.appendChild(balls(line));
      const name = kind === "mine" ? "My numbers" : `${line.strategy}${line.played ? ` · plan #${line.rank}` : ""}`;
      text.appendChild(el("span", "gp-name", name));
      if (kind === "mine") {
        const past = pastYearText(pastYear(line, draw));
        if (past) text.appendChild(el("span", "gp-past", past));
      }
      row.appendChild(text);
      const entryRef = [cb, line, kind, row];
      if (kind === "mine") {
        const x = el("button", "gp-x", "×"); x.title = "Remove";
        x.onclick = (ev) => { ev.preventDefault(); row.remove(); rows.splice(rows.indexOf(entryRef), 1); persist(); refresh(); };
        row.appendChild(x);
      }
      rows.push(entryRef);
      return row;
    }

    function preview() {
      const parsed = parseMany(input.value);
      feedback.textContent = "";
      input.classList.toggle("gp-bad", parsed.some((p) => p.error));
      addBtn.disabled = !parsed.length || parsed.some((p) => p.error);
      for (const p of parsed) {
        const d = el("div");
        if (p.error) d.appendChild(el("span", "gp-err", `“${p.text}”: ${p.error}`));
        else d.appendChild(el("span", "gp-ok", `Ready: ${lineText(p.line)}`));
        feedback.appendChild(d);
      }
      return parsed;
    }
    function addMine() {
      const parsed = preview();
      if (!parsed.length || parsed.some((p) => p.error)) return;
      const have = new Set(rows.map((r) => lineKey(r[1])));
      let added = 0, dupes = 0;
      for (const { line } of parsed) {
        if (have.has(lineKey(line))) { dupes++; continue; }
        have.add(lineKey(line));
        mineList.appendChild(makeRow(line, true, "mine"));
        added++;
      }
      input.value = ""; preview(); persist(); refresh();
      feedback.textContent = "";
      feedback.appendChild(el("span", "gp-ok",
        `Added ${added} line${added === 1 ? "" : "s"}${dupes ? ` (${dupes} already listed)` : ""}. Ticked for this draw.`));
      input.focus();
    }
    input.addEventListener("input", preview);
    input.addEventListener("keydown", (ev) => {
      if (ev.key === "Enter" && !ev.shiftKey) { ev.preventDefault(); addMine(); }
    });
    addBtn.onclick = addMine;
    addBtn.disabled = true;
    for (const line of loadSaved()) mineList.appendChild(makeRow({ ...line, strategy: "My numbers", mine: true }, true, "mine"));

    // ---- footer: totals, options, buttons, log
    const total = el("div", "gp-total");
    foot.appendChild(total);
    let pp = null;
    if (GAME === "powerball") {
      const ppRow = el("label", "gp-small");
      pp = el("input"); pp.type = "checkbox"; pp.onchange = refresh;
      ppRow.appendChild(pp); ppRow.appendChild(el("span", "", "Add Power Play (+$1 per line)"));
      foot.appendChild(ppRow);
    }
    const buttons = el("div", "");
    buttons.style.cssText = "display:flex;gap:8px;margin-top:8px";
    const go = el("button", "gp-btn gp-primary", "Add ticked lines to cart");
    const dry = el("button", "gp-btn gp-secondary", "Dry run");
    buttons.appendChild(go); buttons.appendChild(dry);
    foot.appendChild(buttons);
    foot.appendChild(el("div", "gp-muted", "Adds to the cart only. It never checks out; review the cart and buy yourself."));
    logBox = el("div", "gp-log");
    foot.appendChild(logBox);
    foot.appendChild(el("div", "gp-muted",
      `logic v${LOGIC_VERSION} · ${window.__goldieRemote === "site" ? "from the site" : "built-in copy"}`));

    function refresh() {
      const picked = rows.filter((r) => r[0].checked);
      const planTicked = picked.filter((r) => r[2] === "pick" && r[1].played).length;
      const otherPicks = picked.filter((r) => r[2] === "pick" && !r[1].played).length;
      const mine = picked.filter((r) => r[2] === "mine").length;
      const each = price + (pp && pp.checked ? 1 : 0);
      const parts = [`Plan ${planTicked}/${planned.length}`];
      if (otherPicks) parts.push(`other picks ${otherPicks}`);
      if (mine) parts.push(`my numbers ${mine}`);
      total.textContent = `${parts.join(" · ")} → ${picked.length} line${picked.length === 1 ? "" : "s"}, $${picked.length * each}` +
        `${pp && pp.checked ? " with Power Play" : ""}`;
      total.style.color = planTicked !== planned.length ? "#b45309" : "#1c1917";
      go.disabled = dry.disabled = !picked.length;
    }
    refresh();

    async function startRun(dryRun) {
      const chosen = rows.filter((r) => r[0].checked)
        .sort((a, b) => ((a[1].rank || 99) - (b[1].rank || 99)) || (a[2] === "mine") - (b[2] === "mine"))
        .map((r) => r[1]);
      if (!chosen.length) { log("Tick at least one line."); return; }
      go.disabled = dry.disabled = true;
      body.style.display = "none";                  // keep NC Lottery's buttons clear
      try { await run(draw || { game: GAME, date: null }, chosen, { dryRun, powerPlay: !!(pp && pp.checked) }); }
      catch (e) { log(`Stopped: ${e.message}`); closeEverything(); await sleep(800); }
      finally { body.style.display = ""; refresh(); }
    }
    go.onclick = () => startRun(false);
    dry.onclick = () => startRun(true);
  }

  window.goldieFill = { request, pastYear, run, openPicker, fillBatch, addBatch, cartLines, batches, closeEverything, parseLine, parseMany, LOGIC_VERSION };
  buildPanel();
  }
})();
