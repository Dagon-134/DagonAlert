import pytest

from src.infrastructure.db.sql import Repo


@pytest.fixture
def mock_repo(mocker):
    mock_connect = mocker.patch(
          "src.infrastructure.db.sql.psycopg.connect"
    )
    mock_connection = mocker.MagicMock()

    mock_cursor = mocker.MagicMock()

    mock_connection.cursor.return_value.__enter__.return_value = mock_cursor

    mock_connect.return_value = mock_connection

    repo = Repo("fake_connection")

    return repo, mock_connection, mock_cursor


