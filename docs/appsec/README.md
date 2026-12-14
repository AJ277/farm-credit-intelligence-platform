# Application Security and DevSecOps Lab

## Scope and objectives

This is an independent portfolio project, not a production FCA system. The initial AppSec assessment covers the master repository's Python sources, pinned dashboard dependency inventory, and Git history. Git submodules are separate repositories and require their own scans. Only scan the local dashboard you own and control, using synthetic or public research data; do not scan external FCA or USDA services.

## Continuous integration

The Application Security CI workflow runs on pull requests, pushes to main and appsec-devsecops, weekly on the default branch, and manual dispatch when available. Jobs are independent.

| Control | Tool | Gate / evidence |
| --- | --- | --- |
| SAST | Bandit | JSON report of all severities; high severity and medium-or-higher confidence fail the job |
| SAST | CodeQL | Python security-extended analysis; review GitHub Security code scanning alerts; a successful analysis is not a zero-findings guarantee |
| SCA | pip-audit | Audits the pinned dashboard lock file without installing or resolving dependencies; known vulnerabilities fail the job; inspect skipped or unavailable packages |
| Secrets | Gitleaks | Full checked-out Git history; redacted logs; findings or scanner failures fail the job |
| DAST | OWASP ZAP | Local baseline scan of the running dashboard; reports reviewed manually |

The workflow uses read-only repository permissions by default. Only CodeQL receives security-events write permission. The current action tags and Gitleaks image tag are mutable; pin verified commit SHAs and image digests before production use. No deployment or branch protection is configured here. Enable required status checks after establishing a clean baseline; CodeQL alert enforcement requires appropriate repository rules.

## Run local checks in Ubuntu / WSL

From the repository root:

```bash
python3 -m venv .venv-appsec
source .venv-appsec/bin/activate
python -m pip install bandit pip-audit
mkdir -p /tmp/fca-appsec-results
bandit -r dashboard forecasting scripts -f json -o /tmp/fca-appsec-results/bandit.json
pip-audit -r requirements-dashboard-lock.txt --no-deps --disable-pip --format json --output /tmp/fca-appsec-results/pip-audit.json
docker run --rm -v "$PWD:/repo:ro" ghcr.io/gitleaks/gitleaks:latest git /repo --redact=100 --no-banner
```

Run commands separately; a nonzero exit is evidence to investigate, not proof that the scanner is broken.

## DAST: local OWASP ZAP baseline

Prerequisites: Docker with Linux containers and the existing configured dashboard environment. Start the actual application on loopback, with XSRF and CORS protections left enabled. In terminal 1, from the repository root:

```bash
PYTHONPATH="$PWD" .venv-usda/bin/python -m streamlit run dashboard/app.py --server.address 127.0.0.1 --server.port 8501 --server.headless true
```

Open http://127.0.0.1:8501 and confirm the dashboard loads fully. In terminal 2, on native Linux or WSL with Docker host networking enabled:

```bash
curl -fsS http://127.0.0.1:8501/_stcore/health
mkdir -p /tmp/fca-zap-results
docker run --rm --network host -v /tmp/fca-zap-results:/zap/wrk:rw \
  ghcr.io/zaproxy/zaproxy:stable zap-baseline.py \
  -t http://127.0.0.1:8501 -r zap-report.html -J zap-report.json
```

If the mounted directory is not writable by the ZAP container user, use a dedicated temporary directory with appropriate permissions. If Docker Desktop host networking is unavailable, enable it or use a native Linux Docker host; do not expose the dashboard publicly. Baseline ZAP performs crawling and passive analysis only. It does not validate all Streamlit WebSocket interactions, authenticated flows, or business logic. Exit codes: 0 success, 1 at least one FAIL, 2 WARN only, 3 execution error. Review each alert rather than automatically accepting or suppressing warnings. Do not commit raw reports containing secrets or local data.

## Vulnerability lifecycle

1. Collect dated CI logs, JSON reports, and CodeQL alerts.
2. Validate each finding against the affected source line, dependency version, or observed HTTP response.
3. Record the CWE/CVE where available, severity, confidence, exploitability, impact, owner, and target remediation date.
4. Fix in a separate commit. Upgrade vulnerable dependencies with compatibility testing; rotate any real leaked credential immediately and investigate its exposure.
5. Run the same scan again and run regression tests. Close only with evidence.
6. Record justified false positives or time-limited risk acceptance with a review date; never suppress findings simply to achieve green CI.

Use the register template in this directory. No findings, passed scans, or remediations are claimed until supported by actual reports.

## References

- https://bandit.readthedocs.io/
- https://github.com/pypa/pip-audit
- https://docs.github.com/en/code-security/concepts/code-scanning/codeql/codeql-code-scanning
- https://github.com/gitleaks/gitleaks
- https://www.zaproxy.org/docs/docker/baseline-scan/
