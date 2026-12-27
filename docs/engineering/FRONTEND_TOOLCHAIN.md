# ZIM WEB — FRONTEND TOOLCHAIN REFERENCE

**Last Updated:** 2026-11-25  
**Package Manager:** `npm` (`frontend/package-lock.json`)

---

## 1. INSTALLED PROJECT-LOCAL FRONTEND TOOLS

| Tool | Version | Scope | Script / Command | Purpose |
| :--- | :--- | :--- | :--- | :--- |
| **TypeScript** | `^5.7.3` | `devDependencies` | `npm run typecheck` | Static type checking (`tsc --noEmit`) |
| **Vitest** | `^4.1.12` | `devDependencies` | `npm test` | Unit & component state-machine tests (`src/__tests__/`) |
| **Playwright** | `1.65.1` | `devDependencies` | `npm run test:e2e` | Desktop Chrome & Mobile Chrome (`Pixel 7`) E2E |
| **axe-core (`@axe-core/playwright`)** | Installed | `devDependencies` | Included in `npm run test:e2e` | Automated WCAG 2A / 2AA accessibility audit |
| **Lighthouse CI (`@lhci/cli`)** | `0.15.1` | `devDependencies` | `npm run audit:lhci` | Performance, Accessibility, Best Practices, SEO audits |
| **ESLint (`eslint` + `eslint-config-next`)** | Installed | `devDependencies` | `npm run lint` | Next.js & React code quality |
| **Prettier** | `3.10.1` | `devDependencies` | `npm run format:check` | Code formatting consistency |
| **Knip** | Installed | `devDependencies` | `npm run knip` | Unused file, dependency & export detection |
| **Vercel CLI** | `66.6.0` | Global (`npm -g`) | `vercel deploy ./frontend --yes` | Preview deployment & inspection |

## 2. CONDITIONALLY EXCLUDED / OPTIONAL TOOLS
- **Storybook:** `NOT_REQUIRED` — `frontend/src/components/ui/` primitives are already compact and verified via Vitest + Playwright; adding Storybook adds unnecessary maintenance overhead.
- **Chromatic CLI:** `BLOCKED` — optional visual cloud service requiring Chromatic project token.
