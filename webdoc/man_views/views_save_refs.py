# man_views/views_save_refs.py
# =========================================================
#  Save reference data (9 types) → MySQL
#  สร้างใหม่ทั้งหมดทุกครั้ง (delete old + insert new)
#  พร้อมบันทึก sort_order = ref_count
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
def save_websites_from_refs(user, refs):
    RefWebsite.objects.filter(user=user).delete()

    bulk = []
    for r in refs:
        if r.get("ref_type") != "1":
            continue

        order = int(r.get("ref_count") or 0)
        lang  = r.get("language", "th")

        authors = r.get("authors", [])
        title   = r.get("title", "")
        url     = r.get("url", "")
        access  = r.get("access_date") or None

        obj = RefWebsite(
            user=user,
            sort_order=order,
            ref_no=str(order),

            ref_web_authors_th=authors if lang == "th" else [],
            ref_web_authors_en=authors if lang == "en" else [],

            ref_web_title_th=title if lang == "th" else "",
            ref_web_title_en=title if lang == "en" else "",

            ref_url=url,
            ref_date_access=access
        )
        bulk.append(obj)

    if bulk:
        RefWebsite.objects.bulk_create(bulk)


# ---------------------------------------------------------
#  TYPE 2 — BOOK
# ---------------------------------------------------------
def save_books_from_refs(user, refs):
    RefBook.objects.filter(user=user).delete()

    bulk = []
    for r in refs:
        if r.get("ref_type") != "2":
            continue

        order = int(r.get("ref_count") or 0)
        lang  = r.get("language", "th")

        authors = r.get("authors", [])
        title   = r.get("title", "")
        print_count = r.get("print_count") or None
        city_print  = r.get("city_print", "")
        publisher   = r.get("publisher", "")
        y_print     = r.get("y_print") or None

        obj = RefBook(
            user=user,
            sort_order=order,

            book_authors_th=authors if lang == "th" else [],
            book_authors_en=authors if lang == "en" else [],

            book_title_th=title if lang == "th" else "",
            book_title_en=title if lang == "en" else "",

            book_print_count_th=print_count if lang == "th" else None,
            book_print_count_en=print_count if lang == "en" else None,

            book_city_print_th=city_print if lang == "th" else "",
            book_city_print_en=city_print if lang == "en" else "",

            book_publisher_th=publisher if lang == "th" else "",
            book_publisher_en=publisher if lang == "en" else "",

            book_y_print_th=y_print if lang == "th" else None,
            book_y_print_en=y_print if lang == "en" else None,
        )
        bulk.append(obj)

    if bulk:
        RefBook.objects.bulk_create(bulk)


# ---------------------------------------------------------
#  TYPE 3 — ARTICLE IN BOOK
# ---------------------------------------------------------
def save_article_books_from_refs(user, refs):
    RefArticleBook.objects.filter(user=user).delete()

    bulk = []
    for r in refs:
        if r.get("ref_type") != "3":
            continue

        order = int(r.get("ref_count") or 0)
        lang  = r.get("language", "th")

        obj = RefArticleBook(
            user=user,
            sort_order=order,
            language=lang,

            article_author=r.get("article_author", ""),
            article_title=r.get("article_title", ""),
            editor=r.get("editor", ""),
            book_title=r.get("book_title", ""),
            city_print=r.get("city_print", ""),
            publisher=r.get("publisher", ""),
            y_print=r.get("y_print") or None,
            pages=r.get("pages", ""),
        )
        bulk.append(obj)

    if bulk:
        RefArticleBook.objects.bulk_create(bulk)


# ---------------------------------------------------------
#  TYPE 4 — MULTIMEDIA
# ---------------------------------------------------------
def save_multimedia_from_refs(user, refs):
    RefMultimedia.objects.filter(user=user).delete()

    bulk = []
    for r in refs:
        if r.get("ref_type") != "4":
            continue

        order = int(r.get("ref_count") or 0)
        lang  = r.get("language", "th")

        obj = RefMultimedia(
            user=user,
            sort_order=order,
            language=lang,

            author=r.get("author", ""),
            title=r.get("title", ""),
            format=r.get("format", ""),
            city_prod=r.get("city_prod", ""),
            publisher=r.get("publisher", ""),
            y_prod=r.get("y_prod") or None,
        )
        bulk.append(obj)

    if bulk:
        RefMultimedia.objects.bulk_create(bulk)


