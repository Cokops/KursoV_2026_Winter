from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()


class User(UserMixin, db.Model):
    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class Category(db.Model):
    __tablename__ = "categories"
    id = db.Column(db.Integer, primary_key=True)
    slug = db.Column(db.String(64), unique=True, nullable=False)
    name_ru = db.Column(db.String(128), nullable=False)
    name_en = db.Column(db.String(128), nullable=False)
    name_de = db.Column(db.String(128), nullable=False)

    news = db.relationship("News", back_populates="category")

    def name(self, lang):
        return getattr(self, f"name_{lang}", self.name_ru)


class News(db.Model):
    __tablename__ = "news"
    id = db.Column(db.Integer, primary_key=True)
    category_id = db.Column(db.Integer, db.ForeignKey("categories.id"), nullable=False)
    published_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    image_url = db.Column(db.String(512))
    is_published = db.Column(db.Boolean, default=True, nullable=False)

    category = db.relationship("Category", back_populates="news")
    translations = db.relationship(
        "NewsTranslation", back_populates="news",
        cascade="all, delete-orphan"
    )

    def translation(self, lang):
        for t in self.translations:
            if t.lang == lang:
                return t
        return self.translations[0] if self.translations else None


class NewsTranslation(db.Model):
    __tablename__ = "news_translations"
    id = db.Column(db.Integer, primary_key=True)
    news_id = db.Column(db.Integer, db.ForeignKey("news.id"), nullable=False)
    lang = db.Column(db.String(2), nullable=False)
    title = db.Column(db.String(256), nullable=False)
    summary = db.Column(db.String(512), nullable=False)
    body = db.Column(db.Text, nullable=False)

    news = db.relationship("News", back_populates="translations")

    __table_args__ = (
        db.UniqueConstraint("news_id", "lang", name="uq_news_lang"),
    )
