/**
 * Crawl the built site and assert that every language-switcher link resolves
 * to a page that actually exists. Guards against locale-dependent route
 * segments (category slugs) being carried across locales verbatim.
 *
 * Usage: node scripts/check-language-switcher.mjs   (after `pnpm build`)
 */
import { readdir, readFile, access } from 'node:fs/promises';
import { join, relative } from 'node:path';

const DIST = 'dist';

async function htmlFiles(dir) {
  const out = [];
  for (const entry of await readdir(dir, { withFileTypes: true })) {
    const full = join(dir, entry.name);
    if (entry.isDirectory()) out.push(...(await htmlFiles(full)));
    else if (entry.name.endsWith('.html')) out.push(full);
  }
  return out;
}

const exists = async (p) => access(p).then(() => true, () => false);

const pages = await htmlFiles(DIST);
const failures = [];
const notReciprocal = [];

const pathOf = (href) => decodeURIComponent(href.replace(/^https?:\/\/[^/]+/, '').split('#')[0].split('?')[0]);
const fileFor = (clean) => (clean.endsWith('/') || !clean.includes('.')
  ? join(DIST, clean, 'index.html')
  : join(DIST, clean));

// The switcher links carry aria-label="..." from switchToEn / switchToFr
const switcherLinks = (html) => [...html.matchAll(/<a href="([^"]*)"[^>]*aria-label="(?:Switch to|Passer en|Voir en|Read in)[^"]*"/gi)]
  .map((m) => m[1]);
const hreflangLinks = (html) => [...html.matchAll(/<link rel="alternate" hreflang="(fr|en)" href="([^"]*)"/g)]
  .map((m) => m[2]);

for (const page of pages) {
  const html = await readFile(page, 'utf8');
  const self = '/' + relative(DIST, page).replace(/index\.html$/, '');

  for (const href of new Set([...switcherLinks(html), ...hreflangLinks(html)])) {
    const clean = pathOf(href);
    if (clean === self) continue;
    const target = fileFor(clean);
    if (!(await exists(target))) {
      failures.push({ from: self, to: href });
      continue;
    }
    // A translated page must point back: page N of a category has to reach
    // page N of its counterpart, not fall back to an index that never answers.
    const back = await readFile(target, 'utf8');
    if (!switcherLinks(back).map(pathOf).includes(self)) {
      notReciprocal.push({ from: self, to: href });
    }
  }
}

if (failures.length || notReciprocal.length) {
  if (failures.length) {
    console.error(`\n✗ ${failures.length} language-switcher / hreflang link(s) lead to a 404:\n`);
    for (const f of failures) console.error(`  ${f.from}\n      -> ${f.to}\n`);
  }
  if (notReciprocal.length) {
    console.error(`\n✗ ${notReciprocal.length} translated page(s) do not link back:\n`);
    for (const f of notReciprocal) console.error(`  ${f.from}\n      -> ${f.to}\n`);
  }
  process.exit(1);
}
console.log(`✓ every language-switcher and hreflang link resolves and links back (${pages.length} pages crawled)`);
