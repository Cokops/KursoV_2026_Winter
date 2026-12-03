from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed
from wtforms import (
    StringField, PasswordField, TextAreaField,
    SelectField, BooleanField, SubmitField,
)
from wtforms.validators import DataRequired, Length, Optional, URL, ValidationError
from models import Category


class LoginForm(FlaskForm):
    username = StringField("Логин", validators=[DataRequired()])
    password = PasswordField("Пароль", validators=[DataRequired()])
    submit = SubmitField("Войти")


class SearchForm(FlaskForm):
    query = StringField("Поиск", validators=[Optional()])
    submit = SubmitField("Найти")


class NewsForm(FlaskForm):
    category_id = SelectField("Категория", coerce=int, validators=[DataRequired()])
    
    # Два поля для картинки: одно для URL, другое для файла
    image_url = StringField("URL изображения (ссылка из интернета)", validators=[Optional(), URL(message="Введите корректный URL (начиная с http://)")])
    image_file = FileField("Или загрузите файл с компьютера", validators=[Optional(), FileAllowed(['jpg', 'png', 'jpeg', 'gif'], 'Только изображения!')])
    
    is_published = BooleanField("Опубликовать на сайте", default=False)

    title_ru = StringField("Заголовок (RU)", validators=[Optional(), Length(max=256)])
    summary_ru = TextAreaField("Краткое описание (RU)", validators=[Optional(), Length(max=512)])
    body_ru = TextAreaField("Текст (RU)", validators=[Optional()])

    title_en = StringField("Заголовок (EN)", validators=[Optional(), Length(max=256)])
    summary_en = TextAreaField("Краткое описание (EN)", validators=[Optional(), Length(max=512)])
    body_en = TextAreaField("Текст (EN)", validators=[Optional()])

    title_de = StringField("Заголовок (DE)", validators=[Optional(), Length(max=256)])
    summary_de = TextAreaField("Краткое описание (DE)", validators=[Optional(), Length(max=512)])
    body_de = TextAreaField("Текст (DE)", validators=[Optional()])

    submit = SubmitField("Сохранить")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.category_id.choices = [(c.id, c.name_ru) for c in Category.query.all()]

    def validate(self, extra_validators=None):
        initial_validation = super().validate(extra_validators)
        if not initial_validation:
            return False

        if not self.is_published.data:
            return True

        errors = []
        for lang in ("ru", "en", "de"):
            title = getattr(self, f"title_{lang}")
            summary = getattr(self, f"summary_{lang}")
            body = getattr(self, f"body_{lang}")

            if not title.data:
                title.errors.append("Поле обязательно для публикуемой новости")
                errors.append(False)
            if not summary.data:
                summary.errors.append("Поле обязательно для публикуемой новости")
                errors.append(False)
            if not body.data:
                body.errors.append("Поле обязательно для публикуемой новости")
                errors.append(False)

        return len(errors) == 0