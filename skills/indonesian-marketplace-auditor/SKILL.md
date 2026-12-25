---
name: indonesian-marketplace-auditor
description: Audits Indonesian e-commerce listings and checkouts (Shopee, Tokopedia, TikTok Shop, Blibli) for local dark patterns, grey-market warranty risks, voucher-anchored pricing, pre-checked Proteksi Gadget, and SPayLater/cicilan traps. Triggers on Indonesian marketplace URLs/screenshots or queries like "cek toko ini aman gak", "garansi resmi atau distributor", "worth it gak", or "cek cicilan SPayLater".
---

# Indonesian Marketplace Auditor

Specialized inspection checklist for Indonesian e-commerce platforms (Shopee, Tokopedia, TikTok Shop, Blibli).

## Audit Checklist

1. **Seller Tier vs. Warranty Integrity**
   - Flag `Star+`, `Star`, or `Power Merchant` (non-Official Store / non-Mall) on high-ticket electronics (> Rp 2,000,000).
   - Check warranty badges: `Promo 3 Bulan`, `Garansi Toko`, or `1 Tahun Distributor` on laptops/phones that officially carry **2–3 Years Official Brand Warranty (Garansi Resmi Indonesia)** indicates grey-market or ex-overseas stock.
2. **Voucher-Anchored Pricing (`"Dengan Voucher"`)**
   - If the displayed price says `Dengan Voucher` or `Harga Promo`, check whether the voucher has a **maximum discount cap** (e.g., *diskon s/d Rp 50rb*) or minimum-spend / payment-method lock. Never treat the post-voucher teaser as guaranteed until verified at final checkout.
3. **Pre-Checked Checkout Add-ons**
   - Look for pre-selected **Proteksi Gadget**, **Proteksi Kerusakan**, **Asuransi Pengiriman**, or **Biaya Layanan Aplikasi** at the final checkout screen.
4. **Bundle / Decoy Upsells (`Paket`)**
   - Flag `Paket Antivirus`, `Paket Antigores`, or `Paket Lengkap Combo` on devices that already include built-in security (e.g., Windows Defender) or don't need bundled accessories.
5. **BNPL / Cicilan (`SPayLater`, `GoPayLater`, `Kredivo`, `Akulaku`)**
   - Extract exact monthly installment × tenor + upfront admin/biaya penanganan and pass them to `agentconsumer`'s `bnpl` calculator to expose the true effective APR.
6. **Login-Wall Fallback**
   - If automated browsing hits Shopee's `Masuk Diperlukan` / traffic verification wall, immediately ask the user for a **screenshot of the product or checkout screen** rather than retrying.
