from gyomu_infra.db.error.database import to_database_error
from gyomu_schema.error import DatabaseError
from sqlalchemy.exc import SQLAlchemyError


class TestToDatabaseError:
    def test_success(self) -> None:
        error = SQLAlchemyError("database connection failed")

        result = to_database_error(error)

        assert isinstance(result, DatabaseError)
        assert result.message == str(error)
        assert result.__cause__ is error
