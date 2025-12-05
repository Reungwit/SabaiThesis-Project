from django.contrib.auth.models import AbstractUser
from django.db import models
from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import csrf_exempt
from django.db.models import JSONField
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.conf import settings
from django.contrib.auth.models import User
from django.db import models
from django.contrib.auth.models import AbstractUser

class CustomUser(AbstractUser):
    user_id = models.AutoField(primary_key=True)
    email = models.EmailField(unique=True)
    full_name = models.CharField(max_length=150)
    username = models.CharField(max_length=150,unique=False)
    USERNAME_FIELD = 'email'  
    REQUIRED_FIELDS = ['username', 'full_name']

    def __str__(self):
        return self.email


class BackendCustomUser(models.Model):
    user_id = models.AutoField(primary_key=True)

    class Meta:
        managed = False
        db_table = 'backend_customuser'


class DocIntroduction(models.Model):
    doc_id = models.AutoField(primary_key=True)
    user = models.ForeignKey(                   # <-- เปลี่ยนตรงนี้
        settings.AUTH_USER_MODEL,               # ใช้ auth user เดียวกับระบบ
        on_delete=models.DO_NOTHING,
        db_column='user_id',
        related_name='doc_introductions',)

    # ชื่อโครงงาน
    name_pro_th = models.CharField(max_length=255, blank=True, null=True)
    name_pro_en = models.CharField(max_length=255, blank=True, null=True)

    # ผู้จัดทำ (JSON: {"th": [...], "en": [...]})
    student_name = models.JSONField(blank=True, null=True)

    # ปีการศึกษา
    school_y_BE = models.IntegerField(blank=True, null=True)
    school_y_AD = models.IntegerField(blank=True, null=True)

    # กรรมการ
    comm_dean    = models.CharField(max_length=255, blank=True, null=True)
    comm_prathan = models.CharField(max_length=255, blank=True, null=True)
    comm_first   = models.CharField(max_length=255, blank=True, null=True)
    comm_sec     = models.CharField(max_length=255, blank=True, null=True)

    # อาจารย์ที่ปรึกษา
    advisor_th   = models.CharField(max_length=200, blank=True, null=True)
    advisor_en   = models.CharField(max_length=200, blank=True, null=True)

    # อาจารย์ที่ปรึกษาร่วม (ใน DB เก็บ JSON → ถ้าอยากให้เป็น string ธรรมดา ค่อยเปลี่ยนสคีมา)
    coadvisor_th = models.JSONField(blank=True, null=True)
    coadvisor_en = models.JSONField(blank=True, null=True)

    # ภาควิชา
    dep_th = models.CharField(max_length=255, blank=True, null=True)
    dep_en = models.CharField(max_length=255, blank=True, null=True)

    # timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        managed = False
        db_table = 'doc_introduction'

class SpProject(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        db_column='user_id',
        to_field='user_id'
    )
    name_pro_th = models.CharField(max_length=255)
    name_pro_en = models.CharField(max_length=255)
    case_stu = models.CharField(max_length=100)
    term = models.CharField(max_length=50)
    school_y = models.CharField(max_length=10)
    adviser = models.CharField(max_length=255)
    co_advisor = models.CharField(max_length=255, blank=True, null=True)
    strategic = models.TextField()
    plan = models.TextField()
    key_result = models.TextField()
    bg_and_sig_para1 = models.TextField(default='')
    bg_and_sig_para2 = models.TextField(default='')
    bg_and_sig_para3 = models.TextField(default='')
    purpose_1 = models.CharField(max_length=255, default='')
    purpose_2 = models.CharField(max_length=255, default='')
    purpose_3 = models.CharField(max_length=255, default='')

    class Meta:
        db_table = 'sp_project'

