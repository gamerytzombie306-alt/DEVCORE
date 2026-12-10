---
name: sigma-web-development
description: Website and web application development - HTML/CSS/JS, frameworks, APIs, databases, authentication, deployment, performance, accessibility, PWA.
license: MIT
compatibility: OpenCode, AntiGem, agent-skills
metadata:
  devcore/category: ai-agents
  devcore/version: 1.0.0
---

# SIGMA Web Development

Use for building websites, web applications, APIs, PWAs, and browser-based tools. Covers the full stack from design to deployment.

## When to use this skill

- "Build a landing page for X"
- "Create a dashboard with charts"
- "Build a REST/GraphQL API"
- "Add authentication to the app"
- "Optimise Core Web Vitals"
- "Make it work offline (PWA)"
- "Deploy to Vercel/Netlify/Cloudflare/VPS"

Do not use it for native mobile/desktop apps or game engines.

## Prerequisites

- SIGMA runtime
- Node.js + npm/pnpm (available in environment)
- Optional: Python for backend (FastAPI, Django, Flask)
- Target deployment platform credentials

## Workflow

### 1. Requirements & Architecture

```
Project: <name>
Type: SPA / MPA / SSR / SSG / API / PWA
Stack: <framework, language, database, hosting>
Users: <public / authenticated / admin>
Scale: <expected traffic>
Budget: <free tier / paid / enterprise>
```

**Architecture decisions (record in memory):**
- Rendering: CSR / SSR / SSG / ISR
- State: client / server / URL / hybrid
- Auth: JWT / sessions / magic links / OAuth / passkeys
- Database: SQLite / PostgreSQL / Firebase / Supabase / PlanetScale
- API: REST / GraphQL / tRPC / gRPC-web
- Styling: CSS / Tailwind / CSS Modules / Styled Components
- Testing: Vitest / Playwright / Cypress

### 2. Project Initialisation

```bash
# Frontend (example: Vite + React + TypeScript + Tailwind)
pnpm create vite@latest my-app -- --template react-ts
cd my-app
pnpm install
pnpm add -D tailwindcss postcss autoprefixer
pnpm tailwindcss init -p

# Backend (example: FastAPI)
python -m venv .venv
source .venv/bin/activate
pip install fastapi uvicorn sqlalchemy pydantic python-jose passlib
```

### 3. Development Standards

**Code quality (enforced in CI):**
- ESLint + Prettier (JS/TS)
- Ruff + Black (Python)
- TypeScript strict mode
- No `any` without justification

**Component patterns:**
- Single responsibility
- Props interface exported
- Default props for optional
- Forward refs for DOM components

**API design:**
- OpenAPI/Swagger spec generated from code
- Versioned URLs (`/api/v1/...`)
- Consistent error format (`{error: {code, message, details}}`)
- Pagination: cursor-based for large, offset for small
- Rate limiting headers (`X-RateLimit-*`)

### 4. Authentication & Security

- **Never roll your own crypto.** Use battle-tested libraries.
- **Passwords:** Argon2id (via `passlib` or `bcrypt`)
- **Tokens:** JWT with short expiry + refresh rotation, or secure cookies
- **CSRF:** SameSite=Lax/Strict + CSRF token for state-changing
- **CORS:** Specific origins, credentials only when needed
- **Headers:** CSP, HSTS, X-Frame-Options, Referrer-Policy
- **Input validation:** Zod / Pydantic on every endpoint
- **Secrets:** Environment variables only, never in code

### 5. Database

- **Migrations:** Versioned, reversible, tested (Alembic, Prisma, Drizzle)
- **Indexes:** Add for query patterns, not preemptively
- **Connections:** Pool sized for deployment (serverless = small)
- **RLS:** Row-level security for multi-tenant (PostgreSQL/Supabase)

### 6. Performance (Core Web Vitals)

| Metric | Target | Technique |
|--------|--------|-----------|
| LCP | < 2.5s | Preload hero, optimise images, SSR |
| INP | < 200ms | Code splitting, web workers, debounce |
| CLS | < 0.1 | Reserve space, font-display: optional |
| TTFB | < 800ms | Edge caching, DB query optimisation |
| Bundle | < 170KB gz | Tree shaking, dynamic imports, compression |

**Image optimisation:**
- WebP/AVIF with fallbacks
- Responsive `srcset` + `sizes`
- Lazy loading (`loading="lazy"`)
- Blur placeholders (LQIP)

### 7. Accessibility (WCAG 2.1 AA)

- Semantic HTML (`<main>`, `<nav>`, `<button>`, headings)
- Color contrast (4.5:1 text, 3:1 UI)
- Focus visible (`:focus-visible`)
- ARIA only when native HTML can't do it
- Keyboard navigation (Tab order, skip links)
- Screen reader labels (`aria-label`, `<label>`)
- Reduced motion (`prefers-reduced-motion`)

### 8. PWA (If Required)

- `manifest.json` (name, icons, theme_color, display)
- Service Worker (Workbox): cache-first for static, stale-while-revalidate for API
- Offline page
- Install prompt handling
- Background sync for mutations

### 9. Testing

| Type | Tool | When |
|------|------|------|
| Unit | Vitest / pytest | Every component, utility, API handler |
| Integration | Vitest + MSW / Testcontainers | API contracts, DB operations |
| E2E | Playwright | Critical user flows (auth, checkout, create) |
| Visual | Playwright + pixelmatch | UI regression |
| Performance | Lighthouse CI | Every PR |

### 10. Deployment

**Static (Vercel, Netlify, Cloudflare Pages):**
- `pnpm build` → deploy preview → promote to production
- Edge functions for auth/redirects

**Server (VPS, Railway, Fly.io, Cloudflare Workers):**
- Dockerfile (multi-stage, non-root user)
- Health check endpoint
- Graceful shutdown (SIGTERM)
- Log aggregation
- Metrics (Prometheus + Grafana or hosted)

**Database:**
- Migration runs before deploy (or blue-green)
- Backup verified
- Connection pooling (PgBouncer)

### 11. Observability

- **Logs:** Structured JSON (pino, structlog)
- **Metrics:** RED (Rate, Errors, Duration) + USE (Utilisation, Saturation, Errors)
- **Traces:** OpenTelemetry → Jaeger/Tempo/Honeycomb
- **Alerts:** Error rate > 1%, P99 latency > SLO, disk > 80%

## Rules

- **No `console.log` in production.** Use structured logger.
- **No secrets in repo.** Ever. Not even in `.env.example` with real values.
- **Accessibility is not optional.** WCAG 2.1 AA minimum.
- **Performance budget is a gate.** CI fails if bundle grows.
- **Mobile first.** Test on real devices, not just DevTools.

## Verification

- Lighthouse CI passes (Performance > 90, Accessibility > 95, Best Practices > 90, SEO > 90)
- All tests pass (unit, integration, E2E)
- No critical/high security findings (`npm audit`, `pip-audit`, CSP check)
- Bundle size within budget
- Deploy preview works and matches production config
- Evidence saved: Lighthouse report, test results, audit output

## Integration with SIGMA Runtime

```bash
sigma plan "Build a dashboard with real-time charts, auth, and PostgreSQL backend" --executor model
sigma run "Build a dashboard with real-time charts, auth, and PostgreSQL backend" --executor model
```

The orchestrator creates a pipeline with roles: researcher (stack selection), architect (system design), developer (implementation), qa (testing), security (audit), documentation (README, API docs).