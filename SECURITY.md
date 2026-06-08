# Security Policy

## Supported Versions

MPCViz is pre-release until the first tagged version is published. Security fixes should target the default branch unless maintainers document a supported release series.

## Reporting a Vulnerability

Please report security issues privately to the maintainers. Do not open a public issue for vulnerabilities involving crafted log files, path handling, report export, dependency compromise, or local application exposure.

Include:

- A description of the issue and impact.
- Steps to reproduce.
- A minimal input file when safe to share.
- The MPCViz version, Python version, operating system, and browser.

Maintainers should acknowledge reports promptly, investigate reproducibility, and publish a fix or advisory when appropriate.

## Security Model

MPCViz is a local offline analysis application. It should not require cloud services, telemetry, or access to hardware. The local Dash server is intended for use on trusted developer machines.

Expected safeguards:

- Bind local development servers to loopback by default.
- Treat JSONL, CSV, and NPZ files as untrusted input.
- Avoid executing code from uploaded or opened log files.
- Avoid leaking local file paths in exported reports unless the user opts in.
- Keep report export deterministic and local.

## Safety Boundary

MPCViz is not safety-critical control software. It must not be used as a real-time controller, hardware interlock, alarm system, or automated decision layer for physical systems.
