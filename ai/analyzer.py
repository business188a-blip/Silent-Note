"""
Analyzer
Proposal features: speaker identification + emotion detection
Runs as enrichment pass after transcription.
"""

import re


EMOTIONS = {"""
Analyzer
Proposal features: speaker identification + emotion detection
Emotion detection is text-based NLP (no internet needed).
"""

import re
from dataclasses import dataclass, field


# ── Emotion lexicon ────────────────────────────────────────────────────────
EMOTION_LEXICON = {
    "positive": {
        "keywords": [
            "great", "excellent", "agree", "good", "happy", "pleased",
            "perfect", "wonderful", "fantastic", "brilliant", "success",
            "achieved", "accomplished", "approved", "confirmed", "well done",
            "congratulations", "appreciate", "thank", "helpful", "effective",
            "acha", "theek", "zabardast", "shukriya", "wah", "mubarak",
        ],
        "weight": 1.0,
        "emoji":  "😊",
        "color":  "#22c55e",
    },
    "negative": {
        "keywords": [
            "issue", "problem", "disagree", "bad", "wrong", "concern",
            "unfortunately", "fail", "failure", "error", "mistake", "delay",
            "blocked", "challenge", "difficulty", "risk", "worry", "unclear",
            "confused", "disappointed", "rejected", "denied", "missed",
            "mushkil", "masla", "nahi", "galat", "pareshan",
        ],
        "weight": 1.0,
        "emoji":  "😟",
        "color":  "#ef4444",
    },
    "urgent": {
        "keywords": [
            "urgent", "asap", "critical", "immediately", "must", "deadline",
            "overdue", "emergency", "priority", "blocking", "escalate",
            "zaroor", "abhi", "foran", "jaldi", "kal tak",
        ],
        "weight": 1.5,
        "emoji":  "⚡",
        "color":  "#f59e0b",
    },
    "constructive": {
        "keywords": [
            "suggest", "propose", "recommend", "improve", "enhance",
            "consider", "alternatively", "perhaps", "could", "should we",
            "what if", "idea", "plan", "strategy", "solution", "approach",
            "sochna chahiye", "behtar", "tarika",
        ],
        "weight": 1.0,
        "emoji":  "💡",
        "color":  "#3b82f6",
    },
    "neutral": {
        "keywords": [],
        "weight":   0.5,
        "emoji":    "😐",
        "color":    "#6b7280",
    },
}


@dataclass
class EmotionResult:
    dominant:    str              = "neutral"
    scores:      dict             = field(default_factory=dict)
    sentences:   dict             = field(default_factory=dict)
    overall_tone: str             = "Neutral"
    confidence:  float            = 0.0


class Analyzer:
    def detect_emotions(self, transcript: str) -> EmotionResult:
        """
        Analyse transcript for emotional tone.
        Returns EmotionResult with dominant emotion, scores, and matched sentences.
        """
        if not transcript.strip():
            return EmotionResult()

        sentences = re.split(r"[.!?]+", transcript)
        sentences = [s.strip() for s in sentences if len(s.strip()) > 5]

        scores    = {e: 0.0 for e in EMOTION_LEXICON}
        matched   = {e: [] for e in EMOTION_LEXICON}

        for sentence in sentences:
            lower = sentence.lower()
            sentence_emotions = []

            for emotion, data in EMOTION_LEXICON.items():
                if emotion == "neutral":
                    continue
                hits = sum(1 for kw in data["keywords"] if kw in lower)
                if hits > 0:
                    score = hits * data["weight"]
                    scores[emotion] += score
                    sentence_emotions.append(emotion)
                    if len(matched[emotion]) < 5:  # cap at 5 examples
                        matched[emotion].append(sentence.strip())

            if not sentence_emotions:
                scores["neutral"] += 0.5
                if len(matched["neutral"]) < 3:
                    matched["neutral"].append(sentence.strip())

        # Normalize scores to percentages
        total = sum(scores.values()) or 1
        pct   = {e: round((s / total) * 100) for e, s in scores.items()}

        # Dominant emotion (excluding neutral if others exist)
        non_neutral = {e: s for e, s in scores.items() if e != "neutral"}
        if any(s > 0 for s in non_neutral.values()):
            dominant = max(non_neutral, key=non_neutral.get)
        else:
            dominant = "neutral"

        # Overall tone description
        tone = self._describe_tone(pct)

        # Confidence = how clear the dominant emotion is
        top_score   = scores[dominant]
        total_score = sum(scores.values()) or 1
        confidence  = round(top_score / total_score * 100)

        return EmotionResult(
            dominant     = dominant,
            scores       = pct,
            sentences    = matched,
            overall_tone = tone,
            confidence   = confidence,
        )

    def _describe_tone(self, pct: dict) -> str:
        pos  = pct.get("positive",     0)
        neg  = pct.get("negative",     0)
        urg  = pct.get("urgent",       0)
        con  = pct.get("constructive", 0)

        if urg > 30:
            return "High urgency — action required"
        if pos > 50:
            return "Positive and productive"
        if pos > 30 and neg < 20:
            return "Mostly positive"
        if neg > 50:
            return "Tense or problematic"
        if neg > 30:
            return "Some concerns raised"
        if con > 30:
            return "Constructive discussion"
        if pos > 20 and con > 20:
            return "Balanced and collaborative"
        return "Neutral and informational"

    def identify_speakers(self, audio_path: str) -> dict:
        """
        Speaker diarization using pyannote.audio (offline).
        Returns { speaker_label: [(start_sec, end_sec), ...] }
        Requires: pip install pyannote.audio
        """
        try:
            from pyannote.audio import Pipeline
            pipeline    = Pipeline.from_pretrained("pyannote/speaker-diarization")
            diarization = pipeline(audio_path)
            result      = {}
            for turn, _, speaker in diarization.itertracks(yield_label=True):
                result.setdefault(speaker, []).append(
                    (round(turn.start, 2), round(turn.end, 2))
                )
            return result
        except ImportError:
            return {"error": "pyannote.audio not installed"}
        except Exception as e:
            return {"error": str(e)}
    "positive": ["great", "excellent", "agree", "good", "happy", "perfect",
                 "acha", "theek", "zabardast", "shukriya"],
    "negative": ["issue", "problem", "disagree", "bad", "wrong", "fail",
                 "mushkil", "masla", "nahi", "galat"],
    "urgent":   ["urgent", "asap", "critical", "immediately", "must",
                 "zaroor", "abhi", "foran"],
}


