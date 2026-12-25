import argparse
import base64
import json
import os
from playwright.sync_api import sync_playwright

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SUMMARY_PATH = os.path.join(REPO_ROOT, 'dataset', 'summary_stats.json')
CHARTS_EN_DIR = os.path.join(REPO_ROOT, 'charts', 'en')
CHARTS_AR_DIR = os.path.join(REPO_ROOT, 'charts', 'ar')
REPORTS_DIR = os.path.join(REPO_ROOT, 'reports')

for d in [CHARTS_EN_DIR, CHARTS_AR_DIR, REPORTS_DIR]:
    os.makedirs(d, exist_ok=True)

CHROME_PATH = os.path.join(os.environ.get('LOCALAPPDATA', ''), r'Google\Chrome\Application\chrome.exe')

PLAT_LABELS_EN = {
    'salla': 'Salla',
    'zid': 'Zid',
    'shopify': 'Shopify',
    'woocommerce': 'WooCommerce',
    'magento': 'Magento',
    'easyorders': 'EasyOrders',
    'opencart': 'OpenCart',
    'wordpress': 'WordPress',
    'custom_or_other': 'Custom / Other',
}

PLAT_LABELS_AR = {
    'salla': 'سلة (Salla)',
    'zid': 'زد (Zid)',
    'shopify': 'شوبيفاي (Shopify)',
    'woocommerce': 'ووكومرس (Woo)',
    'magento': 'ماجنتو (Magento)',
    'easyorders': 'إيزي أوردر',
    'opencart': 'أوبن كارت',
    'wordpress': 'ووردبريس',
    'custom_or_other': 'مخصص / أخرى',
}

MARKET_LABELS_AR = {
    'Saudi Arabia': 'السعودية',
    'Egypt': 'مصر',
    'UAE': 'الإمارات',
    'Kuwait': 'الكويت',
    'Other GCC': 'خليج (أخرى)',
    'Other MENA': 'دول عربية أخرى',
}

ISSUE_TITLE_AR = {
    'ai_missing_llms_full_txt': 'غياب ملف /llms-full.txt',
    'ai_missing_mcp_card': 'غياب بطاقة MCP Server Card',
    'ai_missing_llms_txt': 'غياب ملف /llms.txt للذكاء الاصطناعي',
    'ai_no_markdown_negotiation': 'عدم دعم Accept: text/markdown',
    'seo_title_length': 'طول عنوان الصفحة (Title) خارج النطاق المثالي',
    'trk_gtm_only_no_inline_ga4': 'وجود GTM دون وسم GA4 مباشر',
    'trk_no_inline_ad_pixel_gtm': 'عدم رصد بيكسل مباشر (GTM موجود)',
    'seo_meta_description_length': 'طول الوصف التعريفي خارج النطاق المثالي',
    'seo_missing_og_image': 'غياب صورة المشاركة (og:image) للواتساب والسوشيال',
    'trk_no_ad_pixel': 'غياب أي بيكسل إعلاني في الـ HTML الخام (دون GTM)',
    'trk_no_analytics': 'غياب GTM و GA4 في الـ HTML الخام',
    'seo_heading_skip': 'قفز في تسلسل العناوين (H1→H3)',
    'loc_missing_dir': 'غياب سمة الاتجاه (dir) في وسم HTML',
    'seo_missing_h1': 'غياب عنوان H1 الرئيسي بالصفحة',
    'ai_missing_sitemap': 'غياب خريطة الموقع XML Sitemap',
    'seo_missing_jsonld': 'غياب البيانات المنظمة (JSON-LD Schema)',
    'seo_missing_image_alt': 'صور بدون نص بديل (Alt Text)',
    'seo_missing_canonical': 'غياب رابط Canonical الأساسي',
    'ai_missing_robots': 'غياب ملف /robots.txt',
    'seo_missing_meta_description': 'غياب الوصف التعريفي (Meta Description)',
    'loc_rtl_mismatch': 'محتوى عربي بدون سمة dir="rtl"',
    'loc_lang_mismatch': 'تعارض المحتوى العربي مع سمة lang',
    'trk_multiple_ids': 'تعدد معرّفات التتبع لنفس المنصة الإعلانية',
    'seo_moderate_ttfb': 'استجابة سيرفر متوسطة البطء (800–2000ms)',
    'seo_canonical_mismatch': 'عدم تطابق Canonical مع الرابط النهائي',
    'seo_redirect_chain': 'سلسلة تحويلات Redirect متعددة (2+)',
    'seo_multiple_h1': 'تكرار عنوان H1 أكثر من مرة',
    'loc_missing_x_default': 'غياب وسم x-default في hreflang',
    'trk_duplicate_init': 'تكرار تهيئة نفس كود البيكسل (Duplicate Init)',
    'seo_slow_ttfb': 'بطء شديد في زمن استجابة السيرفر (>2000ms)',
}


def chart_shell(title, subtitle, body_html, footer_text, rtl=False):
    direction = 'rtl' if rtl else 'ltr'
    lang = 'ar' if rtl else 'en'
    return f"""<!DOCTYPE html>
<html lang="{lang}" dir="{direction}">
<head>
<meta charset="utf-8">
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    width: 1200px; height: 675px; overflow: hidden;
    background: #0B1320; color: #F8FAFC;
    font-family: 'Segoe UI', Tahoma, Arial, sans-serif;
    padding: 36px 44px 28px;
    display: flex; flex-direction: column; justify-content: space-between;
  }}
  .hdr {{ border-bottom: 1px solid #1E2E48; padding-bottom: 16px; }}
  .eyebrow {{ color: #E2B74B; font-size: 13px; font-weight: 700; letter-spacing: 0.04em; text-transform: uppercase; margin-bottom: 6px; }}
  h1 {{ font-size: 27px; font-weight: 800; color: #FFFFFF; line-height: 1.25; }}
  .sub {{ font-size: 15px; color: #9FB2CC; margin-top: 6px; }}
  .content {{ flex: 1; display: flex; flex-direction: column; justify-content: center; padding: 20px 0 12px; }}
  .ftr {{
    display: flex; justify-content: space-between; align-items: center;
    border-top: 1px solid #1E2E48; padding-top: 12px;
    font-size: 12.5px; color: #8BA0BD;
  }}
  .brand {{ color: #E2B74B; font-weight: 700; }}
  .bar-row {{ display: flex; align-items: center; margin-bottom: 14px; gap: 14px; }}
  .bar-lbl {{ width: 270px; font-size: 15px; font-weight: 600; color: #E2E8F0; flex-shrink: 0; }}
  .bar-track {{ flex: 1; height: 30px; background: #152238; border-radius: 7px; overflow: hidden; position: relative; border: 1px solid #223554; }}
  .bar-fill {{ height: 100%; border-radius: 6px; display: flex; align-items: center; padding: 0 10px; font-weight: 700; font-size: 13px; }}
  .bar-val {{ width: 125px; font-size: 15px; font-weight: 800; color: #F8FAFC; text-align: {'left' if rtl else 'right'}; flex-shrink: 0; font-variant-numeric: tabular-nums; }}
  .bar-sub {{ font-size: 12px; font-weight: 500; color: #9FB2CC; }}
  .kpi-grid {{ display: grid; grid-template-columns: repeat(5, 1fr); gap: 16px; margin-bottom: 24px; }}
  .kpi-card {{ background: #121E33; border: 1px solid #243858; border-radius: 12px; padding: 22px 16px; text-align: center; }}
  .kpi-num {{ font-size: 44px; font-weight: 800; font-variant-numeric: tabular-nums; line-height: 1.1; }}
  .kpi-denom {{ font-size: 16px; color: #8BA0BD; font-weight: 600; }}
  .kpi-title {{ font-size: 15px; font-weight: 700; color: #E2E8F0; margin-top: 10px; }}
  .kpi-note {{ font-size: 12.5px; color: #9FB2CC; margin-top: 6px; }}
  .tbl {{ width: 100%; border-collapse: collapse; font-size: 14.5px; }}
  .tbl th {{ background: #15243D; color: #E2B74B; padding: 12px 14px; text-align: {'right' if rtl else 'left'}; border-bottom: 2px solid #2A4064; font-weight: 700; }}
  .tbl td {{ padding: 12px 14px; border-bottom: 1px solid #1C2C46; color: #E2E8F0; font-variant-numeric: tabular-nums; }}
  .pill {{ display: inline-block; padding: 3px 10px; border-radius: 999px; font-weight: 700; font-size: 13px; }}
  .p-good {{ background: rgba(16,185,129,0.18); color: #34D399; border: 1px solid rgba(52,211,153,0.35); }}
  .p-mid {{ background: rgba(226,183,75,0.18); color: #F5CE67; border: 1px solid rgba(226,183,75,0.35); }}
  .p-bad {{ background: rgba(244,63,94,0.18); color: #FB7185; border: 1px solid rgba(251,113,133,0.35); }}
</style>
</head>
<body>
  <div class="hdr">
    <div class="eyebrow">{'تقرير جاهزية المتاجر الإلكترونية العربية 2027' if rtl else 'STATE OF MENA E-COMMERCE READINESS 2027'}</div>
    <h1>{title}</h1>
    <div class="sub">{subtitle}</div>
  </div>
  <div class="content">{body_html}</div>
  <div class="ftr">
    <span>{footer_text}</span>
    <span class="brand">Ahmed Abdelhamed · ahmed-abdelhamed.com</span>
  </div>
</body>
</html>"""


