# Application threat model — STRIDE

Date: 2026-12-14 | Scope: independent Farm Credit Intelligence & Analytics Platform, master repository and observed interfaces. This is a source-based design review, not a penetration test or official FCA system assessment.

## Assets and trust boundaries

- Browser/user to Streamlit server (HTTP/WebSocket; local loopback is the intended DAST configuration, not a verified deployment setting).
- Streamlit and combined-report code to scripts/secure_launcher.py to scripts/platform.sh to the autonomous agent and local SQLite/document stores.
- USDA CSV and forecast CSV/JSON to dashboard/data.py; model outputs to browser and Markdown report.
- Local .env, Python interpreter, file system and dependencies to application runtime.
- Git contributors/pull requests to GitHub Actions runners, scanner packages, external advisory services and uploaded results. Submodule code is a separate assessment scope.
- Optional external Databricks/Ollama workflows are dependencies/interfaces, not validated by this assessment.

```mermaid
flowchart TD
 U[Local browser] -->|HTTP and WebSocket| D[Streamlit dashboard]
 F[USDA and forecast files] -->|SHA-256 and schema checks| D
 R[Combined report] --> L[Allowlisted secure launcher]
 D --> L
 L -->|Fixed argument list| S[Bash platform launcher]
 E[Local environment and interpreter] --> S
 S --> A[Autonomous agent component]
 A --> Q[(SQLite financial data)]
 A --> I[(Document index)]
 G[GitHub pull request] --> C[CI security scans and regression tests]
 C --> V[Reports and reviewer decisions]
```

## Threat register

Ratings are qualitative priorities for this local research deployment; no CVSS scores or exploitability claims are inferred. High means prioritize before any shared deployment. Medium means plan and verify controls. Low means monitor or document.

| ID | STRIDE category / threat | Existing evidence | Residual priority | Proposed treatment and verification |
|---|---|---|---|---|
| TM-01 | Spoofing / unauthorized dashboard access | No authentication layer observed in dashboard/app.py | High for shared deployment; local only pending verification | Bind to loopback; keep XSRF and CORS enabled; if shared, require authenticated reverse proxy and authorization. Verify listener and session configuration. |
| TM-02 | Tampering / command injection | Shared launcher enforces two exact argument tuples, shell=False, fixed path and timeout. Six mocked regression tests passed. | Low within reviewed call sites | Retain guard, test new commands before expansion; review launcher integrity and trusted interpreter/environment. |
| TM-03 | Tampering / manipulated input or metadata | dashboard/data.py compares SHA-256, checks row counts, duplicates, numeric ranges and validation metadata. | Medium | Hashes alone cannot authenticate data if attacker can replace both files and metadata. Restrict write access; consider signed manifests or independently trusted hashes. Test modified files and metadata. |
| TM-04 | Repudiation / untraceable security changes | Git commit history, CI run records, vulnerability register | Medium | Require PR checks and documented approvals; preserve sanitized reports and commit identifiers; consider signed commits. |
| TM-05 | Information disclosure / local paths and error details | Dashboard displays exception strings and metadata; .env and output/ ignored by Git | Medium | Use generic user-facing errors and access-controlled diagnostic logs; review metadata and sensitive paths before shared deployment. |
| TM-06 | Denial of service / expensive requests and parsing | Subprocess timeout 120 seconds; Streamlit cache TTL 300 seconds for FCA retrieval | Medium | Limit dataset sizes, concurrent requests and runtime resources; assess cache behavior and failure recovery. |
| TM-07 | Elevation of privilege / compromised runtime or dependencies | CI default contents:read; CodeQL has security-events:write; lock file audited | Medium | Run app without admin/root; verify permissions and executable provenance; pin CI actions and scanner image to verified immutable references; audit component environments separately. |
| TM-08 | Tampering / malicious links or untrusted content | Dashboard uses Streamlit rendering and permits http/https source URLs | Medium | Prefer HTTPS and approved source hosts when provenance permits; verify external content and link handling; review generated Markdown. |
| TM-09 | Information disclosure / secrets in Git | Gitleaks found no leaks across 27 commits in run #10; .env ignored | Low | Rotate any actual exposed credentials; continue scanning; avoid raw sensitive output in CI artifacts. |
| TM-10 | Tampering / malicious contributions or CI supply chain | CI checks run on PRs; workflow action tags and container tag are mutable | Medium | Require checks on main; review workflow changes; verify action SHAs and image digests before pinning. Avoid exposing privileged secrets to untrusted PRs. |

## Verification and limitations

- Source review: dashboard/app.py, dashboard/data.py, scripts/secure_launcher.py, scripts/platform.sh, .github/workflows/appsec.yml, .gitignore, .env.example.
- Evidence: [CI run #10](https://github.com/AJ277/farm-credit-intelligence-platform/actions/runs/49351302197).
- Pending: local runtime verification, OWASP ZAP passive baseline, individual CodeQL alerts and final Bandit JSON review, submodule assessments, full integration tests using the configured datasets.
- Threat model is a design artifact. It is not a claim that each risk is a confirmed vulnerability or that proposed controls have been deployed.
