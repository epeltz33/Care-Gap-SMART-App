"""SMART App Launch v2: discovery, authorize redirect, callback, token refresh.

Implemented by hand (docs/decisions.md 006). Not written yet: this module is
built in small, tested steps, one stage of the flow at a time.

Planned flow (standalone launch):
  1. GET /auth/launch   -> discover endpoints from
                           {FHIR_BASE_URL}/.well-known/smart-configuration,
                           generate `state` + PKCE verifier/challenge (S256),
                           store both in the server session, redirect to
                           authorization_endpoint.
  2. GET /auth/callback -> reject if `state` mismatches, exchange code +
                           code_verifier at token_endpoint (confidential
                           client), store tokens + patient ID in the session.
  3. refresh_token()    -> called by the FHIR client when the access token
                           has expired.
"""

from . import auth_bp  # noqa: F401
