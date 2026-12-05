---
name: playwright-e2e
description: "Playwright e2e tests against a mocked backend, and driving the app with the Playwright MCP. Use when adding or fixing e2e tests, mocking endpoints, or checking a user flow in the browser."
metadata:
  rules: 2026-09-05
  type: domain
  reader: both
---

# playwright-e2e

End-to-end tests for the Nuxt SPA run against a **mocked backend** — Django does NOT run. Commands, the covered flows, the mock users and the shared mock data: `nuxt/TESTING.md`.

| | Dev | Test |
|---|---|---|
| Nuxt | `https://localhost:3018` | `https://localhost:3019` |
| Env file | `.env` | `.env.test` |
| Backend URL | `http://localhost:8018/api` | `http://localhost:8019/api` (mocked) |

Playwright intercepts every request to `:8019` with `page.route`. Tests import `test`/`expect` from `./fixtures`, **not** from `@playwright/test`: the custom `test` installs a **catchAll**, so any request without an explicit mock returns `501 {"detail": "No mock for <METHOD> <URL>"}`. A test failing with that message needs a mock, not looser assertions.

Atomic mock helpers live in `e2e/mocks/handlers.ts`, JSON shapes in `e2e/mocks/auth.ts`; compose them per scenario (`login.test.ts` is the instance to copy) and add a helper to `handlers.ts` once an endpoint appears in more than one test. After a successful login the `dashboard.js` middleware calls `fetchCatalogs()` (`GET /catalogs/all/`): mock it with `{}` so the catchAll's 501 does not clutter the log. The auth cookie is `auth_onigies`; `setAuthCookie` in `e2e/helpers.ts` starts a test already logged in.

## Workflow: MCP ↔ e2e tests

Driving the app with the MCP runs against the **real local Django**, whose data is a production restore with real addresses. Local email goes to the console by default; leave `EMAIL_SEND_REAL` unset unless the flow under check is the sending itself, and say so in the report when it was on.

Each time the Playwright MCP is used to check a flow:

1. **Before opening the browser** — check whether an `e2e/*.test.ts` already covers the flow. If it does, run it (`npx playwright test e2e/<file>.test.ts`) instead of exploring; if it is incomplete or broken, use the MCP only on the uncovered part.
2. **While navigating** — keep notes of the URLs in order (including `?token=…`), the fields filled and their values, what was verified (text, element, redirect, cookie), the workarounds needed (Vuetify input quirks, async `onMounted` races) and any bug found.
3. **After** — a new flow with no test, a bug worth a regression test, or an incomplete test becomes a proposal; a one-off exploration is only reported.

## Selector conventions

- **Prefer `getByLabel` / `getByRole` / `getByText`** — resilient to layout changes.
- **Vuetify `v-text-field`** exposes its label to `getByLabel`. Use `{ exact: true }` when labels overlap («Contraseña» vs «Confirmar contraseña» vs «Nueva contraseña»).
- **Icon buttons** (tooltip-only) get no accessible name from Vuetify's `v-tooltip`: add `data-testid="<purpose>-button"` to the source component and use `getByTestId`.
- **Alerts** — `.v-alert` is the root class for any variant.