class SpProjectAuthor(models.Model):
    id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=100)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        db_column='userid',
        to_field='user_id',
        related_name='sp_project_authors'
    )
    
    # ✅ FK ไป sp_project.id
    project = models.ForeignKey(
        'SpProject',
        on_delete=models.CASCADE,
        db_column='sp_id',         # ใช้ชื่อคอลัมน์จริงใน DB
        to_field='id'              # FK ชี้ไปยัง SpProject.id
    )

    class Meta:
        db_table = 'sp_project_author'
        managed = False  # เนื่องจากคุณสร้างตารางเองใน MySQL
# ตั้งตามชื่อตาราง แต่ต้องขึ้นต้นด้วยพิมพ์ใหญ่
class DocCover(models.Model):
    cover_id = models.AutoField(primary_key=True)
    project_name_th = models.CharField(max_length=500, null=True)
    project_name_en = models.CharField(max_length=500, null=True)
    author1_name_th = models.CharField(max_length=255, null=True)
    author2_name_th = models.CharField(max_length=255, null=True)
    author1_name_en = models.CharField(max_length=255, null=True)
    author2_name_en = models.CharField(max_length=255, null=True)
    academic_year = models.CharField(max_length=10, null=True)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        db_column='user_id',
        to_field='user_id'
    )

    class Meta:
        db_table = 'doc_cover'
        managed = False  # เพราะคุณสร้างตารางเองใน phpMyAdmin



# บทคัดย่อและกิตติกรรมประกาศ

class DocAbstract(models.Model):
    
    doc_id = models.AutoField(primary_key=True) 
    # One-to-one relationship กับ User model
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        db_column='user_id',
        to_field='user_id'
    )
    total_pages = models.IntegerField()
    keyword_th = models.CharField(max_length=200)
    keyword_en = models.CharField(max_length=200)
    
    # ใช้ JSONField ของ Django สำหรับเก็บข้อมูล JSON โดยตรง
    abstract_th_json = models.JSONField(default=list)
    abstract_en_json = models.JSONField(null=True, blank=True, default=list)
    acknow_json = models.JSONField(
        verbose_name="", 
        null=True, 
        blank=True, 
        default=list
    )

    class Meta:
        db_table = 'doc_abstract' # กำหนดชื่อตารางในฐานข้อมูล

    def __str__(self):
        return f"Abstract for {self.user.username}"
    
# โมเดลใบรับรองปริญญานิพนธ์ (อิงตาราง certificate เดิม)
class Certificate(models.Model):
    # คีย์หลักอัตโนมัติ (ตามตาราง)
    id = models.AutoField(primary_key=True)  # คอลัมน์ id

    # FK ไปยัง backend_customuser.user_id
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,         # อิง CustomUser
        on_delete=models.CASCADE,         # ลบผู้ใช้ -> ลบใบรับรองตาม
        db_column='user_id',              # คอลัมน์ในตาราง certificate
        to_field='user_id',               # อิงฟิลด์ user_id ของ CustomUser
        related_name='certificates',      # ชื่อ reverse relation
    )

    # ข้อมูลหลัก
    topic = models.CharField(max_length=255)                         # เรื่อง (หัวข้อเล่ม)
    dean = models.CharField(max_length=255)                          # คณบดี
    author1 = models.CharField(max_length=255)                       # ผู้จัดทำคนที่ 1
    author2 = models.CharField(max_length=255, null=True, blank=True) # ผู้จัดทำคนที่ 2 (ไม่บังคับ)

    # คณะกรรมการสอบ
    chairman = models.CharField(max_length=255)                       # ประธานกรรมการ
    committee1 = models.CharField(max_length=255)                     # กรรมการคนที่ 1
    committee2 = models.CharField(max_length=255, null=True, blank=True)  # กรรมการคนที่ 2 (ไม่บังคับ)

    # เวลา (ในตารางตั้ง default อยู่แล้ว ให้ Django ไม่ไปแตะ)
    created_at = models.DateTimeField(null=True, blank=True)
    updated_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'certificate'   # ชื่อตารางจริง
        managed = False            # ตารางมีอยู่แล้ว ไม่ให้ Django migrate

    def __str__(self):
        return f'Certificate({self.user_id} : {self.topic})'

        
