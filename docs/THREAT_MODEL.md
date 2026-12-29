# PayProof Threat Model

## Threats Considered

1. **Fraudulent payers** — users attempting to send money they don't have or double-spend
2. **QR swappers** — attackers replacing merchant QR codes with their own
3. **Phishing senders** — attackers sending fake links/messages
4. **Malicious reporters** — users gaming the community reputation system
5. **Compromised backend** — attacker with database access
6. **Stolen phone** — physical device compromise
7. **SIM swap** — phone number takeover
8. **OTP interception** — SMS-based OTP theft
9. **PIN brute force** — repeated PIN guessing attempts
10. **Replay/tamper** — request replay or payload modification
11. **Insider abuse** — privileged employee misuse
12. **Coerced buddy** — buddy forced to approve a payment

## Mitigations

- Double-entry ledger with idempotency keys prevents double-spend
- Signed trust stickers + Ed25519 verify merchant QR authenticity
- URL scanner detects phishing links before user opens them
- Rate limits + reporter diversity prevent reputation gaming
- Encrypted data at rest + device binding protect against stolen phone
- Play Integrity + device binding mitigate SIM swap
- Rate limiting + lockout prevents PIN brute force
- Request signing with nonce + timestamp prevents replay
- Step-up OTP for sensitive actions limits insider abuse
- Buddy Guard never blocks payments; either side can unpair
