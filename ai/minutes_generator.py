"""
MinutesGenerator  (class diagram)
Attributes: meetingSummary, keyPoints
Produces structured MeetingMinutes object.
"""

import datetime
from dataclasses import dataclass, field


@dataclass
class MeetingMinutes:
    title:          str  = "Untitled Meeting"
    date:           str  = ""
    duration_sec:   int  = 0
    transcript:     str  = ""
    summary:        str  = ""
    action_items:   list = field(default_factory=list)
    key_points:     list = field(default_factory=list)
    decisions:      list = field(default_factory=list)
    keywords:       list = field(default_factory=list)
    speaker_data:   dict = field(default_factory=dict)
    emotion_data:   dict = field(default_factory=dict)
    snapshot_paths: list = field(default_factory=list)
    language:       str  = "en"


class MinutesGenerator:
    def __init__(self):
        self.meetingSummary: str = ""
        self.keyPoints: list     = []

    def generate(
        self,
        transcript:   str,
        summary:      str,
        action_items: list,
        title:        str  = "Meeting",
        duration_sec: int  = 0,
        language:     str  = "en",
        speaker_data: dict = None,
        emotion_data: dict = None,
    ) -> MeetingMinutes:

        self.meetingSummary = summary
        self.keyPoints      = self._key_points(summary)

        return MeetingMinutes(
            title        = title,
            date         = datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
            duration_sec = duration_sec,
            transcript   = transcript,
            summary      = summary,
            action_items = action_items,
            key_points   = self.keyPoints,
            language     = language,
            speaker_data = speaker_data or {},
            emotion_data = emotion_data or {},
        )

    def _key_points(self, summary: str) -> list:
        import re
        # Extract bullet points if present
        bullets = re.findall(r"•\s*(.+)", summary)
        if bullets:
            return bullets[:8]
        # Otherwise split by sentences
        sentences = [s.strip() for s in summary.split(".") if len(s.strip()) > 20]
        return sentences[:6]