(() => {
  function parseIdr(str) {
    const digits = (str || "").replace(/[^\d]/g, "");
    return digits ? Number(digits) : 0;
  }

  function scanPage() {
    const text = document.body ? document.body.innerText || "" : "";
    const title = (document.querySelector("h1")?.innerText || document.title || "Produk Marketplace").trim().slice(0, 80);

    const rpMatches = [...text.matchAll(/(?:rp|idr)\s*([\d.,]+)/gi)]
      .map((m) => parseIdr(m[1]))
      .filter((n) => n >= 1000);
    const bigPrices = rpMatches.filter((n) => n >= 10000);
    const listedPrice = bigPrices.length ? Math.max(...bigPrices) : (rpMatches[0] || 0);

    let fees = 0;
    for (const pat of [
      /(?:ongkos kirim|ongkir|shipping)[^\d\r\n]{0,25}(?:rp\s*)?([\d.,]+)/gi,
      /(?:biaya layanan|biaya aplikasi|biaya penanganan|service fee)[^\d\r\n]{0,25}(?:rp\s*)?([\d.,]+)/gi
    ]) {
      for (const m of text.matchAll(pat)) fees += parseIdr(m[1]);
    }

    // Detect pre-checked protection / insurance checkboxes in DOM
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
      scannedAt: Date.now()
    };

    if (typeof chrome !== "undefined" && chrome.storage?.local) {
      chrome.storage.local.set({ lastScan: payload });
    }
    return payload;
  }

  chrome.runtime.onMessage.addListener((msg, _sender, sendResponse) => {
    if (msg && msg.type === "AGENTCONSUMER_SCAN") {
      sendResponse(scanPage());
    }
  });

  // Initial passive scan after page settles
  setTimeout(scanPage, 1500);
})();
