import pytest

from src.infrastructure.db.sql import Repo


@pytest.fixture
def mock_repo(mocker):
    mock_pool_class = mocker.patch(
        "src.infrastructure.db.sql.AsyncConnectionPool"
    )

    mock_pool = mocker.MagicMock()
    mock_pool.open = mocker.AsyncMock()
    mock_pool.wait = mocker.AsyncMock()
    mock_pool.close = mocker.AsyncMock()

    mock_connection = mocker.MagicMock()
    mock_cursor = mocker.MagicMock()

    pool_context = mocker.MagicMock()
    pool_context.__aenter__ = mocker.AsyncMock(
        return_value=mock_connection
    )
    pool_context.__aexit__ = mocker.AsyncMock(return_value=None)

    mock_pool.connection.return_value = pool_context


    cursor_context = mocker.MagicMock()
    cursor_context.__aenter__ = mocker.AsyncMock(
        return_value=mock_cursor
    )
    cursor_context.__aexit__ = mocker.AsyncMock(return_value=None)

    mock_connection.cursor.return_value = cursor_context


    mock_cursor.execute = mocker.AsyncMock()
    mock_cursor.fetchall = mocker.AsyncMock()
    mock_cursor.fetchone = mocker.AsyncMock()

    mock_pool_class.return_value = mock_pool

    repo = Repo("fake_connection")

    return repo, mock_pool, mock_connection, mock_cursor


