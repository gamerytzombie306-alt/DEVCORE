# Browser Automation Patterns

## Selector priority
1. `getByRole("button", {name})`
2. `getByLabel`
3. `getByText`
4. `getByTestId`
5. CSS (stable ids only)
6. XPath (last resort)

## Wait patterns
```ts
// wrong
await page.waitForTimeout(3000);
// right
await expect(page.getByRole("dialog")).toBeVisible();
await page.waitForResponse(r => r.url().includes("/api/cart") && r.ok());
```

## Auth state
```ts
// once
await page.context().storageState({ path: "auth.json" });
// reuse
use: { storageState: "auth.json" }
```
Gitignore `auth.json`; refresh when stale; assert the post-login URL.

## Downloads / uploads
```ts
const [download] = await Promise.all([
  page.waitForEvent("download"),
  page.getByRole("button", { name: "Export" }).click(),
]);
await download.saveAs("/tmp/export.csv");
await page.getByLabel("Upload").setInputFiles("fixture.csv");
```

## Network mocking
```ts
await page.route("**/api/payments", route =>
  route.fulfill({ status: 200, json: { ok: true } }));
```
Mock third parties; keep your own API real in integration tests.

## Scraping responsibly
- robots.txt and terms respected.
- Rate limit + backoff on 429.
- Cache pages.
- Stop on 403/block pages.
- Store source URL + timestamp with data.

## CI
```yaml
- run: npx playwright install --with-deps chromium
- run: npx playwright test --trace=on-first-retry
```
Upload traces/screenshots on failure.

## Flake debugging
| Symptom | Cause | Fix |
| --- | --- | --- |
| Element not found | not rendered yet | expect visible |
| Random failure | animation | disable animations |
| CI-only | viewport/network | fixed viewport, wait network |
| Login page | expired auth | refresh storageState |
