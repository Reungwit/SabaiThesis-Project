import json
from django.db.models import Q
from django.db.models.signals import post_delete, pre_save
from django.dispatch import receiver
from django.core.files.storage import default_storage
# นำเข้า Model บทที่ 2, 3, 4 จาก models.py
from .models import DocChapter2, DocChapter3, DocChapter4 

def get_all_pic_paths_from_json(data_any):
    """ฟังก์ชันแกะโครงสร้าง JSON เพื่อหา pic_path ทั้งหมด (Recursive)"""
    paths = []
    if isinstance(data_any, str):
        try:
            data = json.loads(data_any)
        except: return []
    else:
        data = data_any

    if isinstance(data, dict):
        # ค้นหาในส่วน pictures
        for pinfo in data.get("pictures", []):
            path = pinfo.get("pic_path") or pinfo.get("path")
            if path: paths.append(path)
        # ค้นหาในส่วน items/subnodes ลึกลงไป
        for key in ["items", "subnodes", "children"]:
            for item in data.get(key, []):
                paths.extend(get_all_pic_paths_from_json(item))
    elif isinstance(data, list):
        for item in data:
            paths.extend(get_all_pic_paths_from_json(item))
    return list(set(paths))

def is_file_still_referenced(file_path, exclude_id=None, sender_model=None):
    """
    ตรวจสอบการใช้รูปซ้ำในทุกฟิลด์ JSON ของบทที่ 2, 3 และ 4 โดยไม่นับ Record ปัจจุบันที่กำลังเซฟ
    """
    # ฟังก์ชันช่วยเช็คทีละ Model
    def check_model(model, path, ex_id):
        qs = model.objects.filter(
            Q(intro_body__icontains=path) | 
            Q(sections_json__icontains=path) | 
            Q(getattr(model, 'tb_sections_json', 'intro_body') if hasattr(model, 'tb_sections_json') else Q(), icontains=path)
        )
        if ex_id and model == sender_model:
            qs = qs.exclude(pk=ex_id)
        return qs.exists()

    return (check_model(DocChapter2, file_path, exclude_id) or 
            check_model(DocChapter3, file_path, exclude_id) or 
            check_model(DocChapter4, file_path, exclude_id))

# --- 1. ลบรูปเมื่อแก้ไขเนื้อหา (Update Content) ---
@receiver(pre_save, sender=DocChapter2)
@receiver(pre_save, sender=DocChapter3)
@receiver(pre_save, sender=DocChapter4)
def cleanup_on_update(sender, instance, **kwargs):
    if not instance.pk: # ถ้าเป็นข้อมูลใหม่ (Create) ไม่ต้องทำอะไร
        return

    try:
        # ดึงข้อมูลเก่าจาก Database มาเปรียบเทียบ
        old_instance = sender.objects.get(pk=instance.pk)
    except sender.DoesNotExist:
        return

    # รวบรวม Path รูปภาพจากทั้งข้อมูลเก่าและใหม่
    fields = ['intro_body', 'sections_json', 'tb_sections_json']
    old_paths = []
    new_paths = []

    for f in fields:
        if hasattr(instance, f):
            old_paths.extend(get_all_pic_paths_from_json(getattr(old_instance, f)))
            new_paths.extend(get_all_pic_paths_from_json(getattr(instance, f)))

    # หาไฟล์ที่ "เคยมี" แต่ "ไม่มีแล้ว" ในข้อมูลใหม่
    deleted_paths = set(old_paths) - set(new_paths)

    for path in deleted_paths:
        # ตรวจสอบว่าบทอื่นยังใช้รูปนี้อยู่ไหม (ไม่นับตัวเองที่กำลังจะเซฟ)
        if not is_file_still_referenced(path, exclude_id=instance.pk, sender_model=sender):
            if default_storage.exists(path):
                print(f"[DEBUG PRE-SAVE] Deleting old file: {path}")
                default_storage.delete(path)

# --- 2. ลบรูปเมื่อลบทั้งแถวข้อมูล (Delete Row) ---
@receiver(post_delete, sender=DocChapter2)
@receiver(post_delete, sender=DocChapter3)
@receiver(post_delete, sender=DocChapter4)
def cleanup_on_delete(sender, instance, **kwargs):
    fields = ['intro_body', 'sections_json', 'tb_sections_json']
    all_paths = []
    
    for f in fields:
        if hasattr(instance, f):
            all_paths.extend(get_all_pic_paths_from_json(getattr(instance, f)))
    
    for path in set(all_paths):
        if not is_file_still_referenced(path):
            if default_storage.exists(path):
                print(f"[DEBUG POST-DELETE] Deleting file from cloud: {path}")
                default_storage.delete(path)