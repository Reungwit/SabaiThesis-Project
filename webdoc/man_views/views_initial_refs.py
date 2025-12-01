# man_views/views_initial_refs.py
# =========================================================
#  ดึงข้อมูลบรรณานุกรมจาก MySQL → เปลี่ยนเป็น dict → ส่งไป refer.html
#  ใช้ sort_order เป็นลำดับหลัก 100%
# =========================================================

from backend.models import (
    RefWebsite,
    RefBook,
    RefArticleBook,
    RefMultimedia,
    RefJournalArticle,
    RefDbArticle,
    RefConfProceedings,
    RefConfPresentation,
    RefNewspaperArticle
)


# ---------------------------------------------------------
#  TYPE 1 — WEBSITE
# ---------------------------------------------------------
def initial_refs_web_from_db(user):
    out = []

    qs = RefWebsite.objects.filter(user=user).order_by("sort_order", "ref_web_id")

    for r in qs:
        order = r.sort_order or r.ref_web_id  # fallback

        # detect language
        lang = "th"
        title = r.ref_web_title_th
        authors = r.ref_web_authors_th

        if r.ref_web_title_en:
            lang = "en"
            title = r.ref_web_title_en
            authors = r.ref_web_authors_en

        out.append({
            "ref_type": "1",
            "language": lang,
            "ref_count": order,
            "__order": order,

            "title": title,
            "authors": authors,
            "url": r.ref_url,
            "access_date": r.ref_date_access.isoformat() if r.ref_date_access else "",
        })

    return out


# ---------------------------------------------------------
#  TYPE 2 — BOOK
# ---------------------------------------------------------
def initial_books_from_db(user):
    out = []

    qs = RefBook.objects.filter(user=user).order_by("sort_order", "ref_book_id")

    for r in qs:
        order = r.sort_order or r.ref_book_id

        lang = "th"
        title = r.book_title_th
        authors = r.book_authors_th
        print_count = r.book_print_count_th
        city_print = r.book_city_print_th
        publisher = r.book_publisher_th
        y_print = r.book_y_print_th

        # ถ้ามีข้อมูลภาษาอังกฤษ ให้ใช้ภาษาอังกฤษแทน
        if r.book_title_en:
            lang = "en"
            title = r.book_title_en
            authors = r.book_authors_en
            print_count = r.book_print_count_en
            city_print = r.book_city_print_en
            publisher = r.book_publisher_en
            y_print = r.book_y_print_en

        out.append({
            "ref_type": "2",
            "language": lang,
            "ref_count": order,
            "__order": order,

            "title": title,
            "authors": authors,
            "print_count": print_count,
            "city_print": city_print,
            "publisher": publisher,
            "y_print": y_print,
        })

    return out


# ---------------------------------------------------------
#  TYPE 3 — ARTICLE IN BOOK
# ---------------------------------------------------------
def initial_refs_article_book_from_db(user):
    out = []

    qs = RefArticleBook.objects.filter(user=user).order_by("sort_order", "ref_artbook_id")

    for r in qs:
        order = r.sort_order or r.ref_artbook_id

        out.append({
            "ref_type": "3",
            "language": r.language,
            "ref_count": order,
            "__order": order,

            "article_author": r.article_author,
            "article_title": r.article_title,
            "editor": r.editor,
            "book_title": r.book_title,
            "city_print": r.city_print,
            "publisher": r.publisher,
            "y_print": r.y_print,
            "pages": r.pages,
        })

    return out


# ---------------------------------------------------------
#  TYPE 4 — MULTIMEDIA
# ---------------------------------------------------------
def initial_refs_multimedia_from_db(user):
    out = []

    qs = RefMultimedia.objects.filter(user=user).order_by("sort_order", "ref_media_id")

    for r in qs:
        order = r.sort_order or r.ref_media_id

        out.append({
            "ref_type": "4",
            "language": r.language,
            "ref_count": order,
            "__order": order,

            "author": r.author,
            "title": r.title,
            "format": r.format,
            "city_prod": r.city_prod,
            "publisher": r.publisher,
            "y_prod": r.y_prod,
        })

    return out


