# Application security assessment — interim technical report

**Assessment dates:** 2026-12-14–2026-12-15 (PST)  
**System:** Farm Credit Intelligence & Analytics Platform (independent portfolio lab)  
**Scope:** Master repository Python source in dashboard/, forecasting/, scripts/; pinned dashboard dependency inventory; Git history; CI regression tests; local WSL dashboard runtime and passive HTTP scan. No official FCA systems were tested.

## Executive summary

An automated application security CI workflow was configured using Bandit, CodeQL, pip-audit and Gitleaks. Initial SAST reported four low-severity/high-confidence subprocess-related findings. Source review did not demonstrate an exploitable command-injection path in the reviewed calls. The duplicated process invocation was replaced with an exact command allowlist in a shared module and six automated security regression tests. Retesting reported two low-severity findings (50% fewer scanner findings, not a quantified reduction in security risk), no medium/high findings, and six passing regression tests. No scan checks were suppressed.

## Evidence and comparison

| Metric | Baseline PR run #4 | Retest PR run #10 |
|---|---:|---:|
| CI jobs passed | 4/4 | 5/5 |
| Bandit lines scanned | 748 | 754 |
| High / medium / low findings | 0 / 0 / 4 | 0 / 0 / 2 |
| Bandit files skipped | 0 | 0 |
| Bandit suppressed findings | 0 | 0 |
| Known dependency vulnerabilities reported | 0 | 0 |
| Git commits scanned by Gitleaks | 24 | 27 |
| Leaks detected by Gitleaks | 0 | 0 |
| Secure launcher tests passed | Not yet implemented | 6/6 |

Baseline pip-audit JSON independently verified: 107 dependency entries, none skipped, zero reported vulnerabilities. Retest pip-audit JSON likewise contains 107 dependency entries, zero skipped and no reported vulnerabilities. The maintainer's CodeQL branch-filtered screenshot showed zero open alerts after successful analysis; individual alerts API access was unavailable.

