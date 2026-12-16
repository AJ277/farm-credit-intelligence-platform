# Farm Credit Intelligence & Analytics Platform
## Application Security Assessment Closeout Record

**Date:** December 15, 2026 (Pacific time)  
**Owner:** Andrew Jay Klein  
**Scope:** Independent local research application; Python/Streamlit dashboard, shared launcher, dependency lock, GitHub CI and loopback NGINX proxy. Not a production or official FCA/USDA system.  
**Status:** Technical assessment documented; release approval and repository reconciliation pending.

### Security testing and remediation

| Measure | Baseline | Retest |
|---|---:|---:|
| Bandit reported findings | 4 | 2 |
| ZAP distinct reported alert variants | 11 | 4 |
| ZAP warning groups | 8 | 4 |
| ZAP high-severity alert variants | 0 | 0 |

The decreases are 50%, 63.6%, and 50%, respectively, in scanner counts, not estimates of risk reduction. The passive ZAP scans covered 77 discovered URLs and 68 reported endpoints. The final scan reported 64 passing rule groups, four warning groups and no failing groups. The scanner retained its rules; these are historical scan totals and include manually dispositioned findings. The 107 audited dependency entries produced no known findings in the recorded dependency audit; this is not a guarantee of dependency safety.

The shared launcher uses an exact allowlist of two command tuples, a fixed launcher path, `shell=False`, error propagation and a 120-second timeout. Six local tests passed. File ownership was `andyj:andyj`; `.env` was mode 600, `scripts/platform.sh` was 755, and `scripts/secure_launcher.py` and `dashboard/app.py` were 644. The trusted interpreter, inherited environment, parent directories and launcher remain security assumptions, not exhaustively verified boundaries.

The loopback proxy applies eight security headers. Its original enforcing CSP was restored after a temporary report-only CSS compatibility test. NGINX syntax validation and reload succeeded; a subsequent file comparison returned no differences against the checked-in proxy configuration. The health endpoint returned `ok`. The browser rendered forecasts, charts, financial results and expanded document retrieval results after hardening. Source-document browser tabs were visible; successful final navigation and the state-selection update were not independently demonstrated in the final screenshots. The console showed blocked inline script execution and external metrics requests; the script's purpose remains unverified.

### Manual disposition evidence

- APPSEC-005: Retain and monitor the security-sensitive subprocess import.
- APPSEC-006: Residual low-severity subprocess risk; owner approved a time-limited exception.
- APPSEC-011: Four final-scan static assets matched installed Streamlit assets by SHA-256; expected public caching for these responses.
- APPSEC-013: Two numeric matches were examined in JavaScript context and identified as a hashing constant and a color-conversion coefficient rather than timestamps.
- APPSEC-014: Modern JavaScript application; traditional passive spider coverage is limited.
- APPSEC-015 through 017: Final passive scan passed cross-origin header rule 90004; configured headers confirmed, main application functionality observed. Full final interaction checks remain limited as noted above.
- APPSEC-018: Inspected disabled agent API returned HTTP 403 `not_available` for the tested interaction request. Three HTML routes returned matching SHA-256 digests. Expected behavior for inspected responses only; no exhaustive API or authenticated cache assessment.
- APPSEC-019: Medium-severity inline CSS finding; report-only test identified styling operations from styled-components and PlotlyChart. Owner approved a time-limited exception. Actual enforcement of stricter CSS was not tested.

### Residual risk acceptance

Andrew Jay Klein approved the proposed APPSEC-006 and APPSEC-019 exceptions in the assessment conversation on December 15, 2026 PST. Both are restricted to the independent local laboratory and expire March 15, 2027. Reassessment is required on material changes, runtime or dependency upgrades, and before external deployment.

APPSEC-006: Maintain the exact allowlist, shell-free execution, trusted runtime assumptions, restricted file permissions, and mandatory security regression testing. Review any new execution path.

APPSEC-019: Maintain the enforced script and resource restrictions, loopback-only scope, cross-origin policies, and other configured headers. Assess nonce/hash or external stylesheet alternatives before expanding scope. Acceptance does not mean the residual findings were eliminated.

This record captures the owner's approval; the tracked register and assessment report still need reconciliation. The prior GitHub write did not complete. No source, workflow, scanner threshold or security control is altered by this record.

### CI and release governance

- Latest verified branch head: `dad960d4879f7b89e91ec207cd3bf018472778c0`.
- Main branch last verified unchanged: `c4ba56b6f799c536cb4d1ab4a89e7f3dace8868f`.
- [CI run 49722850376](https://github.com/AJ277/farm-credit-intelligence-platform/actions/runs/49722850376): Bandit, CodeQL, pip-audit, Gitleaks and secure launcher regression jobs passed.
- [Required checks ruleset](https://github.com/AJ277/farm-credit-intelligence-platform/rules/29506884): active; strict up-to-date required status checks; no bypass actors; default-branch target; pull requests required; force push and deletion restricted.
- [Controlled negative test PR #2](https://github.com/AJ277/farm-credit-intelligence-platform/pull/2): failing required regression check blocked an otherwise conflict-free PR; closed without merging; temporary branch deletion subsequently verified.
- [Release PR #1](https://github.com/AJ277/farm-credit-intelligence-platform/pull/1): last verified open, draft, conflict-free, not merged. Final repository review and separate release approval required. Reverify CI for any later head.

### Remaining release and follow-up items

1. Reconcile approved risk exceptions and final test evidence in the tracked register and assessment report; retain historical findings and explicitly identify outstanding interaction checks.
2. Review the updated documentation and exact PR head, complete remaining browser interaction confirmation, and obtain separate release approval. Do not bypass required checks.
3. After an approved merge, verify default-branch CI and evaluate separate CodeQL alert severity gating and scheduled execution.
4. Review CI dependency/action pinning, submodule scope, scanner coverage, and runtime trust assumptions. No active attack scanning, exhaustive API testing, production deployment, or formal compliance certification is claimed.
