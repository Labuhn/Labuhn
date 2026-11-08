// InstaAdBlocker – blendet gesponserte Inhalte auf instagram.com aus.
// Instagram verschleiert seine CSS-Klassen, deshalb wird nach dem sichtbaren
// Label ("Gesponsert", "Sponsored", ...) gesucht und der umgebende Beitrag versteckt.
(() => {
  "use strict";

  const SPONSORED_LABELS = new Set([
    "sponsored", "gesponsert", "sponsorisé", "sponsorisée", "patrocinado",
    "patrocinada", "sponsorizzato", "gesponsord", "sponsrad", "sponset",
    "sponsoreret", "sponsorowane", "sponzorováno", "sponzorované",
    "szponzorált", "sponsorizat", "реклама", "спонсорская публикация",
    "reklam", "χορηγούμενη", "sponsoroitu", "ממומן", "مُموَّل", "ممول",
    "広告", "赞助内容", "贊助", "광고", "ได้รับการสนับสนุน", "được tài trợ",
    "bersponsor", "disponsori", "dibiayai", "प्रायोजित",
  ]);

  const normalize = (s) => s.replace(/\s+/g, " ").trim().toLowerCase();

  function isSponsoredLabel(el) {
    if (el.childElementCount > 1) return false;
    const text = normalize(el.textContent || "");
    return text.length > 0 && text.length < 40 && SPONSORED_LABELS.has(text);
  }

  // Feed-Beiträge sind <article>. Reels haben kein <article>: dort wird nach oben
  // gelaufen, bis ein Container etwa Bildschirmhöhe erreicht (ein Reel).
  function findPost(el) {
    const article = el.closest("article");
    if (article) return article;
    const minHeight = window.innerHeight * 0.6;
    let node = el.parentElement;
    for (let i = 0; node && node !== document.body && i < 25; i++) {
      if (node.getBoundingClientRect().height >= minHeight) return node;
      node = node.parentElement;
    }
    return null;
  }

  let hiddenCount = 0;

  function scan(root) {
    if (!root || root.nodeType !== Node.ELEMENT_NODE) return;
    const candidates = root.querySelectorAll("span, a, div[dir='auto']");
    for (const el of candidates) {
      if (!isSponsoredLabel(el)) continue;
      const post = findPost(el);
      if (post && !post.classList.contains("iab-hidden") && post !== document.body) {
        post.classList.add("iab-hidden");
        hiddenCount += 1;
        console.debug(`[InstaAdBlocker] Werbung ausgeblendet (${hiddenCount})`);
      }
    }
  }

  let pending = false;
  function scheduleScan() {
    if (pending) return;
    pending = true;
    requestAnimationFrame(() => {
      pending = false;
      scan(document.body);
    });
  }

  function start() {
    scan(document.body);
    new MutationObserver(scheduleScan).observe(document.body, {
      childList: true,
      subtree: true,
      characterData: true,
    });
  }

  if (document.body) start();
  else document.addEventListener("DOMContentLoaded", start, { once: true });
})();
