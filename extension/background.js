/*
 * Background worker: does every network fetch for the panel, so the NC Lottery page
 * cannot interfere and GitHub's cross-site rules don't apply (host permissions cover it).
 *
 * picks.json is checked before it is used: it must be non-empty JSON with a "draws"
 * list. If the site copy is empty or broken (GitHub Pages served empty files on
 * 2026-12-13), the copy committed in the repo is used instead.
 */
const SOURCES = {
  picks: [
    "https://mmukidi.github.io/goldie-lottery/picks.json",
    "https://raw.githubusercontent.com/mmukidi/goldie-lottery/main/reports/picks.json",
  ],
  logic: [
    "https://mmukidi.github.io/goldie-lottery/goldie-cart.js",
  ],
};

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

async function getText(url) {
  const res = await fetch(`${url}${url.includes("?") ? "&" : "?"}t=${Date.now()}`, { cache: "no-store" });
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  const text = await res.text();
  if (!text.trim()) throw new Error("empty file");
  return text;
}

function checkPicks(text) {
  let data;
  try { data = JSON.parse(text); } catch (e) { throw new Error("not valid JSON"); }
  if (!data || !Array.isArray(data.draws)) throw new Error("no draws list");
  return data;
}

function checkLogic(text) {
  const m = text.match(/const LOGIC_VERSION = (\d+);/);
  if (!m) throw new Error("not the Goldie script");
  return { code: text, version: Number(m[1]) };
}

async function load(what) {
  const errors = [];
  for (const url of SOURCES[what] || []) {
    for (let attempt = 1; attempt <= 2; attempt++) {
      try {
        const text = await getText(url);
        const data = what === "picks" ? checkPicks(text) : checkLogic(text);
        return { ok: true, data, source: url, errors };
      } catch (e) {
        errors.push(`${new URL(url).host}: ${e.message}`);
        if (attempt === 1) await sleep(600);
      }
    }
  }
  return { ok: false, errors };
}

chrome.runtime.onMessage.addListener((msg, _sender, reply) => {
  if (!msg || msg.goldie !== "load") return false;
  load(msg.what).then(reply, (e) => reply({ ok: false, errors: [String(e && e.message || e)] }));
  return true;   // reply asynchronously
});
