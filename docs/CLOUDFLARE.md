# PayProof Cloudflare Production Profile

## Configuration

- Proxy the backend through Cloudflare
- TLS Full (strict)
- Authenticated Origin Pulls
- WAF managed rules
- Rate limits for /api/auth/*
- Turnstile keys for bot protection
- Trust CF-Connecting-IP only from Cloudflare's IP ranges
- Optional Worker gateway (wrangler.toml + worker.js)
- cloudflared for exposing laptop backend to phone during demo

## Credentials

All credentials come from environment variables or Wrangler secrets only.

## Origin Security

The origin re-verifies everything — never trust CF-Connecting-IP alone.