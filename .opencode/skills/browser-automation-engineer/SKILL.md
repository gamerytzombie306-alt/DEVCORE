---
name: browser-automation-engineer
description: Automate browsers reliably - Playwright/Puppeteer, selectors, waits, auth state, downloads, scraping at scale and CI debugging. Use when a flow must run unattended, a UI test is flaky, or a site needs data extraction.
license: MIT
compatibility: OpenCode, Claude Code, agent-skills
metadata:
  devcore/category: ai-engineering
  devcore/version: 1.0.0
  devcore/modes: [AI_ENGINEERING, SOFTWARE_ENGINEERING]
  devcore/requires: [authorized-engagement-operator]
---

# Browser Automation Engineer

Browser automation fails because of **timing and state**, not because the click was wrong. Wait for a condition, not for a duration.

## When to use this skill

- End-to-end tests for a web app.
- Scraping a site you are allowed to access.
- Automating a repetitive admin flow.
- An agent needs a browser tool.
- Debugging a test that passes locally and fails in CI.

## Required inputs

1. Target site/app and whether automation is permitted (ToS, robots, auth).
2. User flow or data to extract.
3. Selector strategy and page structure.
4. Environment: headless/headed, viewport, network access, CI.
5. Test data and credentials (never in the prompt).

## Rules

- Respect robots.txt, Terms of Service and rate limits. Identify your bot where required.
- Never automate logins to accounts you do not own.
- Prefer an official API over scraping. Scrape only public or permitted data.
- Do not solve CAPTCHAs or bypass anti-bot protections. If blocked, stop and use an API.
- Never store credentials in code; use env vars or a secret store.

## Workflow

### 1. Decide if a browser is the right tool

| Need | Tool |
| --- | --- |
| Data from an API | HTTP client |
| Static HTML | fetch + parser |
| JS-rendered, permitted | browser automation |
| Login flows you own | browser with test account |
| Anti-bot protected | **stop** - use official API |

### 2. Scaffold with Playwright

```ts
// example.spec.ts
import { test, expect } from "@playwright/test";

test("checkout succeeds", async ({ page }) => {
  await page.goto("/");
  await page.getByRole("button", { name: "Add to cart" }).click();
  await expect(page.getByTestId("cart-count")).toHaveText("1");
  await page.getByRole("link", { name: "Checkout" }).click();
  await expect(page).toHaveURL(/checkout/);
});
```

### 3. Prefer user-facing selectors

Priority: `getByRole` > `getByLabel` > `getByText` > `getByTestId` > CSS > XPath.
CSS tied to classes breaks on every redesign; roles match what the user sees.

### 4. Wait correctly

```ts
// bad
await page.waitForTimeout(3000);
// good
await expect(page.getByRole("dialog")).toBeVisible();
await page.waitForResponse(r => r.url().includes("/api/cart") && r.ok());
await page.waitForLoadState("networkidle"); // sparingly
```

Debug flakiness with `trace: "on-first-retry"`, then inspect the trace, not the logs.

### 5. Manage auth state

```ts
// once per run, then reuse
await page.context().storageState({ path: "auth.json" });
// in config
use: { storageState: "auth.json" }
```

Keep `auth.json` out of git. Refresh tokens when they expire, and fail loudly when the session is stale rather than silently testing a login page.

### 6. Handle downloads, uploads and dialogs

```ts
const [download] = await Promise.all([
  page.waitForEvent("download"),
  page.getByRole("button", { name: "Export" }).click(),
]);
await download.saveAs("/tmp/export.csv");

await page.getByLabel("Upload").setInputFiles("fixture.csv");
page.on("dialog", d => d.accept());
```

### 7. Scrape responsibly

- Rate limit: one request every N seconds, backoff on 429.
- Cache pages you already fetched.
- Respect `robots.txt` and terms; stop on 403/block pages.
- Extract with a parser, validate the schema, and store the source URL + timestamp.

### 8. Run in CI

```yaml
- run: npx playwright install --with-deps chromium
- run: npx playwright test --reporter=html --trace=on-first-retry
```
Use a fixed viewport and locale, freeze the clock if the UI depends on time, and mock third-party services. Artifacts (trace, video, screenshot) must be uploaded on failure.

### 9. Debug checklist

| Symptom | Likely cause | Fix |
| --- | --- | --- |
| Element not found | wrong selector / not rendered yet | role selector + expect visible |
| Flaky | race / animation | wait for condition, disable animations |
| Passes local, fails CI | slower network / different viewport | fixed viewport, wait for network |
| Login page instead of app | expired session | refresh auth state, assert URL |
| Dialog blocked | native dialog | handle `dialog` event |

## Expected outputs

- Test suite with role-based selectors and condition waits.
- Auth-state strategy and CI config.
- Scraper with rate limiting, schema validation and provenance.
- A debugging note for each fixed flake.

## Quality checklist

- [ ] Automation permitted by the site's terms.
- [ ] No CAPTCHA bypass or anti-bot evasion.
- [ ] No hard-coded sleeps (except documented unavoidable cases).
- [ ] Selectors are user-facing.
- [ ] Auth state not committed.
- [ ] Rate limits respected.
- [ ] CI artifacts on failure.
- [ ] Tests fail for a real reason when the app breaks.

## Common failure modes

| Failure | Result | Fix |
| --- | --- | --- |
| Sleep-based waits | slow and flaky | condition waits |
| CSS class selectors | break on redesign | role/testid |
| Scraping at high rate | IP ban | backoff + cache |
| Committed auth.json | credential leak | gitignore + rotate |
| Testing anti-bot sites | wasted effort | use API |
| No trace | cannot debug CI | trace on first retry |

## Verification requirements

- Run the suite three times: no flake.
- Deliberately break the app: the test must fail.
- Confirm no secrets in artifacts.
- Confirm scraping respects robots/terms for the target.

## References

- `../../../references/browser-automation-patterns.md`
- Catalogued: `microsoft/playwright` (Apache-2.0) - see SOURCE_CATALOG.md.
- `testing-and-debugging-engineer`, `computer-use-workflows`.
