# PayProof Privacy

PayProof follows India's Digital Personal Data Protection (DPDP) Act principles.

## Data Collected

- Phone number (encrypted at rest, salted hash for lookups, masked everywhere)
- Device binding key (Android Keystore, never leaves device)
- Sandbox transaction history (virtual money only)
- Alert/event history (user-specific)

## Data NOT Collected

- No Aadhaar, PAN, or government IDs
- No real payment credentials
- No location data (PayProof does not include any location features)
- No phone-number directory (no P2P directory)
- No real SMS content stored permanently

## User Rights

- Delete account option available in Settings
- "Log out of all devices" and per-device session list
- Consent text presented before data collection
- Masked display of personal data everywhere

## Data Retention

- Account data retained until deletion request
- Sandbox demo data cleared on reset
- Alert history persisted per user consent
- Audit logs retained per regulatory requirements

## Data Sharing

- No third-party data sharing without consent
- SMS provider (MSG91/Twilio/Firebase) only in dev mode with MockSmsProvider
- Cloudflare does not send SMS; SmsProvider interface supports production providers
- No data sold to advertisers or analytics companies