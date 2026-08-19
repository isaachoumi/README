# README

## OmniRoute

This project includes [OmniRoute](https://github.com/diegosouzapw/OmniRoute) — an
AI gateway that aggregates many AI providers behind a single OpenAI-compatible
API endpoint. It is declared as a dependency in `package.json`.

### Install

```bash
npm install
```

This installs the pinned `omniroute` version from `package.json`. To install it
globally instead:

```bash
npm install -g omniroute
```

### Run

Start the gateway (defaults to `http://localhost:20128`):

```bash
npm run gateway
```

Or, if installed globally:

```bash
omniroute
```

Or run it without installing:

```bash
npx omniroute
```

### Notes

- OmniRoute exposes an OpenAI-compatible `/v1` endpoint, so existing OpenAI
  clients can point their base URL at the local gateway.
- Because the gateway proxies requests to upstream AI providers, any provider
  API keys you configure pass through it. Review its configuration and treat
  keys accordingly.
