"""
DashboardWidget
Use Case: Access Dashboard
Features: stats, filtering, search, analytics visualization
NFR: loads within 5 seconds
"""

from PyQt6.QtWidgets import QWidget
from storage.database import DataStorage


class DashboardWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.db = DataStorage()
        self._build_ui()

    def _build_ui(self):
        # Full dashboard UI built in next development phase
        pass

    def load_meetings(self, filters: dict = None):
        """Load past meetings from SQLite — target: under 5 seconds (NFR)."""
        return self.db.get_all_meetings(filters=filters)

    def search_meetings(self, query: str):
        return self.db.search_meetings(query)
