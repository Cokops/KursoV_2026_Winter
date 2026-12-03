from flask import Blueprint, render_template, request, abort
from flask_babel import get_locale
from models import News, Category, NewsTranslation
from sqlalchemy import or_

public_bp = Blueprint("public", __name__)
PER_PAGE = 5


@public_bp.route("/")
def index():
    lang = str(get_locale())
    page = request.args.get("page", 1, type=int)
    category_slug = request.args.get("category")
    search_query = request.args.get("q", "").strip()

    query = News.query.filter_by(is_published=True)

    # Фильтр по категории
    if category_slug:
        cat = Category.query.filter_by(slug=category_slug).first_or_404()
        query = query.filter_by(category_id=cat.id)

    # Поиск по тексту (в заголовках и описаниях всех языков)
    if search_query:
        query = query.join(NewsTranslation).filter(
            or_(
                NewsTranslation.title.ilike(f"%{search_query}%"),
                NewsTranslation.summary.ilike(f"%{search_query}%")
            )
        )

    pagination = query.order_by(News.published_at.desc()).paginate(
        page=page, per_page=PER_PAGE, error_out=False
    )
    categories = Category.query.order_by(Category.id).all()

    items = []
    for n in pagination.items:
        items.append({
            "news": n,
            "tr": n.translation(lang),
            "category_name": n.category.name(lang),
        })

    return render_template(
        "index.html",
        items=items,
        pagination=pagination,
        categories=categories,
        current_category=category_slug,
        search_query=search_query,
        lang=lang,
    )


@public_bp.route("/news/<int:news_id>")
def news_detail(news_id):
    lang = str(get_locale())
    news = News.query.filter_by(id=news_id, is_published=True).first_or_404()
    tr = news.translation(lang)
    if not tr:
        abort(404)
    return render_template(
        "news_detail.html",
        news=news,
        tr=tr,
        category_name=news.category.name(lang),
        lang=lang,
    )