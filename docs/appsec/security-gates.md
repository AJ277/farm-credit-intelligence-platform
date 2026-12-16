# Repository security gates — maintainer setup

The connected GitHub integration cannot administer branch protection. Repository ruleset listing returned an empty list on 2026-12-14; legacy protection status is unknown because its API returned 403. The following are proposed controls, not enabled settings.

## 1. Inspect alerts and evidence

1. Open repository **Security and quality** (or **Security**) > **Code scanning**. Filter for appsec-devsecops if available; check open alerts and confirm which branch/analysis is shown. If the default-branch view lacks a scan, that is not evidence of zero findings.
2. Open [run #10](https://github.com/AJ277/farm-credit-intelligence-platform/actions/runs/49351302197), download bandit-results and dependency-audit ZIP artifacts, and review the JSON. Keep the reports private if they contain sensitive data.
3. Record each actual alert with validation evidence, fix/retest status or a documented risk decision.

## 2. Require CI before merging

In repository **Settings > Rules > Rulesets**, choose a new branch ruleset (or use **Settings > Branches** for classic branch protection if that is available instead). Name it Main - AppSec quality gate. Target only the default branch main. Do not target the development branch.

Proposed settings:

- Require pull requests before merging.
- Require status checks to pass before merging; select the exact checks as GitHub lists them, corresponding to:
  - Bandit source scan
  - Python dependency audit
  - Gitleaks repository scan
  - CodeQL Python analysis
  - Secure launcher regression tests
- Require branches to be up to date before merging if appropriate.
- Block force pushes and branch deletion on main.
- For a solo repository, do not require an independent approving reviewer unless one is available; authors cannot approve their own PR.
- Review bypass settings carefully to avoid self-lockout; use minimum privileges.
- If the plan and UI support required code-scanning results, configure alert severity thresholds separately. A successful CodeQL workflow is not equivalent to zero alerts. Bandit currently fails only on high severity and medium-or-higher confidence; evaluate a stricter policy after triage.

Save/activate only after the exact checks are selectable. Verify the rule on a pull request; if checks are not selectable or the rule is not enforced, record that as a limitation. Do not merge the current draft PR until the remaining review and local tests are finished.

## 3. Continuous monitoring

The workflow has a weekly schedule and PR/push triggers. Scheduled execution and manual dispatch depend on the workflow being present on the default branch; these are not yet verified because main has not received the AppSec workflow. Once approved and merged, confirm a scheduled run and set up regular review of findings.

## 4. Local verification

Follow [the AppSec runbook](README.md) to run ZAP against the owned local Streamlit instance. Keep the dashboard bound to loopback. Confirm full integration with local data, then capture sanitized DAST evidence. A successful passive baseline does not prove the absence of all vulnerabilities.

## 5. Implementation evidence — 2026-12-14

The maintainer created and activated [Main - AppSec Security Gate](https://github.com/AJ277/farm-credit-intelligence-platform/rules/29506884). The repository ruleset API confirmed enforcement=active, target=default branch, no bypass actors, deletion and non-fast-forward restrictions, required pull requests with zero approvals, and all five named status checks bound to GitHub Actions. Strict up-to-date branch checking is currently false; enabling it is recommended and remains pending. Separate CodeQL alert-result enforcement is not configured, because the default branch has not yet been scanned. A screenshot of the development branch's code-scanning view showed zero open alerts; the individual alert API was not accessible. Actual negative-path enforcement (blocking a failing PR) remains untested. No merge has been performed.

### Follow-up verification

On 2026-12-14 the maintainer enabled strict required status checks. The repository ruleset API confirmed strict_required_status_checks_policy=true, enforcement=active, default-branch targeting, no bypass actors, and the same five GitHub Actions checks. Negative-path enforcement testing remains pending; separate CodeQL alert-result enforcement is not yet configured. No merge was performed.

### Controlled negative-path test — 2026-12-14

An isolated branch `test/appsec-gate-negative` was created from AppSec commit `0db64b83a420d91e3744c37672162958bb8901f1`. Test commit `76c7359da0d8b4bf0877aad1d8cb898858a8f91f` added a deliberate unittest assertion failure without altering application code. [PR #2](https://github.com/AJ277/farm-credit-intelligence-platform/pull/2) targets main and is not a draft. [CI run #22](https://github.com/AJ277/farm-credit-intelligence-platform/actions/runs/49361522117) reported six original regression tests passing and one intentional failure, with exit code 1; GitHub's PR API returned mergeable=true (no merge conflicts), mergeable_state=blocked, and merged=false. At the last check Bandit, pip-audit, and Gitleaks succeeded and CodeQL was still running. Therefore the failing check and blocked state are verified, but final isolation of the failing check as the only blocker requires review after CodeQL completes. Do not merge PR #2. Close it and delete only the temporary branch after collecting final evidence. Original AppSec PR #1 and main were not changed by the test.

### Final negative-path verification and cleanup

All five jobs of CI run #22 completed: Bandit, CodeQL, dependency audit and Gitleaks succeeded; Secure launcher regression tests failed solely on the intentional assertion (6 original tests passed). GitHub reported mergeable=true, mergeable_state=blocked, draft=false and merged=false after completion. This verifies a failed required check blocks the otherwise conflict-free PR. PR #2 was closed without merging. The main branch SHA remained c4ba56b6f799c536cb4d1ab4a89e7f3dace8868f. Temporary branch deletion requires maintainer action in GitHub UI; the connected integration has no branch deletion action. No application vulnerability was introduced.
