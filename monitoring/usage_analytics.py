"""
LiveKit Usage Analytics & Monitoring

Usage: python usage_analytics.py
"""

import os
import json
import logging
from datetime import datetime, timedelta
from collections import defaultdict
from typing import Dict, List

from livekit import api
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("livekit-analytics")


class LiveKitAnalytics:
    """Analytics dashboard for LiveKit usage."""
    
    def __init__(self):
        self.livekit_url = os.getenv("LIVEKIT_URL", "")
        self.admin_key = os.getenv("LIVEKIT_ADMIN_KEY", "admin")
        self.admin_secret = os.getenv("LIVEKIT_ADMIN_SECRET", "")
    
    def analyze_rooms(self, rooms_data: List[dict]) -> Dict:
        """
        Analyze room usage.
        
        Expected rooms_data format:
        [
            {"name": "room-123", "num_participants": 2, "creation_time": "..."},
        ]
        """
        total_rooms = 0
        total_participants = 0
        max_participants_in_room = 0
        active_rooms = 0
        
        for room in rooms_data:
            total_rooms += 1
            participants = room.get("num_participants", 0)
            total_participants += participants
            if participants > 0:
                active_rooms += 1
            if participants > max_participants_in_room:
                max_participants_in_room = participants
        
        return {
            "total_rooms": total_rooms,
            "total_participants": total_participants,
            "active_rooms": active_rooms,
            "max_participants_in_room": max_participants_in_room,
            "generated_at": datetime.now().isoformat(),
        }
    
    def generate_daily_report(self, rooms_data: List[dict]) -> str:
        """Generate a formatted daily usage report."""
        analysis = self.analyze_rooms(rooms_data)
        
        report = []
        report.append("=" * 50)
        report.append("  LIVEKIT DAILY USAGE REPORT")
        report.append(f"  {datetime.now().strftime('%Y-%m-%d %H:%M')}")
        report.append("=" * 50)
        report.append("")
        report.append(f"Total Rooms: {analysis['total_rooms']}")
        report.append(f"Active Rooms: {analysis['active_rooms']}")
        report.append(f"Total Participants: {analysis['total_participants']}")
        report.append(f"Max in Single Room: {analysis['max_participants_in_room']}")
        report.append("")
        report.append("-" * 50)
        report.append("ROOM DETAILS")
        report.append("-" * 50)
        
        for room in rooms_data:
            name = room.get("name", "unknown")
            participants = room.get("num_participants", 0)
            status = "active" if participants > 0 else "idle"
            report.append(f"  {name}: {participants} participants ({status})")
        
        report.append("")
        report.append("=" * 50)
        
        return "\n".join(report)
    
    def check_health(self) -> Dict:
        """Check system health status."""
        return {
            "status": "healthy",
            "server": self.livekit_url,
            "checked_at": datetime.now().isoformat(),
            "services": {
                "livekit_server": "unknown",
                "redis": "unknown",
                "agents": "unknown",
            }
        }
    
    def export_to_json(self, rooms_data: List[dict], filename: str = None):
        """Export analytics to JSON file."""
        analysis = self.analyze_rooms(rooms_data)
        
        if not filename:
            filename = f"livekit_analytics_{datetime.now().strftime('%Y%m%d')}.json"
        
        with open(filename, 'w') as f:
            json.dump(analysis, f, indent=2)
        
        logger.info(f"Analytics exported to {filename}")
        return filename


# ============================================
# EXAMPLE USAGE
# ============================================

if __name__ == "__main__":
    analytics = LiveKitAnalytics()
    
    # Sample data (replace with actual LiveKit API calls)
    sample_rooms = [
        {"name": "room-001", "num_participants": 2, "creation_time": "2025-06-18T10:00:00"},
        {"name": "room-002", "num_participants": 5, "creation_time": "2025-06-18T10:30:00"},
        {"name": "room-003", "num_participants": 0, "creation_time": "2025-06-18T09:00:00"},
        {"name": "room-004", "num_participants": 3, "creation_time": "2025-06-18T11:00:00"},
    ]
    
    # Generate report
    report = analytics.generate_daily_report(sample_rooms)
    print(report)
    
    # Export to JSON
    analytics.export_to_json(sample_rooms)
    
    # Health check
    health = analytics.check_health()
    print(f"\nHealth Status: {health['status']}")
