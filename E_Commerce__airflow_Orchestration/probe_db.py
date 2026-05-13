import pymssql
conn = pymssql.connect(server='localhost', port=1433, user='sa3', password='sa@123', database='DWH_Artisanat')
cursor = conn.cursor()
cursor.execute("SELECT COLUMN_NAME FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_NAME = 'Dim_Date'")
for row in cursor:
    print(row[0])
conn.close()