# 

class DocChapter1(models.Model):
    doc_id = models.AutoField(primary_key=True)
    user = models.ForeignKey(
        CustomUser,
        on_delete=models.DO_NOTHING,
        db_column='user_id',
        to_field='user_id',
        db_constraint=False
    )
    intro_body = models.TextField(null=True, blank=True)
    sections_json = models.JSONField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=False, null=True)
    updated_at = models.DateTimeField(auto_now_add=False, null=True)

    class Meta:
        managed = False
        db_table = 'doc_chapter_1'

#     Chapter 5 
class Chapter5(models.Model):
    """
    แมปตารางที่มีอยู่แล้ว (managed=False) ตาม DDL:
    """
    doc_id = models.BigAutoField(primary_key=True)
    # อ้างตารางผู้ใช้ที่ระบบ auth ใช้อยู่จริง ผ่าน AUTH_USER_MODEL
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        db_column='user_id',
        related_name='fk_user_ct5',
    )
    intro_th = models.TextField(null=True, blank=True)
    sections_json = models.JSONField(default=list)  # เก็บ list[{title, body, mains:[{text, subs[]}], section_order, main_order}]
    created_at = models.DateTimeField(auto_now_add=False, null=True, blank=True)   # ใช้ค่าจาก DB
    updated_at = models.DateTimeField(auto_now=True)                                # สำหรับ Django ให้ sync เวลาใน obj

    class Meta:
        managed = False              # สำคัญ: ไม่ให้ Django สร้าง/แก้ตาราง
        db_table = 'chapter5'

    def __str__(self):
        return f'Chapter5(doc_id={self.doc_id}, user_id={self.user_id})'




class DocChapter2(models.Model):
    doc_id = models.AutoField(primary_key=True)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        db_column="user_id",
        on_delete=models.RESTRICT,
        related_name="chapter2_docs",
    )
    # คอลัมน์ JSON ตามสกีมาที่คุณตั้ง
    intro_body = models.JSONField(blank=True, null=True)
    sections_json = models.JSONField(blank=True, null=True)

    chap_id = models.IntegerField(default=2, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "doc_chapter_2"   # <<< ชื่อตารางจริงใน MySQL ของคุณ
        managed = False              # อย่าให้ Django migrate/สร้างตารางนี้


# ----------------------------
# บทที่ 3: อิงตารางที่มีอยู่แล้วใน MySQL
# ----------------------------
class DocChapter3(models.Model):
    doc_id = models.AutoField(primary_key=True)  # PK: AUTO_INCREMENT
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        db_column="user_id",
        on_delete=models.RESTRICT,
        related_name="chapter3_docs",
    )
    intro_body = models.JSONField(blank=True, null=True)
    sections_json = models.JSONField(blank=True, null=True)       # เนื้อหา+รูปภาพ (โครงเดียวกับบท 2)
    tb_sections_json = models.JSONField(blank=True, null=True)    # ตารางของแต่ละหัวข้อ
    chap_id = models.IntegerField(blank=True, null=True, db_column="chap_id")
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        managed = False                 # ใช้ตารางเดิม (สร้างใน phpMyAdmin)
        db_table = "doc_chapter_3"
        unique_together = (('user',),)  # ให้ update_or_create(user=...) ชี้ตัวเดียว

class DocChapter4(models.Model):
    # ใช้โครงเดิมของ DocChapter3 เลย
    doc_id = models.AutoField(primary_key=True)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        db_column='user_id',
        on_delete=models.CASCADE,
    )
    intro_body = models.JSONField(null=True, blank=True)
    sections_json = models.JSONField(null=True, blank=True)
    tb_sections_json = models.JSONField(null=True, blank=True)
    chap_id = models.IntegerField(null=True, blank=True)
    updated_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'doc_chapter_4'
        
