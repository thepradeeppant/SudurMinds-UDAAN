import pytest
from backend.app import create_app


@pytest.fixture(autouse=True)
def isolated_environment(monkeypatch):
    monkeypatch.setenv("APP_ENV", "testing")
    monkeypatch.delenv("SQLITE_DATABASE_PATH", raising=False)
    monkeypatch.delenv("SECRET_KEY", raising=False)


@pytest.fixture
def app():
    instance = create_app()
    yield instance
    instance.extensions["test_directory"].cleanup()


@pytest.fixture
def market(app):
    from test_marketplace import Market

    with app.app_context():
        yield Market(app)


@pytest.fixture
def corridor(app):
    from test_discovery import setup_routes

    with app.app_context():
        yield setup_routes(app)


@pytest.fixture
def trip(app):
    from test_itinerary_demo import fixture_data

    with app.app_context():
        yield fixture_data(app)


@pytest.fixture
def order(trip):
    from test_bookings import Order

    return Order(trip)


@pytest.fixture
def allocation(order):
    from test_allocation import Allocation

    return Allocation(order)
