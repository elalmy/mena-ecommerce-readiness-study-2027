import fs from 'node:fs';
import path from 'node:path';
import { pathToFileURL } from 'node:url';

const AUDITOR_PATH = process.env.AUDITOR_PATH || path.resolve('..', 'apify-mena-store-auditor', 'src', 'auditor.js');
const { auditUrl, createAuditContext } = await import(pathToFileURL(AUDITOR_PATH).href);

const PRIVATE_DIR = process.env.PRIVATE_STUDY_DIR || path.resolve('private');
const INPUT_FILE = path.join(PRIVATE_DIR, 'candidates.json');
const RAW_OUT_FILE = path.join(PRIVATE_DIR, 'raw_audit_results.json');

const candidates = JSON.parse(fs.readFileSync(INPUT_FILE, 'utf8'));
console.log(`Loaded ${candidates.length} candidate storefronts.`);

const context = createAuditContext({ delayBetweenRequestsMs: 500 });
const CONCURRENCY = 6;
const results = new Array(candidates.length);
let cursor = 0;
let completed = 0;

async function worker() {
  while (true) {
    const idx = cursor++;
    if (idx >= candidates.length) break;
    const item = candidates[idx];
    try {
      const res = await auditUrl(item.url, {
        checkRobotsAndSitemap: true,
        checkAiReadiness: true,
        checkMarkdownNegotiation: true,
        checkLlmsLinksSample: 0,
        respectRobotsTxt: true,
        timeoutMs: 12000,
      }, context);
      results[idx] = {
        ...res,
        _sampleMeta: {
          marketBucket: item.marketBucket,
          sourceCohort: item.sourceCohort,
          expectedPlatform: item.expectedPlatform || null,
        },
      };
    } catch (err) {
      results[idx] = {
        auditedAt: new Date().toISOString(),
        inputUrl: item.url,
        auditStatus: 'error',
        errorMessage: String(err?.message || err),
        _sampleMeta: {
          marketBucket: item.marketBucket,
          sourceCohort: item.sourceCohort,
          expectedPlatform: item.expectedPlatform || null,
        },
      };
    }
    completed++;
    if (completed % 25 === 0 || completed === candidates.length) {
      const okCount = results.filter((r) => r && r.auditStatus === 'ok').length;
      console.log(`Progress: ${completed}/${candidates.length} (ok: ${okCount})`);
    }
  }
}

const started = Date.now();
const keepAlive = setInterval(() => {}, 1000);
try {
  await Promise.all(Array.from({ length: CONCURRENCY }, () => worker()));
} finally {
  clearInterval(keepAlive);
}
const elapsedSec = ((Date.now() - started) / 1000).toFixed(1);

fs.writeFileSync(RAW_OUT_FILE, JSON.stringify(results, null, 2), 'utf8');

// Print summary
const statusCounts = {};
const platformCounts = {};
const marketCounts = {};
for (const r of results) {
  statusCounts[r.auditStatus] = (statusCounts[r.auditStatus] || 0) + 1;
  if (r.auditStatus === 'ok') {
    platformCounts[r.platform] = (platformCounts[r.platform] || 0) + 1;
    const m = r._sampleMeta.marketBucket;
    marketCounts[m] = (marketCounts[m] || 0) + 1;
  }
}
console.log(`\nFinished in ${elapsedSec}s.`);
console.log('Status counts:', JSON.stringify(statusCounts));
console.log('Platform counts (ok):', JSON.stringify(platformCounts));
console.log('Market counts (ok):', JSON.stringify(marketCounts));
