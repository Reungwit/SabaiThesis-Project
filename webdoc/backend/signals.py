import json
from django.db.models import Q
from django.db.models.signals import post_delete
from django.dispatch import receiver
from django.core.files.storage import default_storage
# นำเข้า Model บทที่ 2, 3, 4
from .models import DocChapter2, DocChapter3, DocChapter4 

def get_all_pic_paths_from_json(data_any):
    """ฟังก์ชันแกะโครงสร้าง JSON เพื่อหา pic_path ทั้งหมด"""
    paths = []
    if isinstance(data_any, str):
        try:
            data = json.loads(data_any)
        except: return []
    else:
        data = data_any

    if isinstance(data, dict):
        # เช็คในส่วน pictures
        for pinfo in data.get("pictures", []):
            path = pinfo.get("pic_path") or pinfo.get("path")
            if path: paths.append(path)
        # เช็คในส่วน items/subnodes (ลึกเข้าไปใน Tree)
        for key in ["items", "subnodes", "children"]:
            for item in data.get(key, []):
                paths.extend(get_all_pic_paths_from_json(item))
    elif isinstance(data, list):
        for item in data:
            paths.extend(get_all_pic_paths_from_json(item))
    return list(set(paths))

def is_file_still_referenced(file_path):
    """ตรวจสอบการใช้รูปซ้ำในทุกบท"""
    c2 = DocChapter2.objects.filter(Q(intro_body__icontains=file_path) | Q(sections_json__icontains=file_path)).exists()
    c3 = DocChapter3.objects.filter(Q(intro_body__icontains=file_path) | Q(sections_json__icontains=file_path) | Q(tb_sections_json__icontains=file_path)).exists()
    c4 = DocChapter4.objects.filter(Q(intro_body__icontains=file_path) | Q(sections_json__icontains=file_path) | Q(tb_sections_json__icontains=file_path)).exists()
    return c2 or c3 or c4

@receiver(post_delete, sender=DocChapter2)
@receiver(post_delete, sender=DocChapter3)
@receiver(post_delete, sender=DocChapter4)
def delete_orphaned_images_from_gcs(sender, instance, **kwargs):
    # 🔹 DEBUG 1: เช็คว่า Signal ทำงานหรือไม่
    print(f"\n[DEBUG] --- Signal Triggered for {sender.__name__} (ID: {instance.pk}) ---")

    fields_to_check = ['intro_body', 'sections_json', 'tb_sections_json']
    all_paths = []
    
    for field_name in fields_to_check:
        raw_data = getattr(instance, field_name, None)
        if raw_data:
            # 🔹 DEBUG 2: เช็คว่าดึงข้อมูลจากฟิลด์ได้ไหม
            paths = get_all_pic_paths_from_json(raw_data)
            print(f"[DEBUG] Checking field '{field_name}': Found {len(paths)} path(s)")
            all_paths.extend(paths)
    
    all_paths = list(set(all_paths))
    print(f"[DEBUG] Total unique paths to check: {all_paths}")

    for path in all_paths:
        # 🔹 DEBUG 3: เช็คว่ายังมีคนใช้รูปนี้อยู่ไหม
        still_used = is_file_still_referenced(path)
        print(f"[DEBUG] Path: {path} | Still referenced elsewhere? {still_used}")

        if not still_used:
            # 🔹 DEBUG 4: เช็คไฟล์บน GCS ก่อนลบ
            if default_storage.exists(path):
                print(f"[DEBUG] File exists on GCS. Attempting to delete...")
                try:
                    default_storage.delete(path)
                    print(f"[DEBUG] SUCCESS: File '{path}' deleted from GCS.")
                except Exception as e:
                    print(f"[DEBUG] ERROR: Failed to delete file: {e}")
            else:
                print(f"[DEBUG] WARNING: File '{path}' NOT FOUND on GCS (Maybe path is wrong?)")
    
    print(f"[DEBUG] --- Signal Finished ---\n")