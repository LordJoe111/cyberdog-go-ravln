# Security Policy

CyberDog GO-RAVLN is a robotics project. Security and safety issues may include software vulnerabilities, unsafe robot motion behavior, leaked credentials, or unintended publication of real motion commands.

## Supported Versions

| Version | Supported |
| --- | --- |
| 0.1.x | Yes |

## Reporting a Vulnerability

Please do not open a public issue for sensitive vulnerabilities. Contact the maintainers privately using the security contact configured for the repository.

Include:

- Affected version or commit
- Steps to reproduce
- Potential impact
- Whether the issue can affect real robot motion
- Any logs with secrets removed

## Sensitive Data

Do not share:

- Robot credentials
- API keys or tokens
- `.env` files
- Private maps or facility layouts
- Videos containing private spaces
- Proprietary CyberDog source code

## Safety-Sensitive Reports

If a vulnerability can cause uncontrolled motion, bypass dry-run, bypass velocity limits, or disable emergency stop behavior, label it as safety-critical in the private report.

