"""
TextProcessor  (class diagram)
Attributes: rawText, processedText
Libraries: spaCy, NLTK
REQ-2.1: generate meeting summaries
REQ-2.2: extract action items and decisions
NFR: summarization within 10 seconds
Languages: English + Urdu
"""

import re
import math
import nltk
from nltk.tokenize import sent_tokenize, word_tokenize
from nltk.corpus import stopwords

nltk.download("punkt",     quiet=True)
nltk.download("punkt_tab", quiet=True)
nltk.download("stopwords", quiet=True)


# ── Trigger patterns ───────────────────────────────────────────────────────

ACTION_PATTERNS = [
    # English — assignment / obligation
    r"\bwill\b", r"\bshould\b", r"\bmust\b", r"\bneed to\b",
    r"\bneeds to\b", r"\bhas to\b", r"\bhave to\b", r"\bgoing to\b",
    r"\bplease\b", r"\bensure\b", r"\bmake sure\b",
    r"\bfollow.?up\b", r"\baction item\b", r"\btodo\b", r"\bto.?do\b",
    r"\bassigned\b", r"\bresponsible\b", r"\bdeadline\b", r"\bby (monday|tuesday|wednesday|thursday|friday|saturday|sunday)\b",
    r"\bby (next|end of|this)\b", r"\bsubmit\b", r"\bsend\b", r"\bprepare\b",
    r"\bcomplete\b", r"\bfinish\b", r"\bdeliver\b", r"\bupdate\b",
    r"\breview\b", r"\bcheck\b", r"\bverify\b", r"\bconfirm\b",
    r"\bschedule\b", r"\bbook\b", r"\barrange\b", r"\bcoordinate\b",
    # Urdu transliteration
    r"\bkarna hai\b", r"\bkarna hoga\b", r"\bchahiye\b",
    r"\bzaroor\b", r"\babhi\b", r"\bforan\b", r"\bjaldi\b",
]

DECISION_PATTERNS = [
    r"\bdecided\b", r"\bagreed\b", r"\bconfirmed\b", r"\bapproved\b",
    r"\bresolved\b", r"\bconcluded\b", r"\bfinalised\b", r"\bfinalized\b",
    r"\bwe will\b", r"\bteam will\b", r"\bgoing forward\b",
    r"\bit was decided\b", r"\bit was agreed\b", r"\bthe decision\b",
    r"\bwe have decided\b", r"\bconsensus\b", r"\bunanimously\b",
    # Urdu
    r"\bfaisla\b", r"\btaiy\b", r"\bmanzoor\b", r"\bsabit\b",
]

TOPIC_PATTERNS = [
    r"\bdiscussed\b", r"\btalked about\b", r"\bregarding\b",
    r"\bconcerning\b", r"\babout\b", r"\btopic\b", r"\bagenda\b",
    r"\bproject\b", r"\bbudget\b", r"\btimeline\b", r"\bschedule\b",
    r"\blaunch\b", r"\brelease\b", r"\bdeployment\b", r"\bfeature\b",
]

NEGATIVE_WORDS = {
    "no", "not", "never", "nothing", "nobody", "none",
    "don't", "doesn't", "didn't", "won't", "wouldn't",
    "can't", "cannot", "couldn't", "shouldn't",
}

ENGLISH_STOPWORDS = None   # lazy loaded


def _get_stopwords() -> set:
    global ENGLISH_STOPWORDS
    if ENGLISH_STOPWORDS is None:
        try:
            ENGLISH_STOPWORDS = set(stopwords.words("english"))
        except Exception:
            ENGLISH_STOPWORDS = set()
    return ENGLISH_STOPWORDS


