import pytest
from datetime import datetime
from app import create_app
from models import db, User, Category, News, NewsTranslation
from config import Config


class TestConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    WTF_CSRF_ENABLED = False


@pytest.fixture
def client():
    app = create_app(TestConfig)
    with app.app_context():
        db.create_all()
        admin = User(username="admin")
        admin.set_password("admin123")
        db.session.add(admin)

        cat = Category(slug="events", name_ru="События", name_en="Events", name_de="Veranstaltungen")
        db.session.add(cat)
        db.session.flush()

        news = News(category_id=cat.id, published_at=datetime.utcnow(), is_published=True)
        db.session.add(news)
        db.session.flush()
        for lang, t in (("ru", "Тест"), ("en", "Test"), ("de", "Test")):
            db.session.add(NewsTranslation(news_id=news.id, lang=lang, title=t, summary="s", body="b"))
        db.session.commit()

    with app.test_client() as c:
        yield c


def test_index_ru(client):
    r = client.get("/?lang=ru")
    assert r.status_code == 200
    assert "Тест".encode() in r.data


def test_index_en(client):
    r = client.get("/?lang=en")
    assert r.status_code == 200
    assert b"Test" in r.data


def test_login_and_create_news(client):
    r = client.post("/admin/login", data={"username": "admin", "password": "admin123"}, follow_redirects=True)
    assert r.status_code == 200
    assert "Управление новостями".encode() in r.data

    data = {
        "category_id": 1,
        "is_published": "y",
        "title_ru": "Новая", "summary_ru": "Кратко", "body_ru": "Текст",
        "title_en": "New", "summary_en": "Brief", "body_en": "Text",
        "title_de": "Neu", "summary_de": "Kurz", "body_de": "Text",
    }
    r = client.post("/admin/news/new", data=data, follow_redirects=True)
    assert r.status_code == 200
    assert "Новая".encode() in r.data
