import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'django_backoffice.settings')
django.setup()

from django.db import connection

with connection.cursor() as cursor:
    cursor.execute("SELECT TOP 1 * FROM dim_client")
    columns = [col[0] for col in cursor.description]
    print(f"COLUMNS: {columns}")
    
    row = cursor.fetchone()
    print(f"SAMPLE DATA: {row}")
