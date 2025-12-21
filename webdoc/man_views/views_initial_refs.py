import json
from webdoc.backend.models import (
    RefWebsite, RefBook, RefArticleBook, RefMultimedia,
    RefJournalArticle, RefDbArticle, RefConfProceedings,
    RefConfPresentation, RefNewspaperArticle
)

def _pk(obj, pk_field):
    return getattr(obj, pk_field)

def _ensure_list(value):
    """
    คืนค่า authors เป็น list เสมอ
    """
    if isinstance(value, list):
        return value
    if isinstance(value, str):
        try:
            return json.loads(value)
        except:
            return []
    return []

# -----------------------------------------
# TYPE 1 — Website
# -----------------------------------------
def initial_refs_web_from_db(user):
    out = []
    rows = RefWebsite.objects.filter(user=user).order_by("ref_web_id")
    for obj in rows:

        lang = "th" if obj.ref_web_title_th else "en"

        raw_authors = obj.ref_web_authors_th if lang == "th" else obj.ref_web_authors_en
        authors = _ensure_list(raw_authors)

        out.append({
            "ref_type": "1",
            "language": lang,
            "authors": authors,
            "title": obj.ref_web_title_th if lang == "th" else obj.ref_web_title_en,
            "url": obj.ref_url,
            "access_date": obj.ref_date_access.isoformat() if obj.ref_date_access else "",
            "ref_count": _pk(obj, "ref_web_id"),
            "__order": _pk(obj, "ref_web_id"),
        })
    return out


# -----------------------------------------
# TYPE 2 — Book
# -----------------------------------------
def initial_books_from_db(user):
    out = []
    rows = RefBook.objects.filter(user=user).order_by("ref_book_id")
    for obj in rows:
        pk = _pk(obj, "ref_book_id")

        # Thai
        if obj.book_title_th:
            authors_th = _ensure_list(obj.book_authors_th)
            out.append({
                "ref_type": "2",
                "language": "th",
                "authors": authors_th,
                "title": obj.book_title_th or "",
                "print_count": obj.book_print_count_th,
                "city_print": obj.book_city_print_th or "",
                "publisher": obj.book_publisher_th or "",
                "y_print": obj.book_y_print_th,
                "ref_count": pk,
                "__order": pk,
            })

        # English
        if obj.book_title_en:
            authors_en = _ensure_list(obj.book_authors_en)
            out.append({
                "ref_type": "2",
                "language": "en",
                "authors": authors_en,
                "title": obj.book_title_en or "",
                "print_count": obj.book_print_count_en,
                "city_print": obj.book_city_print_en or "",
                "publisher": obj.book_publisher_en or "",
                "y_print": obj.book_y_print_en,
                "ref_count": pk,
                "__order": pk,
            })

    return out


# -----------------------------------------
# TYPE 3–9 (เหมือนเดิม ใช้ได้แล้ว)
# -----------------------------------------

def initial_refs_article_book_from_db(user):
    out = []
    rows = RefArticleBook.objects.filter(user=user).order_by("ref_artbook_id")
    for obj in rows:
        pk = _pk(obj, "ref_artbook_id")
        out.append({
            "ref_type": "3",
            "language": obj.language,
            "article_author": obj.article_author or "",
            "article_title": obj.article_title or "",
            "editor": obj.editor or "",
            "book_title": obj.book_title or "",
            "city_print": obj.city_print or "",
            "publisher": obj.publisher or "",
            "y_print": obj.y_print,
            "pages": obj.pages or "",
            "ref_count": pk,
            "__order": pk,
        })
    return out


def initial_refs_multimedia_from_db(user):
    out = []
    rows = RefMultimedia.objects.filter(user=user).order_by("ref_media_id")
    for obj in rows:
        pk = _pk(obj, "ref_media_id")
        out.append({
            "ref_type": "4",
            "language": obj.language,
            "author": obj.author or "",
            "title": obj.title or "",
            "format": obj.format or "",
            "city_prod": obj.city_prod or "",
            "publisher": obj.publisher or "",
            "y_prod": obj.y_prod,
            "ref_count": pk,
            "__order": pk,
        })
    return out


def initial_refs_journal_article_from_db(user):
    out = []
    rows = RefJournalArticle.objects.filter(user=user).order_by("ref_journal_id")
    for obj in rows:
        pk = _pk(obj, "ref_journal_id")
        out.append({
            "ref_type": "5",
            "language": obj.language,
            "author": obj.author or "",
            "article_title": obj.article_title or "",
            "journal_name": obj.journal_name or "",
            "pub_date": obj.pub_date or "",
            "volume_issue": obj.volume_issue or "",
            "pages": obj.pages or "",
            "ref_count": pk,
            "__order": pk,
        })
    return out


def initial_refs_db_article_from_db(user):
    out = []
    rows = RefDbArticle.objects.filter(user=user).order_by("ref_db_id")
    for obj in rows:
        pk = _pk(obj, "ref_db_id")
        out.append({
            "ref_type": "6",
            "language": obj.language,
            "author": obj.author or "",
            "article_title": obj.article_title or "",
            "journal_name": obj.journal_name or "",
            "resource_type": obj.resource_type or "",
            "db_update_date": obj.db_update_date or "",
            "access_date": obj.access_date.isoformat() if obj.access_date else "",
            "url": obj.url or "",
            "ref_count": pk,
            "__order": pk,
        })
    return out


def initial_refs_conf_proceedings_from_db(user):
    out = []
    rows = RefConfProceedings.objects.filter(user=user).order_by("ref_confproc_id")
    for obj in rows:
        pk = _pk(obj, "ref_confproc_id")
        out.append({
            "ref_type": "7",
            "language": obj.language,
            "editor": obj.editor or "",
            "title": obj.title or "",
            "conference_name": obj.conference_name or "",
            "conference_date": obj.conference_date or "",
            "conference_location": obj.conference_location or "",
            "city_print": obj.city_print or "",
            "publisher": obj.publisher or "",
            "y_print": obj.y_print,
            "ref_count": pk,
            "__order": pk,
        })
    return out


def initial_refs_conf_presentation_from_db(user):
    out = []
    rows = RefConfPresentation.objects.filter(user=user).order_by("ref_confpres_id")
    for obj in rows:
        pk = _pk(obj, "ref_confpres_id")
        out.append({
            "ref_type": "8",
            "language": obj.language,
            "presenter": obj.presenter or "",
            "presentation_title": obj.presentation_title or "",
            "editor": obj.editor or "",
            "conference_name": obj.conference_name or "",
            "conference_date": obj.conference_date or "",
            "conference_location": obj.conference_location or "",
            "city_print": obj.city_print or "",
            "publisher": obj.publisher or "",
            "y_print": obj.y_print,
            "page": obj.page or "",
            "ref_count": pk,
            "__order": pk,
        })
    return out


def initial_refs_newspaper_article_from_db(user):
    out = []
    rows = RefNewspaperArticle.objects.filter(user=user).order_by("ref_news_id")
    for obj in rows:
        pk = _pk(obj, "ref_news_id")
        out.append({
            "ref_type": "9",
            "language": obj.language,
            "author": obj.author or "",
            "article_title": obj.article_title or "",
            "newspaper_name": obj.newspaper_name or "",
            "pub_date": obj.pub_date.isoformat() if obj.pub_date else "",
            "section": obj.section or "",
            "page": obj.page or "",
            "ref_count": pk,
            "__order": pk,
        })
    return out
