from datetime import date
from uuid import uuid4

from gyomu_infra.db.repository.market_holiday import MarketHolidayRepository
from gyomu_infra.gyomu.date.market_holiday import MarketHolidayService
from gyomu_schema.error.database import DatabaseError
from gyomu_schema.market_holiday import MarketHoliday
from returns.result import Failure, Result, Success


class DummyMarketHolidayRepository:
    def __init__(self, holidays: list[MarketHoliday]) -> None:
        self._holidays = holidays

    def find_by_market(
        self,
        market: str,
    ) -> Result[list[MarketHoliday], DatabaseError]:
        return Success(
            [holiday for holiday in self._holidays if holiday.market == market]
        )

    def get_supported_market(self) -> Result[list[str], DatabaseError]:
        return Success(["JP"])


class DummyFailureMarketHolidayRepository:
    def find_by_market(
        self,
        market: str,
    ) -> Result[list[MarketHoliday], DatabaseError]:
        return Failure(DatabaseError("failed to find market holidays"))

    def get_supported_market(self) -> Result[list[str], DatabaseError]:
        return Success(["JP"])


class TestMarketHolidayService_FindByMarket:
    def test(self) -> None:
        holidays = [
            MarketHoliday(
                id=uuid4(),
                market="JP",
                holiday=date(2026, 1, 1),
            ),
            MarketHoliday(
                id=uuid4(),
                market="JP",
                holiday=date(2026, 1, 2),
            ),
            MarketHoliday(
                id=uuid4(),
                market="US",
                holiday=date(2026, 7, 4),
            ),
        ]

        repository: MarketHolidayRepository = DummyMarketHolidayRepository(holidays)

        service = MarketHolidayService(repository)

        result = service.find_by_market("JP")

        assert result == Success(holidays[:2])

    def test_failure(self) -> None:
        error = DatabaseError("failed to find market holidays")

        class DummyFailureMarketHolidayRepository:
            def find_by_market(
                self,
                market: str,
            ) -> Result[list[MarketHoliday], DatabaseError]:
                return Failure(error)

            def get_supported_market(self) -> Result[list[str], DatabaseError]:
                return Success([])

        repository: MarketHolidayRepository = DummyFailureMarketHolidayRepository()

        service = MarketHolidayService(repository)

        result = service.find_by_market("JP")

        assert result == Failure(error)


class TestMarketHolidayService_GetSupportedMarket:
    def test_success(self) -> None:
        holidays = [
            MarketHoliday(
                id=uuid4(),
                market="JP",
                holiday=date(2026, 1, 1),
            ),
            MarketHoliday(
                id=uuid4(),
                market="JP",
                holiday=date(2026, 1, 2),
            ),
            MarketHoliday(
                id=uuid4(),
                market="US",
                holiday=date(2026, 7, 4),
            ),
        ]

        repository: MarketHolidayRepository = DummyMarketHolidayRepository(holidays)

        service = MarketHolidayService(repository)

        result = service.get_supported_market()

        assert result == Success(["JP"])

    def test_failure(self) -> None:
        error = DatabaseError("failed to find market holidays")

        class DummyFailureMarketHolidayRepository:
            def find_by_market(
                self,
                market: str,
            ) -> Result[list[MarketHoliday], DatabaseError]:
                return Success(
                    [
                        MarketHoliday(
                            id=uuid4(),
                            market="JP",
                            holiday=date(2026, 1, 1),
                        ),
                        MarketHoliday(
                            id=uuid4(),
                            market="JP",
                            holiday=date(2026, 1, 2),
                        ),
                        MarketHoliday(
                            id=uuid4(),
                            market="US",
                            holiday=date(2026, 7, 4),
                        ),
                    ]
                )

            def get_supported_market(self) -> Result[list[str], DatabaseError]:
                return Failure(error)

        repository: MarketHolidayRepository = DummyFailureMarketHolidayRepository()

        service = MarketHolidayService(repository)

        result = service.get_supported_market()

        assert result == Failure(error)