def score_pill(val):
    if val >= 75:
        return f'<span class="pill p-good">{val}</span>'
    if val >= 55:
        return f'<span class="pill p-mid">{val}</span>'
    return f'<span class="pill p-bad">{val}</span>'


def build_charts(summary, browser):
    n = summary['final_clean_sample_n']
    ov = summary['overall']
    by_plat = summary['by_platform']
    by_mkt = summary['by_market']
    top_issues = summary['top_issues']

    # Filter meaningful platform rows (n >= 5)
    plat_rows = [(k, v) for k, v in by_plat.items() if v['n'] >= 5][:6]
    mkt_rows = [(k, v) for k, v in by_mkt.items() if v['n'] >= 4][:6]

    def render_chart(html, out_path):
        page = browser.new_page(viewport={'width': 1200, 'height': 675}, device_scale_factor=2)
        page.set_content(html, wait_until='load')
        page.screenshot(path=out_path)
        page.close()

    for rtl in (False, True):
        out_dir = CHARTS_AR_DIR if rtl else CHARTS_EN_DIR
        ftr = (
            f'العينة المفحوصة: N = {n} متجر عام (HTTP 200) · محرك الفحص: apify-mena-store-auditor v1.0.0 · ديسمبر 2026'
            if rtl else
            f'Sample: N = {n} public MENA storefronts (HTTP 200) · Engine: apify-mena-store-auditor v1.0.0 · Dec 2026'
        )

        # Chart 1: 5 Readiness Score Pillars
        pillars = [
            ('متوسط الجاهزية الكلي' if rtl else 'Overall Score', ov['mean_overall'], '#E2B74B', f"الوسيط: {ov['median_overall']}" if rtl else f"Median: {ov['median_overall']}"),
            ('السيو التقني' if rtl else 'Technical SEO', ov['mean_seo'], '#38BDF8', f"JSON-LD: {ov['has_jsonld']['pct']}%"),
            ('التعريب و RTL' if rtl else 'Arabic / RTL', ov['mean_localization'], '#34D399', f"خلل RTL: {ov['rtl_mismatch_among_arabic']['pct']}%" if rtl else f"RTL mismatch: {ov['rtl_mismatch_among_arabic']['pct']}%"),
            ('صحة التتبع والإعلانات' if rtl else 'Ad Tracking', ov['mean_tracking'], '#A78BFA', f"تكرار بيكسل: {ov['has_duplicate_tracking']['pct']}%" if rtl else f"Dup tags: {ov['has_duplicate_tracking']['pct']}%"),
            ('جاهزية الذكاء الاصطناعي' if rtl else 'AI Readiness', ov['mean_ai'], '#FB7185', f"llms.txt: {ov['has_llms_txt']['pct']}%"),
        ]
        c1_cards = ''.join(
            f'<div class="kpi-card"><div class="kpi-num" style="color:{col}">{val}<span class="kpi-denom">/100</span></div>'
            f'<div class="kpi-title">{lbl}</div><div class="kpi-note">{note}</div></div>'
            for lbl, val, col, note in pillars
        )
        c1_bars = ''.join(
            f'<div class="bar-row"><div class="bar-lbl">{lbl}</div>'
            f'<div class="bar-track"><div class="bar-fill" style="width:{min(100, val)}%;background:{col};"></div></div>'
            f'<div class="bar-val">{val} / 100</div></div>'
            for lbl, val, col, _ in pillars
        )
        render_chart(chart_shell(
            'متوسط درجات الجاهزية عبر المحاور الخمسة' if rtl else 'Mean Storefront Readiness Across Five Core Pillars',
            f'تقييم آلي شامل لـ {n} متجر إلكتروني في مصر والخليج (المقياس من 0 إلى 100)' if rtl else f'Automated HTTP-only benchmark across {n} public MENA e-commerce storefronts (0–100 scale)',
            f'<div class="kpi-grid">{c1_cards}</div>{c1_bars}',
            ftr, rtl
        ), os.path.join(out_dir, '01-readiness-pillars.png'))

        # Chart 2: Platform Benchmark Table + Visual
        pl_map = PLAT_LABELS_AR if rtl else PLAT_LABELS_EN
        th = (
            '<tr><th>المنصة</th><th>العينة (n)</th><th>الدرجة الكلية</th><th>السيو</th><th>التعريب RTL</th><th>التتبع</th><th>جاهزية AI</th><th>وسيط TTFB</th></tr>'
            if rtl else
            '<tr><th>Platform</th><th>Stores (n)</th><th>Overall</th><th>SEO</th><th>Localization</th><th>Tracking</th><th>AI Ready</th><th>Median TTFB</th></tr>'
        )
        trs = ''
        for pk, pv in plat_rows:
            ttfb_txt = f"{pv['median_ttfb_ms']} ms" if pv['median_ttfb_ms'] else '—'
            trs += (
                f'<tr><td><strong>{pl_map.get(pk, pk)}</strong></td>'
                f'<td>{pv["n"]}</td>'
                f'<td>{score_pill(pv["mean_overall"])}</td>'
                f'<td>{score_pill(pv["mean_seo"])}</td>'
                f'<td>{score_pill(pv["mean_localization"])}</td>'
                f'<td>{score_pill(pv["mean_tracking"])}</td>'
                f'<td>{score_pill(pv["mean_ai"])}</td>'
                f'<td>{ttfb_txt}</td></tr>'
            )
        render_chart(chart_shell(
            'مقارنة الأداء والجاهزية حسب منصة التجارة الإلكترونية' if rtl else 'Readiness Benchmark by E-Commerce Platform',
            'متوسط الدرجات (من 100) ووسيط زمن استجابة السيرفر (TTFB) للمنصات ذات العينة n ≥ 5' if rtl else 'Mean pillar scores (0–100) and median server TTFB for detected platforms with n ≥ 5',
            f'<table class="tbl"><thead>{th}</thead><tbody>{trs}</tbody></table>',
            ftr, rtl
        ), os.path.join(out_dir, '02-platform-benchmark.png'))

        # Chart 3: Ad Tracking & Pixel Stack (Raw HTML)
        track_items = [
            ('Google Tag Manager (GTM)', ov['has_gtm'], '#38BDF8'),
            ('Meta Pixel (Facebook / IG)', ov['has_meta_pixel'], '#60A5FA'),
            ('Google Analytics 4 (GA4)', ov['has_ga4'], '#34D399'),
            ('TikTok Pixel', ov['has_tiktok_pixel'], '#F472B6'),
            ('Snapchat Pixel', ov['has_snapchat_pixel'], '#FBBF24'),
            ('Google Ads Tag', ov['has_google_ads'], '#A78BFA'),
            ('Microsoft Clarity', ov['has_clarity'], '#2DD4BF'),
            ('تحذير تكرار التتبع (Duplicate)' if rtl else 'Duplicate Tracking Warning', ov['has_duplicate_tracking'], '#FB7185'),
        ]
        c3_bars = ''.join(
            f'<div class="bar-row"><div class="bar-lbl">{lbl}</div>'
            f'<div class="bar-track"><div class="bar-fill" style="width:{max(2, d["pct"])}%;background:{col};"></div></div>'
            f'<div class="bar-val">{d["pct"]}% <span class="bar-sub">({d["count"]}/{d["den"]})</span></div></div>'
            for lbl, d, col in track_items
        )
        render_chart(chart_shell(
            'انتشار أكواد التتبع والبيكسل في الـ HTML الخام ومعدل التكرار' if rtl else 'Raw-HTML Ad Tracking & Pixel Adoption vs. Duplicate-Tag Warnings',
            'ملاحظة منهجية: الفحص يرصد الأكواد الظاهرة في الـ HTML الخام (الأكواد المحقونة ديناميكياً داخل GTM قد لا تظهر بدون JS)' if rtl else 'Methodological note: Inspects raw HTTP HTML (tags loaded dynamically inside GTM without inline hints are not counted)',
            c3_bars, ftr, rtl
        ), os.path.join(out_dir, '03-ad-tracking-stack.png'))

        # Chart 4: AI & LLM Crawl Readiness
        ai_items = [
            ('وجود robots.txt' if rtl else 'robots.txt Present', ov['robots_exists'], '#34D399'),
            ('وجود XML Sitemap' if rtl else 'XML Sitemap Present', ov['sitemap_exists'], '#38BDF8'),
            ('حظر أي زاحف AI في robots.txt' if rtl else 'Blocks >= 1 AI Crawler', ov['blocks_any_ai_bot'], '#FB7185'),
            ('حظر GPTBot تحديداً' if rtl else 'Explicitly Blocks GPTBot', ov['blocks_gptbot'], '#F97316'),
            ('حظر ClaudeBot تحديداً' if rtl else 'Explicitly Blocks ClaudeBot', ov['blocks_claudebot'], '#F97316'),
            ('حظر PerplexityBot تحديداً' if rtl else 'Explicitly Blocks PerplexityBot', ov['blocks_perplexitybot'], '#F97316'),
            ('وجود ملف /llms.txt' if rtl else '/llms.txt Implemented', ov['has_llms_txt'], '#E2B74B'),
            ('دعم Accept: text/markdown' if rtl else 'Supports Accept: text/markdown', ov['supports_markdown_accept'], '#A78BFA'),
        ]
        c4_bars = ''.join(
            f'<div class="bar-row"><div class="bar-lbl">{lbl}</div>'
            f'<div class="bar-track"><div class="bar-fill" style="width:{max(1.5, d["pct"])}%;background:{col};"></div></div>'
            f'<div class="bar-val">{d["pct"]}% <span class="bar-sub">({d["count"]}/{d["den"]})</span></div></div>'
            for lbl, d, col in ai_items
        )
        render_chart(chart_shell(
            'فجوة جاهزية المتاجر العربية لزواحف الذكاء الاصطناعي (AI & GEO)' if rtl else 'The AI & LLM Crawlability Gap Across MENA Storefronts',
            'رصد robots.txt وخرائط المواقع وسياسات حظر زواحف الذكاء الاصطناعي ومعيار llms.txt' if rtl else 'Live verification of robots.txt AI crawler directives, XML sitemaps, /llms.txt, and Markdown negotiation',
            c4_bars, ftr, rtl
        ), os.path.join(out_dir, '04-ai-readiness.png'))

        # Chart 5: Top 8 High & Medium Severity Actionable Failures
        top8 = summary.get('top_actionable_issues', top_issues)[:8]
        sev_col = {'high': '#FB7185', 'medium': '#E2B74B', 'low': '#38BDF8'}
        c5_bars = ''
        for iss in top8:
            lbl = ISSUE_TITLE_AR.get(iss['code'], iss['title']) if rtl else iss['title']
            col = sev_col.get(iss.get('severity'), '#E2B74B')
            c5_bars += (
                f'<div class="bar-row"><div class="bar-lbl" style="width:360px;font-size:14px;">{lbl}</div>'
                f'<div class="bar-track"><div class="bar-fill" style="width:{max(2, iss["pct"])}%;background:{col};"></div></div>'
                f'<div class="bar-val">{iss["pct"]}% <span class="bar-sub">({iss["count"]}/{n})</span></div></div>'
            )
        render_chart(chart_shell(
            'أكثر 8 مشاكل تقنية عالية ومتوسطة الخطورة في المتاجر العربية' if rtl else 'Top 8 High & Medium Severity Issues Across MENA Storefronts',
            'المشاكل القابلة للإصلاح المباشر (الأحمر: خطورة عالية · الذهبي: خطورة متوسطة)' if rtl else 'Actionable technical, localization, and tracking failures (Rose: High · Gold: Medium severity)',
            c5_bars, ftr, rtl
        ), os.path.join(out_dir, '05-top-issues.png'))

        # Chart 6: Market Comparison
        c6_bars = ''
        for mk, mv in mkt_rows:
            mlbl = MARKET_LABELS_AR.get(mk, mk) if rtl else mk
            ttfb_s = f"{mv['median_ttfb_ms']} ms" if mv['median_ttfb_ms'] else '—'
            col = '#34D399' if mv['mean_overall'] >= 70 else ('#E2B74B' if mv['mean_overall'] >= 58 else '#FB7185')
            c6_bars += (
                f'<div class="bar-row"><div class="bar-lbl">{mlbl} <span class="bar-sub">(n={mv["n"]})</span></div>'
                f'<div class="bar-track"><div class="bar-fill" style="width:{mv["mean_overall"]}%;background:{col};color:#0B1320;">'
                f'{"السيو" if rtl else "SEO"} {mv["mean_seo"]} · {"التعريب" if rtl else "RTL"} {mv["mean_localization"]} · TTFB {ttfb_s}</div></div>'
                f'<div class="bar-val">{mv["mean_overall"]} / 100</div></div>'
            )
        render_chart(chart_shell(
            'مقارنة متوسط الجاهزية وسرعة الاستجابة حسب السوق' if rtl else 'Storefront Readiness & Latency by Regional Market',
            'متوسط الدرجة الكلية ووسيط زمن الاستجابة TTFB في الأسواق ذات العينة n ≥ 4' if rtl else 'Mean overall readiness score and median server TTFB across regional market cohorts (n ≥ 4)',
            c6_bars, ftr, rtl
        ), os.path.join(out_dir, '06-market-comparison.png'))