class DocResearch(models.Model): #ประวิติผู้วิจัย
    doc_id = models.AutoField(primary_key=True, db_column='doc_id')
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        db_column='user_id',
        on_delete=models.DO_NOTHING,
    )
    info_research = models.JSONField(db_column='info_research')

    class Meta:
        managed = False                  
        db_table = 'doc_researcher'        


class DocContents(models.Model):
    doc_id = models.AutoField(primary_key=True)
    user = models.ForeignKey(
        CustomUser,
        db_column='user_id',
        on_delete=models.DO_NOTHING
    )
    page_index_json = models.JSONField(null=True, blank=True)
    updated_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'doc_contents'

        
class RefWebsite(models.Model):
    ref_web_id = models.AutoField(primary_key=True)
    ref_no = models.CharField(max_length=10)  # ลำดับ (1,2,3,...) ที่เคยใช้เดิม

    # ผู้แต่ง (เก็บเป็น list[str]) แยกไทย/อังกฤษ
    ref_web_authors_th = models.JSONField()
    ref_web_authors_en = models.JSONField()

    # ชื่อเรื่องหน้าเว็บ แยกไทย/อังกฤษ
    ref_web_title_th = models.CharField(max_length=255)
    ref_web_title_en = models.CharField(max_length=255)

    # URL และวันที่เข้าถึง
    ref_url = models.CharField(max_length=255)
    ref_date_access = models.DateField(blank=True, null=True)

    # ใช้เก็บ "ลำดับจริงของรายการ" ในบรรณานุกรม (1, 2, 3, ...)
    sort_order = models.IntegerField(
        blank=True,
        null=True,
        help_text="ลำดับจริงของรายการอ้างอิง (1,2,3,)"
    )

    user = models.ForeignKey(
        BackendCustomUser,
        db_column='user_id',
        to_field='user_id',
        on_delete=models.CASCADE,
        related_name='ref_websites'
    )

    class Meta:
        managed = False
        db_table = 'doc_ref_web'


# -----------------------------
#     REF TYPE 2 — BOOK
# -----------------------------
class RefBook(models.Model):
    ref_book_id = models.AutoField(primary_key=True)

    # ผู้แต่งหนังสือ
    book_authors_en = models.JSONField(blank=True, null=True)
    book_authors_th = models.JSONField(default=list, blank=True)

    # ชื่อหนังสือ
    book_title_en = models.CharField(max_length=255, blank=True, null=True)
    book_title_th = models.CharField(max_length=255, default='', blank=True)

    # ครั้งที่พิมพ์
    book_print_count_en = models.IntegerField(blank=True, null=True)
    book_print_count_th = models.IntegerField(default=0, blank=True)

    # เมืองที่พิมพ์
    book_city_print_en = models.CharField(max_length=255, blank=True, null=True)
    book_city_print_th = models.CharField(max_length=255, default='', blank=True)

    # สำนักพิมพ์
    book_publisher_en = models.CharField(max_length=255, blank=True, null=True)
    book_publisher_th = models.CharField(max_length=255, default='', blank=True)

    # ปีที่พิมพ์
    book_y_print_en = models.IntegerField(blank=True, null=True)
    book_y_print_th = models.IntegerField(default=0, blank=True)

    # ลำดับจริงของรายการหนังสือ
    sort_order = models.IntegerField(
        blank=True,
        null=True,
        help_text="ลำดับจริงของรายการหนังสือ (1,2,3,)"
    )

    user = models.ForeignKey(
        BackendCustomUser,
        db_column='user_id',
        to_field='user_id',
        on_delete=models.CASCADE,
        related_name='ref_books'
    )

    class Meta:
        managed = False
        db_table = 'doc_ref_book'


