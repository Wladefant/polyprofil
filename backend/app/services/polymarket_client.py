"""Polymarket Data API Client for fetching user activities."""
import httpx
from datetime import datetime
from typing import List, Dict, Optional, AsyncGenerator
from app.core.config import get_settings
import asyncio
import structlog

settings = get_settings()
logger = structlog.get_logger()


class PolymarketClient:
    """Client for interacting with Polymarket Data API."""

    BASE_URL = settings.polymarket_api_base_url
    TIMEOUT = settings.polymarket_api_timeout
    BATCH_SIZE = settings.batch_size
    MAX_OFFSET = 10000

    def __init__(self):
        self.client = httpx.AsyncClient(
            base_url=self.BASE_URL,
            timeout=self.TIMEOUT,
            headers={"Accept": "application/json"}
        )

    async def close(self):
        """Close the HTTP client."""
        await self.client.aclose()

    async def get_user_activity(
        self,
        user_address: str,
        limit: int = 500,
        offset: int = 0,
        activity_type: Optional[str] = None,
        market: Optional[str] = None,
        sort_by: str = "TIMESTAMP",
        order_by: str = "DESC"
    ) -> Dict:
        """
        Fetch user activities from Polymarket API.

        Args:
            user_address: User wallet address (0x-prefixed)
            limit: Max records per response (0-500)
            offset: Pagination offset (0-10000)
            activity_type: Filter by type (TRADE, REDEEM, etc.)
            market: Filter by condition ID
            sort_by: Sort field (TIMESTAMP, TOKENS, CASH)
            order_by: Sort direction (ASC, DESC)

        Returns:
            API response with data and pagination info
        """
        params = {
            "user": user_address,
            "limit": min(limit, 500),
            "offset": min(offset, self.MAX_OFFSET),
            "sortBy": sort_by,
            "orderBy": order_by,
        }

        if activity_type:
            params["type"] = activity_type
        if market:
            params["market"] = market

        try:
            response = await self.client.get("/activity", params=params)
            response.raise_for_status()
            data = response.json()
            # API returns array directly, wrap in dict for consistency
            if isinstance(data, list):
                return {"data": data}
            return data
        except httpx.HTTPStatusError as e:
            logger.error("Polymarket API error", status_code=e.response.status_code, error=str(e))
            raise
        except httpx.RequestError as e:
            logger.error("Polymarket API request error", error=str(e))
            raise

    async def fetch_activities_by_date_range(
        self,
        user_address: str,
        start_date: datetime,
        end_date: datetime,
        max_records: int = 10000,
        progress_callback: Optional[callable] = None
    ) -> List[Dict]:
        """
        Fetch ALL user activities within a specific date range.

        Args:
            user_address: User wallet address
            start_date: Start of analysis period
            end_date: End of analysis period
            max_records: Absolute limit to prevent infinite loops
            progress_callback: Optional callback for progress updates

        Returns:
            Complete list of activities in date range, sorted chronologically
        """
        all_activities = []
        offset = 0
        start_timestamp = int(start_date.timestamp())
        end_timestamp = int(end_date.timestamp()) + 3600  # Add 1 hour buffer for clock skew

        logger.info(
            "Fetching activities",
            user=user_address,
            start_date=start_date.isoformat(),
            end_date=end_date.isoformat()
        )

        while len(all_activities) < max_records and offset < self.MAX_OFFSET:
            try:
                response = await self.get_user_activity(
                    user_address,
                    limit=self.BATCH_SIZE,
                    offset=offset
                )

                activities = response.get("data", [])
                if not activities:
                    break

                # Filter by date range
                in_range = []
                earliest_in_batch = float('inf')
                latest_in_batch = 0

                for activity in activities:
                    timestamp = activity.get("timestamp", 0)
                    earliest_in_batch = min(earliest_in_batch, timestamp)
                    latest_in_batch = max(latest_in_batch, timestamp)

                    if start_timestamp <= timestamp <= end_timestamp:
                        in_range.append(activity)

                all_activities.extend(in_range)

                # If all records are before start_date, we've gone too far back
                if latest_in_batch < start_timestamp:
                    logger.info("Reached activities before date range, stopping")
                    break

                # If we're past the end date and no matches, skip ahead
                if earliest_in_batch > end_timestamp and not in_range:
                    offset += self.BATCH_SIZE
                    continue

                offset += self.BATCH_SIZE

                if progress_callback:
                    await progress_callback(len(all_activities), offset)

                logger.info(f"Fetched {len(all_activities)} activities in range, offset={offset}")

                # Rate limiting - be nice to the API
                await asyncio.sleep(0.1)

            except Exception as e:
                logger.error("Error fetching activities", error=str(e))
                break

        # Sort chronologically
        all_activities.sort(key=lambda x: x.get("timestamp", 0))

        logger.info(f"Total activities fetched: {len(all_activities)}")
        return all_activities

    async def stream_activities(
        self,
        user_address: str,
        start_date: datetime,
        end_date: datetime
    ) -> AsyncGenerator[List[Dict], None]:
        """
        Stream activities in batches for memory efficiency.

        Yields batches of activities within the date range.
        """
        offset = 0
        start_timestamp = int(start_date.timestamp())
        end_timestamp = int(end_date.timestamp()) + 3600  # Add 1 hour buffer for clock skew

        while offset < self.MAX_OFFSET:
            response = await self.get_user_activity(
                user_address,
                limit=self.BATCH_SIZE,
                offset=offset
            )

            activities = response.get("data", [])
            if not activities:
                break

            in_range = [
                a for a in activities
                if start_timestamp <= a.get("timestamp", 0) <= end_timestamp
            ]

            if in_range:
                yield in_range

            # Check if we've gone past the date range
            latest = max(a.get("timestamp", 0) for a in activities)
            if latest < start_timestamp:
                break

            offset += self.BATCH_SIZE
            await asyncio.sleep(0.1)


# Singleton client instance
_polymarket_client: Optional[PolymarketClient] = None


async def get_polymarket_client() -> PolymarketClient:
    """Get or create Polymarket client instance."""
    global _polymarket_client
    if _polymarket_client is None:
        _polymarket_client = PolymarketClient()
    return _polymarket_client


async def close_polymarket_client():
    """Close Polymarket client."""
    global _polymarket_client
    if _polymarket_client:
        await _polymarket_client.close()
        _polymarket_client = None