class Analyzer:
    def detect_emotions(self, transcript: str) -> dict:
        """
        Text-based emotion detection.
        Returns { emotion: [matching sentences] }
        """
        results = {k: [] for k in list(EMOTIONS.keys()) + ["neutral"]}
        for sentence in re.split(r"[.!?]", transcript):
            sentence = sentence.strip()
            if not sentence:
                continue
            lower   = sentence.lower()
            matched = False
            for emotion, keywords in EMOTIONS.items():
                if any(kw in lower for kw in keywords):
                    results[emotion].append(sentence)
                    matched = True
                    break
            if not matched:
                results["neutral"].append(sentence)
        return results

    def identify_speakers(self, audio_path: str) -> dict:
        """
        Speaker diarization using pyannote.audio (offline).
        Returns { speaker_label: [(start_sec, end_sec), ...] }
        Requires: pip install pyannote.audio  (done separately)
        """
        try:
            from pyannote.audio import Pipeline
            pipeline    = Pipeline.from_pretrained("pyannote/speaker-diarization")
            diarization = pipeline(audio_path)
            result      = {}
            for turn, _, speaker in diarization.itertracks(yield_label=True):
                result.setdefault(speaker, []).append(
                    (round(turn.start, 2), round(turn.end, 2))
                )
            return result
        except ImportError:
            return {"error": "pyannote.audio not installed"}
        except Exception as e:
            return {"error": str(e)}
