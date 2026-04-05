import logging
from django.core.exceptions import ValidationError
from email_validator import validate_email, EmailNotValidError

logger = logging.getLogger(__name__)

def validate_email_strict(value):
    """
    ตรวจสอบความถูกต้องของอีเมลแบบเข้มงวด (Strict Validation)
    รวมถึงการเช็ค Syntax และ MX Records (Domain Deliverability)
    """
    logger.debug(f"[VALIDATOR] Start: validate_email_strict for {value}")
    try:
        # check_deliverability=True: ตรวจสอบ MX records ของโดเมนอีเมล
        # จะบล็อกทันทีหากโดเมนไม่มีเซิร์ฟเวอร์รับอีเมลจริง
        valid = validate_email(value, check_deliverability=True)
        
        # คืนค่าอีเมลที่ถูก normalize (เช่น ตัวพิมพ์เล็ก)
        normalized_email = valid.normalized
        logger.info(f"[VALIDATOR] Success: {normalized_email} is valid and deliverable.")
        return normalized_email
        
    except EmailNotValidError as e:
        logger.warning(f"[VALIDATOR] Failed: {value} - Error: {str(e)}")
        # แสดงข้อความ Error เป็นภาษาไทยตามความเหมาะสม
        error_msg = str(e)
        if "The domain name" in error_msg and "does not exist" in error_msg:
            raise ValidationError("ไม่พบโดเมนนี้ในระบบอินเทอร์เน็ต (Domain not found)")
        elif "The email address is not valid" in error_msg:
            raise ValidationError("รูปแบบอีเมลไม่ถูกต้อง")
        else:
            raise ValidationError(f"อีเมลนี้ไม่สามารถใช้งานได้: {error_msg}")
    except Exception as e:
        logger.error(f"[VALIDATOR] System Error: {str(e)}")
        # ในกรณีระบบ DNS ล่มถาวร อาจจะปล่อยผ่านหรือบล็อกตามความเหมาะสม
        # แต่ในที่นี้เราเลือก "บล็อกเด็ดขาด" ตามคำสั่ง
        raise ValidationError("เกิดข้อผิดพลาดในการตรวจสอบความถูกต้องของอีเมล กรุณาลองใหม่อีกครั้ง")
