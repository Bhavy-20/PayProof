"""Scam Playbook Matcher — TF-IDF + rules based scam stage prediction."""

import json
import math
import re
from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any
from pathlib import Path


@dataclass
class PlaybookStage:
    """A stage in a scam playbook."""
    name: str
    trigger_phrases: List[str]
    typical_next_steps: List[str] = field(default_factory=list)


@dataclass
class Playbook:
    """A scam playbook with ordered stages."""
    name: str
    description: str
    stages: List[PlaybookStage]


@dataclass
class MatchResult:
    """Result of matching a message against playbooks."""
    scam_name: Optional[str]
    stages_seen: List[str]
    predicted_next_step: Optional[str]
    recommended_action: str
    confidence: float
    match_details: Dict[str, Any]


class PlaybookMatcher:
    """Matches messages against scam playbooks using TF-IDF + rules."""

    def __init__(self, playbooks: Optional[List[Playbook]] = None):
        self.playbooks = playbooks or []
        self._tfidf_vocab: Dict[str, int] = {}
        self._tfidf_idf: Dict[str, float] = {}
        self._build_tfidf()

    def _build_tfidf(self):
        """Build TF-IDF vocabulary from all playbook trigger phrases."""
        doc_freq: Dict[str, int] = {}
        total_docs = len(self.playbooks)

        for pb in self.playbooks:
            words_in_pb = set()
            for stage in pb.stages:
                for phrase in stage.trigger_phrases:
                    words = self._tokenize(phrase)
                    for w in words:
                        words_in_pb.add(w)
            for w in words_in_pb:
                doc_freq[w] = doc_freq.get(w, 0) + 1

        for w, df in doc_freq.items():
            self._tfidf_idf[w] = math.log((total_docs + 1) / (df + 1)) + 1.0
            self._tfidf_vocab[w] = len(self._tfidf_vocab)

    def _tokenize(self, text: str) -> List[str]:
        """Simple tokenization."""
        text = text.lower()
        text = re.sub(r'[^\w\s]', ' ', text)
        return [w for w in text.split() if len(w) > 2]

    def _tfidf_vector(self, text: str) -> Dict[str, float]:
        """Compute TF-IDF vector for text."""
        words = self._tokenize(text)
        if not words:
            return {}

        tf: Dict[str, int] = {}
        for w in words:
            tf[w] = tf.get(w, 0) + 1

        # Normalize TF
        max_tf = max(tf.values()) if tf else 1
        tfidf: Dict[str, float] = {}
        for w, count in tf.items():
            if w in self._tfidf_idf:
                tfidf[w] = (count / max_tf) * self._tfidf_idf[w]

        return tfidf

    def _cosine_similarity(self, v1: Dict[str, float], v2: Dict[str, float]) -> float:
        """Compute cosine similarity between two TF-IDF vectors."""
        if not v1 or not v2:
            return 0.0

        dot = sum(v1.get(k, 0) * v2.get(k, 0) for k in set(v1) | set(v2))
        norm1 = math.sqrt(sum(v * v for v in v1.values()))
        norm2 = math.sqrt(sum(v * v for v in v2.values()))

        if norm1 == 0 or norm2 == 0:
            return 0.0

        return dot / (norm1 * norm2)

    def load_from_file(self, filepath: str):
        """Load playbooks from a JSON file."""
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)

        self.playbooks = []
        for pb_data in data.get("playbooks", []):
            stages = []
            for stage_data in pb_data.get("stages", []):
                stages.append(PlaybookStage(
                    name=stage_data["name"],
                    trigger_phrases=stage_data.get("trigger_phrases", []),
                    typical_next_steps=stage_data.get("typical_next_steps", []),
                ))
            self.playbooks.append(Playbook(
                name=pb_data["name"],
                description=pb_data.get("description", ""),
                stages=stages,
            ))

        self._build_tfidf()

    def match(self, text: str) -> MatchResult:
        """Match a message against all playbooks.

        Returns the best matching playbook with stages seen, predicted next step,
        and recommended action.
        """
        if not self.playbooks:
            return MatchResult(
                scam_name=None,
                stages_seen=[],
                predicted_next_step=None,
                recommended_action="No playbooks loaded",
                confidence=0.0,
                match_details={},
            )

        text_lower = text.lower()
        text_vector = self._tfidf_vector(text)

        best_match: Optional[MatchResult] = None
        best_score = 0.0

        for pb in self.playbooks:
            # Rule-based: check if any trigger phrases appear in text
            stages_seen = []
            matched_phrases = 0
            total_trigger_phrases = 0

            for stage in pb.stages:
                stage_matched = False
                for phrase in stage.trigger_phrases:
                    total_trigger_phrases += 1
                    phrase_lower = phrase.lower()
                    if phrase_lower in text_lower:
                        matched_phrases += 1
                        stage_matched = True
                if stage_matched:
                    stages_seen.append(stage.name)

            # TF-IDF similarity with the playbook's overall content
            pb_text = " ".join(
                phrase
                for stage in pb.stages
                for phrase in stage.trigger_phrases
            )
            pb_vector = self._tfidf_vector(pb_text)
            similarity = self._cosine_similarity(text_vector, pb_vector)

            # Combined score: rule match + TF-IDF similarity
            rule_score = matched_phrases / max(total_trigger_phrases, 1)
            combined_score = 0.6 * rule_score + 0.4 * similarity

            if combined_score > best_score and combined_score > 0.1:
                best_score = combined_score

                # Predict next step: the stage after the last matched stage
                predicted_next = None
                if stages_seen:
                    last_seen_idx = -1
                    for i, stage in enumerate(pb.stages):
                        if stage.name in stages_seen:
                            last_seen_idx = i
                    if last_seen_idx >= 0 and last_seen_idx + 1 < len(pb.stages):
                        predicted_next = pb.stages[last_seen_idx + 1].name
                        if pb.stages[last_seen_idx + 1].typical_next_steps:
                            predicted_next = pb.stages[last_seen_idx + 1].typical_next_steps[0]

                # Determine recommended action
                if combined_score >= 0.6:
                    action = f"High confidence {pb.name} scam detected. Do not proceed."
                elif combined_score >= 0.3:
                    action = f"Possible {pb.name} scam pattern. Verify before proceeding."
                else:
                    action = "No clear scam pattern detected."

                best_match = MatchResult(
                    scam_name=pb.name,
                    stages_seen=stages_seen,
                    predicted_next_step=predicted_next,
                    recommended_action=action,
                    confidence=combined_score,
                    match_details={
                        "matched_phrases": matched_phrases,
                        "total_phrases": total_trigger_phrases,
                        "tfidf_similarity": similarity,
                        "description": pb.description,
                    },
                )

        if best_match is None:
            return MatchResult(
                scam_name=None,
                stages_seen=[],
                predicted_next_step=None,
                recommended_action="No scam pattern detected",
                confidence=0.0,
                match_details={},
            )

        return best_match
