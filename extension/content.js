(() => {
  const ALLOWED_MARKETPLACE_HOSTS = [
    "shopee.co.id",
    "tokopedia.com",
    "blibli.com",
    "lazada.co.id",
    "bukalapak.com",
    "zalora.co.id",
    "tiktok.com",
    "amazon.com",
    "amazon.sg"
  ];
  const host = location.hostname.toLowerCase();
  const isMarketplace = ALLOWED_MARKETPLACE_HOSTS.some((d) => host === d || host.endsWith("." + d));
  if (!isMarketplace) return;

  const BADGE_ID = "agentconsumer-live-badge";
  let dismissedUrl = "";

  function parseIdr(str) {
    const digits = (str || "").replace(/[^\d]/g, "");
    return digits ? Number(digits) : 0;
  }

  function fmtRp(n) {
    return "Rp " + Math.round(n).toLocaleString("id-ID");
  }

  function isStrikethrough(el) {
    if (!el) return false;
    if (el.closest("del, s, strike")) return true;
    const style = window.getComputedStyle(el);
    return style.textDecorationLine.includes("line-through");
  }

  function extractVisibleSalePrice() {
    // 1. Check checkout total labels first
    const bodyText = document.body ? document.body.innerText || "" : "";
    const totalMatch = bodyText.match(/(?:total pembayaran|total belanja|total tagihan|total pesanan)\s*[:\n]?\s*rp\s*([\d.,]+)/i);
    if (totalMatch) {
      const val = parseIdr(totalMatch[1]);
      if (val >= 1000) return val;
    }

    // 2. Scan DOM text nodes for Rp prices, ignoring strikethrough/original anchor prices
    const candidates = [];
    const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
    let node;
    while ((node = walker.nextNode())) {
      const txt = (node.nodeValue || "").trim();
      if (!/rp\s*[\d.,]+/i.test(txt)) continue;
      const parent = node.parentElement;
      if (!parent || isStrikethrough(parent)) continue;
      const rect = parent.getBoundingClientRect();
      if (rect.width === 0 || rect.height === 0) continue;

      const fontSize = parseFloat(window.getComputedStyle(parent).fontSize) || 14;
      for (const m of txt.matchAll(/rp\s*([\d.,]+)/gi)) {
        const val = parseIdr(m[1]);
        if (val >= 1000 && val <= 500000000) {
          candidates.push({ val, fontSize, top: rect.top });
        }
      }
    }

    if (candidates.length > 0) {
      // Prefer prominent (larger font) prices near the top of the product card
      candidates.sort((a, b) => (b.fontSize - a.fontSize) || (a.top - b.top));
      return candidates[0].val;
    }

    // 3. Fallback to regex on bodyText
    const rpMatches = [...bodyText.matchAll(/(?:rp|idr)\s*([\d.,]+)/gi)]
      .map((m) => parseIdr(m[1]))
      .filter((n) => n >= 10000);
    return rpMatches.length ? rpMatches[0] : 0;
  }

  function scanPage() {
    const text = document.body ? document.body.innerText || "" : "";
    const title = (document.querySelector("h1")?.innerText || document.title || "Produk Marketplace").trim().slice(0, 80);
    const listedPrice = extractVisibleSalePrice();

    let fees = 0;
    for (const pat of [
      /(?:ongkos kirim|ongkir|shipping)[^\d\r\n]{0,25}(?:rp\s*)?([\d.,]+)/gi,
      /(?:biaya layanan|biaya aplikasi|biaya penanganan|service fee)[^\d\r\n]{0,25}(?:rp\s*)?([\d.,]+)/gi
    ]) {
      for (const m of text.matchAll(pat)) fees += parseIdr(m[1]);
    }

    let precheckedAddons = 0;
    const checkedBoxes = document.querySelectorAll('input[type="checkbox"]:checked, [role="checkbox"][aria-checked="true"]');
    checkedBoxes.forEach((box) => {
      const containerText = (box.closest("label, div, li, section")?.innerText || "").slice(0, 180);
      if (/proteksi|asuransi|garansi tambahan|donasi|insurance/i.test(containerText)) {
        const m = containerText.match(/rp\s*([\d.,]+)/i);
        precheckedAddons += m ? parseIdr(m[1]) : 15000;
      }
    });

    const cicilanMatch = text.match(/(\d+)\s*[x×]\s*(?:rp\s*)?([\d.,]+)/i);
    const hasBnpl = Boolean(cicilanMatch || /spaylater|paylater|cicilan/i.test(text));
    const hasUrgency = /flash sale|stok tinggal|habis dalam|only \d+ left|pesan sebelum/i.test(text);
    const hasVoucher = /dengan voucher|voucher toko|potongan rp/i.test(text);
    const hasWarrantyRisk = /garansi toko|promo 3 bulan|star\+/i.test(text) && !/garansi resmi/i.test(text);

    const tco = listedPrice + fees;
    const workHrs = tco / 150000;
    const feePct = listedPrice > 0 ? (fees / listedPrice) * 100 : 0;

    let totalSev = 0;
    let maxSev = 0;
    const flags = [];
    if (precheckedAddons > 0) { totalSev += 4; maxSev = Math.max(maxSev, 4); flags.push(`Add-on tercentang (${fmtRp(precheckedAddons)})`); }
    if (feePct >= 15) { totalSev += 4; maxSev = Math.max(maxSev, 4); flags.push(`Drip Pricing (+${feePct.toFixed(1)}%)`); }
    if (hasUrgency) { totalSev += 3; maxSev = Math.max(maxSev, 3); flags.push("Fake Urgency"); }
    if (hasWarrantyRisk) { totalSev += 4; maxSev = Math.max(maxSev, 4); flags.push("Garansi Non-Resmi"); }

    const riskHigh = totalSev >= 6 || maxSev >= 4;
    let score = 100 - 10; // neutral need=5 baseline
    const budgetPct = (tco / 3000000) * 100;
    if (budgetPct > 30) score -= Math.min(25, Math.floor((budgetPct - 30) * 0.6) + 5);
    if (feePct > 10) score -= Math.min(15, Math.floor(feePct * 0.5));
    score -= Math.min(30, totalSev * 3);
    score = Math.max(0, Math.min(100, score));

    let coolHrs = 0;
    if (tco >= 500000) coolHrs = tco >= 1500000 ? 72 : 24;
    if ((hasUrgency || riskHigh) && coolHrs < 24) coolHrs = 24;

    let verdict = "BELI";
    if (score < 45) verdict = "LEWATI";
    else if (score < 72 || coolHrs > 0 || riskHigh) verdict = "TUNDA";

    const payload = {
      url: location.href,
      title,
      listedPrice,
      fees,
      precheckedAddons,
      hasBnpl,
      bnplTenor: cicilanMatch ? Number(cicilanMatch[1]) : 6,
      bnplAmount: cicilanMatch ? parseIdr(cicilanMatch[2]) : 0,
      hasUrgency,
      hasVoucher,
      hasWarrantyRisk,
      tco,
      workHrs,
      score,
      verdict,
      coolHrs,
      flags,
      scannedAt: Date.now()
    };

    if (typeof chrome !== "undefined" && chrome.storage?.local) {
      chrome.storage.local.set({ lastScan: payload });
    }
    renderFloatingBadge(payload);
    return payload;
  }

  function renderFloatingBadge(data) {
    if (!data || data.listedPrice < 1000 || dismissedUrl === location.href) return;
    let badge = document.getElementById(BADGE_ID);
    if (!badge) {
      badge = document.createElement("div");
      badge.id = BADGE_ID;
      badge.style.cssText = [
        "position:fixed", "bottom:16px", "right:16px", "z-index:2147483647",
        "background:#0f172a", "color:#f8fafc", "border:1px solid #334155",
        "border-radius:12px", "padding:10px 14px", "max-width:310px",
        "font-family:system-ui,-apple-system,sans-serif", "font-size:12px",
        "box-shadow:0 8px 24px rgba(0,0,0,0.28)", "line-height:1.45"
      ].join(";");
      document.body.appendChild(badge);
    }

    const pillBg = data.verdict === "BELI" ? "#15803d" : data.verdict === "TUNDA" ? "#b45309" : "#b91c1c";
    const coolText = data.coolHrs > 0 ? ` (${data.coolHrs}h)` : "";
    const flagsText = data.flags.length ? data.flags.join(" · ") : "Tidak ada dark pattern terdeteksi";

    badge.innerHTML = `
      <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:5px;">
        <span style="background:${pillBg};color:#fff;padding:2px 8px;border-radius:999px;font-weight:700;font-size:11px;">
          AgentConsumer: ${data.verdict}${coolText}
        </span>
        <button id="ac-close-btn" type="button" aria-label="Tutup" style="background:none;border:none;color:#94a3b8;font-size:14px;cursor:pointer;padding:0 4px;">✕</button>
      </div>
      <div style="font-weight:700;">${fmtRp(data.tco)} <span style="font-weight:400;color:#cbd5e1;">(${data.workHrs.toFixed(1)} jam kerja)</span></div>
      <div style="color:#cbd5e1;font-size:11px;margin-top:3px;">${flagsText}</div>
    `;

    const closeBtn = document.getElementById("ac-close-btn");
    if (closeBtn) {
      closeBtn.onclick = () => {
        dismissedUrl = location.href;
        badge.remove();
      };
    }
  }

  chrome.runtime.onMessage.addListener((msg, _sender, sendResponse) => {
    if (msg && msg.type === "AGENTCONSUMER_SCAN") {
      sendResponse(scanPage());
    }
  });

  // Auto-scan on initial load, SPA navigation, and DOM price/checkbox updates
  let scanTimer = null;
  function scheduleScan() {
    clearTimeout(scanTimer);
    scanTimer = setTimeout(scanPage, 900);
  }

  setTimeout(scanPage, 1500);
  const observer = new MutationObserver(scheduleScan);
  if (document.body) {
    observer.observe(document.body, { childList: true, subtree: true });
  }
  document.addEventListener("change", scheduleScan, true);
})();
