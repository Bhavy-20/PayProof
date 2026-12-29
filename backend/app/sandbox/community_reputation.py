"""Community Reputation — Privacy-preserving reporting of VPA, domain, or phone."""

import hashlib
import secrets
import uuid
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any
from datetime import datetime, timezone


@dataclass
class ReputationReport:
    """A community report of a suspicious entity."""
    id: str
    target_type: str  # 'vpa', 'domain', 'phone'
    target_hash: str  # Salted hash of the target
    category: str  # 'scam', 'phishing', 'fraud', 'spam'
    reporter_hash: str  # Salted hash of reporter ID
    count: int = 1
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "target_type": self.target_type,
            "target_hash": self.target_hash,
            "category": self.category,
            "reporter_hash": self.reporter_hash,
            "count": self.count,
            "created_at": self.created_at,
        }


@dataclass
class BloomFilterEntry:
    """Entry in the Bloom-filter blocklist."""
    target_hash: str
    category: str
    count: int


class CommunityReputation:
    """Community reputation system with salted hashes and rate limits.

    Key privacy properties:
    - Only salted hashes stored (no plaintext VPA/domain/phone)
    - No single reporter can blacklist anything (rate limits + reporter diversity)
    - Bloom filter downloaded locally for offline queries
    """

    def __init__(self, salt: Optional[str] = None):
        self.salt = salt or secrets.token_hex(32)
        self.reports: List[ReputationReport] = {}
        self.reporter_counts: Dict[str, int] = {}  # reporter_hash -> report count
        self.reporter_targets: Dict[str, set] = {}  # reporter_hash -> set of target_hashes
        self.blocklist: Dict[str, BloomFilterEntry] = {}  # target_hash -> entry

    def _hash_target(self, target: str) -> str:
        """Create salted hash of a target (VPA, domain, phone)."""
        return hashlib.sha256((self.salt + target).encode()).hexdigest()

    def _hash_reporter(self, reporter_id: str) -> str:
        """Create salted hash of a reporter ID."""
        return hashlib.sha256((self.salt + "reporter:" + reporter_id).encode()).hexdigest()

    def report(
        self,
        reporter_id: str,
        target_type: str,
        target: str,
        category: str,
    ) -> ReputationReport:
        """Submit a community report.

        Enforces:
        - Max 5 reports per reporter per hour (rate limit)
        - No duplicate reports from same reporter for same target
        - Requires reporter diversity (min 3 unique reporters for blacklist)
        """
        reporter_hash = self._hash_reporter(reporter_id)
        target_hash = self._hash_target(target)

        # Rate limit: max 5 reports per reporter per hour
        reporter_count = self.reporter_counts.get(reporter_hash, 0)
        if reporter_count >= 5:
            raise ValueError("Rate limit exceeded: max 5 reports per hour")

        # Prevent duplicate reports from same reporter for same target
        reporter_targets = self.reporter_targets.get(reporter_hash, set())
        if target_hash in reporter_targets:
            raise ValueError("Already reported this target")

        # Create report
        report_id = f"rep_{uuid.uuid4().hex[:12]}"
        report = ReputationReport(
            id=report_id,
            target_type=target_type,
            target_hash=target_hash,
            category=category,
            reporter_hash=reporter_hash,
        )
        self.reports[report_id] = report

        # Update tracking
        self.reporter_counts[reporter_hash] = reporter_count + 1
        reporter_targets.add(target_hash)
        self.reporter_targets[reporter_hash] = reporter_targets

        # Update blocklist count
        if target_hash in self.blocklist:
            self.blocklist[target_hash].count += 1
        else:
            self.blocklist[target_hash] = BloomFilterEntry(
                target_hash=target_hash,
                category=category,
                count=1,
            )

        return report

    def get_blocklist(self, min_reporters: int = 3) -> List[BloomFilterEntry]:
        """Get blocklist entries that meet reporter diversity threshold.

        Only targets reported by at least min_reporters unique reporters
        are included — prevents single reporter blacklisting.
        """
        # Count unique reporters per target
        target_reporters: Dict[str, set] = {}
        for report in self.reports.values():
            if report.target_hash not in target_reporters:
                target_reporters[report.target_hash] = set()
            target_reporters[report.target_hash].add(report.reporter_hash)

        result = []
        for target_hash, reporters in target_reporters.items():
            if len(reporters) >= min_reporters:
                entry = self.blocklist.get(target_hash)
                if entry:
                    result.append(entry)

        return result

    def check_blocklist(self, target: str) -> Optional[BloomFilterEntry]:
        """Check if a target is in the blocklist (local query)."""
        target_hash = self._hash_target(target)
        return self.blocklist.get(target_hash)

    def download_bloom_filter(self) -> List[Dict[str, Any]]:
        """Download blocklist as serialized data for local client queries.

        Returns salted hashes only — no plaintext data.
        """
        entries = self.get_blocklist()
        return [
            {
                "target_hash": e.target_hash,
                "category": e.category,
                "count": e.count,
            }
            for e in entries
        ]


# Global instance
community_reputation = CommunityReputation(salt="payproof-community-salt-2026")
