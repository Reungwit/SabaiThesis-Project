import mysql.connector
from mysql.connector import Error

def connect():
    config = {
        'user': 'admin',      # ใส่ user ของคุณ
        'password': 'Cl\,H3@[8|mA-z9U',   # ใส่ password ที่คุณตั้ง (เอาให้ชัวร์)
        'host': '35.187.224.239', # ใส่ Public IP ของ Cloud SQL
        'database': 'doc_db', # ใส่ชื่อ Database ของคุณ
        'port': '3306'
    }

    print(f"กำลังทดสอบเชื่อมต่อกับ {config['host']}...")
    
    try:
        conn = mysql.connector.connect(**config)
        if conn.is_connected():
            print("✅ เย้! เชื่อมต่อสำเร็จ (Connection Successful)")
            print("แสดงว่า User/Password และ IP ถูกต้อง 100%")
            conn.close()
    except Error as e:
        print(f"❌ เชื่อมต่อไม่ได้: {e}")
        print("\nข้อแนะนำ:")
        if e.errno == 1045:
            print("- รหัสผ่านผิดแน่นอน (ลอง reset password ใน Cloud Console อีกรอบ)")
            print("- หรือชื่อ User ผิด")
        elif e.errno == 2003:
             print("- IP ผิด หรือ Firewall บล็อก (เช็ค Authorized Networks)")
        elif e.errno == 1049:
            print("- ชื่อ Database ผิด (ไม่มีฐานข้อมูลชื่อนี้)")

if __name__ == '__main__':
    connect()