/*
 * Bridge (runs in the extension's own world on nclottery.com): passes the panel's
 * "load picks" / "load logic" requests to the background worker and posts the answers
 * back to the page. The page script cannot call the extension directly.
 */
window.addEventListener("message", (event) => {
  if (event.source !== window) return;
  const msg = event.data;
  if (!msg || msg.goldieRequest !== true || typeof msg.id !== "string") return;
  if (msg.what !== "picks" && msg.what !== "logic") return;
  let answered = false;
  const answer = (result) => {
    if (answered) return;
    answered = true;
    window.postMessage({ goldieReply: true, id: msg.id, result }, "*");
  };
  try {
    chrome.runtime.sendMessage({ goldie: "load", what: msg.what }, (result) => {
      if (chrome.runtime.lastError) answer({ ok: false, errors: [chrome.runtime.lastError.message] });
      else answer(result || { ok: false, errors: ["no answer from the extension"] });
    });
  } catch (e) {
    answer({ ok: false, errors: [`extension unavailable (${e.message}); reload the page`] });
  }
});
// Let the page script know the bridge is ready.
window.postMessage({ goldieBridge: "ready" }, "*");
