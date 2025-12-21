import json
from django.utils.dateparse import parse_date
from webdoc.backend.models import (
    RefWebsite, RefBook, RefArticleBook, RefMultimedia,
    RefJournalArticle, RefDbArticle, RefConfProceedings,
    RefConfPresentation, RefNewspaperArticle
)

# ===========================
# ฟังก์ชันใหม่: แปลง "" → None และ "123" → 123
# ===========================
def to_int(value):
    if value is None:
        return None
    if value == "":
        return None
    try:
        return int(value)
    except:
        return None


# -----------------------------------------
# TYPE 1 — Website
# -----------------------------------------
def save_websites_from_refs(user, refs):
    RefWebsite.objects.filter(user=user).delete()
    bulk = []
    for r in refs:
        if r.get("ref_type") != "1":
            continue

        lang = (r.get("language") or "th").lower()
        authors = r.get("authors") or []
        access_date = parse_date(r.get("access_date")) if r.get("access_date") else None

        if lang == "th":
            a_th, a_en = authors, []
            t_th, t_en = r.get("title") or "", ""
        else:
            a_th, a_en = [], authors
            t_th, t_en = "", r.get("title") or ""

        bulk.append(RefWebsite(
            user=user,
            ref_no=str(r.get("ref_count")),
            ref_web_authors_th=a_th,
            ref_web_authors_en=a_en,
            ref_web_title_th=t_th,
            ref_web_title_en=t_en,
            ref_url=r.get("url") or "",
            ref_date_access=access_date,
        ))

    if bulk:
        RefWebsite.objects.bulk_create(bulk)


# -----------------------------------------
# TYPE 2 — Book  ✔ แก้ print_count + y_print
# -----------------------------------------
def save_books_from_refs(user, refs):
    RefBook.objects.filter(user=user).delete()
    bulk = []
    for r in refs:
        if r.get("ref_type") != "2":
            continue
        
        lang = (r.get("language") or "th").lower()
        authors = r.get("authors") or []

        data = {}
        if lang == "th":
            data.update({
                "book_authors_th": authors,
                "book_title_th": r.get("title") or "",
                "book_print_count_th": to_int(r.get("print_count")),
                "book_city_print_th": r.get("city_print") or "",
                "book_publisher_th": r.get("publisher") or "",
                "book_y_print_th": to_int(r.get("y_print")),
            })
        else:
            data.update({
                "book_authors_en": authors,
                "book_title_en": r.get("title") or "",
                "book_print_count_en": to_int(r.get("print_count")),
                "book_city_print_en": r.get("city_print") or "",
                "book_publisher_en": r.get("publisher") or "",
                "book_y_print_en": to_int(r.get("y_print")),
            })

        bulk.append(RefBook(user=user, **data))

    if bulk:
        RefBook.objects.bulk_create(bulk)


# -----------------------------------------
# TYPE 3 — Article in Book  ✔ แก้ y_print
# -----------------------------------------
def save_article_books_from_refs(user, refs):
    RefArticleBook.objects.filter(user=user).delete()
    bulk = []
    for r in refs:
        if r.get("ref_type") != "3":
            continue

        bulk.append(RefArticleBook(
            user=user,
            language=r.get("language"),
            article_author=r.get("article_author"),
            article_title=r.get("article_title"),
            editor=r.get("editor"),
            book_title=r.get("book_title"),
            city_print=r.get("city_print"),
            publisher=r.get("publisher"),
            y_print=to_int(r.get("y_print")),
            pages=r.get("pages"),
        ))
    if bulk:
        RefArticleBook.objects.bulk_create(bulk)


# -----------------------------------------
# TYPE 4 — Multimedia  ✔ แก้ y_prod
# -----------------------------------------
def save_multimedia_from_refs(user, refs):
    RefMultimedia.objects.filter(user=user).delete()
    bulk = []
    for r in refs:
        if r.get("ref_type") != "4":
            continue

        bulk.append(RefMultimedia(
            user=user,
            language=r.get("language"),
            author=r.get("author"),
            title=r.get("title"),
            format=r.get("format"),
            city_prod=r.get("city_prod"),
            publisher=r.get("publisher"),
            y_prod=to_int(r.get("y_prod")),
        ))
    if bulk:
        RefMultimedia.objects.bulk_create(bulk)


