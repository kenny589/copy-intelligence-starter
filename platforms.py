"""
Platform connectors for Instantly and SmartLead.
Pulls campaign data, sequences, and analytics via API.
"""
from __future__ import annotations

import time
import requests
from typing import Optional


class InstantlyClient:
    """Instantly API v2 client — pulls campaigns, sequences, and analytics."""

    BASE_URL = "https://api.instantly.ai/api/v2"

    def __init__(self, api_key: str):
        self.api_key = api_key
        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        }

    def _get(self, endpoint: str, params: Optional[dict] = None) -> dict:
        url = f"{self.BASE_URL}{endpoint}"
        resp = requests.get(url, headers=self.headers, params=params or {})
        resp.raise_for_status()
        return resp.json()

    def _post(self, endpoint: str, data: Optional[dict] = None) -> dict:
        url = f"{self.BASE_URL}{endpoint}"
        resp = requests.post(url, headers=self.headers, json=data or {})
        resp.raise_for_status()
        return resp.json()

    def list_campaigns(self, status: Optional[int] = None) -> list[dict]:
        """List all campaigns. Status: 0=draft, 1=active, 2=paused, 3=completed."""
        params = {}
        if status is not None:
            params["status"] = status
        campaigns = []
        starting_after = None

        while True:
            if starting_after:
                params["starting_after"] = starting_after
            data = self._get("/campaigns", params)
            items = data if isinstance(data, list) else data.get("data", data.get("items", []))
            if not items:
                break
            campaigns.extend(items)
            # Cursor pagination
            next_cursor = data.get("next_starting_after") if isinstance(data, dict) else None
            if not next_cursor or len(items) < 100:
                break
            starting_after = next_cursor

        return campaigns

    def get_campaign(self, campaign_id: str) -> dict:
        """Get full campaign details including sequences."""
        return self._get(f"/campaigns/{campaign_id}")

    def get_analytics(self, campaign_id: str) -> dict:
        """Get campaign analytics (sent, replies, bounces, etc.)."""
        return self._get("/campaigns/analytics", {"campaign_id": campaign_id})

    def pull_all_data(self, min_sends: int = 50) -> list[dict]:
        """Pull all campaigns with sequences and analytics. Returns enriched campaign list."""
        print("  Fetching campaigns from Instantly...")
        campaigns = self.list_campaigns()
        print(f"  Found {len(campaigns)} campaigns")

        results = []
        for i, camp in enumerate(campaigns):
            camp_id = camp.get("id")
            camp_name = camp.get("name", "Untitled")
            print(f"  [{i+1}/{len(campaigns)}] {camp_name[:50]}...")

            try:
                # Get full campaign details (includes sequences)
                details = self.get_campaign(camp_id)
                # Get analytics
                analytics = self.get_analytics(camp_id)
                time.sleep(0.3)  # Rate limit courtesy
            except Exception as e:
                print(f"    Skipped (error: {e})")
                continue

            sent = analytics.get("emails_sent_count", 0) or analytics.get("contacted_count", 0) or 0
            if isinstance(sent, str):
                sent = int(sent)

            if sent < min_sends:
                continue

            replies = analytics.get("reply_count", 0)
            if isinstance(replies, str):
                replies = int(replies)
            bounces = analytics.get("bounced_count", 0)
            if isinstance(bounces, str):
                bounces = int(bounces)

            reply_rate = (replies / sent * 100) if sent > 0 else 0

            # Extract sequences
            sequences = details.get("sequences", [])
            steps = []
            if sequences and isinstance(sequences, list):
                for seq in sequences:
                    seq_steps = seq.get("steps", [])
                    for step in seq_steps:
                        variants = step.get("variants", [])
                        for var in variants:
                            steps.append({
                                "subject": var.get("subject", ""),
                                "body": var.get("body", ""),
                                "step_number": step.get("order", 0),
                            })

            results.append({
                "id": camp_id,
                "name": camp_name,
                "status": camp.get("status"),
                "sent": sent,
                "replies": replies,
                "bounces": bounces,
                "reply_rate": round(reply_rate, 2),
                "bounce_rate": round((bounces / sent * 100) if sent > 0 else 0, 2),
                "sequences": steps,
                "platform": "instantly",
            })

        print(f"  Pulled {len(results)} campaigns with {min_sends}+ sends")
        return results


class SmartLeadClient:
    """SmartLead API v1 client — pulls campaigns, sequences, and analytics."""

    BASE_URL = "https://server.smartlead.ai/api/v1"

    def __init__(self, api_key: str):
        self.api_key = api_key

    def _get(self, endpoint: str, params: Optional[dict] = None) -> dict:
        url = f"{self.BASE_URL}{endpoint}"
        all_params = {"api_key": self.api_key}
        if params:
            all_params.update(params)
        resp = requests.get(url, params=all_params)
        resp.raise_for_status()
        return resp.json()

    def list_campaigns(self) -> list[dict]:
        """List all campaigns."""
        data = self._get("/campaigns/")
        return data if isinstance(data, list) else []

    def get_sequences(self, campaign_id: int) -> list[dict]:
        """Get campaign sequences."""
        data = self._get(f"/campaigns/{campaign_id}/sequences")
        return data if isinstance(data, list) else [data] if data else []

    def get_analytics(self, campaign_id: int) -> dict:
        """Get campaign analytics."""
        return self._get(f"/campaigns/{campaign_id}/analytics")

    def pull_all_data(self, min_sends: int = 50) -> list[dict]:
        """Pull all campaigns with sequences and analytics."""
        print("  Fetching campaigns from SmartLead...")
        campaigns = self.list_campaigns()
        print(f"  Found {len(campaigns)} campaigns")

        results = []
        for i, camp in enumerate(campaigns):
            camp_id = camp.get("id")
            camp_name = camp.get("name", "Untitled")
            print(f"  [{i+1}/{len(campaigns)}] {camp_name[:50]}...")

            try:
                analytics = self.get_analytics(camp_id)
                sequences = self.get_sequences(camp_id)
                time.sleep(1.1)  # SmartLead rate limit: 60 req/60s
            except Exception as e:
                print(f"    Skipped (error: {e})")
                continue

            sent = int(analytics.get("sent_count", 0) or analytics.get("unique_sent_count", 0) or 0)
            if sent < min_sends:
                continue

            replies = int(analytics.get("reply_count", 0) or 0)
            bounces = int(analytics.get("bounce_count", 0) or 0)
            reply_rate = (replies / sent * 100) if sent > 0 else 0

            # Extract sequences
            steps = []
            for seq in sequences:
                variants = seq.get("sequence_variants", [])
                for var in variants:
                    steps.append({
                        "subject": var.get("subject", ""),
                        "body": var.get("email_body", ""),
                        "step_number": seq.get("seq_number", 0),
                    })

            results.append({
                "id": camp_id,
                "name": camp_name,
                "status": camp.get("status"),
                "sent": sent,
                "replies": replies,
                "bounces": bounces,
                "reply_rate": round(reply_rate, 2),
                "bounce_rate": round((bounces / sent * 100) if sent > 0 else 0, 2),
                "sequences": steps,
                "platform": "smartlead",
            })

        print(f"  Pulled {len(results)} campaigns with {min_sends}+ sends")
        return results
