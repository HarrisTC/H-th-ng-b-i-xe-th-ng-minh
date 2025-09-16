import mysql.connector
from datetime import datetime

db = mysql.connector.connect(user='root', password='08202002', host='localhost', database='card')

uid = "03 86 2C 30"  # Without surrounding quotes
mycursor = db.cursor()

# Use the formatted datetime string in the query
mycursor.execute("UPDATE card_infor SET Time_in = '0', In_use = 0 WHERE Uid = %s", (uid,))

db.commit()  # Commit the changes
db.close()
