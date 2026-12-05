import mysql.connector

conexion = mysql.connector.connect(
    host="localhost",
    user="eco_backend",
    password="Clave_de_seguridad",
    database="eco_circulo_db"
)

cursor = conexion.cursor()
cursor.execute("SHOW TABLES")
tablas = cursor.fetchall()

print("Tablas encontradas:")
for tabla in tablas:
    print(tabla[0])

cursor.close()
conexion.close()
