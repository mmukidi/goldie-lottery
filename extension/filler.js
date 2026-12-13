/*
 * Goldie picks → NC Lottery cart.
 *
 * Runs on nclottery.com's Powerball and Mega Millions pages. Adds a small panel that
 * loads the day's picks from the Goldie site (picks.json), fills each chosen line into
 * NC Lottery's own number picker, checks the picker shows exactly those numbers and
 * the right draw date, and presses "Add To Cart". It never opens checkout or buys:
 * you review the cart and buy yourself.
 *
 * Built against the picker as it was on 2026-12-13 (an AngularJS widget whose classes
 * start with "mwc-"). If NC Lottery changes the page, the panel says which step failed
 * and adds nothing more.
 */
(function () {
  "use strict";

  const PICKS_URL = "https://mmukidi.github.io/goldie-lottery/picks.json";
  // Runs on every nclottery.com page but only acts on the two game pages (any letter case).
  const PATH = location.pathname.toLowerCase();
  if (!/^\/(powerball|mega-?millions)\/?$/.test(PATH)) return;
  const GAME = PATH.startsWith("/mega") ? "megamillions" : "powerball";
  const LABEL = GAME === "megamillions" ? "Mega Millions" : "Powerball";
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

  // ------------------------------------------------------------------ waiting helpers
  async function waitFor(fn, what, timeout = 15000) {
    const start = Date.now();
    while (Date.now() - start < timeout) {
      const value = fn();
      if (value) return value;
      await sleep(200);
    }
    throw new Error(`Timed out waiting for ${what}.`);
  }

  const container = () => document.querySelector(".mwc-dbg-game-container");
  const whitesGrid = () => container() && container().querySelector(".mwc-line-open-web.mwc-slots");
  const bonusGrid = () => container() && container().querySelector(".mwc-line-open-web.mwc-eslots");
  const cartCount = () => {
    try { return (window.ng_fw.getShoppingCart().items || []).length; } catch (e) { return null; }
  };

  // ------------------------------------------------------------------ the picker
  function buyOnlineGameId() {
    const link = [...document.querySelectorAll("a")].find((a) => /loadGame\(\d+\)/.test(a.href || ""));
    const match = link && link.href.match(/loadGame\((\d+)\)/);
    if (!match) throw new Error("Could not find the Buy Online link on this page.");
    return Number(match[1]);
  }

  async function openPicker() {
    if (whitesGrid()) return;
    await waitFor(() => window.ng_fw && window.ng_fw.loadGame, "the NC Lottery game loader");
    window.ng_fw.loadGame(buyOnlineGameId());
    // A Quick Pick chooser opens first; "Build My Numbers" opens the number picker.
    const build = await waitFor(
      () => whitesGrid() || [...document.querySelectorAll("span,button,a")]
        .find((e) => /^\s*Build My Numbers\s*$/i.test(e.textContent)),
      "the Build My Numbers button");
    if (!whitesGrid()) build.click();
    await waitFor(() => whitesGrid() && bonusGrid(), "the number picker");
    await sleep(400);
  }

  function nextDrawDate() {
    // The picker header reads like "NEXT DRAW: Mon, Dec 14, 2026".
    const text = document.body.innerText || "";
    const m = text.match(/NEXT DRAW:\s*\w{3},\s*(\w{3})\s+(\d{1,2}),\s*(\d{4})/i);
    if (!m) return null;
    const month = "JanFebMarAprMayJunJulAugSepOctNovDec".indexOf(m[1].slice(0, 3)) / 3 + 1;
    return `${m[3]}-${String(month).padStart(2, "0")}-${String(m[2]).padStart(2, "0")}`;
  }

  function setSelect(model, wanted) {
    const sel = container().querySelector(`select[ng-model=${model}]`);
    if (!sel) throw new Error(`The picker has no ${model} menu.`);
    const opt = [...sel.options].find((o) => o.text.trim() === wanted);
    if (!opt) throw new Error(`The ${model} menu has no "${wanted}" option.`);
    if (sel.value !== opt.value) {
      sel.value = opt.value;
      sel.dispatchEvent(new Event("change", { bubbles: true }));
    }
  }

  function slotValues() {
    return [...container().querySelectorAll("mwc-dbg-game-line-closed-web input")].map((i) => i.value.trim());
  }

  async function clearTicket() {
    const clear = [...container().querySelectorAll("button")].find((b) => /clear all/i.test(b.textContent));
    if (clear) { clear.click(); await sleep(400); }
    // Clicking a picked number again unpicks it; do that for anything still filled.
    for (const td of [...container().querySelectorAll(".mwc-line-open-web td.mwc-active")]) {
      td.click(); await sleep(80);
    }
  }

  async function fillLine(line) {
    setSelect("futureDraws", "Next Draw");
    setSelect("numberOfLine", "1 Ticket");
    await sleep(500);
    await clearTicket();
    for (const n of line.whites) {
      const cell = whitesGrid().querySelector(`td[n="${n}"]`);
      if (!cell) throw new Error(`No white ball ${n} in the picker.`);
      cell.click(); await sleep(120);
    }
    const bonus = bonusGrid().querySelector(`td[n="${line.bonus}"]`);
    if (!bonus) throw new Error(`No ${LABEL === "Powerball" ? "Powerball" : "Mega Ball"} ${line.bonus} in the picker.`);
    bonus.click(); await sleep(400);
    const want = [...line.whites.map(String), String(line.bonus)];
    const got = slotValues();
    if (got.join(",") !== want.join(",")) {
      throw new Error(`The picker shows ${got.join(" ")} instead of ${want.join(" ")}; nothing was added for this line.`);
    }
  }

  const visible = (e) => !!(e && e.offsetParent !== null);

  async function setAddon(cls, wanted) {
    // Add-on toggles read "Yes / No"; aria-checked says which is on.
    const box = document.querySelector(`.mwc-dbg-game-upsell-addon.${cls}`);
    if (!box) return false;
    const toggle = box.querySelector("[aria-checked]");
    if (!toggle) return false;
    if ((toggle.getAttribute("aria-checked") === "true") !== wanted) { toggle.click(); await sleep(300); }
    return (toggle.getAttribute("aria-checked") === "true") === wanted;
  }

  // The add-ons step's Continue button lives in the widget footer on wide screens and inside
  // the game panel on narrow ones; use whichever is visible.
  const upsellContinue = () => [...document.querySelectorAll(
    ".mwc-dbg-game-upsell-widget button, .mwc-dbg-game-upsell-container button")]
    .find((b) => visible(b) && /^\s*continue\s*$/i.test(b.textContent));

  async function addToCart({ powerPlay = false } = {}) {
    const before = cartCount();
    const button = container().querySelector("button.mwc-add-to-cart");
    if (!button || button.disabled) throw new Error("The Add To Cart button is not available.");
    button.click();
    // NC Lottery then shows an add-ons step (Power Play / Double Play) with Continue,
    // unless the game has no add-ons, in which case the line goes straight in.
    const step = await waitFor(() => {
      const now = cartCount();
      if (now !== null && before !== null && now > before) return "added";
      return upsellContinue() ? "upsell" : null;
    }, "NC Lottery's add-ons step or the cart (if it asked you to sign in, sign in and run again)", 15000);
    if (step === "upsell") {
      if (!(await setAddon("mwc-addon-powerplay", powerPlay)) && powerPlay) log("Power Play option not found; left as is.");
      await setAddon("mwc-addon-doubleplay", false);
      const cont = upsellContinue();
      if (!cont) throw new Error("Could not find Continue on the add-ons step.");
      cont.click();
      await waitFor(() => {
        const now = cartCount();
        return now !== null && before !== null && now > before ? now : null;
      }, "the cart to update after Continue", 15000);
    }
    await sleep(800);
    // The Shopping Cart window opens after each add. Close it so the next line can start.
    try { window.ng_fw.closeAllGames(); } catch (e) { /* ignore */ }
    try { window.ng_fw.closeAllPopups && window.ng_fw.closeAllPopups(); } catch (e) { /* ignore */ }
    await sleep(800);
  }

  // ------------------------------------------------------------------ the run
  const DONE_KEY = "goldie-added";
  function doneSet() {
    try { return new Set(JSON.parse(localStorage.getItem(DONE_KEY) || "[]")); } catch (e) { return new Set(); }
  }
  function markDone(key) {
    const set = doneSet(); set.add(key);
    try { localStorage.setItem(DONE_KEY, JSON.stringify([...set].slice(-200))); } catch (e) { /* ignore */ }
  }
  const lineKey = (draw, line) => `${draw.game}|${draw.date}|${line.whites.join("-")}+${line.bonus}`;

  async function run(draw, lines, { dryRun = false, again = false, powerPlay = false } = {}) {
    log(`Opening the ${LABEL} picker…`);
    await openPicker();
    const shown = nextDrawDate();
    if (shown && shown !== draw.date) {
      throw new Error(`NC Lottery's next draw is ${shown}, but these picks are for ${draw.date}. Nothing added.`);
    }
    let added = 0;
    for (const line of lines) {
      const key = lineKey(draw, line);
      const text = `${line.whites.map((n) => String(n).padStart(2, "0")).join(" ")} + ${String(line.bonus).padStart(2, "0")}`;
      if (!again && doneSet().has(key)) { log(`Skipped ${text}: already added from this browser.`); continue; }
      if (!whitesGrid()) await openPicker();
      await fillLine(line);
      if (dryRun) { log(`Dry run: filled ${text} (${line.strategy}) and did not add it.`); await clearTicket(); continue; }
      await addToCart({ powerPlay });
      markDone(key);
      added += 1;
      log(`Added ${text} (${line.strategy}).`);
    }
    if (dryRun) await clearTicket();
    log(dryRun ? "Dry run finished. Your cart was not changed."
               : `Done: ${added} line${added === 1 ? "" : "s"} added. Open the cart (top right), review, and buy before the cutoff.`);
    if (!dryRun && added) { try { window.ng_fw.openShoppingCart && window.ng_fw.openShoppingCart(); } catch (e) { /* ignore */ } }
  }

  // ------------------------------------------------------------------ the panel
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
    const panel = el("div", "position:fixed;left:12px;bottom:12px;z-index:2147483647;width:300px;" +
      "background:#fff;color:#1c1917;border:2px solid #1c1917;border-radius:14px;padding:12px;" +
      "font:14px/1.4 system-ui,sans-serif;box-shadow:0 8px 30px rgba(0,0,0,.25)");
    const head = el("div", "display:flex;justify-content:space-between;align-items:center;margin-bottom:6px");
    head.appendChild(el("strong", "", `Goldie picks · ${LABEL}`));
    const hide = el("button", "border:0;background:none;font-size:18px;cursor:pointer", "×");
    hide.title = "Hide";
    hide.onclick = () => panel.remove();
    head.appendChild(hide);
    panel.appendChild(head);
    const body = el("div");
    panel.appendChild(body);
    logBox = el("div", "max-height:140px;overflow:auto;font-size:12px;color:#44403c;margin-top:8px");
    panel.appendChild(logBox);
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
    if (!draw || !draw.lines || !draw.lines.length) {
      body.textContent = "No logged picks for the next draw yet.";
      return;
    }
    body.appendChild(el("div", "color:#57534e;font-size:12px;margin-bottom:6px",
      `Draw ${draw.date} · cutoff ${draw.cutoff || "10:00 PM ET"} · picks updated ${feed.updated || "?"}`));
    const boxes = [];
    for (const line of draw.lines) {
      const row = el("label", "display:flex;gap:8px;align-items:center;padding:2px 0;cursor:pointer");
      const cb = el("input"); cb.type = "checkbox"; cb.checked = !!line.played;
      const nums = `${line.whites.map((n) => String(n).padStart(2, "0")).join(" ")} + ${String(line.bonus).padStart(2, "0")}`;
      row.appendChild(cb);
      const t = el("span", "font-variant-numeric:tabular-nums");
      t.innerHTML = `<b>${nums}</b> <span style="color:#78716c;font-size:12px">${line.strategy}${line.played ? " · played" : ""}</span>`;
      row.appendChild(t);
      body.appendChild(row);
      boxes.push([cb, line]);
    }
    let pp = null;
    if (GAME === "powerball") {
      const ppRow = el("label", "display:flex;gap:6px;align-items:center;font-size:12px;color:#57534e;margin-top:4px");
      pp = el("input"); pp.type = "checkbox";
      ppRow.appendChild(pp);
      ppRow.appendChild(el("span", "", "Add Power Play (+$1 per line)"));
      body.appendChild(ppRow);
    }
    const again = el("label", "display:flex;gap:6px;align-items:center;font-size:12px;color:#57534e;margin-top:4px");
    const againCb = el("input"); againCb.type = "checkbox";
    again.appendChild(againCb);
    again.appendChild(el("span", "", "Add again even if added before from this browser"));
    body.appendChild(again);
    const buttons = el("div", "display:flex;gap:8px;margin-top:8px");
    const go = el("button", "flex:1;padding:8px;border-radius:999px;border:0;background:#1c1917;color:#fff;font-weight:700;cursor:pointer", "Add checked lines to cart");
    const dry = el("button", "padding:8px 10px;border-radius:999px;border:1px solid #1c1917;background:#fff;cursor:pointer", "Dry run");
    buttons.appendChild(go); buttons.appendChild(dry);
    body.appendChild(buttons);
    body.appendChild(el("div", "font-size:11px;color:#78716c;margin-top:6px",
      "Adds to the cart only. It never checks out; review the cart and buy yourself."));

    async function start(dryRun) {
      const chosen = boxes.filter(([cb]) => cb.checked).map(([, line]) => line);
      if (!chosen.length) { log("Tick at least one line."); return; }
      go.disabled = dry.disabled = true;
      body.style.display = "none";            // keep NC Lottery's buttons clear while it runs
      try { await run(draw, chosen, { dryRun, again: againCb.checked, powerPlay: !!(pp && pp.checked) }); }
      catch (e) { log(`Stopped: ${e.message}`); }
      finally { go.disabled = dry.disabled = false; body.style.display = ""; }
    }
    go.onclick = () => start(false);
    dry.onclick = () => start(true);
  }

  // Expose the runner for testing from the console: goldieFill.run(...)
  window.goldieFill = { run, fillLine, openPicker, addToCart, nextDrawDate, slotValues, clearTicket };
  buildPanel();
})();
