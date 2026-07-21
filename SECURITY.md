# Security Policy

## Supported scope

Microgrid Pro is designed for local use, engineering education, portfolio demonstrations, and preliminary feasibility studies. The application does not create a persistent user database by default.

## Safe deployment

- Never commit `.env`, `.streamlit/secrets.toml`, API keys, private keys, or customer secrets.
- Use private repository/deployment access or an identity provider when real customer, facility, consumption, or financial data is processed.
- Do not expose a development server directly to the internet. Deploy behind a maintained HTTPS platform or reverse proxy.
- Keep dependencies updated and review Dependabot alerts before merging.
- Treat imported JSON project files as untrusted. The application limits upload size, depth, field ranges, and text length, but files should still come from trusted users.

## External services

PVGIS and Nominatim requests can transmit project location and system parameters to their respective services. Do not submit confidential coordinates unless the deployment policy permits it.

## Reporting a vulnerability

Report suspected vulnerabilities through GitHub private vulnerability reporting or a private security advisory when available. Do not include customer data, credentials, precise facility locations, or active secrets in a public issue.