# ---------------------------------------------------------
#  TYPE 5 — JOURNAL ARTICLE
# ---------------------------------------------------------
def initial_refs_journal_article_from_db(user):
    out = []

    qs = RefJournalArticle.objects.filter(user=user).order_by("sort_order", "ref_journal_id")

    for r in qs:
        order = r.sort_order or r.ref_journal_id

        out.append({
            "ref_type": "5",
            "language": r.language,
            "ref_count": order,
            "__order": order,

            "author": r.author,
            "article_title": r.article_title,
            "journal_name": r.journal_name,
            "pub_date": r.pub_date,
            "volume_issue": r.volume_issue,
            "pages": r.pages,
        })

    return out


# ---------------------------------------------------------
#  TYPE 6 — DATABASE ARTICLE
# ---------------------------------------------------------
def initial_refs_db_article_from_db(user):
    out = []

    qs = RefDbArticle.objects.filter(user=user).order_by("sort_order", "ref_db_id")

    for r in qs:
         # รองรับทั้ง date object (เก่า) และ string (ใหม่)
        def to_str_date(v):
            if hasattr(v, "strftime"):
                return v.strftime("%Y-%m-%d")     # แปลง date → string
            return v or ""                       # ถ้าเป็น string/varchar หรือ None

        out.append({
            "ref_type": "6",
            "language": r.language or "th",
            "author": r.author or "",
            "article_title": r.article_title or "",
            "journal_name": r.journal_name or "",
            "resource_type": r.resource_type or "",
            "db_update_date": to_str_date(r.db_update_date),
            "access_date": to_str_date(r.access_date),
            "url": r.url or "",
        })

    return out


# ---------------------------------------------------------
#  TYPE 7 — CONFERENCE PROCEEDINGS
# ---------------------------------------------------------
def initial_refs_conf_proceedings_from_db(user):
    out = []

    qs = RefConfProceedings.objects.filter(user=user).order_by("sort_order", "ref_confproc_id")

    for r in qs:
        order = r.sort_order or r.ref_confproc_id

        out.append({
            "ref_type": "7",
            "language": r.language,
            "ref_count": order,
            "__order": order,

            "editor": r.editor,
            "title": r.title,
            "conference_name": r.conference_name,
            "conference_date": r.conference_date,
            "conference_location": r.conference_location,
            "city_print": r.city_print,
            "publisher": r.publisher,
            "y_print": r.y_print,
        })

    return out


# ---------------------------------------------------------
#  TYPE 8 — CONFERENCE PRESENTATION
# ---------------------------------------------------------
def initial_refs_conf_presentation_from_db(user):
    out = []

    qs = RefConfPresentation.objects.filter(user=user).order_by("sort_order", "ref_confpres_id")

    for r in qs:
        order = r.sort_order or r.ref_confpres_id

        out.append({
            "ref_type": "8",
            "language": r.language,
            "ref_count": order,
            "__order": order,

            "presenter": r.presenter,
            "presentation_title": r.presentation_title,
            "editor": r.editor,
            "conference_name": r.conference_name,
            "conference_date": r.conference_date,
            "conference_location": r.conference_location,
            "city_print": r.city_print,
            "publisher": r.publisher,
            "y_print": r.y_print,
            "page": r.page,
        })

    return out


# ---------------------------------------------------------
#  TYPE 9 — NEWSPAPER ARTICLE
# ---------------------------------------------------------
def initial_refs_newspaper_article_from_db(user):
    out = []

    qs = RefNewspaperArticle.objects.filter(user=user).order_by("sort_order", "ref_news_id")

    for r in qs:
        order = r.sort_order or r.ref_news_id

        out.append({
            "ref_type": "9",
            "language": r.language,
            "ref_count": order,
            "__order": order,

            "author": r.author,
            "article_title": r.article_title,
            "newspaper_name": r.newspaper_name,
            "pub_date": r.pub_date.isoformat() if r.pub_date else "",
            "section": r.section,
            "page": r.page,
        })

    return out
