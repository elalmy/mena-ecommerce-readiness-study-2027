# State of MENA E-Commerce Readiness 2027

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25642169.svg)](https://doi.org/10.5281/zenodo.25642169)
[![License: CC BY 4.0](https://img.shields.io/badge/License-CC%20BY%204.0-E2B74B.svg)](LICENSE)
[![ORCID](https://img.shields.io/badge/ORCID-0009--0001--0899--0876-A6CE39.svg)](https://orcid.org/0009-0001-0899-0876)
[![Sample Size](https://img.shields.io/badge/Sample-N%20%3D%20162%20MENA%20Stores-0B1320.svg)](dataset/mena_stores_2027_anonymized.csv)
[![Audit Engine](https://img.shields.io/badge/Engine-apify--mena--store--auditor%20v1.0.0-10B981.svg)](https://github.com/elalmy/apify-mena-store-auditor)

**An open empirical benchmark study auditing Technical SEO, Arabic RTL Localization, Ad Tracking Hygiene, and AI Crawlability across 162 public e-commerce storefronts in Egypt, Saudi Arabia, the UAE, Kuwait, and the broader MENA region.**

- 📄 **[Download Full Report — English (PDF)](reports/MENA-Ecommerce-Readiness-Study-2027-EN.pdf)**
- 📄 **[تحميل التقرير الكامل — العربية (PDF)](reports/MENA-Ecommerce-Readiness-Study-2027-AR.pdf)**
- 📊 **[Anonymized Open Dataset (CSV)](dataset/mena_stores_2027_anonymized.csv)** · **[JSON](dataset/mena_stores_2027_anonymized.json)** · **[Aggregate Stats JSON](dataset/summary_stats.json)**
- 🌐 **Author & Companion Web Page:** [Ahmed Abdelhamed](https://ahmed-abdelhamed.com/en/) · **ORCID:** [0009-0001-0899-0876](https://orcid.org/0009-0001-0899-0876)

---

## Executive Summary (`N = 162` Clean Storefronts from `246` Candidates)

![Mean Storefront Readiness Across Five Core Pillars](charts/en/01-readiness-pillars.png)

| Core Metric | Result (`N = 162`) | 95% Wilson CI / Detail |
| :--- | :---: | :--- |
| **Mean Overall Technical Readiness** | **72.7 / 100** | Median: `74.0` |
| **Technical SEO Score** | **79.5 / 100** | `27.8%` lack JSON-LD; `28.4%` lack `<h1>`; `23.5%` lack canonical |
| **Arabic / RTL Localization Score** | **87.3 / 100** | **`27.7%`** (`31/112`) of Arabic stores missing `dir="rtl"` (CI: `20.2–36.6%`) |
| **Ad Tracking Hygiene Score** | **60.5 / 100** | **`13.6%`** (`22/162`) trigger duplicate tracking warnings (CI: `9.1–19.7%`) |
| **AI Crawl Readiness Score** | **61.6 / 100** | `35.2%` have `/llms.txt`; `35.8%` support `Accept: text/markdown` |
| **Median Server TTFB** | **354 ms** | P75: `535 ms` |
| **Explicit AI Bot Blocks (`robots.txt`)** | **1.9%** | `3/162` block `GPTBot`; `>92%` never mention AI bots at all |

### Key Finding: Platform Defaults Drive AI Readiness — Not Merchant Configuration
- **Shopify MENA (`n = 29`):** `96.6%` (`28/29`) publish a valid `/llms.txt` automatically (platform default), earning the highest AI Readiness (`84.9`) and SEO (`84.7`) scores — yet lag Salla on Arabic RTL (`74.7` vs. `100.0`).
- **Salla (`n = 51`):** `100.0%` (`51/51`) achieve perfect Arabic RTL localization (`100.0/100`) and `100.0%` support `Accept: text/markdown` at the edge (`31.4%` also publish `/llms.txt`).
- **Custom / Enterprise / WooCommerce / Magento:** Storefronts outside SaaS defaults rarely implement `/llms.txt` or Markdown negotiation and carry the highest incidence of missing canonicals, missing `<h1>` tags, and broken Arabic RTL markup.

![Readiness Benchmark by E-Commerce Platform](charts/en/02-platform-benchmark.png)

---

## Visual Highlights

| Ad Tracking & Duplicate Tags | AI & LLM Crawlability Gap |
| :---: | :---: |
| ![Ad Tracking Stack](charts/en/03-ad-tracking-stack.png) | ![AI Readiness](charts/en/04-ai-readiness.png) |

| Top High & Medium Issues | Regional Market Comparison |
| :---: | :---: |
| ![Top 8 Issues](charts/en/05-top-issues.png) | ![Market Comparison](charts/en/06-market-comparison.png) |

*(Full Arabic RTL chart editions are available under [`charts/ar/`](charts/ar/).)*

---

## Methodology, Ethics & Privacy

1. **Stratified Public Sampling (`246` candidates):** Combines `45` unbiased `salla.sa` public storefronts sampled from the December 2026 Common Crawl index (`CC-MAIN-2026-51`) with `201` well-known public D2C and omnichannel retail storefronts across Egypt (`72`), Saudi Arabia (`57` + `45` Salla GCC), UAE (`47`), Kuwait (`13`), Jordan (`4`), Qatar (`3`), Morocco (`3`), and Bahrain (`2`).
2. **Polite, Non-Circumventing Audit:** Executed on `2026-12-25` using the open-source [`apify-mena-store-auditor`](https://github.com/elalmy/apify-mena-store-auditor) v1.0.0 engine (`HTTP-only`, `respectRobotsTxt: true`, `500 ms` per-host rate limit, `12 s` timeout). `38` WAF/bot-challenged domains, `3` `robots.txt`-disallowed sites, `3` rate-limited responses, `5` timeouts, `4` HTTP errors, `29` DNS/connection failures, and `2` thin responses (`<1.5 KB`) were transparently excluded — yielding **`N = 162` clean public storefronts**.
3. **Strict Anonymization:** Zero store names, domains, URLs, page titles, canonicals, or pixel IDs are published in this repository. Each record is assigned a random anonymized key (`MENA-001`–`MENA-162`).
4. **Raw-HTML Scope Note:** Pixels injected dynamically inside Google Tag Manager (`55.6%` of stores expose GTM in raw HTML) are not executed without JavaScript; raw-HTML pixel detection represents a lower bound while raw-HTML SEO, RTL, and Schema reflect exact crawler/AI-fetcher visibility.

---

## Repository Structure

```text
├── reports/
│   ├── MENA-Ecommerce-Readiness-Study-2027-EN.pdf   # Full English report (11 pages)
│   └── MENA-Ecommerce-Readiness-Study-2027-AR.pdf   # التقرير العربي الكامل (8 صفحات)
├── dataset/
│   ├── mena_stores_2027_anonymized.csv              # 162 anonymized store records (UTF-8 BOM)
│   ├── mena_stores_2027_anonymized.json             # Structured JSON mirror
│   └── summary_stats.json                           # Full aggregate metrics & 95% Wilson CIs
├── charts/
│   ├── en/                                          # 6 Retina PNG charts (English)
│   └── ar/                                          # 6 Retina PNG charts (Arabic RTL)
├── scripts/
│   ├── run_audit.mjs                                # Reproducible local audit runner
│   ├── analyze_and_anonymize.py                     # Privacy scrubbing & statistical aggregation
│   └── generate_charts_and_pdfs.py                  # Chromium SVG/HTML chart & PDF generator
├── CITATION.cff                                     # Machine-readable academic citation
└── LICENSE                                          # CC BY 4.0 (data/reports) · MIT (scripts)
```

---

## How to Cite

**APA:**
> Abdelhamed, A. (ORCID: 0009-0001-0899-0876) (2026). *State of MENA E-Commerce Readiness 2027: Technical SEO, Arabic RTL Localization, Ad Tracking, and AI Crawlability Across Public Storefronts* (Version v1.0.0) [Dataset]. Zenodo. https://doi.org/10.5281/zenodo.25642169

**BibTeX:**
```bibtex
@dataset{abdelhamed_2026_mena_ecommerce_2027,
  author    = {Abdelhamed, Ahmed},
  title     = {State of MENA E-Commerce Readiness 2027: Technical SEO, Arabic RTL Localization, Ad Tracking, and AI Crawlability Across Public Storefronts},
  year      = {2026},
  month     = dec,
  version   = {v1.0.0},
  publisher = {Zenodo},
  doi       = {10.5281/zenodo.25642169},
  url       = {https://doi.org/10.5281/zenodo.25642169}
}
```

---

## الملخص بالعربية

<div dir="rtl">

**تقرير جاهزية المتاجر الإلكترونية في مصر والخليج 2027** هو أول دراسة قياسية مفتوحة البيانات تفحص **162 متجراً إلكترونياً عاماً** (من أصل 246 مرشحاً في مصر والسعودية والإمارات والكويت والخليج) عبر سلة وزد وشوبيفاي وووكومرس وماجنتو والمنصات المخصصة، باستخدام الأداة المفتوحة المصدر [`apify-mena-store-auditor`](https://apify.com/ahmed-abdelhamed/apify-mena-store-auditor).

- **متوسط الجاهزية الكلي:** `72.7 / 100` (السيو `79.5` · التعريب `87.3` · التتبع `60.5` · جاهزية AI `61.6`).
- **27.7%** من المتاجر ذات المحتوى العربي (`31` من `112`) لا تحتوي على سمة `dir="rtl"`.
- **13.6%** من المتاجر بها تحذيرات تكرار أكواد التتبع/البيكسل في الـ HTML الخام.
- **27.8%** بدون JSON-LD Schema، و **28.4%** بدون عنوان `<h1>` رئيسي، و **23.5%** بدون رابط Canonical.
- **جاهزية الذكاء الاصطناعي تقودها المنصات السحابية تلقائياً:** شوبيفاي تنشر `/llms.txt` افتراضياً على `96.6%` من متاجرها، وسلة تدعم `Accept: text/markdown` على `100%` من متاجرها، بينما تفتقر معظم المتاجر المخصصة وووكومرس وماجنتو لهذه المعايير.

- [تحميل التقرير العربي الكامل (PDF)](reports/MENA-Ecommerce-Readiness-Study-2027-AR.pdf)
- إعداد: [أحمد عبد الحميد](https://ahmed-abdelhamed.com/) — مؤلف كتاب [ما لا يسع المُعلن جهله](https://ahmed-abdelhamed.com/book/) (ISBN `978-633-8670-02-3`).

</div>