# ---------------------------------------------------------
#  TYPE 5 — JOURNAL ARTICLE
# ---------------------------------------------------------
def save_journal_articles_from_refs(user, refs):
    RefJournalArticle.objects.filter(user=user).delete()

    bulk = []
    for r in refs:
        if r.get("ref_type") != "5":
            continue

        order = int(r.get("ref_count") or 0)

        obj = RefJournalArticle(
            user=user,
            sort_order=order,
            language=r.get("language", "th"),

            author=r.get("author", ""),
            article_title=r.get("article_title", ""),
            journal_name=r.get("journal_name", ""),
            pub_date=r.get("pub_date", ""),
            volume_issue=r.get("volume_issue", ""),
            pages=r.get("pages", ""),
        )
        bulk.append(obj)

    if bulk:
        RefJournalArticle.objects.bulk_create(bulk)


# ---------------------------------------------------------
#  TYPE 6 — DATABASE ARTICLE
# ---------------------------------------------------------
def save_db_articles_from_refs(user, refs):
    RefDbArticle.objects.filter(user=user).delete()

    bulk = []
    for r in refs:
        if r.get("ref_type") != "6":
            continue

        order = int(r.get("ref_count") or 0)

        obj = RefDbArticle(
            user=user,
            sort_order=order,
            language=r.get("language", "th"),

            author=r.get("author", ""),
            article_title=r.get("article_title", ""),
            journal_name=r.get("journal_name", ""),
            resource_type=r.get("resource_type", ""),
            db_update_date=r.get("db_update_date") or None,
            access_date=r.get("access_date") or None,
            url=r.get("url", ""),
        )
        bulk.append(obj)

    if bulk:
        RefDbArticle.objects.bulk_create(bulk)


# ---------------------------------------------------------
#  TYPE 7 — CONFERENCE PROCEEDINGS
# ---------------------------------------------------------
def save_conf_proceedings_from_refs(user, refs):
    RefConfProceedings.objects.filter(user=user).delete()

    bulk = []
    for r in refs:
        if r.get("ref_type") != "7":
            continue

        order = int(r.get("ref_count") or 0)

        obj = RefConfProceedings(
            user=user,
            sort_order=order,
            language=r.get("language", "th"),

            editor=r.get("editor", ""),
            title=r.get("title", ""),
            conference_name=r.get("conference_name", ""),
            conference_date=r.get("conference_date", ""),
            conference_location=r.get("conference_location", ""),
            city_print=r.get("city_print", ""),
            publisher=r.get("publisher", ""),
            y_print=r.get("y_print") or None,
        )
        bulk.append(obj)

    if bulk:
        RefConfProceedings.objects.bulk_create(bulk)


# ---------------------------------------------------------
#  TYPE 8 — CONFERENCE PRESENTATION
# ---------------------------------------------------------
def save_conf_presentations_from_refs(user, refs):
    RefConfPresentation.objects.filter(user=user).delete()

    bulk = []
    for r in refs:
        if r.get("ref_type") != "8":
            continue

        order = int(r.get("ref_count") or 0)

        obj = RefConfPresentation(
            user=user,
            sort_order=order,
            language=r.get("language", "th"),

            presenter=r.get("presenter", ""),
            presentation_title=r.get("presentation_title", ""),
            editor=r.get("editor", ""),
            conference_name=r.get("conference_name", ""),
            conference_date=r.get("conference_date", ""),
            conference_location=r.get("conference_location", ""),
            city_print=r.get("city_print", ""),
            publisher=r.get("publisher", ""),
            y_print=r.get("y_print") or None,
            page=r.get("page", ""),
        )
        bulk.append(obj)

    if bulk:
        RefConfPresentation.objects.bulk_create(bulk)


# ---------------------------------------------------------
#  TYPE 9 — NEWSPAPER ARTICLE
# ---------------------------------------------------------
def save_newspaper_articles_from_refs(user, refs):
    RefNewspaperArticle.objects.filter(user=user).delete()

    bulk = []
    for r in refs:
        if r.get("ref_type") != "9":
            continue

        order = int(r.get("ref_count") or 0)

        obj = RefNewspaperArticle(
            user=user,
            sort_order=order,
            language=r.get("language", "th"),

            author=r.get("author", ""),
            article_title=r.get("article_title", ""),
            newspaper_name=r.get("newspaper_name", ""),
            pub_date=r.get("pub_date") or None,
            section=r.get("section", ""),
            page=r.get("page", ""),
        )
        bulk.append(obj)

    if bulk:
        RefNewspaperArticle.objects.bulk_create(bulk)