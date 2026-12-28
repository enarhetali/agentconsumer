let lang = "id";

function fmtRp(n) {
  return "Rp " + Math.round(n).toLocaleString("id-ID");
}

function compute() {
  const price = Math.max(0, Number(document.getElementById("price").value) || 0);
  const fees = Math.max(0, Number(document.getElementById("fees").value) || 0);
  const prechecked = Math.max(0, Number(document.getElementById("prechecked").value) || 0);
  const need = Math.min(10, Math.max(1, Number(document.getElementById("need").value) || 5));
  const hasUrg = document.getElementById("dpUrgency").checked;
  const hasWar = document.getElementById("dpWarranty").checked;

  const tco = price + fees;
  const wage = 150000;
  const budget = 3000000;
  const workHrs = tco / wage;
  const budgetPct = (tco / budget) * 100;
  const feePct = price > 0 ? (fees / price) * 100 : 0;

  const findings = [];
  if (prechecked > 0) findings.push({ sev: 4, text: lang === "id" ? `Add-on tercentang (${fmtRp(prechecked)})` : `Pre-checked add-ons (${fmtRp(prechecked)})` });
  if (feePct >= 15) findings.push({ sev: 4, text: lang === "id" ? `Drip Pricing (+${feePct.toFixed(1)}% biaya)` : `Drip Pricing (+${feePct.toFixed(1)}% fees)` });
  if (hasUrg) findings.push({ sev: 3, text: lang === "id" ? "Fake Urgency (Timer / Stok terbatas)" : "Fake Urgency (Timer / Scarcity)" });
  if (hasWar) findings.push({ sev: 4, text: lang === "id" ? "Risiko Garansi Non-Resmi" : "Grey-Market Warranty Risk" });

  const totalSev = findings.reduce((s, f) => s + f.sev, 0);
  const maxSev = findings.reduce((m, f) => Math.max(m, f.sev), 0);
  const riskHigh = totalSev >= 6 || maxSev >= 4;

  let score = 100;
  if (need <= 3) score -= 25; else if (need <= 5) score -= 10;
  if (budgetPct > 30) score -= Math.min(25, Math.floor((budgetPct - 30) * 0.6) + 5);
  if (feePct > 10) score -= Math.min(15, Math.floor(feePct * 0.5));
  score -= Math.min(30, totalSev * 3);
  score = Math.max(0, Math.min(100, score));

  let coolHrs = 0;
  if (tco >= 500000) coolHrs = tco >= 1500000 ? 72 : 24;
  if ((hasUrg || riskHigh) && coolHrs < 24) coolHrs = 24;

  let verdict = "BUY";
  if (score < 45) verdict = "SKIP";
  else if (score < 72 || coolHrs > 0 || riskHigh) verdict = "WAIT";

  const labels = lang === "id" ? { BUY: "BELI", WAIT: "TUNDA", SKIP: "LEWATI" } : { BUY: "BUY", WAIT: "WAIT", SKIP: "SKIP" };
  const pill = document.getElementById("verdictPill");
  pill.textContent = labels[verdict] + (coolHrs > 0 ? ` (${coolHrs}h)` : "");
  pill.style.color = verdict === "BUY" ? "var(--buy-fg)" : verdict === "WAIT" ? "var(--wait-fg)" : "var(--skip-fg)";
  pill.style.background = verdict === "BUY" ? "var(--buy-bg)" : verdict === "WAIT" ? "var(--wait-bg)" : "var(--skip-bg)";

  document.getElementById("scoreText").textContent = `${lang === "id" ? "Skor Rasionalitas" : "Rationality Score"}: ${score}/100`;
  document.getElementById("tcoText").textContent = `${lang === "id" ? "Total Biaya" : "True TCO"}: ${fmtRp(tco)} (${workHrs.toFixed(1)} ${lang === "id" ? "jam kerja" : "hrs"})`;

  const ul = document.getElementById("radarList");
  ul.innerHTML = findings.length
    ? findings.map((f) => `<li>[${f.sev}/5] ${f.text}</li>`).join("")
    : `<li>${lang === "id" ? "Tidak ada dark pattern terdeteksi." : "No dark patterns detected."}</li>`;
}

function applyScan(data) {
  if (!data) return;
  if (data.title) document.getElementById("itemName").value = data.title;
  if (data.listedPrice) document.getElementById("price").value = data.listedPrice;
  document.getElementById("fees").value = data.fees || 0;
  document.getElementById("prechecked").value = data.precheckedAddons || 0;
  document.getElementById("dpUrgency").checked = Boolean(data.hasUrgency);
  document.getElementById("dpWarranty").checked = Boolean(data.hasWarrantyRisk);
  compute();
}

function requestScan() {
  if (typeof chrome !== "undefined" && chrome.tabs) {
    chrome.tabs.query({ active: true, currentWindow: true }, (tabs) => {
      if (tabs[0]?.id) {
        chrome.tabs.sendMessage(tabs[0].id, { type: "AGENTCONSUMER_SCAN" }, (res) => {
          if (chrome.runtime.lastError) {
            chrome.storage.local.get("lastScan", (d) => applyScan(d.lastScan));
          } else {
            applyScan(res);
          }
        });
      }
    });
  }
}

document.getElementById("btnRescan").addEventListener("click", requestScan);
document.getElementById("btnLang").addEventListener("click", () => {
  lang = lang === "id" ? "en" : "id";
  document.getElementById("btnLang").textContent = lang === "id" ? "EN" : "ID";
  compute();
});

for (const id of ["itemName", "price", "fees", "prechecked", "need", "dpUrgency", "dpWarranty"]) {
  document.getElementById(id).addEventListener("input", compute);
  document.getElementById(id).addEventListener("change", compute);
}

requestScan();
compute();
