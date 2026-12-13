# Project screenshot assets

These assets are screenshots of real application interfaces. Do not replace them with generated UI, stock imagery, mockups, or redesigned concepts.

## Available screenshots

| Asset | Project | Source | Treatment |
|---|---|---|---|
| `openshield/policies-audit.png` | OpenShield | Existing real capture at `assets/img/articles/openshield/policies.png` | Copied byte-for-byte; demo network; L0 Observe; simulated execution |
| `mapatempo/evidence-chain.png` | MapaTempo | Existing real capture at `assets/img/articles/mapatempo/evidence-chain.png` | Copied byte-for-byte; real application screen; São Sebastião evidence chain |
| `agent-flow/agent-configuration.webp` | Agent Flow Full | Screenshot supplied by the user from the real Streamlit application | Kept the provider responses visible; resized and re-encoded to WebP; no UI redraw or retouching |
| `techjobscout-lite/candidate-profile.webp` | TechJobScout Lite | Screenshot supplied by the user from the published static application | Selected the Candidate step and cropped to 4:3; resized and re-encoded to WebP; no UI redraw or retouching |

The images were visually inspected before inclusion. The Agent Flow capture contains OpenAI and Anthropic 401 authentication responses; the caption clarifies that these prove requests and surfaced authentication handling, not successful agent execution. The TechJobScout capture contains the candidate profile details intentionally present in the user-supplied screenshot; review the image before reusing it in another public context. No API key or provider secret is visible in either new capture.

## Capture standard

- Desktop target: 1440 × 900 CSS pixels; keep the application viewport visible without browser chrome where practical.
- Use a clean application state, readable text, and consistent theme.
- Use only demo/fictitious or public data; remove client names, internal hostnames and private IPs. Do not show credentials.
- Do not retouch, redraw, or fabricate product UI. Cropping for presentation is allowed only when it does not remove context needed to understand the screen.
- Record the repository commit SHA and capture date in the follow-up commit or screenshot metadata.

## Capture standard

- Desktop target: 1440 × 900 CSS pixels; keep the application viewport visible without browser chrome where practical.
- Use a clean application state, readable text, and consistent theme.
- Use only demo/fictitious or public data; remove credentials, personal identifiers, client names, internal hostnames and private IPs.
- Do not retouch, redraw, or fabricate product UI. Cropping for presentation is allowed only when it does not remove context needed to understand the screen.
- Record the repository commit SHA and capture date in the follow-up commit or screenshot metadata.
