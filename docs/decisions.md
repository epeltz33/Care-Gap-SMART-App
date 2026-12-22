# Architecture Decision Log

Short records of the design decisions behind CareGap: what was decided, why, and what it costs. New entries go at the bottom. A decision is never edited after the fact. If it changes, add a new entry that supersedes the old one, so the history stays honest.

**Template**

```
## NNN — Title
**Date:** YYYY-MM-DD · **Status:** Accepted | Superseded by NNN
**Context:** What problem or constraint forced a choice.
**Decision:** What we chose.
**Consequences:** What this costs or makes harder, and what it rules out.
```

---

## 001 — Flask as backend-for-frontend; tokens stay server-side
**Date:** 2026-10-23 · **Status:** Accepted
**Context:** SMART on FHIR allows browser-only apps (public clients) to run the OAuth flow entirely in JavaScript. That puts access tokens to clinical data in the browser, where any XSS vulnerability can steal them.
**Decision:** Flask acts as a confidential OAuth client. It runs the authorization code + PKCE flow, keeps access and refresh tokens in a server-side session store, and gives React only an httpOnly, Secure, SameSite session cookie. React never calls the FHIR server directly.
**Consequences:** More code and a stateful session store, and every FHIR request goes through Flask, adding a network hop. In exchange, tokens can't be read by page scripts, and Flask becomes the single choke point for authorization checks and audit logging (see 002, 005).

## 002 — No clinical data persisted; no PHI in logs
**Date:** 2026-10-23 · **Status:** Accepted
**Context:** Caching FHIR resources locally would make pages faster but create a second copy of patient data that would need to be secured, kept in sync, and eventually deleted.
**Decision:** The FHIR server is the only source of truth. Postgres stores sessions, users/roles, and the audit log only. Application logs record resource types and IDs, never clinical values, names, or birth dates.
**Consequences:** Every page load fetches live from FHIR, so performance depends on the FHIR server. If that becomes a problem, the fix is short-lived in-memory caching scoped to a session, not database persistence.

## 003 — Care-gap rules defined as data
**Date:** 2026-10-23 · **Status:** Accepted
**Context:** Hardcoding each care gap as a Python function makes rules hard to review for clinical correctness and requires code changes to add or adjust one.
**Decision:** Each rule is a YAML file in `backend/app/rules/definitions/` specifying qualifying codes (with code system), the evidence to look for, the lookback window, and thresholds. A generic engine evaluates all rules; it contains no rule-specific logic.
**Consequences:** The YAML schema must be designed and validated up front, and some complex logic may not fit it. The production-grade equivalent is CQL (Clinical Quality Language); migrating to CQL is a possible future direction, not a current goal.

## 004 — Discover auth endpoints instead of hardcoding them
**Date:** 2026-10-23 · **Status:** Accepted
**Context:** The app must run against the SMART Health IT sandbox, a local HAPI server, and eventually Epic's sandbox, each with different OAuth endpoints.
**Decision:** On launch, read `{fhir_base}/.well-known/smart-configuration` and use the endpoints and capabilities it returns. The only per-environment config is the FHIR base URL and client credentials.
**Consequences:** One extra HTTP call per launch (cacheable), plus a clear error path when discovery fails or the server lacks a required capability.

## 005 — Request minimum-necessary SMART scopes
**Date:** 2026-10-23 · **Status:** Accepted
**Context:** Broad scopes like `patient/*.rs` are convenient but grant access to far more data than the app uses.
**Decision:** Phase 1 requests `launch/patient openid fhirUser patient/Patient.rs patient/Condition.rs patient/Observation.rs patient/MedicationRequest.rs` (SMART v2 syntax). Any new scope requires a new entry in this log.
**Consequences:** Adding a feature that needs a new resource type means updating scopes and re-authorizing. That friction is intentional.

## 006 — Implement the OAuth flow by hand
**Date:** 2026-10-23 · **Status:** Accepted
**Context:** SMART client libraries exist and would save time, but they hide the flow this project is meant to demonstrate understanding of.
**Decision:** Write discovery, the authorize redirect, `state` and PKCE handling, the token exchange, and refresh directly with `requests`. Follow the SMART App Launch v2 spec.
**Consequences:** More code to write and test, and more room for security mistakes. The mitigation is unit tests for each step, including rejecting a mismatched `state` and a failed PKCE verification.

## 007 — Synthetic data and a real FHIR server in CI
**Date:** 2026-10-23 · **Status:** Accepted
**Context:** Mocking FHIR responses alone wouldn't catch real-world issues like paging, search parameter behavior, and missing fields.
**Decision:** Unit tests use small Synthea fixture bundles committed to the repo. Integration tests run in GitHub Actions against the `hapiproject/hapi` Docker image, seeded with Synthea patients at runtime. The full Synthea output is never committed.
**Consequences:** CI is slower, since HAPI takes time to start and seed. In exchange, every PR is tested against a real FHIR R4 server.

## 008 — Server-side sessions in Postgres; SameSite=Lax cookie
**Date:** 2026-10-23 · **Status:** Accepted
**Context:** Decision 001 needs a server-side store for tokens. The session cookie must also survive the OAuth callback, which arrives as a top-level cross-site redirect from the authorization server.
**Decision:** Use Flask-Session with the SQLAlchemy backend, so sessions live in the Postgres instance we already run. The cookie is httpOnly, Secure (except local dev over http), and `SameSite=Lax`. `Strict` would drop the cookie on the callback redirect and lose the stored `state` and PKCE verifier.
**Consequences:** No extra infrastructure (e.g., Redis). Expired sessions accumulate and need periodic cleanup. `Lax` still blocks the cookie on cross-site POSTs; the `state` check remains the CSRF defense for the callback.

## 009 — Only follow paging links on the FHIR server's own origin
**Date:** 2026-12-22 · **Status:** Accepted
**Context:** The next-page URL in a search Bundle is chosen by the server, and the FHIR client sends the access token with every request. A bad or compromised link could send that token to another host, or over plain http.
**Decision:** Follow a `next` link only if its scheme, host, and port match `FHIR_BASE_URL`. Otherwise raise an error instead of returning partial results, since missing data could look like a care gap.
**Consequences:** A server that serves pages from a different host, or a misconfigured proxy, will fail until its base URL is fixed or this decision is superseded.
