"""GA5-AA2-EV02: ejercicios SQL con sqlite3 y consultas parametrizadas."""

import sqlite3


conexion = sqlite3.connect("taller.db")
conexion.row_factory = sqlite3.Row
cursor = conexion.cursor()

cursor.execute(
    """
    CREATE TABLE IF NOT EXISTS estudiantes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT NOT NULL,
        edad INTEGER,
        promedio REAL
    )
    """
)
cursor.execute("DELETE FROM estudiantes")

# INSERT: los signos ? separan los datos del texto SQL.
cursor.execute("INSERT INTO estudiantes (nombre, edad, promedio) VALUES (?, ?, ?)", ("Marta", 21, 4.5))
cursor.executemany(
    "INSERT INTO estudiantes (nombre, edad, promedio) VALUES (?, ?, ?)",
    [("Luis", 19, 3.8), ("Sara", 24, 4.9), ("Juan", 22, 4.2)],
)
conexion.commit()

print("Todos:", [dict(fila) for fila in cursor.execute("SELECT * FROM estudiantes").fetchall()])
print("Mayores de 20:", [dict(fila) for fila in cursor.execute("SELECT * FROM estudiantes WHERE edad > ?", (20,)).fetchall()])
print("Mejores 3:", [dict(fila) for fila in cursor.execute("SELECT * FROM estudiantes ORDER BY promedio DESC LIMIT 3").fetchall()])

cursor.execute("UPDATE estudiantes SET promedio = ? WHERE id = ?", (4.0, 2))
print("Filas actualizadas:", cursor.rowcount)
cursor.execute("DELETE FROM estudiantes WHERE id = ?", (1,))
print("Filas eliminadas:", cursor.rowcount)
conexion.commit()

ataque = "' OR '1'='1"
# INSEGURO: nunca use f-strings con datos escritos por un usuario.
insegura = f"SELECT * FROM estudiantes WHERE nombre = '{ataque}'"
print("Consulta insegura devuelve:", len(cursor.execute(insegura).fetchall()), "filas")
# SEGURO: el parametro se trata como texto y no cambia la consulta.
segura = cursor.execute("SELECT * FROM estudiantes WHERE nombre = ?", (ataque,)).fetchall()
print("Consulta segura devuelve:", len(segura), "filas")

conexion.close()
