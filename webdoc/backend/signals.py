import json
from django.db.models.signals import post_delete
from django.dispatch import receiver
from django.core.files.storage import default_storage
# นำเข้า Model ทั้ง 3 บทของคุณ
from .models import DocChapter2, DocChapter3, DocChapter4 

def get_all_pic_paths_from_json(data_any):
    """
    ฟังก์ชันช่วยดึง pic_path ทั้งหมดออกมาจากโครงสร้าง JSON ของบทเรียน
    """
    paths = []
    # แปลงจาก string เป็น dict หากจำเป็น
    def get_all_pic_paths_from_json(data_any):
        if isinstance(data_any, str):
            try:
                data = json.loads(data_any) # แปลง string เป็น dict ก่อน
            except:
                return []
        else:
            data = data_any
    
    if isinstance(data, dict):
        # ค้นหาในส่วน pictures ที่คุณใช้ในทุกบท
        for pinfo in data.get("pictures", []):
            path = pinfo.get("pic_path") or pinfo.get("path")
            if path: paths.append(path)
            
        # ค้นหาลึกลงไปใน items/children (walk_item_tree structure)
        for item in data.get("items", []):
            paths.extend(get_all_pic_paths_from_json(item))
            
    return list(set(paths)) # คืนค่าเป็น List ของ path ที่ไม่ซ้ำ

def is_file_still_referenced(file_path):
    """
    ตรวจสอบว่าไฟล์นี้ยังถูกอ้างอิงอยู่ใน JSON ของบทอื่นๆ หรือไม่
    """
    # ใช้ __icontains เพื่อค้นหา string ภายในก้อน JSON ใน MySQL
    check_ch2 = DocChapter2.objects.filter(content_json__icontains=file_path).exists()
    check_ch3 = DocChapter3.objects.filter(content_json__icontains=file_path).exists()
    check_ch4 = DocChapter4.objects.filter(content_json__icontains=file_path).exists()
    
    return check_ch2 or check_ch3 or check_ch4

@receiver(post_delete, sender=DocChapter2)
@receiver(post_delete, sender=DocChapter3)
@receiver(post_delete, sender=DocChapter4)
def delete_orphaned_images_from_gcs(sender, instance, **kwargs):
    """
    Signal ทำงานหลังจากลบข้อมูลใน Database เพื่อตรวจสอบและลบไฟล์จริงใน GCS
    """
    # 1. ดึงฟิลด์ JSON ที่คุณเก็บข้อมูล (สมมติว่าชื่อ content_json)
    raw_data = getattr(instance, 'sections_json', None)
    if not raw_data:
        return

    # 2. หา pic_path ทั้งหมดที่อยู่ใน Object ที่กำลังจะถูกลบ
    pic_paths = get_all_pic_paths_from_json(raw_data)

    # 3. วนลูปเช็คทีละไฟล์
    for path in pic_paths:
        # เช็คว่าหลังจากลบตัวนี้ไปแล้ว ยังมีคนอื่นใช้ path นี้อยู่อีกไหม
        if not is_file_still_referenced(path):
            try:
                if default_storage.exists(path):
                    default_storage.delete(path)
                    print(f"Successfully deleted orphaned file from Cloud: {path}")
            except Exception as e:
                print(f"Error deleting {path} from GCS: {e}")