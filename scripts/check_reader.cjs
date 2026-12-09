// Exercise the pinned Explorer application against an explicit bundle URL.
const { createRequire } = require('node:module');
const { resolve } = require('node:path');
const { createHash } = require('node:crypto');
const { readFileSync } = require('node:fs');

async function main() {
  const [explorer, url] = process.argv.slice(2);
  const requireExplorer = createRequire(resolve(explorer, 'apps/okf-explorer/package.json'));
  const { chromium, expect } = requireExplorer('@playwright/test');
  const manifest = JSON.parse(readFileSync(resolve(__dirname, '../generated/manifest.json')));
  const browser = await chromium.launch({ channel: 'chrome' });
  try {
    const page = await browser.newPage({ viewport: { width: 1440, height: 1000 } });
    const errors = [];
    page.on('pageerror', error => errors.push(error.message));
    page.on('console', message => {
      if (message.type() === 'error') errors.push(message.location().url + ' ' + message.text());
    });
    const bundle = new URL(url).searchParams.get('bundle');
    const loaded = page.waitForResponse(response => response.url() === bundle && response.ok());
    await page.goto(url);
    const bytes = await (await loaded).body();
    const expected = manifest.artifacts.find(file => file.path === 'okf-bundle.json');
    expect(createHash('sha256').update(bytes).digest('hex')).toBe(expected.sha256);
    const details = page.getByRole('complementary', { name: 'Record details' });
    const toggle = details.getByRole('button', { name: 'Toggle details' });
    if (await toggle.getAttribute('aria-expanded') !== 'true') await toggle.click();
    await expect(details).toContainText('Can an under-16 factor justify a referral?');
    await expect(details).toContainText('an under-21 flag alone cannot establish');
    await expect(details.getByRole('link', { name: 'Taxonomy of Risk Factors (ODS)' })).toHaveAttribute('href', /publishing.service.gov.uk.*\.ods$/);
    await details.getByRole('button', { name: 'Inspect Under 16' }).click();
    await expect(page).toHaveURL(/inspect\.node=factors%2Funder-16.md/i);
    await page.keyboard.press('Escape');

    const family = page.locator('[data-facet-key="source_family"]');
    const expand = family.locator('.facet-toggle');
    if (await expand.getAttribute('aria-expanded') !== 'true') await expand.click();
    const history = family.locator('.facet-values [data-facet-value="Historical GitHub"]');
    await history.click();
    const toolbar = page.getByRole('region', { name: 'Explore current set' });
    await expect(toolbar).toContainText('2 highlighted / 126 in scope');
    const actions = toolbar.getByRole('button', { name: 'Selection actions' });
    if (await actions.isVisible()) await actions.click();
    await toolbar.getByRole('button', { name: 'Keep highlighted' }).click();
    await expect(toolbar).toContainText('/ 2 in scope');
    await page.reload();
    await expect(toolbar).toContainText('/ 2 in scope');
    if (await actions.isVisible()) await actions.click();
    await toolbar.getByRole('button', { name: 'Clear search and selections' }).click();
    if (await expand.getAttribute('aria-expanded') !== 'true') await expand.click();
    await history.click();
    await expect(toolbar).toContainText('2 highlighted / 126 in scope');
    await history.click();

    const search = page.getByRole('textbox', { name: 'Search nodes' });
    await search.fill('no-such-vdf-record-7a13');
    await expect(page.getByText(/No records match|No results|No matching records/i).first()).toBeVisible();
    expect(errors).toEqual([]);
    console.log(JSON.stringify({ reader_sha256: expected.sha256, records: manifest.concepts, source_links: 'passed', facet_reset_and_reload: 'passed', empty_search: 'passed' }));
  } finally {
    await browser.close();
  }
}

main().catch(error => { console.error(error.message); process.exitCode = 1; });