class TextProcessor:
    def __init__(self):
        self.rawText: str       = ""
        self.processedText: str = ""

    def process(self, transcript: str) -> tuple:
        """
        Main entry: returns (summary, action_items)
        """
        self.rawText = transcript.strip()
        if not self.rawText:
            return "", []

        sentences    = self._split_sentences(self.rawText)
        summary      = self._summarize_tfidf(sentences)
        actions      = self._extract_actions(sentences)
        decisions    = self._extract_decisions(sentences)
        keywords     = self._extract_keywords(self.rawText)

        # Build enriched summary
        parts = []
        if summary:
            parts.append(summary)
        if decisions:
            parts.append("\nKey Decisions:")
            parts.extend(f"  • {d}" for d in decisions)
        if keywords:
            parts.append(f"\nKey Topics:  {',  '.join(keywords)}")

        self.processedText = "\n".join(parts)
        return self.processedText, actions

    # ── Sentence splitting ─────────────────────────────────────────────────
    def _split_sentences(self, text: str) -> list:
        """Split into sentences, filter noise."""
        try:
            sents = sent_tokenize(text)
        except Exception:
            sents = re.split(r"[.!?]+", text)

        cleaned = []
        for s in sents:
            s = s.strip()
            # Skip very short, repetitive, or filler sentences
            if len(s) < 10:
                continue
            words = s.split()
            if len(words) < 3:
                continue
            # Skip pure filler (testing, hello, etc.)
            filler = {"testing", "hello", "hi", "okay", "ok", "yes", "no",
                      "um", "uh", "hmm", "yeah", "alright"}
            if all(w.lower().strip(".,!?") in filler for w in words):
                continue
            cleaned.append(s)
        return cleaned

    # ── TF-IDF extractive summarization ───────────────────────────────────
    def _summarize_tfidf(self, sentences: list) -> str:
        """
        Score sentences using TF-IDF.
        Selects top sentences preserving original order.
        """
        if not sentences:
            return ""
        if len(sentences) <= 3:
            return " ".join(sentences)

        stops = _get_stopwords()

        # Build corpus of words per sentence
        def _words(s):
            return [
                w.lower() for w in re.sub(r"[^a-zA-Z\s]", " ", s).split()
                if w.lower() not in stops and len(w) > 2
            ]

        corpus = [_words(s) for s in sentences]
        n_docs = len(corpus)

        # TF per sentence
        tf = []
        for words in corpus:
            freq = {}
            for w in words:
                freq[w] = freq.get(w, 0) + 1
            total = max(len(words), 1)
            tf.append({w: c / total for w, c in freq.items()})

        # IDF across sentences
        df = {}
        for words in corpus:
            for w in set(words):
                df[w] = df.get(w, 0) + 1
        idf = {w: math.log(n_docs / (c + 1)) + 1 for w, c in df.items()}

        # TF-IDF score per sentence
        scores = []
        for i, (sent, tf_i) in enumerate(zip(sentences, tf)):
            score = sum(tf_i[w] * idf.get(w, 1) for w in tf_i)

            # Boost: longer sentences carry more information
            word_count = len(sent.split())
            if 15 <= word_count <= 40:
                score *= 1.2

            # Boost: sentences near the beginning (intro context)
            if i < 3:
                score *= 1.15

            # Boost: sentences with decision/action signals
            lower = sent.lower()
            if any(re.search(p, lower) for p in DECISION_PATTERNS):
                score *= 1.3
            if any(re.search(p, lower) for p in ACTION_PATTERNS):
                score *= 1.2

            scores.append((score, i, sent))

        # Pick top N — target ~30% of sentences, min 3, max 8
        n = max(3, min(8, len(sentences) // 3))
        top = sorted(scores, key=lambda x: x[0], reverse=True)[:n]

        # Restore original order
        top_sorted = sorted(top, key=lambda x: x[1])
        return " ".join(s for _, _, s in top_sorted)

    # ── Action item extraction ─────────────────────────────────────────────
    def _extract_actions(self, sentences: list) -> list:
        """
        Extract sentences that are likely action items.
        Score-based — multiple triggers increase confidence.
        """
        actions = []
        seen = set()

        for sent in sentences:
            lower = sent.lower()

            # Count how many action triggers match
            hits = sum(
                1 for p in ACTION_PATTERNS
                if re.search(p, lower)
            )
            if hits == 0:
                continue

            # Skip if sentence is mostly negative ("we will NOT do this")
            neg_hits = sum(1 for nw in NEGATIVE_WORDS if nw in lower.split())
            if neg_hits >= 2:
                continue

            # Deduplicate near-identical sentences
            key = re.sub(r"\s+", " ", sent.lower().strip())[:60]
            if key in seen:
                continue
            seen.add(key)

            # Clean up the sentence for display
            clean = sent.strip()
            if not clean.endswith((".", "!", "?")):
                clean += "."

            actions.append(clean)

        # Sort by number of trigger hits (most actionable first)
        def _score(s):
            l = s.lower()
            return sum(1 for p in ACTION_PATTERNS if re.search(p, l))

        return sorted(actions, key=_score, reverse=True)[:10]

    # ── Decision extraction ────────────────────────────────────────────────
    def _extract_decisions(self, sentences: list) -> list:
        decisions = []
        for sent in sentences:
            lower = sent.lower()
            if any(re.search(p, lower) for p in DECISION_PATTERNS):
                clean = sent.strip()
                if not clean.endswith((".", "!", "?")):
                    clean += "."
                decisions.append(clean)
        return decisions[:5]

    # ── Keyword extraction ─────────────────────────────────────────────────
    def _extract_keywords(self, text: str) -> list:
        """Extract top meaningful keywords from the transcript."""
        stops = _get_stopwords()
        words = re.sub(r"[^a-zA-Z\s]", " ", text.lower()).split()
        freq = {}
        for w in words:
            if w not in stops and len(w) > 3:
                freq[w] = freq.get(w, 0) + 1

        # Filter low frequency
        freq = {w: c for w, c in freq.items() if c >= 2}
        top = sorted(freq, key=freq.get, reverse=True)[:8]
        return [w.capitalize() for w in top]