# -----------------------------
#   REF TYPE 3 — ARTICLE IN BOOK
# -----------------------------
class RefArticleBook(models.Model):
    ref_artbook_id = models.AutoField(primary_key=True)
    language = models.CharField(max_length=2)  # th / en

    article_author = models.CharField(max_length=255, blank=True, null=True)
    article_title = models.CharField(max_length=255, blank=True, null=True)
    editor = models.CharField(max_length=255, blank=True, null=True)
    book_title = models.CharField(max_length=255, blank=True, null=True)
    city_print = models.CharField(max_length=255, blank=True, null=True)
    publisher = models.CharField(max_length=255, blank=True, null=True)
    y_print = models.IntegerField(blank=True, null=True)
    pages = models.CharField(max_length=50, blank=True, null=True)

    # ลำดับจริงของ Article in Book
    sort_order = models.IntegerField(
        blank=True,
        null=True,
        help_text="ลำดับจริงของ Article in Book"
    )

    user = models.ForeignKey(
        BackendCustomUser,
        db_column='user_id',
        to_field='user_id',
        on_delete=models.CASCADE,
        related_name='ref_article_books'
    )

    class Meta:
        managed = False
        db_table = 'doc_ref_article_book'


# -----------------------------
#   REF TYPE 4 — MULTIMEDIA
# -----------------------------
class RefMultimedia(models.Model):
    ref_media_id = models.AutoField(primary_key=True)
    language = models.CharField(max_length=2)

    author = models.CharField(max_length=255, blank=True, null=True)
    title = models.CharField(max_length=255, blank=True, null=True)
    format = models.CharField(max_length=100, blank=True, null=True)
    city_prod = models.CharField(max_length=255, blank=True, null=True)
    publisher = models.CharField(max_length=255, blank=True, null=True)
    y_prod = models.IntegerField(blank=True, null=True)

    # ลำดับจริงของ Multimedia
    sort_order = models.IntegerField(
        blank=True,
        null=True,
        help_text="ลำดับจริงของ Multimedia"
    )

    user = models.ForeignKey(
        BackendCustomUser,
        db_column='user_id',
        to_field='user_id',
        on_delete=models.CASCADE,
        related_name='ref_multimedia'
    )

    class Meta:
        managed = False
        db_table = 'doc_ref_multimedia'


# -----------------------------
#   REF TYPE 5 — JOURNAL ARTICLE
# -----------------------------
class RefJournalArticle(models.Model):
    ref_journal_id = models.AutoField(primary_key=True)
    language = models.CharField(max_length=2)

    author = models.CharField(max_length=255, blank=True, null=True)
    article_title = models.CharField(max_length=255, blank=True, null=True)
    journal_name = models.CharField(max_length=255, blank=True, null=True)
    pub_date = models.CharField(max_length=50, blank=True, null=True)
    volume_issue = models.CharField(max_length=50, blank=True, null=True)
    pages = models.CharField(max_length=50, blank=True, null=True)

    # ลำดับจริงของ Journal Article
    sort_order = models.IntegerField(
        blank=True,
        null=True,
        help_text="ลำดับจริงของ Journal Article"
    )

    user = models.ForeignKey(
        BackendCustomUser,
        db_column='user_id',
        to_field='user_id',
        on_delete=models.CASCADE,
        related_name='ref_journal_articles'
    )

    class Meta:
        managed = False
        db_table = 'doc_ref_journal_article'


# -----------------------------
#   REF TYPE 6 — DATABASE ARTICLE
# -----------------------------
class RefDbArticle(models.Model):
    ref_db_id = models.AutoField(primary_key=True)
    language = models.CharField(max_length=2)

    author = models.CharField(max_length=255, blank=True, null=True)
    article_title = models.CharField(max_length=255, blank=True, null=True)
    journal_name = models.CharField(max_length=255, blank=True, null=True)
    resource_type = models.CharField(max_length=100, blank=True, null=True)
    db_update_date = models.CharField(max_length=20, blank=True, null=True)
    access_date = models.DateField(blank=True, null=True)
    url = models.CharField(max_length=255, blank=True, null=True)

    # ลำดับจริงของ Database Article
    sort_order = models.IntegerField(
        blank=True,
        null=True,
        help_text="ลำดับจริงของ Database Article"
    )

    user = models.ForeignKey(
        BackendCustomUser,
        db_column='user_id',
        to_field='user_id',
        on_delete=models.CASCADE,
        related_name='ref_db_articles'
    )

    class Meta:
        managed = False
        db_table = 'doc_ref_db_article'


