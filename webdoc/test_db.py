import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'webdoc.settings')
django.setup()

from backend.models import CustomUser, BackendCustomUser

print('-- CustomUser table mapping --')
print(f"Table name: {CustomUser._meta.db_table}")
print(f"Count: {CustomUser.objects.count()}")

try:
    print('-- BackendCustomUser table mapping --')
    print(f"Table name: {BackendCustomUser._meta.db_table}")
    print(f"Count: {BackendCustomUser.objects.count()}")
except Exception as e:
    print("Error querying BackendCustomUser:", e)

from django.db import connection
cursor = connection.cursor()
cursor.execute("SHOW TABLES")
tables = cursor.fetchall()
print("-- All Tables --")
for t in tables:
    if 'user' in t[0] or 'custom' in t[0]:
        print(t[0])

        38 41 42 46 47 48