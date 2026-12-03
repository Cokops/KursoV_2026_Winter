import os
import uuid
from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app
from flask_login import login_user, logout_user, login_required, current_user
from datetime import datetime
from models import db, User, News, NewsTranslation
from forms import LoginForm, NewsForm

admin_bp = Blueprint("admin", __name__)


def save_image(file):
    if not file:
        return None
    ext = file.filename.rsplit('.', 1)[1].lower()
    filename = f"{uuid.uuid4().hex}.{ext}"
    filepath = os.path.join(current_app.root_path, 'static', 'uploads', filename)
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    file.save(filepath)
    return f"uploads/{filename}"


@admin_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("admin.dashboard"))
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user and user.check_password(form.password.data):
            login_user(user)
            return redirect(url_for("admin.dashboard"))
        flash("Неверный логин или пароль", "danger")
    return render_template("admin/login.html", form=form)


@admin_bp.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("public.index"))


@admin_bp.route("/")
@login_required
def dashboard():
    news_list = News.query.order_by(News.published_at.desc()).all()
    return render_template("admin/dashboard.html", news_list=news_list)


@admin_bp.route("/news/new", methods=["GET", "POST"])
@login_required
def news_create():
    form = NewsForm()
    if form.validate_on_submit():
        def safe_get(field_name):
            val = getattr(form, field_name).data
            return val.strip() if val else ""

        # Приоритет: если загружен файл — используем его. Иначе берем URL.
        image_path = save_image(form.image_file.data) or form.image_url.data or None

        news = News(
            category_id=form.category_id.data,
            image_url=image_path,
            is_published=form.is_published.data,
            published_at=datetime.utcnow(),
        )
        db.session.add(news)
        db.session.flush()
        
        for lang in ("ru", "en", "de"):
            db.session.add(NewsTranslation(
                news_id=news.id,
                lang=lang,
                title=safe_get(f"title_{lang}"),
                summary=safe_get(f"summary_{lang}"),
                body=safe_get(f"body_{lang}"),
            ))
        db.session.commit()
        flash("Новость добавлена", "success")
        return redirect(url_for("admin.dashboard"))
    return render_template("admin/news_form.html", form=form, action="Создать")


@admin_bp.route("/news/<int:news_id>/edit", methods=["GET", "POST"])
@login_required
def news_edit(news_id):
    news = News.query.get_or_404(news_id)
    form = NewsForm(obj=news)
    
    if request.method == "GET":
        form.category_id.data = news.category_id
        form.is_published.data = news.is_published
        # Если картинка была ссылкой из интернета, заполняем поле URL
        if news.image_url and not news.image_url.startswith('uploads/'):
            form.image_url.data = news.image_url
            
        for lang in ("ru", "en", "de"):
            tr = next((t for t in news.translations if t.lang == lang), None)
            if tr:
                getattr(form, f"title_{lang}").data = tr.title
                getattr(form, f"summary_{lang}").data = tr.summary
                getattr(form, f"body_{lang}").data = tr.body

    if form.validate_on_submit():
        def safe_get(field_name):
            val = getattr(form, field_name).data
            return val.strip() if val else ""

        news.category_id = form.category_id.data
        news.is_published = form.is_published.data
        
        # Если загружен новый файл — перезаписываем
        if form.image_file.data:
            news.image_url = save_image(form.image_file.data)
        # Если ввели новый URL — перезаписываем
        elif form.image_url.data:
            news.image_url = form.image_url.data
        
        for lang in ("ru", "en", "de"):
            tr = next((t for t in news.translations if t.lang == lang), None)
            if not tr:
                tr = NewsTranslation(news_id=news.id, lang=lang)
                db.session.add(tr)
            tr.title = safe_get(f"title_{lang}")
            tr.summary = safe_get(f"summary_{lang}")
            tr.body = safe_get(f"body_{lang}")
            
        db.session.commit()
        flash("Новость обновлена", "success")
        return redirect(url_for("admin.dashboard"))
        
    return render_template("admin/news_form.html", form=form, action="Редактировать")


@admin_bp.route("/news/<int:news_id>/delete", methods=["POST"])
@login_required
def news_delete(news_id):
    news = News.query.get_or_404(news_id)
    db.session.delete(news)
    db.session.commit()
    flash("Новость удалена", "info")
    return redirect(url_for("admin.dashboard"))


@admin_bp.route("/news/<int:news_id>/toggle", methods=["POST"])
@login_required
def news_toggle(news_id):
    news = News.query.get_or_404(news_id)
    
    if not news.is_published:
        has_valid_translation = False
        for tr in news.translations:
            if (tr.title and tr.title.strip() and 
                tr.summary and tr.summary.strip() and 
                tr.body and tr.body.strip()):
                has_valid_translation = True
                break
        
        if not has_valid_translation:
            flash("Ошибка! Нельзя опубликовать пустую новость.", "danger")
            return redirect(url_for("admin.dashboard"))

    news.is_published = not news.is_published
    db.session.commit()
    
    status_text = "опубликована" if news.is_published else "скрыта"
    flash(f"Новость успешно {status_text}", "success")
    return redirect(url_for("admin.dashboard"))