from flask import Flask, render_template, request, redirect, url_for
import pymysql
import os
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'static/fotos'
app.secret_key = 'adopta123'

def get_db():
    return pymysql.connect(
        host='localhost',
        user='root',
        password='',
        database='adopta_caribe',
        cursorclass=pymysql.cursors.DictCursor
    )

@app.route('/')
def inicio():
    return render_template('index.html')

@app.route('/mascotas')
def listar_mascotas():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM mascotas")
    mascotas = cur.fetchall()
    conn.close()
    return render_template('mascotas.html', mascotas=mascotas)

@app.route('/mascotas/nueva', methods=['GET', 'POST'])
def agregar_mascota():
    if request.method == 'POST':
        nombre = request.form['nombre']
        tipo = request.form['tipo']
        edad = request.form['edad']
        unidad = request.form['unidad']
        color = request.form['color']
        raza = request.form['raza']
        foto = request.files['foto']

        nombre_foto = secure_filename(foto.filename)
        ruta_foto = os.path.join(app.config['UPLOAD_FOLDER'], nombre_foto)
        foto.save(ruta_foto)

        conn = get_db()
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO mascotas (nombre, tipo, edad, unidad_edad, color, raza, foto)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """, (nombre, tipo, edad, unidad, color, raza, nombre_foto))
        conn.commit()
        conn.close()
        return redirect(url_for('listar_mascotas'))
    return render_template('agregar_mascota.html')

@app.route('/mascotas/editar/<int:id>', methods=['GET', 'POST'])
def editar_mascota(id):
    conn = get_db()
    cur = conn.cursor()

    if request.method == 'POST':
        nombre = request.form['nombre']
        tipo = request.form['tipo']
        edad = request.form['edad']
        unidad = request.form['unidad']
        color = request.form['color']
        raza = request.form['raza']
        foto = request.files['foto']

        if foto and foto.filename:
            nombre_foto = secure_filename(foto.filename)
            ruta_foto = os.path.join(app.config['UPLOAD_FOLDER'], nombre_foto)
            foto.save(ruta_foto)
            cur.execute("""
                UPDATE mascotas
                SET nombre=%s, tipo=%s, edad=%s, unidad_edad=%s, color=%s, raza=%s, foto=%s
                WHERE id=%s
            """, (nombre, tipo, edad, unidad, color, raza, nombre_foto, id))
        else:
            cur.execute("""
                UPDATE mascotas
                SET nombre=%s, tipo=%s, edad=%s, unidad_edad=%s, color=%s, raza=%s
                WHERE id=%s
            """, (nombre, tipo, edad, unidad, color, raza, id))

        conn.commit()
        conn.close()
        return redirect(url_for('listar_mascotas'))

    cur.execute("SELECT * FROM mascotas WHERE id=%s", (id,))
    mascota = cur.fetchone()
    conn.close()
    return render_template('editar_mascota.html', mascota=mascota)

@app.route('/clientes')
def listar_clientes():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM clientes")
    clientes = cur.fetchall()
    conn.close()
    return render_template('clientes.html', clientes=clientes)

@app.route('/clientes/nuevo', methods=['GET', 'POST'])
def agregar_cliente():
    if request.method == 'POST':
        datos = (
            request.form['cedula'],
            request.form['nombre'],
            request.form['direccion'],
            request.form['telefono'],
            request.form['correo']
        )
        conn = get_db()
        cur = conn.cursor()
        cur.execute("INSERT INTO clientes (cedula, nombre, direccion, telefono, correo) VALUES (%s, %s, %s, %s, %s)", datos)
        conn.commit()
        conn.close()
        return redirect(url_for('listar_clientes'))
    return render_template('agregar_cliente.html')

from datetime import date

@app.route('/adopciones')
def listar_adopciones():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        SELECT a.id, c.nombre AS cliente, m.nombre AS mascota, a.fecha
        FROM adopciones a
        JOIN clientes c ON a.cliente_id = c.id
        JOIN mascotas m ON a.mascota_id = m.id
    """)
    adopciones = cur.fetchall()
    conn.close()
    return render_template('adopciones.html', adopciones=adopciones)

@app.route('/adopciones/nueva', methods=['GET', 'POST'])
def nueva_adopcion():
    conn = get_db()
    cur = conn.cursor()
    if request.method == 'POST':
        cliente_id = request.form['cliente_id']
        mascota_id = request.form['mascota_id']
        fecha = date.today()
        cur.execute("INSERT INTO adopciones (cliente_id, mascota_id, fecha) VALUES (%s, %s, %s)",
                    (cliente_id, mascota_id, fecha))
        cur.execute("UPDATE mascotas SET adoptada = TRUE WHERE id = %s", (mascota_id,))
        conn.commit()
        conn.close()
        return redirect(url_for('listar_adopciones'))

    cur.execute("SELECT id, nombre FROM clientes")
    clientes = cur.fetchall()
    cur.execute("SELECT id, nombre FROM mascotas WHERE adoptada = FALSE")
    mascotas = cur.fetchall()
    conn.close()
    return render_template('nueva_adopcion.html', clientes=clientes, mascotas=mascotas)



if __name__ == '__main__':
    app.run(debug=True)