# -----------------------------------------
# TYPE 5 — Journal Article
# -----------------------------------------
def save_journal_articles_from_refs(user, refs):
    RefJournalArticle.objects.filter(user=user).delete()
    bulk = []
    for r in refs:
        if r.get("ref_type") != "5":
            continue

        bulk.append(RefJournalArticle(
            user=user,
            language=r.get("language"),
            author=r.get("author"),
            article_title=r.get("article_title"),
            journal_name=r.get("journal_name"),
            pub_date=r.get("pub_date"),
            volume_issue=r.get("volume_issue"),
            pages=r.get("pages"),
        ))
    if bulk:
        RefJournalArticle.objects.bulk_create(bulk)


# -----------------------------------------
# TYPE 6 — DB Article
# -----------------------------------------
def save_db_articles_from_refs(user, refs):
    RefDbArticle.objects.filter(user=user).delete()
    bulk = []
    for r in refs:
        if r.get("ref_type") != "6":
            continue

        access_date = parse_date(r.get("access_date")) if r.get("access_date") else None

        bulk.append(RefDbArticle(
            user=user,
            language=r.get("language"),
            author=r.get("author"),
            article_title=r.get("article_title"),
            journal_name=r.get("journal_name"),
            resource_type=r.get("resource_type"),
            db_update_date=r.get("db_update_date"),
            access_date=access_date,
            url=r.get("url"),
        ))
    if bulk:
        RefDbArticle.objects.bulk_create(bulk)


# -----------------------------------------
# TYPE 7 — Conf Proceedings  ✔ แก้ y_print
# -----------------------------------------
def save_conf_proceedings_from_refs(user, refs):
    RefConfProceedings.objects.filter(user=user).delete()
    bulk = []
    for r in refs:
        if r.get("ref_type") != "7":
            continue

        bulk.append(RefConfProceedings(
            user=user,
            language=r.get("language"),
            editor=r.get("editor"),
            title=r.get("title"),
            conference_name=r.get("conference_name"),
            conference_date=r.get("conference_date"),
            conference_location=r.get("conference_location"),
            city_print=r.get("city_print"),
            publisher=r.get("publisher"),
            y_print=to_int(r.get("y_print")),
        ))
    if bulk:
        RefConfProceedings.objects.bulk_create(bulk)


# -----------------------------------------
# TYPE 8 — Conf Presentation  ✔ แก้ y_print
# -----------------------------------------
def save_conf_presentations_from_refs(user, refs):
    RefConfPresentation.objects.filter(user=user).delete()
    bulk = []
    for r in refs:
        if r.get("ref_type") != "8":
            continue

        bulk.append(RefConfPresentation(
            user=user,
            language=r.get("language"),
            presenter=r.get("presenter"),
            presentation_title=r.get("presentation_title"),
            editor=r.get("editor"),
            conference_name=r.get("conference_name"),
            conference_date=r.get("conference_date"),
            conference_location=r.get("conference_location"),
            city_print=r.get("city_print"),
            publisher=r.get("publisher"),
            y_print=to_int(r.get("y_print")),
            page=r.get("page"),
        ))
    if bulk:
        RefConfPresentation.objects.bulk_create(bulk)


# -----------------------------------------
# TYPE 9 — Newspaper Article
# -----------------------------------------
def save_newspaper_articles_from_refs(user, refs):
    RefNewspaperArticle.objects.filter(user=user).delete()
    bulk = []
    for r in refs:
        if r.get("ref_type") != "9":
            continue

        pub_date = parse_date(r.get("pub_date")) if r.get("pub_date") else None

        bulk.append(RefNewspaperArticle(
            user=user,
            language=r.get("language"),
            author=r.get("author"),
            article_title=r.get("article_title"),
            newspaper_name=r.get("newspaper_name"),
            pub_date=pub_date,
            section=r.get("section"),
            page=r.get("page"),
        ))
    if bulk:
        RefNewspaperArticle.objects.bulk_create(bulk)