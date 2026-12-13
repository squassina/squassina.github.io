# Project screenshot assets

These assets are screenshots of real application interfaces. Do not replace them with generated UI, stock imagery, mockups, or redesigned concepts.

## Available screenshots

| Asset | Project | Capture date | Source / reference revision | Treatment and limitation |
|---|---|---|---|---|
| `openshield/policies-audit.png` | OpenShield | Original capture date not recorded | Reused from `assets/img/articles/openshield/policies.png`; capture-time source commit was not recorded | Copied byte-for-byte; demo network; L0 Observe; simulated execution. Current repository tip is not asserted as the screenshot's source revision. |
| `mapatempo/evidence-chain.png` | MapaTempo | Original capture date not recorded | Reused from `assets/img/articles/mapatempo/evidence-chain.png`; capture-time source commit was not recorded | Copied byte-for-byte; real application screen; São Sebastião evidence chain; correlation caveat visible. Current repository tip is not asserted as the screenshot's source revision. |
| `agent-flow/agent-configuration.png` | Agent Flow Full | 2026-12-13 | Current repository tip reviewed: `squassina/agent-flow` `1bd2528617ab322b562c2968a88d04d2a8018157` (2026-10-03); exact running-build revision was not recorded | User-supplied real Streamlit capture; converted to PNG at its original 1690 × 1381 dimensions, without cropping or UI redraw. Gemini returned 51 models; OpenAI and Anthropic returned 401 authentication responses. This is evidence of live endpoint requests and surfaced auth failures, not a successful agent run. |
| `techjobscout-lite/candidate-profile.png` | TechJobScout Lite | 2026-12-13 | Current repository tip reviewed: `squassina/TechJobScout-lite` `c0ec98f1549f06b4790e080a1e7338a2bf711e74` (2026-11-11); exact deployed revision was not recorded | User-supplied capture of the published browser app; existing 4:3 Candidate-step crop retained at 720 × 540 pixels and converted to PNG, without UI redraw. The screenshot includes the owner's real name and CV-derived profile details. No API key is visible; review or replace these personal details before public release. |

The two new screenshots were visually inspected before inclusion. No API key or provider secret is visible. The TechJobScout Lite image contains personal profile information intentionally present in the supplied capture; this is not synthetic candidate data and is a known deviation from the preferred capture standard.

## Capture standard

- Desktop target: 1440 × 900 CSS pixels; keep the application viewport visible without browser chrome where practical.
- Use a clean application state, readable text, and consistent theme.
- Use synthetic/fictitious candidate data or public non-personal data. Do not show real CV content, job applications, customer records, API keys, provider credentials, personal email addresses, local IP/MAC addresses, device identities, or tokens.
- Do not retouch, redraw, or fabricate product UI. Crop only when enough context remains to explain the interface. Redaction of personal or secret values is allowed if the interface itself is not reconstructed.
- Store application screenshots as PNG. Do not use JPEG or WebP for new or migrated UI screenshot assets.
- Record the capture date, source repository and exact commit used to run the application. If the source revision cannot be established, say so rather than inferring it from the repository's current tip.
