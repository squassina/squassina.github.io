# Project screenshot assets

These assets are screenshots of real application interfaces. Do not replace them with generated UI, stock imagery, mockups, or redesigned concepts.

## Available screenshots

| Asset | Project | Source | Treatment |
|---|---|---|---|
| `openshield/policies-audit.png` | OpenShield | Existing real capture at `assets/img/articles/openshield/policies.png` | Copied byte-for-byte; demo network; L0 Observe; simulated execution |
| `mapatempo/evidence-chain.png` | MapaTempo | Existing real capture at `assets/img/articles/mapatempo/evidence-chain.png` | Copied byte-for-byte; real application screen; São Sebastião evidence chain |

The source files were visually inspected before reuse. No pixels were modified, and no customer or account-specific data is visible in the reviewed captures.

## Captures still required

### Agent Flow Full

The primary portfolio case is the Full Docker deployment, not the Lite edition. Capture the real Streamlit interface after starting the current repository build:

1. Start the Full version with Docker Compose from `agent-flow/full/`.
2. Use a demo agent and a harmless sample workflow; never show API keys or private provider credentials.
3. Capture the agent configuration and the completed flow/run view, including execution history and token/cost reporting where available.
4. Keep the Lite edition clearly labelled as a separate browser demonstration if it is shown.

### TechJobScout Lite

Capture the current static Lite application, not the separate Full TechJobScout product described in the technical article:

1. Open the deployed static application or serve the current repository locally.
2. Use a fictional CV/profile and synthetic or public sample job postings.
3. Show the explainable Fit Score and its component breakdown.
4. Do not expose personal CV data, API keys, provider settings, or account-specific content.

## Capture standard

- Desktop target: 1440 × 900 CSS pixels; keep the application viewport visible without browser chrome where practical.
- Use a clean application state, readable text, and consistent theme.
- Use only demo/fictitious or public data; remove credentials, personal identifiers, client names, internal hostnames and private IPs.
- Do not retouch, redraw, or fabricate product UI. Cropping for presentation is allowed only when it does not remove context needed to understand the screen.
- Record the repository commit SHA and capture date in the follow-up commit or screenshot metadata.
