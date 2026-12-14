# Application security assessment — interim technical report

**Assessment date:** 2026-12-14  
**System:** Farm Credit Intelligence & Analytics Platform (independent portfolio lab)  
**Scope:** Master repository Python source in dashboard/, forecasting/, scripts/; pinned dashboard dependency inventory; Git history; CI regression tests. No official FCA systems were tested.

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

Baseline pip-audit JSON independently verified: 107 dependency entries, none skipped, zero reported vulnerabilities. Retest log reports no known vulnerabilities; retest dependency JSON not independently reviewed. CodeQL analysis completed and uploaded results, but individual alert status is not yet verified.

- [Baseline run #4](https://github.com/AJ277/farm-credit-intelligence-platform/actions/runs/49349375031)
- [Retest run #10](https://github.com/AJ277/farm-credit-intelligence-platform/actions/runs/49351302197)
- [Hardening commit](https://github.com/AJ277/farm-credit-intelligence-platform/commit/d75eb669e1089ca25e6a46917dd90c3f2e1f70db)
- Baseline artifact SHA-256 verified against supplied digests: Bandit 26e07622383097bfc64b3b2aa568baf52bd5c2023af61e52ee60caa4db3e25ae; dependency audit c6a122c8841531afbcf1dee096d4796b7273aadcc169542d8239dc1d6ebd2ff1.
- [Vulnerability register](vulnerability-register.csv) and [STRIDE threat model](threat-model.md).

## Residual risks and review

The shared secure launcher still imports subprocess and invokes a local executable with shell=False. Its exact argument allowlist rejects unauthorized strings and non-string values before execution; the approved calls, invalid JSON, process error and timeout behaviors have mocked unit tests. Residual Bandit B404/B603 patterns are expected from source review but require latest JSON verification. Do not dismiss scanner findings or declare zero vulnerabilities merely because CI succeeds.

GitHub ruleset listing returned no repository rulesets; legacy branch protection could not be read with the connected integration. No mandatory checks are claimed. CodeQL alert API was inaccessible to the integration. See the manual setup guide.

## Secure development alignment

Conceptual mapping to NIST SP 800-218 SSDF v1.1: PW.1 secure design (STRIDE), PW.5 secure coding (allowlist), PW.7 code review and analysis (Bandit/CodeQL), PW.8 executable testing (security regression; dynamic testing pending), RV.1 vulnerability identification (scanner results), RV.2 assessment and remediation (register and retest), PO.4 criteria for security checks (workflow gates; repository enforcement pending). This is a practice mapping, not a certification or formal compliance assessment.

## Remaining acceptance criteria

1. Review the latest Bandit and pip-audit JSON and CodeQL alerts; record dispositions and residual risk decisions.
2. On the configured development machine, check out the AppSec branch, verify full dashboard and report integration, perform local OWASP ZAP passive baseline and evaluate alerts. Never scan external FCA/USDA services.
3. Establish required checks on main through GitHub settings; verify enforcement on a test PR.
4. Review CI action and tool version pinning, assess separate submodules, and document limitations. Do not claim complete platform coverage.
5. Obtain maintainer review, complete any additional remediation and publish a final dated report before merging.

No DAST, final release approval, formal risk acceptance, or production deployment is claimed in this interim report.
