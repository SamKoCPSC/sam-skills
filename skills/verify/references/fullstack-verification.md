# Full-Stack Verification Checklist

Use the sections matching the surfaces touched by your diff. Skip sections
unrelated to the change, and never claim a check without running it.

## 1. Frontend / UI
- [ ] **Real render & interaction**: Drive the actual rendered flow in a real
  browser (or Playwright/Cypress/headless browser runner) — click, type, submit,
  navigate, and reload the page to verify state persists across refreshes.
- [ ] **Zero silent runtime errors**: Check browser console errors, uncaught
  promise rejections, React/framework hydration warnings, and failed network
  requests (4xx/5xx where unexpected).
- [ ] **Non-happy UI states**: Verify loading, empty, validation-error, and
  server-error states render cleanly without layout breakage or stuck spinners.
- [ ] **Responsive / layout sanity**: Check both desktop and narrow/mobile
  viewports when layout or styling changed.
- [ ] **Accessibility basics**: Interactive controls are keyboard-reachable,
  forms have labels, and error messages are visible and tied to fields.

## 2. Backend / API Endpoints
- [ ] **Real request/response contract**: Hit the running endpoint with real
  HTTP/GraphQL/RPC calls (not mocked handlers) and inspect status code,
  headers, and exact response payload shape.
- [ ] **Boundary validation**: Send malformed, missing, out-of-range, and
  unexpectedly typed fields; verify clean 4xx validation errors and confirm no
  partial side effects occurred.
- [ ] **Auth & authorization**: Test unauthenticated requests (401) and
  authenticated requests from a user who does **not** own the target resource
  (403/404) whenever endpoints touch user or tenant data.
- [ ] **Idempotency & retries**: Re-submit create/update/webhook calls where
  retries can happen and verify no duplicate rows, double charges, or duplicate
  emails/events.

## 3. Database, Schema & Persistence
- [ ] **Migration execution**: Run migrations cleanly against a fresh or
  realistic local database (and test rollback/down migration if supported).
- [ ] **Independent read-back**: After exercising the feature through the app
  or API, query the database directly (or fetch in a fresh session) to verify
  exact stored columns, foreign keys, timestamps, and constraints.
- [ ] **Existing data compatibility**: Verify existing rows created before the
  migration still load and behave properly with the new code.

## 4. Background Jobs, Webhooks & Async Flows
- [ ] **End-to-end execution**: Trigger the job/event and observe both job
  completion and resulting state changes, not merely that a message was
  enqueued.
- [ ] **Failure & retry handling**: Verify behavior when a downstream call
  fails or a payload is delivered twice.

## 5. Cross-Layer Regression Check
- [ ] **Shared types & contracts**: Confirm frontend client, backend handler,
  and DB schema agree on field names, nullability, and enum values.
- [ ] **Neighboring flows**: Exercise at least one adjacent flow sharing the
  same layout, middleware, auth guard, or table to confirm no collateral
  regression.