- [Baseline run #4](https://github.com/AJ277/farm-credit-intelligence-platform/actions/runs/49349375031)
- [Retest run #10](https://github.com/AJ277/farm-credit-intelligence-platform/actions/runs/49351302197)
- [Hardening commit](https://github.com/AJ277/farm-credit-intelligence-platform/commit/d75eb669e1089ca25e6a46917dd90c3f2e1f70db)
- Baseline artifact SHA-256 verified against supplied digests: Bandit 26e07622383097bfc64b3b2aa568baf52bd5c2023af61e52ee60caa4db3e25ae; dependency audit c6a122c8841531afbcf1dee096d4796b7273aadcc169542d8239dc1d6ebd2ff1.
- Retest artifact SHA-256 matches GitHub metadata: Bandit 4ddd4dc71f7390eadabccd88c8a3942720d726871cdcf08f5caef37a67d67c6d; dependency audit ac4d45e37133e4ac8a74ef3efa8862837a0a9810d53093c1005a4fbc98697640.
- [Vulnerability register](vulnerability-register.csv) and [STRIDE threat model](threat-model.md).

## Residual risks and review

The shared secure launcher still imports subprocess and invokes a local executable with shell=False. Its exact argument allowlist rejects unauthorized strings and non-string values before execution; the approved calls, invalid JSON, process error and timeout behaviors have mocked unit tests. Retest Bandit JSON confirms B404 at reported line 4 and B603 at reported line 28, both in scripts/secure_launcher.py, low severity/high confidence. Artifact digests match GitHub run #10 metadata. B404 is an informational import warning (APPSEC-005); B603 is a residual low-risk pattern (APPSEC-006) with no demonstrated injection path through the reviewed interface. Owner acceptance is pending. The trusted launcher, interpreter, inherited environment and write permissions remain assumptions to verify locally. The original four locations have been resolved by consolidation; the two residual warnings remain visible and unsuppressed. Do not dismiss scanner findings or declare zero vulnerabilities merely because CI succeeds.

The maintainer activated ruleset 29506884, verified via the GitHub API: five required checks, strict up-to-date enforcement, pull requests required, deletion and force-push restrictions, and no bypass actors. Controlled PR #2 was blocked after one intentional regression failure and four successful scanning jobs; closed without merging and temporary branch deletion verified. See [security gate evidence](security-gates.md). Separate CodeQL alert severity enforcement remains pending.

## Local runtime and passive DAST baseline — 2026-12-15 PST

At local commit a686814, six secure-launcher regression tests passed; all four submodules were initialized. Streamlit 1.67.0 ran in the existing Python 3.13.18 virtual environment. Health returned HTTP 200 and ss confirmed WSL loopback binding at 127.0.0.1:8501. The ignored .env configuration file was initially mode 644 and changed to 600; stat confirmed the correction (APPSEC-007). No disclosure was demonstrated. The agricultural forecasting dashboard loaded; real finance/document interactions and end-to-end combined report verification remain pending.

ZAP 2.17.1, generated 2026-12-16 04:04:25 UTC (December 15 PST), targeted only http://127.0.0.1:8501. The Automation Framework plan used a one-minute traditional spider, passive scan configuration/wait and HTML/JSON report generation; no active scanner job. The supplied terminal output reported 77 URLs, 60 passing rule groups, 8 warning rule groups and 0 failed rule groups. JSON and HTML agree on 11 distinct alert variants: 0 high, 2 medium, 6 low, 3 informational. The JSON insight counted 68 endpoints, 86% JavaScript content types and 14 internal log warnings; zap.log was not supplied for review. The scanner caps alerts per rule, and these counts are not exhaustive coverage of interactive WebSocket or business logic.

| Alert variant | Risk / confidence | Register ID |
|---|---|---|
| 10020-1 anti-clickjacking | Medium / Medium | APPSEC-008 |
| 10021 nosniff | Low / Medium | APPSEC-009 |
| 10038-1 CSP | Medium / High | APPSEC-010 |
| 10049-3 cacheable content | Informational / Medium | APPSEC-011 |
| 10063-1 Permissions-Policy | Low / Medium | APPSEC-012 |
| 10096 timestamp | Low / Low | APPSEC-013 |
| 10109 modern application | Informational / Medium | APPSEC-014 |
| 90004-2 COEP | Low / Medium | APPSEC-015 |
| 90004-3 COOP | Low / Medium | APPSEC-016 |
| 90004-1 CORP | Low / Medium | APPSEC-017 |
| 10049-2 storable non-cacheable | Informational / Medium | APPSEC-018 |

Prioritize browser security headers via a loopback-only reverse proxy with WebSocket support. Test CSP compatibility and cross-origin policies; avoid weakening built-in CORS or XSRF. Public static asset caching may be appropriate; inspect the reported OpenAPI response and timestamp context before final disposition. The modern application alert reflects scanner coverage, not a demonstrated vulnerability. No findings have been suppressed or accepted. Raw artifacts remain local; SHA-256 of supplied files:
- JSON: b7f44b57435e4690d820638f8fb7d2f6d7750ea8f0c455e69c29da7c0cf08046
- HTML: 659de9ed9c437926e647b4b8185b4f30f26a3ed4c0ffea7bc5b07f8ffcf2f044
- YAML: 3ef216d191d4b1225d0cbd065017f15ed95293a5d1da9fc9394bfe75b02e71ee

## Local NGINX hardening and DAST retest — 2026-12-15 PST

Maintainer implemented a Docker NGINX reverse proxy on WSL loopback port 8502 forwarding to Streamlit on port 8501, with HTTP/1.1 WebSocket forwarding and a read-only configuration mount. nginx -t succeeded. HTTP health and root requests succeeded; root response showed X-Frame-Options DENY, X-Content-Type-Options nosniff, Referrer-Policy no-referrer, Permissions-Policy denying camera/microphone/geolocation and enforcing CSP (script-src self, style-src self unsafe-inline, restricted resource sources, object-src none and frame-ancestors none). ss confirmed both listeners on 127.0.0.1. No COEP, COOP or CORP directive was explicitly added. Subsequent browser screenshots support successful dashboard rendering and interaction; combined-report CLI remains unverified. Direct upstream access remains possible locally; the new headers apply to the proxy entry point only.

Retest ZAP 2.17.1 report generated 2026-12-16 04:13:00 UTC (December 15 PST), targeting http://127.0.0.1:8502. YAML confirmed the same one-minute traditional spider/passive scan plan, no active scan. HTML and JSON agree.

| Metric | Direct baseline | Proxy retest |
|---|---:|---:|
| URLs (terminal output) | 77 | 77 |
| Endpoints (JSON insight) | 68 | 68 |
| Passing rule groups | 60 | 63 |
| Warning groups | 8 | 5 |
| Failed rule groups | 0 | 0 |
| High / medium / low / informational alert variants | 0 / 2 / 6 / 3 | 0 / 1 / 2 / 2 |
| Distinct alert variants | 11 | 5 |

The missing anti-clickjacking, nosniff, CSP, and Permissions-Policy alerts were not reproduced and their corrective headers were independently observed (APPSEC-008/009/010/012); subsequent browser acceptance checks passed for the demonstrated functions. Missing-header findings are closed for the proxy entry point only. New medium/high-confidence CSP inline-style warning 10055-6 is APPSEC-019. Retest also reports CORP (90004-1), timestamp (10096), modern application (10109), and cacheable content (10049-3). COEP, COOP, and storable non-cacheable variants were not reproduced but no corresponding corrective control was implemented, so those are not closed. The reduction is 37.5% of warning groups and 54.5% of distinct alert variants, not measured risk reduction. No rules ignored per terminal output. Fourteen internal scanner log warnings remain unreviewed; identical endpoint counts do not prove identical coverage. Raw reports remain local. Supplied retest artifact SHA-256 hashes:
- JSON: d871af61d3e8f86f6966d7ec626b14aaa161a01ab03c3a3dffc6bc3e4ce786bf
- HTML: b61cb46dd8eeb24e8fa68897ca5e3076746004c6adc7cf64e006a9b58e6a4158
- YAML: e2c575bd80c986b4152d8ae8f193458eeead18edfa3ef861ae77d697934b9470

## Browser acceptance evidence — 2026-12-15 PST

Maintainer supplied screenshots of agricultural forecasts (41 states, development MAE 15.35 BU/acre), state selection changing from five to eight states with chart updates, financial screening (2026Q3, five displayed institutions, highest nonaccrual ratio 2.470%), and document intelligence excerpts, page references, and lexical scores. The final document screenshot explicitly shows localhost:8502; earlier dashboard screenshots omit the address bar and were supplied in response to proxy acceptance testing. A linked public FCA PDF opened in a separate browser tab. These observations support the tested dashboard workflows, not exhaustive browser testing or verification of the combined-report CLI. The proxy configuration is still local; reproducibility documentation is pending.

## Final cross-origin hardening and combined report verification — 2026-12-15 PST

The maintainer added CORP same-origin, COEP require-corp and COOP same-origin to the local NGINX proxy in stages; nginx -t and reload succeeded, and curl confirmed all three headers. The third passive scan reported 63 passing and 5 warning groups (CORP no longer reported, COEP warning returned). The fourth scan's terminal output reported 64 passing, 4 warning groups, 0 failed, 0 ignored and 77 URLs. ZAP 2.17.1 JSON and HTML were independently parsed and agree on four alert variants, 0 high, 1 medium, 1 low, 2 informational, with 68 endpoints in the JSON. The YAML confirms a one-minute traditional spider and passive analysis only on 127.0.0.1:8502. Rule 90004 passed and all three missing isolation header variants were absent. Final browser compatibility after the added isolation headers has not yet been confirmed. Direct upstream port 8501 still bypasses proxy headers.

| Metric | Baseline | Initial proxy | Final hardened proxy |
|---|---:|---:|---:|
| Distinct alert variants | 11 | 5 | 4 |
| Warning groups | 8 | 5 | 4 |
| Passing rule groups | 60 | 63 | 64 |
| High / medium / low / informational | 0 / 2 / 6 / 3 | 0 / 1 / 2 / 2 | 0 / 1 / 1 / 2 |
| URLs | 77 | 77 | 77 |

This is a 63.6% reduction in reported distinct alert variants and 50% reduction in warning groups, not a quantified security risk reduction. Fourteen scanner log warnings remain unreviewed. Final report generation time 2026-12-16 04:31:54 UTC. Remaining alert types: 10055-6 inline styles (Medium/High confidence, 3 instances); 10096 timestamp (Low/Low, 2); 10109 modern application (Informational/Medium, 3); 10049-3 cacheable content (Informational/Medium, 4). APPSEC-018 is not reproduced but remains pending endpoint review; no corresponding corrective cache policy was added. Formal risk acceptance remains pending.

SHA-256 of supplied final artifacts:
- JSON: 8540064e4867d345884c89280833ec704669560a25c87cb6ee1b642796043447
- HTML: 7bb1c8e76bc1ff72de52aaa5d5faab8336074a858a63bee54b7167d28c056da8
- YAML: 27f8de08ab8d54142facc9abd22624c0d5121ae7b4e0dbe20ab045a5b5419ba5

Combined-report CLI executed in the existing virtual environment and generated a 2.8 KB Markdown report. Supplied head and tail show 2026Q3 financial screening, 2025 USDA indicators, experimental 2026 forecasts, development MAE, FCA page references, source attribution and explicit research limitations. This verifies report generation and inspected sections, not independent accuracy of every underlying data point. Final proxy configuration capture, post-isolation browser verification and residual risk decisions remain outstanding.

## Reproducible NGINX configuration

The maintainer supplied the tested NGINX configuration, preserved in [nginx/default.conf](nginx/default.conf) in commit bed59c2f9db7228a616b451aa26cb04a605ce982. Repository content was fetched and compared with the supplied text. The maintainer subsequently fast-forwarded the local branch from a686814 to 266698b and ran diff -u against the running configuration; no differences were returned. The downloaded NGINX image digest reported by Docker was sha256:2ece2c0e9b7e6585b9877609bb3d843d8fd336abc61a05b5b11661e313fdc442.

For a new local Linux/WSL lab instance, start Streamlit on 127.0.0.1:8501 using the configured project environment, then from the repository root validate and launch the proxy (port 8502 must be free; do not launch a second container with the existing name):

```bash
IMAGE=nginx@sha256:2ece2c0e9b7e6585b9877609bb3d843d8fd336abc61a05b5b11661e313fdc442
sudo docker run --rm --network host \
  -v "$PWD/docs/appsec/nginx/default.conf:/etc/nginx/conf.d/default.conf:ro" \
  "$IMAGE" nginx -t
sudo docker run -d --name fca-security-proxy --network host \
  -v "$PWD/docs/appsec/nginx/default.conf:/etc/nginx/conf.d/default.conf:ro" \
  "$IMAGE"
curl -fsS http://127.0.0.1:8502/_stcore/health
curl -sS -D - -o /dev/null http://127.0.0.1:8502/
ss -ltnp | grep -E ':8501|:8502'
```

These reproduction commands use the reported digest instead of the mutable stable tag; the digest-pinned invocation itself has not been rerun. The configuration is for a local lab, not production: direct upstream access is still possible locally, and TLS, authentication, upstream isolation and deployment-specific resource policies need separate design and testing before external exposure. Final browser verification following the cross-origin header changes and residual finding dispositions remain pending.

## Manual timestamp alert validation — 2026-12-15 PST

The maintainer retrieved the two reported static JavaScript bundles over the loopback proxy and inspected the source context of each numeric match. In emotion-styled.browser.esm.DdOkyKg_.js, 1540483477 (0x5BD1E995) is a MurmurHash2-style multiplication constant used with character-code inputs and bitwise operations. In opacities.Blb4Ho7_.js, the reported digits 2104542553 occur within the decimal coefficient .2104542553 in a color conversion formula involving cube roots. Neither reported occurrence is a Unix timestamp. APPSEC-013 is closed as a manually validated false positive for these occurrences. The scanner rule remains enabled, no vendor assets were changed, and future matches require independent review. The historical final DAST count remains four reported variants, including this subsequently dispositioned alert.

## Manual static caching validation — 2026-12-15 PST

The maintainer retrieved the four resources reported by the final scan via the loopback proxy and compared SHA-256 digests of the HTTP response bodies to the corresponding installed Streamlit package files. All four comparisons returned True: favicon.png (image/png), emotion-styled.browser.esm.DdOkyKg_.js, opacities.Blb4Ho7_.js and utils.ob4wbeQt.js (application/javascript). Each returned HTTP 200 and Cache-Control: public, immutable, max-age=31536000. This validates expected static vendor asset caching for these four responses; no user-specific content was demonstrated. APPSEC-011 is dispositioned as expected behavior for the validated final-scan assets, not a scanner false positive. Earlier scan assets outside this set and dynamic endpoints were not independently verified by this comparison. APPSEC-018 (storable non-cacheable content) remains a separate endpoint review. Retain scanning without suppression and review any new cache alerts involving sensitive content. Historical scan counts are unchanged.

## Manual API and HTML cache validation — 2026-12-15 PST

The maintainer inspected the local /_stcore/agent/openapi.json response: HTTP 200, application/json, Cache-Control no-cache, and info.x-streamlit-agent-api=disabled. A single POST with an empty JSON object to /_stcore/agent/interact returned HTTP 403 Forbidden and the not_available error code at 2026-12-16 04:40:20 UTC. All eight configured security headers were present on the error response. The GET response bodies from /, /robots.txt and /sitemap.xml produced the same SHA-256 digest: ddc07668cbe37c6e6e003786a0df9ffb0cbd320deada94e5fa56197c62400351. This supports a shared application-shell response rather than distinct content on those routes. No sensitive disclosure was demonstrated in the inspected responses. APPSEC-018 is closed as expected behavior within the tested configuration. No-cache requires revalidation, not a prohibition on storage. This does not establish security for all sessions or API routes; the MCP endpoint was not independently exercised and OpenAPI inspection was limited to selected fields. Keep the agent API disabled unless needed and separately assessed. No cache policy change or scanner suppression was made.

## CSP compatibility assessment and rollback — 2026-12-15 PST

The maintainer observed an enforced CSP blocking an inline script and an external Streamlit metrics configuration request. The main dashboard rendered; metrics tracking reported deactivation. The blocked inline script's purpose has not been independently established. No relaxation of script-src or connect-src was made.

A temporary Content-Security-Policy-Report-Only header with style-src 'self' was added alongside the original enforced policy. The configuration passed nginx -t and both headers were confirmed by curl. Browser console evidence identified inline style violations from styled-components and PlotlyChart, including a grouped set of 26 console messages. This demonstrates that the proposed strict style policy would block observed style operations; actual enforced-policy functional impact was not tested. A time-limited local-lab exception for APPSEC-019 is recommended, not yet accepted. The maintainer restored the original configuration, nginx -t and reload succeeded (2026-12-16 04:49:28 UTC), and diff -u against the repository configuration returned no differences. The temporary report-only directive was removed from the configuration. Retain script restrictions and review nonce/hash or external stylesheet alternatives on upgrades or before external deployment. Final owner risk acceptance and release approval remain pending.

## Secure development alignment

Conceptual mapping to NIST SP 800-218 SSDF v1.1: PW.1 secure design (STRIDE), PW.5 secure coding (allowlist), PW.7 code review and analysis (Bandit/CodeQL), PW.8 executable testing (security regression and passive DAST baseline/retest), RV.1 vulnerability identification (scanner results), RV.2 assessment and remediation (register and retest), PO.4 criteria for security checks (workflow gates and verified negative-path repository enforcement). This is a practice mapping, not a certification or formal compliance assessment.

## Remaining acceptance criteria

1. Obtain maintainer review and explicit residual risk decision for APPSEC-006; retain APPSEC-005 for monitoring. Static artifact review completed; CodeQL branch screenshot showed zero open alerts.
2. Verify browser compatibility after final isolation policies, review residual CSP, reassess dynamic cache/API exposure if the configuration changes (APPSEC-018 manual review completed), obtain owner risk dispositions. The preserved configuration was verified against the local file. Combined-report generation and inspected sections verified. Repeat passive scan if policies change. Never scan external FCA/USDA services.
3. After approved initial merge and a successful main-branch CodeQL scan, evaluate separate alert severity enforcement and confirm scheduled CI operation.
4. Review CI action and tool version pinning, assess separate submodules, and document limitations. Do not claim complete platform coverage.
5. Obtain maintainer review, complete any additional remediation and publish a final dated report before merging.

Passive DAST baseline and initial remediation retest completed; no active attack scanning, final release approval, formal risk acceptance, or production deployment is claimed.
