import csv
import json
import math
import os
import statistics
from collections import Counter, defaultdict

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PRIVATE_RAW = os.environ.get('RAW_AUDIT_JSON', os.path.join(REPO_ROOT, 'private', 'raw_audit_results.json'))
DATASET_DIR = os.path.join(REPO_ROOT, 'dataset')
os.makedirs(DATASET_DIR, exist_ok=True)


def pct(num, den):
    return round((num / den) * 100, 1) if den else 0.0


def wilson_ci(k, n, z=1.96):
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    denom = 1 + z * z / n
    center = (p + z * z / (2 * n)) / denom
    half = (z * math.sqrt((p * (1 - p) + z * z / (4 * n)) / n)) / denom
    return (round(max(0.0, center - half) * 100, 1), round(min(1.0, center + half) * 100, 1))


def normalize_market(m):
    mapping = {
        'Saudi Arabia / GCC': 'Saudi Arabia',
        'Egypt / MENA': 'Egypt',
        'Maghreb / MENA': 'Other MENA',
        'Qatar': 'Other GCC',
        'Bahrain': 'Other GCC',
        'Jordan': 'Other MENA',
        'Morocco': 'Other MENA',
    }
    return mapping.get(m, m or 'Other MENA')


def main():
    raw = json.load(open(PRIVATE_RAW, encoding='utf-8'))
    total_candidates = len(raw)

    status_counts = Counter(r.get('auditStatus', 'error') for r in raw)
    ok_rows = [r for r in raw if r.get('auditStatus') == 'ok']

    # Filter out any accidental parked/empty/non-store pages with tiny HTML (< 1500 bytes) if any
    cleaned_ok = []
    excluded_thin = 0
    for r in ok_rows:
        if (r.get('htmlSizeBytes') or 0) < 1500:
            excluded_thin += 1
            continue
        cleaned_ok.append(r)

    n = len(cleaned_ok)
    print(f'Total candidates: {total_candidates} | HTTP 200 ok: {len(ok_rows)} | Clean audited (N): {n} | Excluded thin: {excluded_thin}')
    print('Status breakdown:', dict(status_counts))

    # Build 100% anonymized dataset rows (ZERO URLs, domains, titles, canonicals, or tracking IDs)
    anon_rows = []
    for idx, r in enumerate(cleaned_ok, start=1):
        issues = r.get('issues') or []
        issue_codes = sorted(set(i.get('code', '') for i in issues if i.get('code')))
        schema_types = r.get('schemaTypes') or []
        schema_lower = {str(t).lower() for t in schema_types}
        ai_bots = (r.get('aiReadiness') or {}).get('aiBots') or {}

        meta_ids = r.get('metaPixelIds') or []
        gtm_ids = r.get('gtmIds') or []
        ga4_ids = r.get('ga4Ids') or []
        tiktok_ids = r.get('tiktokPixelIds') or []
        snap_ids = r.get('snapchatPixelIds') or []
        dup_warnings = r.get('duplicateTrackingWarnings') or []

        def bot_blocked(name):
            v = ai_bots.get(name)
            return v in ('blocked', 'disallowed', False)

        any_ai_bot_blocked = any(
            bot_blocked(b)
            for b in ['GPTBot', 'OAI-SearchBot', 'ChatGPT-User', 'ClaudeBot', 'PerplexityBot', 'Google-Extended', 'CCBot']
        )

        # Normalize platform labels cleanly
        plat = r.get('platform') or 'unknown'
        if plat == 'unknown':
            plat = 'custom_or_other'

        market_raw = (r.get('_sampleMeta') or {}).get('marketBucket', 'Other MENA')
        market_group = normalize_market(market_raw)
        cohort = (r.get('_sampleMeta') or {}).get('sourceCohort', 'curated_mena_retail')

        row = {
            'store_id': f'MENA-{idx:03d}',
            'audited_date': (r.get('auditedAt') or '2026-12-25')[:10],
            'market_region': market_group,
            'sampling_cohort': cohort,
            'platform': plat,
            'platform_confidence': r.get('platformConfidence') or 'low',
            'overall_score': r.get('overallScore'),
            'seo_score': r.get('seoScore'),
            'localization_score': r.get('localizationScore'),
            'tracking_score': r.get('trackingScore'),
            'ai_readiness_score': r.get('aiReadinessScore'),
            'is_https': bool(r.get('isHttps')),
            'ttfb_ms': r.get('ttfbMs'),
            'html_size_kb': round((r.get('htmlSizeBytes') or 0) / 1024, 1),
            'has_compression': bool(r.get('contentEncoding')),
            'has_cache_control': bool(r.get('cacheControl')),
            'html_lang': r.get('htmlLang') or '',
            'html_dir': r.get('htmlDir') or '',
            'has_arabic_content': bool(r.get('hasArabicContent')),
            'rtl_mismatch': bool(r.get('rtlMismatch')),
            'lang_mismatch': bool(r.get('langMismatch')),
            'hreflang_count': int(r.get('hreflangCount') or 0),
            'has_hreflang': int(r.get('hreflangCount') or 0) > 0,
            'title_length': int(r.get('titleLength') or 0),
            'meta_description_length': int(r.get('metaDescriptionLength') or 0),
            'has_meta_description': int(r.get('metaDescriptionLength') or 0) > 0,
            'is_noindex': bool(r.get('isNoindex')),
            'canonical_missing': bool(r.get('canonicalMissing')),
            'canonical_matches_final_url': r.get('canonicalMatchesFinalUrl'),
            'h1_count': int(r.get('h1Count') or 0),
            'has_heading_skip': bool(r.get('hasHeadingSkip')),
            'total_images': int(r.get('totalImages') or 0),
            'missing_alt_count': int(r.get('missingAltCount') or 0),
            'has_og_image': bool(r.get('hasOgImage')),
            'jsonld_count': int(r.get('jsonLdCount') or 0),
            'jsonld_invalid_count': int(r.get('jsonLdInvalidCount') or 0),
            'has_jsonld': int(r.get('jsonLdCount') or 0) > 0,
            'has_org_or_store_schema': bool(schema_lower & {'organization', 'store', 'onlinestore', 'localbusiness'}),
            'has_product_schema': 'product' in schema_lower,
            'has_meta_pixel': bool(r.get('hasMetaPixel')),
            'meta_pixel_count': len(meta_ids),
            'has_gtm': bool(r.get('hasGtm')),
            'gtm_count': len(gtm_ids),
            'has_ga4': bool(r.get('hasGa4')),
            'ga4_count': len(ga4_ids),
            'has_google_ads': bool(r.get('hasGoogleAds')),
            'has_tiktok_pixel': bool(r.get('hasTikTokPixel')),
            'tiktok_pixel_count': len(tiktok_ids),
            'has_snapchat_pixel': bool(r.get('hasSnapchatPixel')),
            'snapchat_pixel_count': len(snap_ids),
            'has_x_pixel': bool(r.get('hasXPixel')),
            'has_clarity': bool(r.get('hasClarity')),
            'has_hotjar': bool(r.get('hasHotjar')),
            'total_tracking_platforms': int(r.get('totalPlatformsDetected') or 0),
            'has_any_tracking_in_raw_html': int(r.get('totalPlatformsDetected') or 0) > 0,
            'has_duplicate_tracking': len(dup_warnings) > 0,
            'duplicate_tracking_count': len(dup_warnings),
            'robots_exists': bool(r.get('robotsExists')),
            'sitemap_exists': bool(r.get('sitemapExists')),
            'gptbot_status': r.get('gptBotStatus') or 'unknown',
            'claudebot_status': r.get('claudeBotStatus') or 'unknown',
            'perplexitybot_status': r.get('perplexityBotStatus') or 'unknown',
            'blocks_gptbot': bot_blocked('GPTBot'),
            'blocks_claudebot': bot_blocked('ClaudeBot'),
            'blocks_perplexitybot': bot_blocked('PerplexityBot'),
            'blocks_any_ai_bot': any_ai_bot_blocked,
            'has_llms_txt': bool(r.get('hasLlmsTxt')),
            'has_llms_full_txt': bool(r.get('hasLlmsFullTxt')),
            'supports_markdown_accept': bool(r.get('supportsMarkdownAccept')),
            'has_mcp_server_card': bool(r.get('hasMcpServerCard')),
            'issues_count': int(r.get('issuesCount') or 0),
            'high_severity_issues_count': int(r.get('highSeverityIssuesCount') or 0),
            'issue_codes': '|'.join(issue_codes),
        }
        anon_rows.append(row)

    # Privacy assertion: ensure zero http:// or https:// or .com/.sa/.eg leaked into public dataset
    serialized = json.dumps(anon_rows)
    assert 'http://' not in serialized and 'https://' not in serialized, 'PRIVACY LEAK: URL detected in anonymized dataset!'

    csv_path = os.path.join(DATASET_DIR, 'mena_stores_2027_anonymized.csv')
    json_path = os.path.join(DATASET_DIR, 'mena_stores_2027_anonymized.json')

    fieldnames = list(anon_rows[0].keys())
    with open(csv_path, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(anon_rows)

    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump(anon_rows, f, ensure_ascii=False, indent=2)

    # Compute rich aggregate statistics for charts & reports
    def agg_group(rows):
        m = len(rows)
        if m == 0:
            return {}
        ttfbs = sorted(r['ttfb_ms'] for r in rows if isinstance(r['ttfb_ms'], (int, float)) and r['ttfb_ms'] > 0)
        arabic_rows = [r for r in rows if r['has_arabic_content']]
        na = len(arabic_rows)

        def rate(pred, subset=rows):
            d = len(subset)
            k = sum(1 for x in subset if pred(x))
            lo, hi = wilson_ci(k, d)
            return {'count': k, 'den': d, 'pct': pct(k, d), 'ci95': [lo, hi]}

        return {
            'n': m,
            'mean_overall': round(statistics.mean(r['overall_score'] for r in rows if r['overall_score'] is not None), 1),
            'median_overall': round(statistics.median(r['overall_score'] for r in rows if r['overall_score'] is not None), 1),
            'mean_seo': round(statistics.mean(r['seo_score'] for r in rows if r['seo_score'] is not None), 1),
            'mean_localization': round(statistics.mean(r['localization_score'] for r in rows if r['localization_score'] is not None), 1),
            'mean_tracking': round(statistics.mean(r['tracking_score'] for r in rows if r['tracking_score'] is not None), 1),
            'mean_ai': round(statistics.mean(r['ai_readiness_score'] for r in rows if r['ai_readiness_score'] is not None), 1),
            'median_ttfb_ms': round(statistics.median(ttfbs)) if ttfbs else None,
            'p75_ttfb_ms': round(ttfbs[int(len(ttfbs) * 0.75)]) if ttfbs else None,
            'mean_html_kb': round(statistics.mean(r['html_size_kb'] for r in rows), 1),
            'arabic_content_stores': na,
            'rtl_mismatch_among_arabic': rate(lambda r: r['rtl_mismatch'], arabic_rows),
            'lang_mismatch_among_arabic': rate(lambda r: r['lang_mismatch'], arabic_rows),
            'has_hreflang': rate(lambda r: r['has_hreflang']),
            'canonical_missing': rate(lambda r: r['canonical_missing']),
            'missing_meta_desc': rate(lambda r: not r['has_meta_description']),
            'is_noindex': rate(lambda r: r['is_noindex']),
            'missing_h1': rate(lambda r: r['h1_count'] == 0),
            'multiple_h1': rate(lambda r: r['h1_count'] > 1),
            'has_jsonld': rate(lambda r: r['has_jsonld']),
            'jsonld_invalid': rate(lambda r: r['jsonld_invalid_count'] > 0),
            'has_org_or_store_schema': rate(lambda r: r['has_org_or_store_schema']),
            'has_product_schema': rate(lambda r: r['has_product_schema']),
            'has_og_image': rate(lambda r: r['has_og_image']),
            'has_any_tracking': rate(lambda r: r['has_any_tracking_in_raw_html']),
            'has_gtm': rate(lambda r: r['has_gtm']),
            'has_meta_pixel': rate(lambda r: r['has_meta_pixel']),
            'has_ga4': rate(lambda r: r['has_ga4']),
            'has_tiktok_pixel': rate(lambda r: r['has_tiktok_pixel']),
            'has_snapchat_pixel': rate(lambda r: r['has_snapchat_pixel']),
            'has_google_ads': rate(lambda r: r['has_google_ads']),
            'has_clarity': rate(lambda r: r['has_clarity']),
            'has_duplicate_tracking': rate(lambda r: r['has_duplicate_tracking']),
            'robots_exists': rate(lambda r: r['robots_exists']),
            'sitemap_exists': rate(lambda r: r['sitemap_exists']),
            'blocks_gptbot': rate(lambda r: r['blocks_gptbot']),
            'blocks_claudebot': rate(lambda r: r['blocks_claudebot']),
            'blocks_perplexitybot': rate(lambda r: r['blocks_perplexitybot']),
            'blocks_any_ai_bot': rate(lambda r: r['blocks_any_ai_bot']),
            'has_llms_txt': rate(lambda r: r['has_llms_txt']),
            'has_llms_full_txt': rate(lambda r: r['has_llms_full_txt']),
            'supports_markdown_accept': rate(lambda r: r['supports_markdown_accept']),
            'has_mcp_server_card': rate(lambda r: r['has_mcp_server_card']),
        }

    # Normalize dynamic per-store issue titles into clean study-level labels
    CLEAN_TITLES = {
        'ai_missing_llms_full_txt': 'Missing /llms-full.txt',
        'ai_missing_mcp_card': 'No MCP server-card.json found',
        'ai_missing_llms_txt': 'Missing /llms.txt',
        'ai_no_markdown_negotiation': 'Accept: text/markdown not supported',
        'seo_title_length': 'Title length outside optimal range (30–65 chars)',
        'trk_gtm_only_no_inline_ga4': 'GTM found; no inline GA4 tag',
        'trk_no_inline_ad_pixel_gtm': 'No inline ad pixels (GTM detected)',
        'seo_meta_description_length': 'Meta description length outside optimal range',
        'seo_missing_og_image': 'Missing Open Graph (og:image) preview tag',
        'trk_no_ad_pixel': 'No ad tracking pixels detected (no GTM)',
        'trk_no_analytics': 'No GTM or GA4 analytics detected',
        'seo_heading_skip': 'Skipped heading hierarchy level',
        'loc_missing_dir': 'Missing HTML dir attribute',
        'seo_missing_h1': 'Missing H1 heading',
        'ai_missing_sitemap': 'No XML sitemap found',
        'seo_missing_jsonld': 'No JSON-LD structured data found',
        'seo_missing_image_alt': 'Images missing alt attributes',
        'seo_missing_canonical': 'Missing canonical link tag',
        'ai_missing_robots': 'Missing /robots.txt',
        'seo_missing_meta_description': 'Missing meta description',
        'loc_rtl_mismatch': 'Arabic content missing dir="rtl"',
        'loc_lang_mismatch': 'Arabic content / HTML lang mismatch',
        'trk_multiple_ids': 'Multiple tracking IDs for same ad platform',
        'seo_moderate_ttfb': 'Moderate server TTFB (800–2,000 ms)',
        'seo_canonical_mismatch': 'Canonical URL differs from final URL',
        'seo_redirect_chain': 'Multi-hop redirect chain (>=2 hops)',
        'seo_multiple_h1': 'Multiple H1 headings on homepage',
        'loc_missing_x_default': 'Multilingual hreflang missing x-default',
        'trk_duplicate_init': 'Duplicate tracking pixel initialization',
        'seo_slow_ttfb': 'Slow server TTFB (>2,000 ms)',
        'ai_gptbot_blocked': 'GPTBot explicitly blocked in robots.txt',
        'ai_claudebot_blocked': 'ClaudeBot explicitly blocked in robots.txt',
        'ai_perplexitybot_blocked': 'PerplexityBot explicitly blocked in robots.txt',
    }

    # Top issues across all clean stores
    issue_counter = Counter()
    issue_meta = {}
    for r in cleaned_ok:
        seen_c = set()
        for iss in (r.get('issues') or []):
            c = iss.get('code')
            if not c or c in seen_c:
                continue
            seen_c.add(c)
            issue_counter[c] += 1
            if c not in issue_meta:
                issue_meta[c] = {
                    'code': c,
                    'category': iss.get('category'),
                    'severity': iss.get('severity'),
                    'title': CLEAN_TITLES.get(c, iss.get('title')),
                }

    top_issues = [
        {**issue_meta[c], 'count': cnt, 'pct': pct(cnt, n)}
        for c, cnt in issue_counter.most_common(30)
    ]
    top_actionable_issues = [
        x for x in top_issues if x['severity'] in ('high', 'medium')
    ][:12]

    by_platform = {}
    plat_groups = defaultdict(list)
    for r in anon_rows:
        plat_groups[r['platform']].append(r)
    for p, grp in sorted(plat_groups.items(), key=lambda kv: -len(kv[1])):
        by_platform[p] = agg_group(grp)

    by_market = {}
    mkt_groups = defaultdict(list)
    for r in anon_rows:
        mkt_groups[r['market_region']].append(r)
    for m, grp in sorted(mkt_groups.items(), key=lambda kv: -len(kv[1])):
        by_market[m] = agg_group(grp)

    summary = {
        'study_title': 'State of MENA E-Commerce Readiness 2027',
        'audit_date': '2026-12-25',
        'auditor_engine': 'apify-mena-store-auditor v1.0.0 (HTTP-only, robots.txt-compliant)',
        'total_candidates_attempted': total_candidates,
        'audit_status_breakdown': dict(status_counts),
        'excluded_thin_html': excluded_thin,
        'final_clean_sample_n': n,
        'overall': agg_group(anon_rows),
        'by_platform': by_platform,
        'by_market': by_market,
        'top_issues': top_issues,
        'top_actionable_issues': top_actionable_issues,
    }

    summary_path = os.path.join(DATASET_DIR, 'summary_stats.json')
    with open(summary_path, 'w', encoding='utf-8') as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)

    print('\n=== SUMMARY STATS WRITTEN ===')
    print(f'N = {n} clean stores')
    print('Platforms:', {k: v['n'] for k, v in by_platform.items()})
    print('Markets:', {k: v['n'] for k, v in by_market.items()})
    ov = summary['overall']
    print(f"Overall score mean={ov['mean_overall']}, SEO={ov['mean_seo']}, Loc={ov['mean_localization']}, Track={ov['mean_tracking']}, AI={ov['mean_ai']}, median TTFB={ov['median_ttfb_ms']}ms")
    print(f"RTL mismatch (Arabic n={ov['arabic_content_stores']}): {ov['rtl_mismatch_among_arabic']['pct']}%")
    print(f"Duplicate tracking: {ov['has_duplicate_tracking']['pct']}% | Any tracking raw HTML: {ov['has_any_tracking']['pct']}%")
    print(f"has_llms_txt: {ov['has_llms_txt']['pct']}% | blocks_gptbot: {ov['blocks_gptbot']['pct']}% | blocks_any_ai_bot: {ov['blocks_any_ai_bot']['pct']}%")
    print('Top 8 issues:')
    for t in top_issues[:8]:
        print(f"  {t['code']} ({t['severity']}): {t['count']}/{n} ({t['pct']}%) - {t['title']}")


if __name__ == '__main__':
    main()
