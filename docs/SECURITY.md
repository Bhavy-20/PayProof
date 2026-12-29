# PayProof Security

PayProof is a hardened prototype. It is **not independently audited or penetration-tested**.

## OWASP MASVS Mapping

### L1: Basic Security
| Control | Implementation | Status |
|---------|---------------|--------|
| Data storage | SQLCipher for local DB, Android Keystore for keys | ✅ Implemented |
| Network | TLS only, certificate pinning | ✅ Implemented |
| Authentication | OTP + Turnstile + device binding | ✅ Implemented |
| Session management | Short-lived tokens + refresh token rotation | ✅ Implemented |
| Cryptography | Argon2id for PIN, Ed25519 for signatures | ✅ Implemented |
| Platform interaction | No accessibility services, no overlays, no silent reads | ✅ Implemented |

### L2: Defense in Depth
| Control | Implementation |
|---------|---------------|
| Request signing with nonce + timestamp window + idempotency key | ✅ Implemented |
| Per-IP, per-device, per-account rate limiting | ✅ Implemented |
| Strict CORS and security headers | ✅ Implemented |
| Masked structured logs (no verbose errors) | ✅ Implemented |
| IDOR checks on every endpoint | ✅ Implemented |
| Hash-chained tamper-evident audit log | ✅ Implemented |
| Root/emulator/debugger warnings | ✅ Implemented |
| Auto-lock, backups disabled for sensitive data | ✅ Implemented |

## Known Limitations
- Not independently audited or penetration-tested.
- No detector is 100% accurate — always verify before trusting.
- Google Play's SMS/notification permission restrictions apply; sideload/APK path available.
- The real UPI PIN is entered through the bank's/NPCI's SDK — PayProof's keypad is for the sandbox only.

## Compliance
- Follows India's DPDP Act principles
- No Aadhaar, PAN, or government IDs collected
- Phone encrypted at rest + salted hash for lookups
- Masked display of personal data everywhere