def img_b64(path):
    with open(path, 'rb') as f:
        return 'data:image/png;base64,' + base64.b64encode(f.read()).decode('ascii')


def build_pdf_en(summary, orcid, browser):
    n = summary['final_clean_sample_n']
    tot = summary['total_candidates_attempted']
    st = summary['audit_status_breakdown']
    ov = summary['overall']
    by_plat = summary['by_platform']
    top_issues = summary['top_issues']

    orcid_line = f' · ORCID: <a href="https://orcid.org/{orcid}">{orcid}</a>' if orcid else ''
    orcid_cite = f' (ORCID: {orcid})' if orcid else ''

    c1 = img_b64(os.path.join(CHARTS_EN_DIR, '01-readiness-pillars.png'))
    c2 = img_b64(os.path.join(CHARTS_EN_DIR, '02-platform-benchmark.png'))
    c3 = img_b64(os.path.join(CHARTS_EN_DIR, '03-ad-tracking-stack.png'))
    c4 = img_b64(os.path.join(CHARTS_EN_DIR, '04-ai-readiness.png'))
    c5 = img_b64(os.path.join(CHARTS_EN_DIR, '05-top-issues.png'))
    c6 = img_b64(os.path.join(CHARTS_EN_DIR, '06-market-comparison.png'))

    plat_rows_html = ''
    for pk, pv in by_plat.items():
        if pv['n'] < 3:
            continue
        plat_rows_html += f"""<tr>
          <td><strong>{PLAT_LABELS_EN.get(pk, pk)}</strong></td>
          <td>{pv['n']}</td>
          <td>{pv['mean_overall']}</td>
          <td>{pv['mean_seo']}</td>
          <td>{pv['mean_localization']}</td>
          <td>{pv['mean_tracking']}</td>
          <td>{pv['mean_ai']}</td>
          <td>{pv['median_ttfb_ms'] or '—'} ms</td>
          <td>{pv['has_jsonld']['pct']}%</td>
          <td>{pv['has_duplicate_tracking']['pct']}%</td>
        </tr>"""

    issues_rows_html = ''
    for iss in summary.get('top_actionable_issues', top_issues)[:12]:
        issues_rows_html += f"""<tr>
          <td><code>{iss['code']}</code></td>
          <td>{iss['category']}</td>
          <td>{iss['severity']}</td>
          <td>{iss['title']}</td>
          <td>{iss['count']}/{n}</td>
          <td><strong>{iss['pct']}%</strong></td>
        </tr>"""

    status_rows_html = ''.join(f'<tr><td><code>{k}</code></td><td>{v}</td><td>{round(v/tot*100, 1)}%</td></tr>' for k, v in st.items())

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>State of MENA E-Commerce Readiness 2027</title>
<style>
  @page {{ size: A4; margin: 18mm 16mm 18mm 16mm; }}
  @page :first {{ margin: 0; }}
  * {{ box-sizing: border-box; }}
  body {{ font-family: 'Segoe UI', Arial, sans-serif; color: #1E293B; line-height: 1.55; font-size: 10.5pt; margin: 0; }}
  .cover {{
    width: 210mm; height: 297mm; background: linear-gradient(155deg, #0B1320 0%, #112240 65%, #0B1320 100%);
    color: #F8FAFC; padding: 26mm 22mm; display: flex; flex-direction: column; justify-content: space-between;
    page-break-after: always;
  }}
  .cover-tag {{ display: inline-block; background: rgba(226,183,75,0.16); border: 1px solid #E2B74B; color: #E2B74B; padding: 6px 14px; border-radius: 999px; font-size: 9.5pt; font-weight: 700; letter-spacing: 0.06em; text-transform: uppercase; }}
  .cover h1 {{ font-size: 31pt; line-height: 1.15; margin: 18px 0 14px; color: #FFFFFF; }}
  .cover .sub {{ font-size: 13.5pt; color: #CBD5E1; max-width: 155mm; line-height: 1.5; }}
  .cover-kpis {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px; margin-top: 26px; }}
  .ckpi {{ background: rgba(255,255,255,0.05); border: 1px solid rgba(226,183,75,0.3); border-radius: 10px; padding: 14px; }}
  .ckpi-v {{ font-size: 22pt; font-weight: 800; color: #E2B74B; }}
  .ckpi-l {{ font-size: 9pt; color: #CBD5E1; margin-top: 4px; }}
  .cover-meta {{ border-top: 1px solid #263B5E; padding-top: 16px; font-size: 10pt; color: #CBD5E1; }}
  .cover-meta strong {{ color: #FFFFFF; }}
  .cover-meta a {{ color: #E2B74B; text-decoration: none; }}
  .cover code {{ background: rgba(226,183,75,0.16); color: #F5CE67; border: 1px solid rgba(226,183,75,0.35); padding: 2px 6px; }}
  h2 {{ color: #0B1320; font-size: 15.5pt; border-bottom: 2px solid #E2B74B; padding-bottom: 5px; margin: 18px 0 10px; page-break-after: avoid; }}
  h3 {{ color: #1E3A5F; font-size: 12pt; margin: 14px 0 6px; page-break-after: avoid; }}
  p {{ margin: 0 0 9px; }}
  ul, ol {{ margin: 4px 0 10px 20px; padding: 0; }}
  li {{ margin-bottom: 4px; }}
  .callout {{ background: #F8FAFC; border-left: 4px solid #E2B74B; padding: 12px 14px; border-radius: 4px; margin: 12px 0; page-break-inside: avoid; }}
  .stat-grid {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; margin: 12px 0; }}
  .stat-box {{ background: #0B1320; color: #F8FAFC; border-radius: 8px; padding: 12px; text-align: center; }}
  .stat-box .v {{ font-size: 20pt; font-weight: 800; color: #E2B74B; }}
  .stat-box .l {{ font-size: 8.5pt; color: #CBD5E1; margin-top: 3px; }}
  .chart-wrap {{ margin: 12px 0; text-align: center; page-break-inside: avoid; }}
  .chart-wrap img {{ width: 100%; border-radius: 8px; border: 1px solid #CBD5E1; }}
  .chart-cap {{ font-size: 8.5pt; color: #64748B; margin-top: 4px; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 8.8pt; margin: 10px 0 14px; page-break-inside: avoid; }}
  th {{ background: #0B1320; color: #E2B74B; padding: 7px 6px; text-align: left; }}
  td {{ padding: 6px; border-bottom: 1px solid #E2E8F0; }}
  tr:nth-child(even) td {{ background: #F8FAFC; }}
  code {{ background: #F1F5F9; padding: 1px 4px; border-radius: 3px; font-size: 8.5pt; }}
  pre {{ background: #0F172A; color: #E2E8F0; padding: 10px 12px; border-radius: 6px; font-size: 8pt; white-space: pre-wrap; }}
  .pb {{ page-break-before: always; }}
  .small {{ font-size: 8.8pt; color: #475569; }}
</style>
</head>
<body>

<div class="cover">
  <div>
    <span class="cover-tag">Open Empirical Benchmark Study · 2027 Edition</span>
    <h1>State of MENA E-Commerce Readiness 2027</h1>
    <p class="sub">An Empirical HTTP-Only Audit of Technical SEO, Arabic RTL Localization, Ad Tracking Hygiene, and AI Crawlability Across {n} Public E-Commerce Storefronts in Egypt, Saudi Arabia, the UAE, and the GCC.</p>
    <div class="cover-kpis">
      <div class="ckpi"><div class="ckpi-v">{n}</div><div class="ckpi-l">Cleanly Audited Public Storefronts (from {tot} candidates)</div></div>
      <div class="ckpi"><div class="ckpi-v">{ov['mean_overall']}/100</div><div class="ckpi-l">Mean Overall Technical Readiness Score</div></div>
      <div class="ckpi"><div class="ckpi-v">{ov['has_llms_txt']['pct']}%</div><div class="ckpi-l">Storefronts Publishing /llms.txt for AI Agents</div></div>
    </div>
  </div>
  <div class="cover-meta">
    <p><strong>Author:</strong> Ahmed Abdelhamed{orcid_line}</p>
    <p><strong>Website:</strong> <a href="https://ahmed-abdelhamed.com/">ahmed-abdelhamed.com</a> · <strong>Open Repository:</strong> <a href="https://github.com/elalmy/mena-ecommerce-readiness-study-2027">github.com/elalmy/mena-ecommerce-readiness-study-2027</a></p>
    <p><strong>Audit Engine:</strong> <code>apify-mena-store-auditor</code> v1.0.0 (MIT) · <strong>Data Collection Date:</strong> December 25, 2026</p>
    <p><strong>License:</strong> Creative Commons Attribution 4.0 International (CC BY 4.0) · <strong>Companion Book:</strong> <em>Ma La Yasa' Al-Mu'lin Jahluh</em> (ISBN 978-633-8670-02-3)</p>
  </div>
</div>

<h2>1. Abstract &amp; Executive Summary</h2>
<p>E-commerce merchants across Egypt, Saudi Arabia, the UAE, and the broader GCC invest heavily in paid social acquisition (Meta, TikTok, Snapchat, Google Ads) while competing for visibility across both traditional search engines and emerging AI-driven discovery engines (ChatGPT Search, Perplexity, Claude, Google AI Overviews). Yet empirical, reproducible technical benchmarks tailored to Arabic-first and regional e-commerce stacks (Salla, Zid, Shopify, WooCommerce, Magento, and custom retail platforms) remain scarce.</p>
<p>On December 25, 2026, we conducted a polite, reproducible, HTTP-only technical audit of <strong>{tot} public MENA e-commerce candidate URLs</strong> using the open-source <code>apify-mena-store-auditor</code> v1.0.0 engine, strictly respecting <code>robots.txt</code> and excluding anti-bot challenge responses without circumvention. A final cohort of <strong>N = {n} cleanly reachable public storefronts</strong> (HTTP 200 non-challenge HTML) was analyzed and published as a fully anonymized open dataset (CC BY 4.0).</p>

<div class="stat-grid">
  <div class="stat-box"><div class="v">{ov['mean_overall']}/100</div><div class="l">Mean Overall Readiness<br>(Median: {ov['median_overall']})</div></div>
  <div class="stat-box"><div class="v">{ov['mean_tracking']}/100</div><div class="l">Mean Ad Tracking Score<br>(Lowest Pillar; AI: {ov['mean_ai']})</div></div>
  <div class="stat-box"><div class="v">{ov['median_ttfb_ms']} ms</div><div class="l">Median Server TTFB<br>(P75: {ov['p75_ttfb_ms']} ms)</div></div>
  <div class="stat-box"><div class="v">{ov['rtl_mismatch_among_arabic']['pct']}%</div><div class="l">Arabic Storefronts Missing dir="rtl"<br>({ov['rtl_mismatch_among_arabic']['count']}/{ov['rtl_mismatch_among_arabic']['den']}, 95% CI: {ov['rtl_mismatch_among_arabic']['ci95'][0]}–{ov['rtl_mismatch_among_arabic']['ci95'][1]}%)</div></div>
  <div class="stat-box"><div class="v">{ov['has_duplicate_tracking']['pct']}%</div><div class="l">Stores with Duplicate Ad Tags<br>({ov['has_duplicate_tracking']['count']}/{ov['has_duplicate_tracking']['den']}, 95% CI: {ov['has_duplicate_tracking']['ci95'][0]}–{ov['has_duplicate_tracking']['ci95'][1]}%)</div></div>
  <div class="stat-box"><div class="v">{ov['blocks_any_ai_bot']['pct']}%</div><div class="l">Stores Blocking ≥1 AI Crawler<br>({ov['blocks_any_ai_bot']['count']}/{ov['blocks_any_ai_bot']['den']} in robots.txt)</div></div>
</div>

<div class="chart-wrap">
  <img src="{c1}" alt="Mean Storefront Readiness Across Five Core Pillars">
  <div class="chart-cap">Figure 1. Mean technical readiness scores across all five audit pillars (N = {n} public MENA storefronts).</div>
</div>

<div class="callout">
  <strong>Key Headline Takeaways:</strong>
  <ul>
    <li><strong>AI Readiness Is Driven Almost Entirely by SaaS Platform Defaults:</strong> While <strong>{ov['has_llms_txt']['pct']}%</strong> ({ov['has_llms_txt']['count']}/{n}) expose <code>/llms.txt</code> and <strong>{ov['supports_markdown_accept']['pct']}%</strong> ({ov['supports_markdown_accept']['count']}/{n}) return <code>text/markdown</code>, nearly all of that readiness comes from SaaS defaults—Shopify auto-generates <code>/llms.txt</code> on 96.6% of its MENA stores (28/29) and Salla serves <code>Accept: text/markdown</code> across 100% of its stores (51/51)—whereas non-SaaS/custom, WooCommerce, and Magento storefronts remain largely unready. Meanwhile, only <strong>{ov['blocks_any_ai_bot']['pct']}%</strong> explicitly block AI crawlers in <code>robots.txt</code>, and over 92% never mention AI bots at all.</li>
    <li><strong>Arabic RTL &amp; Internationalization Friction Persists:</strong> Among storefronts rendering Arabic homepage content (n = {ov['arabic_content_stores']}), <strong>{ov['rtl_mismatch_among_arabic']['pct']}%</strong> lack a matching <code>dir="rtl"</code> attribute and <strong>{ov['lang_mismatch_among_arabic']['pct']}%</strong> exhibit an HTML <code>lang</code> mismatch; <strong>{round(100 - ov['has_hreflang']['pct'], 1)}%</strong> omit <code>hreflang</code> annotations altogether.</li>
    <li><strong>Ad Tracking Fragmentation &amp; Duplicate Tags:</strong> In raw HTTP HTML, <strong>{ov['has_any_tracking']['pct']}%</strong> expose at least one tracking tag (GTM: {ov['has_gtm']['pct']}%, Meta Pixel: {ov['has_meta_pixel']['pct']}%, GA4: {ov['has_ga4']['pct']}%, TikTok: {ov['has_tiktok_pixel']['pct']}%, Snapchat: {ov['has_snapchat_pixel']['pct']}%), while <strong>{ov['has_duplicate_tracking']['pct']}%</strong> trigger duplicate-tag warnings that risk double-counted conversion events.</li>
    <li><strong>Structured Data &amp; Technical SEO Fundamentals Lag:</strong> <strong>{round(100 - ov['has_jsonld']['pct'], 1)}%</strong> lack JSON-LD structured data, <strong>{ov['canonical_missing']['pct']}%</strong> omit a canonical link tag, and <strong>{ov['missing_meta_desc']['pct']}%</strong> ship without a homepage meta description.</li>
  </ul>
</div>

<h2>2. Methodology, Sampling Frame &amp; Limitations</h2>
<h3>2.1 Stratified Public Sampling Frame</h3>
<p>To balance unbiased SMB discovery with major regional commerce volume, we assembled a stratified candidate pool of <strong>{tot} unique public storefront homepages</strong> from two public sources: (1) unbiased <code>salla.sa</code> merchant storefronts sampled from the December 2026 Common Crawl web index (<code>CC-MAIN-2026-51</code>), and (2) publicly known direct-to-consumer (D2C) and omnichannel retail storefronts operating across Egypt, Saudi Arabia, the UAE, Kuwait, Qatar, Bahrain, Jordan, and Morocco spanning Salla, Zid, Shopify, WooCommerce, Magento, and custom retail architectures.</p>

<h3>2.2 Audit Execution &amp; Filtering Funnel</h3>
<p>Every URL was audited sequentially per host using <code>apify-mena-store-auditor</code> v1.0.0 (Node.js HTTP-only fetch, <code>respectRobotsTxt: true</code>, 500 ms per-host rate limit, 12 s timeout, max 5 redirects, no headless browser, zero WAF/CAPTCHA circumvention). Stores returning non-200 status codes, Cloudflare/Akamai bot challenges, timeouts, or <code>robots.txt</code> disallows were excluded transparently rather than bypassed:</p>
<table>
  <thead><tr><th>Audit Outcome Status</th><th>Count</th><th>Share of Candidates</th></tr></thead>
  <tbody>{status_rows_html}</tbody>
</table>
<p class="small">After additionally excluding {summary['excluded_thin_html']} ultra-thin/parked HTML responses (&lt;1.5 KB), the final clean analytical sample comprises <strong>N = {n} live public MENA storefronts</strong>.</p>

<h3>2.3 Privacy, Anonymization &amp; Methodological Limitations</h3>
<ul>
  <li><strong>Strict Merchant Anonymization:</strong> Because the goal is ecosystem benchmarking rather than naming individual businesses, the public dataset strips all store URLs, domain names, page titles, canonicals, and tracking pixel IDs, publishing only anonymized IDs (<code>MENA-001</code> to <code>MENA-{n:03d}</code>), platform classifications, regional buckets, boolean/numeric indicators, and issue codes.</li>
  <li><strong>Raw-HTML Inspection Scope:</strong> Because the auditor intentionally runs HTTP-only without executing client-side JavaScript, pixels or analytics scripts injected purely via Google Tag Manager (GTM) or client-side hydration without inline HTML signatures are not directly visible. Consequently, raw-HTML pixel adoption rates represent a <em>lower bound</em> for stores using GTM ({ov['has_gtm']['pct']}% of the sample), while raw-HTML SEO/Schema/RTL measurements directly mirror what non-JS crawlers and AI fetchers receive.</li>
  <li><strong>Statistical Uncertainty:</strong> Proportion confidence intervals reported in <code>dataset/summary_stats.json</code> use 95% Wilson score intervals. Small platform sub-cohorts (n &lt; 10) should be interpreted directionally.</li>
</ul>

<h2 class="pb">3. Platform-by-Platform Benchmark</h2>
<p>Platform architecture strongly shapes out-of-the-box SEO, Arabic RTL correctness, structured data, and server response latency. Figure 2 and Table 2 compare all detected platforms in the sample.</p>
<div class="chart-wrap">
  <img src="{c2}" alt="Readiness Benchmark by E-Commerce Platform">
  <div class="chart-cap">Figure 2. Mean pillar scores and median server TTFB across major detected MENA platforms (n ≥ 5).</div>
</div>
<table>
  <thead><tr><th>Platform</th><th>n</th><th>Overall</th><th>SEO</th><th>RTL/Loc</th><th>Tracking</th><th>AI Ready</th><th>Median TTFB</th><th>JSON-LD</th><th>Dup Tags</th></tr></thead>
  <tbody>{plat_rows_html}</tbody>
</table>

<div class="chart-wrap">
  <img src="{c6}" alt="Storefront Readiness by Regional Market">
  <div class="chart-cap">Figure 3. Mean overall readiness and median TTFB across regional MENA market cohorts (n ≥ 4).</div>
</div>

<h2 class="pb">4. Ad Tracking Hygiene &amp; Pixel Infrastructure</h2>
<p>In performance-driven MENA e-commerce—where Meta (Facebook/Instagram), TikTok, and Snapchat drive a large share of D2C revenue—tracking hygiene directly governs CPA accuracy and algorithmic bidding. Figure 4 summarizes raw-HTML tag detection and duplicate-tag warnings.</p>
<div class="chart-wrap">
  <img src="{c3}" alt="Ad Tracking & Pixel Adoption">
  <div class="chart-cap">Figure 4. Raw-HTML tracking tag detection rates and duplicate-tag warning prevalence (N = {n}).</div>
</div>
<p>Notably, <strong>{ov['has_duplicate_tracking']['pct']}%</strong> of audited storefronts exhibit duplicate tracking warnings in raw HTML (most commonly caused by installing a native platform integration alongside a manual theme snippet or GTM container). Left unresolved, duplicate firing inflates reported conversions and distorts ROAS optimization.</p>

<h2>5. AI &amp; LLM Crawlability Readiness</h2>
<p>As shoppers increasingly ask ChatGPT, Perplexity, Gemini, and Claude for product comparisons and store recommendations, machine-readable discovery signals (<code>robots.txt</code> AI crawler policy, XML sitemaps, <code>/llms.txt</code>, and Markdown content negotiation) are becoming a new competitive layer. Figure 5 highlights a striking adoption gap across MENA commerce.</p>
<div class="chart-wrap">
  <img src="{c4}" alt="AI & LLM Crawlability Gap">
  <div class="chart-cap">Figure 5. AI crawler access policies and machine-readability standards across MENA storefronts (N = {n}).</div>
</div>

<h2 class="pb">6. Top Technical SEO &amp; Localization Failure Modes</h2>
<div class="chart-wrap">
  <img src="{c5}" alt="Top 8 Audit Issues">
  <div class="chart-cap">Figure 6. The eight most frequent audit findings across the N = {n} cohort.</div>
</div>
<table>
  <thead><tr><th>Issue Code</th><th>Category</th><th>Severity</th><th>Description</th><th>Affected</th><th>Rate</th></tr></thead>
  <tbody>{issues_rows_html}</tbody>
</table>

<h2>7. Actionable 10-Point Remediation Checklist for MENA Storefronts</h2>
<ol>
  <li><strong>Enforce <code>dir="rtl"</code> and accurate <code>lang</code> on Arabic templates:</strong> Match <code>&lt;html lang="ar" dir="rtl"&gt;</code> whenever homepage copy is Arabic, and deploy reciprocal <code>hreflang</code> + <code>x-default</code> on bilingual AR/EN stores.</li>
  <li><strong>Audit for duplicate pixels before scaling ad spend:</strong> Choose a single source of truth (either native Salla/Zid/Shopify CAPI integration <em>or</em> GTM—never both firing the same event ID without deduplication).</li>
  <li><strong>Publish clean JSON-LD Schema:</strong> Output valid <code>Organization</code> / <code>OnlineStore</code> schema on the homepage and <code>Product</code> + <code>Offer</code> (with regional currency SAR/EGP/AED) on product pages.</li>
  <li><strong>Fix missing canonicals and meta descriptions:</strong> Prevent parameter-driven duplicate indexing (UTM tags, sort/filter parameters) with self-referencing HTTPS canonical tags.</li>
  <li><strong>Review <code>robots.txt</code> AI crawler policies intentionally:</strong> Decide explicitly whether to allow AI search crawlers (<code>OAI-SearchBot</code>, <code>PerplexityBot</code>, <code>Claude-SearchBot</code>) instead of relying on accidental defaults.</li>
  <li><strong>Publish a concise <code>/llms.txt</code>:</strong> Provide AI assistants with structured links to your top categories, shipping/COD policy, return policy, and brand overview.</li>
  <li><strong>Optimize server TTFB below 800 ms:</strong> Enable full-page caching (LiteSpeed Cache / Cloudflare APO / CDN edge caching) to reduce bounce rates on paid mobile ad clicks.</li>
  <li><strong>Verify <code>sitemap.xml</code> is declared in <code>robots.txt</code>:</strong> Ensure every clean product/category URL is discoverable by both Google and Bing.</li>
  <li><strong>Add descriptive image <code>alt</code> attributes &amp; <code>og:image</code>:</strong> Improves Arabic image search visibility and WhatsApp/social link previews.</li>
  <li><strong>Re-audit after every theme or app change:</strong> Run an automated check (e.g., via <code>apify-mena-store-auditor</code> or browser devtools) after installing marketing apps that inject third-party scripts.</li>
</ol>

<h2 class="pb">8. How to Cite, Open Data &amp; Author</h2>
<h3>Recommended Citation (APA)</h3>
<div class="callout">
  Abdelhamed, A.{orcid_cite} (2026). <em>State of MENA E-Commerce Readiness 2027: Technical SEO, Arabic RTL Localization, Ad Tracking, and AI Crawlability Across Public Storefronts</em> (Version 1.0.0) [Dataset &amp; Report]. GitHub / Zenodo. https://github.com/elalmy/mena-ecommerce-readiness-study-2027
</div>
<h3>BibTeX</h3>
<pre>@dataset{{abdelhamed_2026_mena_ecommerce_2027,
  author    = {{Abdelhamed, Ahmed}},
  title     = {{State of MENA E-Commerce Readiness 2027: Technical SEO, Arabic RTL Localization, Ad Tracking, and AI Crawlability Across Public Storefronts}},
  year      = {{2026}},
  month     = dec,
  version   = {{1.0.0}},
  publisher = {{Zenodo / GitHub}},
  url       = {{https://ahmed-abdelhamed.com/en/mena-ecommerce-study-2027/}}
}}</pre>

<h3>Open-Source Ecosystem &amp; Reproducibility</h3>
<ul>
  <li><strong>Anonymized Dataset &amp; Scripts:</strong> <code>https://github.com/elalmy/mena-ecommerce-readiness-study-2027</code> (CC BY 4.0)</li>
  <li><strong>Audit Engine Used:</strong> <code>https://apify.com/ahmed-abdelhamed/apify-mena-store-auditor</code> (Source: <code>https://github.com/elalmy/apify-mena-store-auditor</code>)</li>
  <li><strong>Companion Free Tools:</strong> <em>AI Crawl Inspector</em> (Chrome/Edge/Firefox), <em>AdTrack Doctor</em>, <em>Cache Doctor</em>, and <em>Abdelhamed Commerce MCP</em> — all documented at <code>https://ahmed-abdelhamed.com/en/developer/</code></li>
  <li><strong>About the Author:</strong> Ahmed Abdelhamed is an Egyptian media buyer, WordPress developer, and SEO/automation consultant with 11+ years of experience serving 222+ clients across 39 countries, and author of <em>Ma La Yasa' Al-Mu'lin Jahluh</em> (Dar Alamat Publishing, 2026, ISBN 978-633-8670-02-3). Contact: <code>info@ahmed-abdelhamed.com</code>.</li>
</ul>
</body>
</html>"""

    out_pdf = os.path.join(REPORTS_DIR, 'MENA-Ecommerce-Readiness-Study-2027-EN.pdf')
    page = browser.new_page()
    page.set_content(html, wait_until='load')
    page.pdf(path=out_pdf, format='A4', print_background=True, prefer_css_page_size=True)
    page.close()
    print('Generated EN PDF:', out_pdf, os.path.getsize(out_pdf), 'bytes')


def build_pdf_ar(summary, orcid, browser):
    n = summary['final_clean_sample_n']
    tot = summary['total_candidates_attempted']
    st = summary['audit_status_breakdown']
    ov = summary['overall']
    by_plat = summary['by_platform']
    top_issues = summary['top_issues']

    orcid_line = f' · ORCID: <span dir="ltr">{orcid}</span>' if orcid else ''

    c1 = img_b64(os.path.join(CHARTS_AR_DIR, '01-readiness-pillars.png'))
    c2 = img_b64(os.path.join(CHARTS_AR_DIR, '02-platform-benchmark.png'))
    c3 = img_b64(os.path.join(CHARTS_AR_DIR, '03-ad-tracking-stack.png'))
    c4 = img_b64(os.path.join(CHARTS_AR_DIR, '04-ai-readiness.png'))
    c5 = img_b64(os.path.join(CHARTS_AR_DIR, '05-top-issues.png'))
    c6 = img_b64(os.path.join(CHARTS_AR_DIR, '06-market-comparison.png'))

    plat_rows_html = ''
    for pk, pv in by_plat.items():
        if pv['n'] < 3:
            continue
        plat_rows_html += f"""<tr>
          <td><strong>{PLAT_LABELS_AR.get(pk, pk)}</strong></td>
          <td>{pv['n']}</td>
          <td>{pv['mean_overall']}</td>
          <td>{pv['mean_seo']}</td>
          <td>{pv['mean_localization']}</td>
          <td>{pv['mean_tracking']}</td>
          <td>{pv['mean_ai']}</td>
          <td dir="ltr">{pv['median_ttfb_ms'] or '—'} ms</td>
          <td>{pv['has_jsonld']['pct']}%</td>
          <td>{pv['has_duplicate_tracking']['pct']}%</td>
        </tr>"""

    issues_rows_html = ''
    for iss in summary.get('top_actionable_issues', top_issues)[:12]:
        ar_t = ISSUE_TITLE_AR.get(iss['code'], iss['title'])
        issues_rows_html += f"""<tr>
          <td>{ar_t}</td>
          <td dir="ltr"><code>{iss['code']}</code></td>
          <td>{iss['severity']}</td>
          <td>{iss['count']}/{n}</td>
          <td><strong>{iss['pct']}%</strong></td>
        </tr>"""

    status_ar = {
        'ok': 'تم الفحص بنجاح (HTTP 200)',
        'blocked': 'محمي بحائط حماية WAF/Bot Challenge (تم الاستبعاد باحترام)',
        'rate_limited': 'تحديد معدل الطلبات المؤقت (HTTP 429 — تم الاستبعاد)',
        'robots_disallowed': 'مانع الزحف في robots.txt (تم الالتزام والاستبعاد)',
        'http_error': 'خطأ خادم أو صفحة غير متاحة (4xx/5xx)',
        'timeout': 'انتهاء مهلة الاتصال (>12 ثانية)',
        'error': 'فشل DNS أو اتصال شبكة',
    }
    status_rows_html = ''.join(
        f'<tr><td>{status_ar.get(k, k)}</td><td>{v}</td><td>{round(v/tot*100, 1)}%</td></tr>'
        for k, v in st.items()
    )

    html = f"""<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<title>تقرير جاهزية المتاجر الإلكترونية العربية 2027</title>
<style>
  @page {{ size: A4; margin: 18mm 16mm 18mm 16mm; }}
  @page :first {{ margin: 0; }}
  * {{ box-sizing: border-box; }}
  body {{ font-family: 'Segoe UI', Tahoma, Arial, sans-serif; color: #1E293B; line-height: 1.65; font-size: 10.5pt; margin: 0; }}
  .cover {{
    width: 210mm; height: 297mm; background: linear-gradient(155deg, #0B1320 0%, #112240 65%, #0B1320 100%);
    color: #F8FAFC; padding: 26mm 22mm; display: flex; flex-direction: column; justify-content: space-between;
    page-break-after: always;
  }}
  .cover-tag {{ display: inline-block; background: rgba(226,183,75,0.16); border: 1px solid #E2B74B; color: #E2B74B; padding: 6px 14px; border-radius: 999px; font-size: 9.5pt; font-weight: 700; }}
  .cover h1 {{ font-size: 30pt; line-height: 1.25; margin: 18px 0 14px; color: #FFFFFF; }}
  .cover .sub {{ font-size: 13pt; color: #CBD5E1; line-height: 1.65; }}
  .cover-kpis {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px; margin-top: 26px; }}
  .ckpi {{ background: rgba(255,255,255,0.05); border: 1px solid rgba(226,183,75,0.3); border-radius: 10px; padding: 14px; }}
  .ckpi-v {{ font-size: 22pt; font-weight: 800; color: #E2B74B; }}
  .ckpi-l {{ font-size: 9pt; color: #CBD5E1; margin-top: 4px; }}
  .cover-meta {{ border-top: 1px solid #263B5E; padding-top: 16px; font-size: 10pt; color: #CBD5E1; }}
  .cover-meta strong {{ color: #FFFFFF; }}
  .cover-meta a {{ color: #E2B74B; text-decoration: none; }}
  .cover code {{ background: rgba(226,183,75,0.16); color: #F5CE67; border: 1px solid rgba(226,183,75,0.35); padding: 2px 6px; }}
  h2 {{ color: #0B1320; font-size: 15.5pt; border-bottom: 2px solid #E2B74B; padding-bottom: 5px; margin: 18px 0 10px; page-break-after: avoid; }}
  h3 {{ color: #1E3A5F; font-size: 12pt; margin: 14px 0 6px; page-break-after: avoid; }}
  p {{ margin: 0 0 9px; }}
  ul, ol {{ margin: 4px 20px 10px 0; padding: 0; }}
  li {{ margin-bottom: 5px; }}
  .callout {{ background: #F8FAFC; border-right: 4px solid #E2B74B; padding: 12px 14px; border-radius: 4px; margin: 12px 0; page-break-inside: avoid; }}
  .stat-grid {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; margin: 12px 0; }}
  .stat-box {{ background: #0B1320; color: #F8FAFC; border-radius: 8px; padding: 12px; text-align: center; }}
  .stat-box .v {{ font-size: 20pt; font-weight: 800; color: #E2B74B; }}
  .stat-box .l {{ font-size: 8.5pt; color: #CBD5E1; margin-top: 4px; }}
  .chart-wrap {{ margin: 12px 0; text-align: center; page-break-inside: avoid; }}
  .chart-wrap img {{ width: 100%; border-radius: 8px; border: 1px solid #CBD5E1; }}
  .chart-cap {{ font-size: 8.5pt; color: #64748B; margin-top: 4px; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 8.8pt; margin: 10px 0 14px; page-break-inside: avoid; }}
  th {{ background: #0B1320; color: #E2B74B; padding: 7px 6px; text-align: right; }}
  td {{ padding: 6px; border-bottom: 1px solid #E2E8F0; }}
  tr:nth-child(even) td {{ background: #F8FAFC; }}
  code {{ background: #F1F5F9; padding: 1px 4px; border-radius: 3px; font-size: 8.5pt; direction: ltr; display: inline-block; }}
  .pb {{ page-break-before: always; }}
</style>
</head>
<body>

<div class="cover">
  <div>
    <span class="cover-tag">دراسة قياسية مفتوحة البيانات · إصدار 2027</span>
    <h1>تقرير جاهزية المتاجر الإلكترونية في مصر والخليج 2027</h1>
    <p class="sub">فحص تقني ميداني شمل {n} متجراً إلكترونياً عاماً عبر سلة وزد وشوبيفاي وووكومرس وماجنتو والمنصات المخصصة؛ لقياس السيو التقني، التعريب و RTL، صحة البيكسل والتتبع، وجاهزية الزحف للذكاء الاصطناعي.</p>
    <div class="cover-kpis">
      <div class="ckpi"><div class="ckpi-v">{n}</div><div class="ckpi-l">متجر عام تم فحصه بنجاح (من أصل {tot} مرشح)</div></div>
      <div class="ckpi"><div class="ckpi-v">{ov['mean_overall']}/100</div><div class="ckpi-l">متوسط درجة الجاهزية التقنية الكلية</div></div>
      <div class="ckpi"><div class="ckpi-v">{ov['has_llms_txt']['pct']}%</div><div class="ckpi-l">نسبة المتاجر التي تنشر ملف /llms.txt</div></div>
    </div>
  </div>
  <div class="cover-meta">
    <p><strong>إعداد الباحث:</strong> أحمد عبد الحميد{orcid_line}</p>
    <p><strong>الموقع الرسمي:</strong> <span dir="ltr">ahmed-abdelhamed.com</span> · <strong>مستودع البيانات المفتوحة:</strong> <span dir="ltr">github.com/elalmy/mena-ecommerce-readiness-study-2027</span></p>
    <p><strong>أداة الفحص:</strong> <code>apify-mena-store-auditor</code> v1.0.0 · <strong>تاريخ جمع البيانات:</strong> 25 ديسمبر 2026</p>
    <p><strong>الترخيص:</strong> رخصة المشاع الإبداعي <span dir="ltr">CC BY 4.0</span> · <strong>الكتاب المرجعي:</strong> <em>ما لا يسع المُعلن جهله</em> (<span dir="ltr">ISBN 978-633-8670-02-3</span>)</p>
  </div>
</div>

<h2>1. الملخص التنفيذي وأبرز النتائج</h2>
<p>تصرف المتاجر الإلكترونية في مصر والسعودية والإمارات والخليج ملايين الدولارات شهرياً على الإعلانات الممولة، بالتوازي مع تحول سلوك البحث نحو محركات الإجابة بالذكاء الاصطناعي (مثل ChatGPT Search و Perplexity و Google AI Overviews). تقدم هذه الدراسة أول قياس رقمي مفتوح البيانات ومُعاد الإنتاج لفحص الجاهزية التقنية الفعلية للمتاجر العربية.</p>
<p>في 25 ديسمبر 2026، فحصنا <strong>{tot} متجراً إلكترونياً عاماً</strong> باستخدام أداة الفحص المفتوحة المصدر <code>apify-mena-store-auditor</code> (فحص HTTP خام يحترم <code>robots.txt</code> بالكامل دون تجاوز أي حوائط حماية)، لنصل إلى عينة نهائية نظيفة قوامها <strong>N = {n} متجراً</strong> منشورة بالكامل بصيغة مجهّلة الهوية.</p>

<div class="stat-grid">
  <div class="stat-box"><div class="v">{ov['mean_overall']}/100</div><div class="l">متوسط الجاهزية الكلي<br>(الوسيط: {ov['median_overall']})</div></div>
  <div class="stat-box"><div class="v">{ov['mean_tracking']}/100</div><div class="l">متوسط صحة التتبع الإعلاني<br>(أضعف محور؛ الذكاء الاصطناعي: {ov['mean_ai']})</div></div>
  <div class="stat-box"><div class="v" dir="ltr">{ov['median_ttfb_ms']} ms</div><div class="l">وسيط زمن استجابة السيرفر TTFB<br>(الربع الأبطأ P75: <span dir="ltr">{ov['p75_ttfb_ms']} ms</span>)</div></div>
  <div class="stat-box"><div class="v">{ov['rtl_mismatch_among_arabic']['pct']}%</div><div class="l">متاجر عربية بدون dir="rtl"<br>({ov['rtl_mismatch_among_arabic']['count']} من {ov['rtl_mismatch_among_arabic']['den']} متجر عربي)</div></div>
  <div class="stat-box"><div class="v">{ov['has_duplicate_tracking']['pct']}%</div><div class="l">متاجر بها تكرار أكواد التتبع<br>({ov['has_duplicate_tracking']['count']} من {ov['has_duplicate_tracking']['den']})</div></div>
  <div class="stat-box"><div class="v">{ov['blocks_any_ai_bot']['pct']}%</div><div class="l">متاجر تحظر زاحف AI أو أكثر<br>({ov['blocks_any_ai_bot']['count']} من {ov['blocks_any_ai_bot']['den']} في robots.txt)</div></div>
</div>

<div class="chart-wrap">
  <img src="{c1}" alt="متوسط درجات الجاهزية">
  <div class="chart-cap">الشكل 1: متوسط درجات الجاهزية عبر المحاور الخمسة (N = {n} متجراً إلكترونياً عربياً).</div>
</div>

<div class="callout">
  <strong>أهم 4 خلاصات تستحق الانتباه فوراً:</strong>
  <ul>
    <li><strong>جاهزية الذكاء الاصطناعي تقودها المنصات السحابية تلقائياً وليس التجار:</strong> رغم ظهور <code>/llms.txt</code> في <strong>{ov['has_llms_txt']['pct']}%</strong> ودعم <code>Accept: text/markdown</code> في <strong>{ov['supports_markdown_accept']['pct']}%</strong>، كشف التفكيك حسب المنصة أن السبب الرئيسي هو التفعيل الافتراضي من المنصات (شوبيفاي تولّد <code>/llms.txt</code> على 96.6% من متاجرها، وسلة تدعم <code>text/markdown</code> على 100% من متاجرها)، بينما تظل غالبية المتاجر المخصصة وووكومرس وماجنتو غير مهيأة؛ كما أن أكثر من 92% من المتاجر لا تذكر زواحف الذكاء الاصطناعي أصلاً في <code>robots.txt</code>.</li>
    <li><strong>فجوة في التعريب و RTL:</strong> من بين المتاجر التي تعرض محتوى عربياً على صفحتها الرئيسية (n = {ov['arabic_content_stores']})، هناك <strong>{ov['rtl_mismatch_among_arabic']['pct']}%</strong> بدون سمة <code>dir="rtl"</code> و <strong>{ov['lang_mismatch_among_arabic']['pct']}%</strong> بها تعارض في وسم <code>lang</code>، كما تفتقر <strong>{round(100 - ov['has_hreflang']['pct'], 1)}%</strong> لوسوم <code>hreflang</code>.</li>
    <li><strong>تتبع إعلاني به تسريبات وتكرار:</strong> <strong>{ov['has_duplicate_tracking']['pct']}%</strong> من المتاجر تظهر بها تحذيرات تكرار بيكسل/تتبع في الـ HTML الخام، مما يعرض حسابات الإعلانات لاحتساب تحويلات مزدوجة وتشويه قرارات الـ ROAS.</li>
    <li><strong>أساسيات السيو والبيانات المنظمة:</strong> <strong>{round(100 - ov['has_jsonld']['pct'], 1)}%</strong> بدون JSON-LD Schema، و <strong>{ov['canonical_missing']['pct']}%</strong> بدون رابط Canonical، و <strong>{ov['missing_meta_desc']['pct']}%</strong> بدون Meta Description.</li>
  </ul>
</div>

<h2>2. المنهجية والعينة وحدود الدراسة</h2>
<p>اعتمدنا إطاراً عينياً مزدوجاً يجمع بين متاجر <code>salla.sa</code> المسحوبة عشوائياً من فهرس Common Crawl الرسمي (<code>CC-MAIN-2026-51</code>) ومتاجر التجزئة والبراندات المباشرة (D2C) في مصر والسعودية والإمارات والكويت وقطر والبحرين والأردن والمغرب.</p>
<table>
  <thead><tr><th>نتيجة الفحص</th><th>العدد</th><th>النسبة من المرشحين</th></tr></thead>
  <tbody>{status_rows_html}</tbody>
</table>
<ul>
  <li><strong>حماية خصوصية التجار:</strong> لا يحتوي ملف البيانات المنشور على أي اسم متجر أو دومين أو معرّف بيكسل؛ كل صف يحمل رمزاً مجهّلاً (<code>MENA-001</code> إلى <code>MENA-{n:03d}</code>) لخدمة التحليل الإحصائي فقط.</li>
  <li><strong>حدود الفحص الخام (HTTP-Only):</strong> الأداة تفحص الـ HTML الخام دون تشغيل جافاسكريبت؛ لذا قد لا تظهر الأكواد المحقونة ديناميكياً داخل GTM ({ov['has_gtm']['pct']}% من العينة)، بينما تعكس قراءات السيو والـ Schema والـ RTL بدقة ما تراه زواحف البحث والذكاء الاصطناعي.</li>
</ul>

<h2>3. مقارنة المنصات والأسواق</h2>
<div class="chart-wrap">
  <img src="{c2}" alt="مقارنة المنصات">
  <div class="chart-cap">الشكل 2: مقارنة متوسط درجات الجاهزية ووسيط TTFB حسب منصة التجارة الإلكترونية.</div>
</div>
<table>
  <thead><tr><th>المنصة</th><th>العدد</th><th>الكلي</th><th>السيو</th><th>RTL</th><th>التتبع</th><th>AI</th><th>وسيط TTFB</th><th>JSON-LD</th><th>تكرار التتبع</th></tr></thead>
  <tbody>{plat_rows_html}</tbody>
</table>

<div class="chart-wrap pb">
  <img src="{c6}" alt="مقارنة الأسواق">
  <div class="chart-cap">الشكل 3: متوسط الجاهزية الكلية وسرعة استجابة السيرفر حسب السوق العربي.</div>
</div>

<h2>4. خريطة التتبع والبيكسل وجاهزية الذكاء الاصطناعي</h2>
<div class="chart-wrap">
  <img src="{c3}" alt="انتشار أكواد التتبع">
  <div class="chart-cap">الشكل 4: نسب رصد أكواد التتبع والبيكسل في الـ HTML الخام ومعدل تحذيرات التكرار.</div>
</div>

<div class="chart-wrap pb">
  <img src="{c4}" alt="جاهزية الذكاء الاصطناعي">
  <div class="chart-cap">الشكل 5: سياسات robots.txt وزواحف الذكاء الاصطناعي وتبني /llms.txt في السوق العربي.</div>
</div>

<h2>5. أكثر المشاكل التقنية تكراراً وخطة الإصلاح العملية</h2>
<div class="chart-wrap">
  <img src="{c5}" alt="أكثر 8 مشاكل تكراراً">
  <div class="chart-cap">الشكل 6: المشاكل الثمانية الأكثر تكراراً عبر {n} متجراً عربياً.</div>
</div>
<table>
  <thead><tr><th>المشكلة</th><th>الكود</th><th>الخطورة</th><th>المتاجر المتأثرة</th><th>النسبة</th></tr></thead>
  <tbody>{issues_rows_html}</tbody>
</table>

<h2 class="pb">6. قائمة إصلاح عملية من 10 خطوات لأصحاب المتاجر والوكالات</h2>
<ol>
  <li><strong>ضبط <code>dir="rtl"</code> و <code>lang="ar"</code> في القالب العربي:</strong> وتفعيل وسوم <code>hreflang</code> مع <code>x-default</code> للمتاجر ثنائية اللغة.</li>
  <li><strong>مراجعة تكرار البيكسل قبل زيادة الميزانية الإعلانية:</strong> اعتمد مصدراً واحداً فقط للحدث (إما الربط المباشر مع CAPI أو GTM، دون تشغيل الاثنين معاً بدون Deduplication).</li>
  <li><strong>إضافة JSON-LD Schema صالحة:</strong> <code>Organization</code> / <code>OnlineStore</code> في الرئيسية، و <code>Product</code> + <code>Offer</code> بالعملة المحلية في صفحات المنتجات.</li>
  <li><strong>إغلاق فجوات Canonical و Meta Description:</strong> لحماية ميزانية الزحف من روابط الفلاتر و UTM.</li>
  <li><strong>مراجعة سياسة زواحف الذكاء الاصطناعي في <code>robots.txt</code> عن وعي:</strong> فرّق بين زواحف البحث (<code>OAI-SearchBot</code>، <code>PerplexityBot</code>) وزواحف التدريب.</li>
  <li><strong>إنشاء ملف <code>/llms.txt</code> مختصر:</strong> يعرّف وكلاء الذكاء الاصطناعي بأقسام متجرك وسياسة الشحن والدفع عند الاستلام والاسترجاع.</li>
  <li><strong>خفض زمن استجابة السيرفر (TTFB) تحت 800ms:</strong> عبر كاش الصفحات الكامل و CDN لتقليل ضياع نقرات الإعلانات الممولة على الموبايل.</li>
  <li><strong>التأكد من إدراج خريطة الموقع <code>Sitemap</code> داخل <code>robots.txt</code>.</strong></li>
  <li><strong>إضافة نصوص بديلة <code>alt</code> وصورة مشاركة <code>og:image</code></strong> لتحسين معاينات واتساب والظهور في بحث الصور.</li>
  <li><strong>إعادة الفحص الدوري بعد تركيب أي تطبيق أو ثيم جديد</strong> للتأكد من عدم حقن أكواد تتبع مكررة أو وسوم تمنع الأرشفة.</li>
</ol>

<h2>7. الاستشهاد بالدراسة ومعلومات الباحث</h2>
<div class="callout">
  <strong>صيغة الاستشهاد المقترحة:</strong><br>
  أحمد عبد الحميد (2026). <em>تقرير جاهزية المتاجر الإلكترونية في مصر والخليج 2027: دراسة قياسية للسيو التقني والتعريب والتتبع الإعلاني وجاهزية الذكاء الاصطناعي</em> (الإصدار 1.0.0). البيانات المفتوحة والتقرير على <span dir="ltr">https://github.com/elalmy/mena-ecommerce-readiness-study-2027</span> و <span dir="ltr">https://ahmed-abdelhamed.com/mena-ecommerce-study-2027/</span>.
</div>
<p><strong>عن الباحث:</strong> أحمد عبد الحميد — متخصص إعلانات ممولة وتطوير متاجر ووردبريس وسيو وأتمتة (خبرة +11 سنة مع أكثر من 222 عميلاً في 39 دولة)، ومؤلف كتاب <em>ما لا يسع المُعلن جهله</em> (دار علامات للنشر والتوزيع، 2026، الترقيم الدولي <span dir="ltr">978-633-8670-02-3</span>). للتواصل الصحفي أو البحثي: <code>info@ahmed-abdelhamed.com</code>.</p>
</body>
</html>"""

    out_pdf = os.path.join(REPORTS_DIR, 'MENA-Ecommerce-Readiness-Study-2027-AR.pdf')
    page = browser.new_page()
    page.set_content(html, wait_until='load')
    page.pdf(path=out_pdf, format='A4', print_background=True, prefer_css_page_size=True)
    page.close()
    print('Generated AR PDF:', out_pdf, os.path.getsize(out_pdf), 'bytes')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--orcid', default='', help='Optional ORCID ID e.g. 0009-0001-2345-6789')
    args = ap.parse_args()

    summary = json.load(open(SUMMARY_PATH, encoding='utf-8'))
    launch_kwargs = {'headless': True}
    if os.path.exists(CHROME_PATH):
        launch_kwargs['executable_path'] = CHROME_PATH

    with sync_playwright() as p:
        browser = p.chromium.launch(**launch_kwargs)
        try:
            build_charts(summary, browser)
            build_pdf_en(summary, args.orcid.strip(), browser)
            build_pdf_ar(summary, args.orcid.strip(), browser)
        finally:
            browser.close()
    print('ALL CHARTS AND PDFs GENERATED SUCCESSFULLY.')


if __name__ == '__main__':
    main()
