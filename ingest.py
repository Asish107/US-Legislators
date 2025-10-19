import csv
import psycopg2
from datetime import datetime

# PostgreSQL connection
conn = psycopg2.connect(
    dbname="legislators_db",
    user="asish",
    password="", 
    host="localhost",
    port=5432
)


cur = conn.cursor()
csv_file = "data/legislators-current.csv"
with open(csv_file, newline='', encoding='utf-8') as f:
    reader = csv.DictReader(f)
    # for i, row in enumerate(reader):
    #     if i >= 10:
    #         break
    #     print(row)
    for row in reader:
        govtrack_id = int(row['govtrack_id'])
        first_name = row['first_name']
        last_name = row['last_name']
        birthday = row['birthday'] or None
        if birthday:
            birthday = datetime.strptime(birthday, '%Y-%m-%d').date()
        gender = row['gender'] or None
        type_ = row['type'] or None
        state = row['state'] or None
        district = row['district']
        district = int(district) if district else None
        party = row['party'] or None
        url = row['url'] or None
        cur.execute("""
            INSERT INTO legislators (
                govtrack_id, first_name, last_name, birthday, gender, type, state, district, party, url
            ) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
            ON CONFLICT (govtrack_id) DO NOTHING
        """, (govtrack_id, first_name, last_name, birthday, gender, type_, state, district, party, url))
conn.commit()
cur.close()
conn.close()
print("Data ingestion complete!")