# -----------------------------
#   REF TYPE 7 — CONFERENCE PROCEEDINGS
# -----------------------------
class RefConfProceedings(models.Model):
    ref_confproc_id = models.AutoField(primary_key=True)
    language = models.CharField(max_length=2)

    editor = models.CharField(max_length=255, blank=True, null=True)
    title = models.CharField(max_length=255, blank=True, null=True)
    conference_name = models.CharField(max_length=255, blank=True, null=True)
    conference_date = models.CharField(max_length=100, blank=True, null=True)
    conference_location = models.CharField(max_length=255, blank=True, null=True)
    city_print = models.CharField(max_length=255, blank=True, null=True)
    publisher = models.CharField(max_length=255, blank=True, null=True)
    y_print = models.IntegerField(blank=True, null=True)

    # ลำดับจริงของ Conference Proceedings
    sort_order = models.IntegerField(
        blank=True,
        null=True,
        help_text="ลำดับจริงของ Conference Proceedings"
    )

    user = models.ForeignKey(
        BackendCustomUser,
        db_column='user_id',
        to_field='user_id',
        on_delete=models.CASCADE,
        related_name='ref_conf_proceedings'
    )

    class Meta:
        managed = False
        db_table = 'doc_ref_conf_proceedings'


# -----------------------------
#   REF TYPE 8 — CONFERENCE PRESENTATION
# -----------------------------
class RefConfPresentation(models.Model):
    ref_confpres_id = models.AutoField(primary_key=True)
    language = models.CharField(max_length=2)

    presenter = models.CharField(max_length=255, blank=True, null=True)
    presentation_title = models.CharField(max_length=255, blank=True, null=True)
    editor = models.CharField(max_length=255, blank=True, null=True)
    conference_name = models.CharField(max_length=255, blank=True, null=True)
    conference_date = models.CharField(max_length=100, blank=True, null=True)
    conference_location = models.CharField(max_length=255, blank=True, null=True)
    city_print = models.CharField(max_length=255, blank=True, null=True)
    publisher = models.CharField(max_length=255, blank=True, null=True)
    y_print = models.IntegerField(blank=True, null=True)
    page = models.CharField(max_length=50, blank=True, null=True)

    # ลำดับจริงของ Conference Presentation
    sort_order = models.IntegerField(
        blank=True,
        null=True,
        help_text="ลำดับจริงของ Conference Presentation"
    )

    user = models.ForeignKey(
        BackendCustomUser,
        db_column='user_id',
        to_field='user_id',
        on_delete=models.CASCADE,
        related_name='ref_conf_presentations'
    )

    class Meta:
        managed = False
        db_table = 'doc_ref_conf_presentation'


# -----------------------------
#   REF TYPE 9 — NEWSPAPER ARTICLE
# -----------------------------
class RefNewspaperArticle(models.Model):
    ref_news_id = models.AutoField(primary_key=True)
    language = models.CharField(max_length=2)

    author = models.CharField(max_length=255, blank=True, null=True)
    article_title = models.CharField(max_length=255, blank=True, null=True)
    newspaper_name = models.CharField(max_length=255, blank=True, null=True)
    pub_date = models.DateField(blank=True, null=True)
    section = models.CharField(max_length=100, blank=True, null=True)
    page = models.CharField(max_length=50, blank=True, null=True)

    # ลำดับจริงของ Newspaper Article
    sort_order = models.IntegerField(
        blank=True,
        null=True,
        help_text="ลำดับจริงของ Newspaper Article"
    )

    user = models.ForeignKey(
        BackendCustomUser,
        db_column='user_id',
        to_field='user_id',
        on_delete=models.CASCADE,
        related_name='ref_newspaper_articles'
    )

    class Meta:
        managed = False
        db_table = 'doc_ref_newspaper_article'