# ============================================================
# Hogar San Ramón - Programa en Python (Tkinter + MySQL)
# Va junto con la base de datos: base_de_datos_hogar_san_ramon.sql
#
# GUÍA RÁPIDA (el programa va en este orden):
#   1) CONEXIÓN ........ se conecta a MySQL y muestra los errores
#   2) VALIDACIONES .... revisan lo que escribe la persona ANTES de guardar
#   3) INTERFAZ ........ una sola "pestaña genérica" que sirve para todas las tablas
#   4) MATEMÁTICAS ..... porcentajes, matrices, promedio, derivada y donaciones
#   5) REPORTES ........ botón "Reportes": gráficas de cada campo de matemáticas
#   6) LOGIN ........... ventana para entrar con usuario y contraseña
#   7) PRINCIPAL ....... crea todas las pestañas del sistema
#
# Pestañas: Residentes, Cuidados, Plan de atención, Personal, Turnos, Asignación,
#           Asistencia, Donaciones, Usuarios y Estadísticas.
# Todas (menos Estadísticas) tienen: registrar, modificar, eliminar, mostrar y buscar.
# El botón "Reportes" aparece SOLO en la pestaña Estadísticas y abre las gráficas.
# En la ventana de Reportes también se puede DESCARGAR A EXCEL e IMPRIMIR el reporte.
# Parte contable (Reportes): botón "Pagos del personal" = pago SEMANAL de 4 semanas seguidas y, al final, el TOTAL PAGO MENSUAL.
# ============================================================

import tkinter as tk                       # tkinter: para hacer las ventanas
from tkinter import ttk, messagebox        # ttk: tablas y listas desplegables; messagebox: mensajes
import mysql.connector                     # para conectarse a la base de datos MySQL
import hashlib                             # para encriptar la contraseña (sha256)
import os                                  # para encontrar la carpeta del programa (imagen del login)
import re                                  # para revisar el formato del CI
import math                                # para las gráficas (ángulos de la torta y escalas)
from datetime import datetime, timedelta   # para trabajar con fechas y horas
from tkinter import filedialog             # para la ventana "Guardar como"
import tempfile                            # para la carpeta temporal (archivo que se manda a imprimir)
try:
    # openpyxl crea los archivos de Excel. Se instala con:  pip install openpyxl
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment
    from openpyxl.chart import PieChart, BarChart, Reference
    from openpyxl.chart.label import DataLabelList
    from openpyxl.worksheet.properties import PageSetupProperties
    HAY_EXCEL = True                       # True = openpyxl está instalado
except ImportError:
    HAY_EXCEL = False                      # False = no está instalado: el programa sigue funcionando, solo sin Excel


# ============================================================
# COLORES (negro, azul y celeste)
# ============================================================
NEGRO, AZUL, CELESTE = "#0B0F1A", "#1565C0", "#81D4FA"
BEBE = "#CDEBFA"                           # celeste bebé para el fondo


def pintar(v):
    # se llama justo después de crear cada ventana principal
    v.configure(bg=BEBE)
    for clase in ("Frame", "Label", "Toplevel"):
        v.option_add(f"*{clase}.background", BEBE)
    v.option_add("*Label.foreground", NEGRO)
    for opcion, color in (("background", AZUL), ("foreground", "white"),
                          ("activeBackground", CELESTE), ("activeForeground", NEGRO)):
        v.option_add(f"*Button.{opcion}", color)
    for clase in ("Entry", "Text"):
        v.option_add(f"*{clase}.background", "white")
        v.option_add(f"*{clase}.foreground", NEGRO)
    e = ttk.Style(v)
    e.theme_use("clam")                    # este tema permite cambiar colores
    e.configure("TNotebook", background=BEBE)
    e.configure("TNotebook.Tab", background=AZUL, foreground="white", padding=(8, 4))
    e.map("TNotebook.Tab", background=[("selected", NEGRO)], foreground=[("selected", "white")])
    e.configure("Treeview", background="white", fieldbackground="white", foreground=NEGRO)
    e.map("Treeview", background=[("selected", AZUL)], foreground=[("selected", "white")])
    e.configure("Treeview.Heading", background=AZUL, foreground="white")
    e.map("Treeview.Heading", background=[("active", AZUL)])
    e.configure("TButton", background=AZUL, foreground="white")
    e.map("TButton", background=[("active", CELESTE)], foreground=[("active", NEGRO)])
    e.configure("TCombobox", fieldbackground="white", background=CELESTE)


# ============================================================
# 1) CONEXIÓN
# ============================================================
def conectar():
    # abre una conexión con la base de datos que está en internet (Clever Cloud)
    return mysql.connector.connect(
        host="blwb0gm9ri14u7s5jq6z-mysql.services.clever-cloud.com",   # dirección del servidor
        port=3306,                                                     # puerto de MySQL
        user="TU USUARIO",                                       # usuario de la base de datos
        password="TU CONTRASEÑA",                               # contraseña de la base de datos
        database="TU BASE DE DATOS",                               # nombre de la base de datos
        connection_timeout=10,                                         # espera máximo 10 segundos
        use_pure=True,
        ssl_disabled=True)


def ejecutar(sql, datos=(), leer=False):
    # ejecuta una instrucción SQL. Si leer=True devuelve las filas (select); si no, guarda los cambios.
    db = conectar()                        # abre la conexión
    try:
        cur = db.cursor()                  # el cursor es el que ejecuta el SQL
        cur.execute(sql, datos)            # los %s del SQL se reemplazan por los datos (así se evita el "SQL injection")
        if leer:
            return cur.fetchall()          # devuelve todas las filas encontradas
        db.commit()                        # insert, update y delete: se guardan los cambios
    finally:
        db.close()                         # SIEMPRE se cierra la conexión, haya error o no


def mostrar_error(e):
    # traduce los errores de MySQL a mensajes que se entienden
    codigo = getattr(e, "errno", None)     # número del error (si el error no tiene número, queda en None)
    detalle = str(e)                       # texto completo del error
    if codigo == 1062:                     # 1062 = dato repetido (UNIQUE)
        if "ci_residente" in detalle:
            mensaje = "Ya existe un residente con ese CI."
        elif "uq_residente_cama" in detalle:
            mensaje = "Esa cama ya está ocupada. Cada habitación admite máximo 4 residentes (a, b, c, d)."
        elif "nombre_usuario" in detalle:
            mensaje = "Ese nombre de usuario ya existe."
        elif "usuario.id_personal" in detalle:
            mensaje = "Esa persona del personal ya tiene un usuario."
        elif "uq_asignacion_persona_dia" in detalle:
            mensaje = "Esa persona ya tiene un turno asignado ese día."
        elif "uq_asistencia_asignacion" in detalle:
            mensaje = "Esa asignación de turno ya tiene su asistencia registrada."
        else:
            mensaje = "Ya existe un registro con ese dato."
    elif codigo == 1451:                   # 1451 = se quiere borrar algo que otra tabla está usando
        mensaje = "No se puede eliminar: tiene registros relacionados en otras tablas."
    elif codigo == 1452:                   # 1452 = se usa un dato que no existe en la otra tabla
        mensaje = "El dato relacionado (residente, personal, turno, etc.) no existe."
    elif codigo == 3819:                   # 3819 = no se cumplió un CHECK de la base de datos
        if "chk_residente_ci" in detalle:
            mensaje = "El CI debe tener de 6 a 8 números. La extensión es opcional: 2 o 3 caracteres con al menos una letra (ejemplo 1234567 o 12345671A)."
        elif "chk_asistencia_minimo_6h" in detalle:
            mensaje = "Se trabajaron menos de 6 horas. Solo se permite con motivo (licencia, permiso o emergencia)."
        else:
            mensaje = "Hay un dato que no cumple las reglas de la base de datos."
    else:
        mensaje = detalle                  # cualquier otro error: se muestra tal cual
    messagebox.showerror("Error", mensaje)


# ============================================================
# 2) VALIDACIONES
# Cada función recibe la lista "v" con lo que se escribió en el formulario (en el mismo orden
# de los campos) y devuelve un texto con el error, o None si todo está bien.
# Son las mismas reglas (CHECK) que tiene la base de datos.
# ============================================================
FECHA_MIN = datetime(2020, 1, 1)           # fecha más antigua permitida (igual que el CHECK del SQL)
FECHA_MAX = datetime(2030, 12, 31)         # fecha más lejana permitida
MAX_HORARIOS = 4                           # un cuidado puede tener hasta 4 horarios


def fecha_valida(texto):
    # convierte un texto AAAA-MM-DD en fecha; si el formato está mal devuelve None
    try:
        return datetime.strptime(texto, "%Y-%m-%d")
    except ValueError:
        return None


def hora_valida(texto):
    # convierte un texto HH:MM en hora; si el formato está mal devuelve None
    try:
        return datetime.strptime(texto, "%H:%M")
    except ValueError:
        return None


def armar_fecha(texto):
    # acepta la fecha completa (AAAA-MM-DD) o solo mes y día (MM-DD, se usa el año actual)
    f = fecha_valida(texto)
    if f is None:
        f = fecha_valida(str(datetime.now().year) + "-" + texto)
    return f


def horas_entre(ingreso, salida):
    # horas trabajadas entre el ingreso y la salida
    segundos = (salida - ingreso).total_seconds()
    if segundos < 0:                       # si la salida es menor, el turno pasó de medianoche
        segundos = segundos + 24 * 3600    # se suman 24 horas
    return segundos / 3600


def validar_residente(v):
    ci, nombres, apellidos, fecha, habitacion, cama = v      # se separa la lista en variables
    # CI: de 6 a 8 números; la extensión (complemento) es OPCIONAL: 2 o 3 caracteres con al menos una letra (1A, AB)
    if not re.fullmatch(r"[0-9]{6,8}([A-Za-z][A-Za-z0-9]{1,2}|[0-9][A-Za-z][A-Za-z0-9]?|[0-9][0-9][A-Za-z])?", ci):
        return "El CI debe tener de 6 a 8 números. La extensión es opcional: 2 o 3 caracteres con al menos una letra (ejemplo 1234567 o 12345671A)."
    if not 3 <= len(nombres) <= 40:
        return "Los nombres deben tener entre 3 y 40 caracteres."
    if not 3 <= len(apellidos) <= 30:
        return "Los apellidos deben tener entre 3 y 30 caracteres."
    f = fecha_valida(fecha)
    if f is None:
        return "Fecha inválida. Use el formato AAAA-MM-DD."
    if f >= datetime(1951, 1, 1):
        return "La fecha de nacimiento debe ser anterior al 1950-01-01."
    if not habitacion.isdigit() or not 1 <= int(habitacion) <= 300:     # isdigit: solo números
        return "La habitación debe ser un número entero entre 1 y 300."
    if cama == "":
        return "Elija la cama (a, b, c o d)."
    return None                            # None = no hay ningún error


def leer_horarios(texto):
    # separa "08:00, 14:00" en una lista de horas ["08:00", "14:00"]
    # devuelve (lista, None) si está bien, o (None, mensaje) si hay un error
    partes = [p.strip() for p in texto.split(",")]          # split corta el texto en cada coma
    if len(partes) > MAX_HORARIOS:
        return None, f"Puede poner como máximo {MAX_HORARIOS} horarios."
    horas = []
    for p in partes:
        h = hora_valida(p)
        if h is None:
            return None, "Cada horario debe tener el formato HH:MM (ejemplo 08:30). Para varios, sepárelos con coma: 08:00, 14:00, 20:00"
        h_texto = h.strftime("%H:%M")                       # se escribe siempre con 2 dígitos (8:30 -> 08:30)
        if h_texto in horas:
            return None, "Hay un horario repetido."
        horas.append(h_texto)
    return horas, None


def validar_cuidado(v):
    residente, descripcion, horario = v
    if residente == "":
        return "Elija un residente."
    if not 10 <= len(descripcion) <= 250:
        return "La descripción debe tener entre 10 y 250 caracteres."
    horas, error = leer_horarios(horario)      # se revisan todos los horarios escritos
    if error:
        return error
    return None


def validar_plan(v):
    descripcion, inicio, fin, residente = v
    if not 5 <= len(descripcion) <= 200:
        return "La descripción debe tener entre 5 y 200 caracteres."
    f_inicio = fecha_valida(inicio)
    if f_inicio is None:
        return "Fecha de inicio inválida. Use el formato AAAA-MM-DD."
    if not FECHA_MIN <= f_inicio <= FECHA_MAX:
        return "La fecha de inicio debe estar entre 2020-01-01 y 2030-12-31."
    if fin != "":                          # la fecha de fin es opcional: solo se revisa si se escribió
        f_fin = fecha_valida(fin)
        if f_fin is None:
            return "Fecha de fin inválida. Use AAAA-MM-DD o déjela vacía."
        if f_fin < f_inicio:
            return "La fecha de fin no puede ser anterior a la fecha de inicio."
    if residente == "":
        return "Elija un residente."
    return None


def validar_personal(v):
    nombres, apellidos, telefono, cargo = v
    if not 3 <= len(nombres) <= 40:
        return "Los nombres deben tener entre 3 y 40 caracteres."
    if not 3 <= len(apellidos) <= 30:
        return "Los apellidos deben tener entre 3 y 30 caracteres."
    # teléfono: 8 caracteres, todos números, y el primero es 6 o 7
    if len(telefono) != 8 or not telefono.isdigit() or telefono[0] not in "67":
        return "El teléfono debe tener 8 números y empezar con 6 o 7."
    if cargo == "":
        return "Elija un cargo."
    return None


def validar_turno(v):
    nombre, inicio, fin = v
    if not 4 <= len(nombre) <= 15:
        return "El nombre del turno debe tener entre 4 y 15 caracteres."
    h_inicio = hora_valida(inicio)
    h_fin = hora_valida(fin)
    if h_inicio is None or h_fin is None:
        return "Las horas deben tener el formato HH:MM (ejemplo 08:30)."
    if h_inicio == h_fin:
        return "La hora de inicio debe ser diferente a la hora de fin."
    return None


def validar_asignacion(v):
    fecha, personal, turno = v
    f = armar_fecha(fecha)
    if f is None:
        return "Fecha inválida. Escriba mes y día (MM-DD, ejemplo 12-01) o la fecha completa AAAA-MM-DD."
    if not FECHA_MIN <= f <= FECHA_MAX:
        return "La fecha debe estar entre 2020-01-01 y 2030-12-31."
    if personal == "":
        return "Elija una persona del personal."
    if turno == "":
        return "Elija un turno."
    return None


def validar_asistencia(v):
    asignacion, ingreso, salida, motivo = v
    if asignacion == "":
        return "Elija una asignación de turno."
    h_ingreso = hora_valida(ingreso)
    if h_ingreso is None:
        return "La hora de ingreso debe tener el formato HH:MM (ejemplo 08:30)."
    if salida != "":                       # la hora de salida es opcional
        h_salida = hora_valida(salida)
        if h_salida is None:
            return "La hora de salida debe tener el formato HH:MM o quedar vacía."
        if h_salida == h_ingreso:
            return "La hora de ingreso y la hora de salida no pueden ser iguales."
        horas = horas_entre(h_ingreso, h_salida)
        # regla de las 6 horas: menos de 6 horas solo se permite si hay licencia, permiso o emergencia
        if horas < 6 and motivo == "":
            minutos = round(horas * 60)
            return (f"Se trabajaron {minutos // 60} h {minutos % 60} min y el mínimo es 6 horas. "
                    "Solo se permite menos si hay un motivo: elija licencia, permiso o emergencia.")
    return None


def validar_donacion(v):
    fecha, monto, tipo, fuente, donante, detalle = v
    f = armar_fecha(fecha)
    if f is None:
        return "Fecha inválida. Escriba mes y día (MM-DD, ejemplo 12-01) o la fecha completa AAAA-MM-DD."
    if not FECHA_MIN <= f <= FECHA_MAX:
        return "La fecha debe estar entre 2020-01-01 y 2030-12-31."
    if f > datetime.now():
        return "La fecha de la donación no puede ser futura."
    try:
        numero = float(monto.replace(",", "."))      # se acepta coma o punto como separador decimal
    except ValueError:
        return "El monto debe ser un número (ejemplo 150 o 150.50)."
    if not 0 < numero <= 500000:
        return "El monto debe ser mayor a 0 y como máximo 500000 Bs."
    if tipo == "":
        return "Elija el tipo: dinero o especie."
    if fuente == "":
        return "Elija la fuente de la donación."
    if donante != "" and not 3 <= len(donante) <= 40:
        return "El donante debe tener entre 3 y 40 caracteres (o déjelo vacío)."
    if tipo == "especie" and detalle == "":
        return "En una donación en especie el detalle es obligatorio (ejemplo: 10 bolsas de arroz)."
    if detalle != "" and not 5 <= len(detalle) <= 100:
        return "El detalle debe tener entre 5 y 100 caracteres (o déjelo vacío)."
    return None


def validar_usuario(v):
    usuario, estado, rol, personal, clave = v
    if not 4 <= len(usuario) <= 15:
        return "El usuario debe tener entre 4 y 15 caracteres."
    if estado == "":
        return "Elija el estado."
    if rol == "":
        return "Elija un rol."
    if personal == "":
        return "Elija una persona del personal."
    if len(clave) < 8:
        return "La contraseña debe tener al menos 8 caracteres."
    return None


# ---- "preparar": últimos ajustes a los datos justo antes de guardarlos en la base de datos ----
def preparar_fecha(d):
    # convierte lo escrito (puede ser solo MM-DD) a la fecha completa AAAA-MM-DD
    d[0] = armar_fecha(d[0]).strftime("%Y-%m-%d")
    return d


def preparar_donacion(d):
    d = preparar_fecha(d)                  # la fecha es el primer campo
    d[1] = d[1].replace(",", ".")          # el monto: la coma se cambia por punto
    return d


def preparar_cuidado(d):
    # los horarios (tercer campo) se guardan ordenados y separados por coma: "08:00, 14:00, 20:00"
    horas, error = leer_horarios(d[2])
    d[2] = ", ".join(sorted(horas))            # sorted ordena de la hora más temprana a la más tarde
    return d


def preparar_residente(d):
    # la persona escribe el NÚMERO de la habitación (quinto campo), pero la base de datos guarda su id
    d[0] = d[0].upper()                        # la extensión se guarda en mayúsculas (1234567ab -> 1234567AB)
    numero = int(d[4])
    ejecutar("insert ignore into habitacion (numero) values (%s)", (numero,))   # si esa habitación no existe, se crea
    filas = ejecutar("select id_habitacion from habitacion where numero = %s", (numero,), True)
    d[4] = filas[0][0]                         # se cambia el número por el id de la habitación
    return d


def preparar_usuario(d):
    # la contraseña (último campo) se guarda encriptada; el login la encripta igual para comparar
    d[4] = hashlib.sha256(d[4].encode()).hexdigest()
    return d


# ============================================================
# 3) INTERFAZ: UNA PESTAÑA GENÉRICA PARA TODAS LAS TABLAS
# Todas las pestañas hacen lo mismo (registrar, modificar, eliminar, mostrar, buscar);
# solo cambian los campos y el SQL. Por eso se escribe una vez y se usa 10 veces.
# Los datos de cada pestaña se guardan en un diccionario "m".
# ============================================================
def crear_modulo(cuaderno, titulo, campos, columnas, consulta, validar,
                 sql_ins, sql_mod, sql_del, preparar=None, responsable=None):
    # cuaderno    = el conjunto de pestañas donde se agrega esta
    # titulo      = nombre de la pestaña
    # campos      = lista de (etiqueta, tipo, origen). tipo: "texto", "clave" (contraseña) o "lista" (desplegable)
    #               origen (solo para "lista"): un select que devuelve (id, texto) o una lista fija de textos
    # columnas    = títulos de las columnas de la tabla
    # consulta    = select de la tabla: la primera columna es el id y las demás siguen el orden de los campos
    # validar     = función que revisa los datos antes de guardar
    # sql_ins / sql_mod / sql_del = SQL de registrar, modificar y eliminar
    # preparar    = función opcional que ajusta los datos antes de guardar
    # responsable = id de la persona que inició sesión; se agrega al final de los datos al REGISTRAR
    marco = tk.Frame(cuaderno, padx=10, pady=10)       # la hoja de la pestaña
    cuaderno.add(marco, text=titulo)

    # --- formulario: una etiqueta y una caja por cada campo ---
    entradas = []
    fila = 0
    for etiqueta, tipo, origen in campos:
        tk.Label(marco, text=etiqueta).grid(row=fila, column=0, sticky="w")
        if tipo == "lista":
            entrada = ttk.Combobox(marco, width=52, state="readonly")   # lista desplegable
        elif tipo == "clave":
            entrada = tk.Entry(marco, width=52, show="*")               # show="*" oculta lo que se escribe
        else:
            entrada = tk.Entry(marco, width=52)                         # caja de texto normal
        entrada.grid(row=fila, column=1, pady=2, sticky="w")
        entradas.append(entrada)
        fila = fila + 1

    # --- marco de los botones ---
    botones = tk.Frame(marco)
    botones.grid(row=fila, column=0, columnspan=2, pady=8)

    # --- caja de búsqueda ---
    fila_buscar = tk.Frame(marco)
    fila_buscar.grid(row=fila + 1, column=0, columnspan=2, sticky="w", pady=(0, 5))
    tk.Label(fila_buscar, text="Buscar:").pack(side="left")
    caja_buscar = tk.Entry(fila_buscar, width=40)
    caja_buscar.pack(side="left", padx=5)

    # --- tabla donde se muestran los registros ---
    tabla = ttk.Treeview(marco, columns=columnas, show="headings", height=8)
    for c in columnas:
        tabla.heading(c, text=c)                       # título de la columna
        tabla.column(c, width=max(120, len(c) * 8))    # ancho de la columna
    tabla.grid(row=fila + 2, column=0, columnspan=2)

    # --- el diccionario "m" guarda todo lo de esta pestaña ---
    m = {"campos": campos, "entradas": entradas, "tabla": tabla, "buscar": caja_buscar,
         "consulta": consulta, "validar": validar, "sql_ins": sql_ins, "sql_mod": sql_mod,
         "sql_del": sql_del, "preparar": preparar, "responsable": responsable,
         "id": None,        # id del registro elegido en la tabla (None = ninguno)
         "datos": {}}       # filas que trae la consulta: id -> fila

    # --- se conectan los botones y la tabla con las funciones de abajo ---
    tabla.bind("<<TreeviewSelect>>", lambda evento: elegir(m))        # al elegir una fila
    caja_buscar.bind("<KeyRelease>", lambda evento: llenar_tabla(m))  # al escribir en "Buscar"
    lista_botones = [("Registrar", lambda: guardar(m, True)),
                     ("Modificar", lambda: guardar(m, False)),
                     ("Eliminar", lambda: eliminar(m)),
                     ("Mostrar", lambda: mostrar(m)),
                     ("Limpiar", lambda: limpiar_form(m))]
    for texto, funcion in lista_botones:
        tk.Button(botones, text=texto, width=10, command=funcion).pack(side="left", padx=3)
    return m


def llenar(entradas, valores):
    # pone los valores dentro de las cajas del formulario
    for entrada, v in zip(entradas, valores):
        texto = "" if v is None else str(v)            # None (vacío en la base de datos) se muestra como ""
        if isinstance(entrada, ttk.Combobox):
            entrada.set(texto)                         # la lista desplegable se llena con set
        else:
            entrada.delete(0, tk.END)                  # primero se borra lo que había
            entrada.insert(0, texto)                   # luego se escribe el valor nuevo


def limpiar(entradas):
    # vacía todas las cajas del formulario
    for entrada in entradas:
        if isinstance(entrada, ttk.Combobox):
            entrada.set("")
        else:
            entrada.delete(0, tk.END)


def limpiar_form(m):
    limpiar(m["entradas"])
    m["id"] = None                                     # ya no hay ningún registro elegido


def refrescar(m):
    # se usa al cambiar de pestaña: limpia el formulario y vuelve a leer la base de datos
    limpiar_form(m)
    mostrar(m)


def cargar_listas(m):
    # llena las listas desplegables con los datos actuales de la base de datos
    for entrada, (etiqueta, tipo, origen) in zip(m["entradas"], m["campos"]):
        if tipo == "lista":
            if isinstance(origen, list):
                entrada["values"] = origen             # lista fija (por ejemplo activo / inactivo)
            else:
                filas = ejecutar(origen, (), True)     # lista que sale de la base de datos
                entrada["values"] = [str(f[0]) + " - " + str(f[1]) for f in filas]   # "3 - Ana Pérez"


def mostrar(m):
    # lee la base de datos y muestra los registros en la tabla
    m["datos"].clear()                                 # se borran los datos anteriores
    try:
        cargar_listas(m)
        filas = ejecutar(m["consulta"], (), True)
    except Exception as e:
        mostrar_error(e)
        return
    for f in filas:
        m["datos"][str(f[0])] = f                      # se guarda cada fila usando su id como llave
    llenar_tabla(m)


def llenar_tabla(m):
    # muestra en la tabla solo las filas que contienen el texto del cuadro "Buscar"
    tabla = m["tabla"]
    texto = m["buscar"].get().strip().lower()          # lower() = todo en minúsculas, para no distinguir mayúsculas
    for item in tabla.get_children():                  # primero se borran todas las filas de la tabla
        tabla.delete(item)
    for iid, fila in m["datos"].items():
        valores = ["" if x is None else x for x in fila[1:]]    # fila[1:] = todo menos el id
        linea = " ".join(str(x) for x in valores).lower()       # toda la fila en un solo texto
        if texto in linea:                                      # si lo buscado está en la fila, se muestra
            tabla.insert("", tk.END, iid=iid, values=valores)


def elegir(m):
    # al hacer clic en una fila de la tabla, sus datos pasan al formulario para modificar o eliminar
    item = m["tabla"].selection()
    if item:
        fila = m["datos"][item[0]]
        m["id"] = fila[0]                              # el primer dato de la fila es el id
        limpiar(m["entradas"])
        llenar(m["entradas"], fila[1:])


def convertir(m, valores):
    # de las listas desplegables se toma solo el id ("3 - Ana Pérez" -> "3"); un campo vacío pasa a None (NULL)
    resultado = []
    for entrada, v in zip(m["entradas"], valores):
        if v == "":
            resultado.append(None)
        elif isinstance(entrada, ttk.Combobox):
            resultado.append(v.split(" - ")[0])
        else:
            resultado.append(v)
    return resultado


def guardar(m, nuevo):
    # nuevo=True: botón Registrar (insert).  nuevo=False: botón Modificar (update)
    if not nuevo and m["id"] is None:
        messagebox.showwarning("Aviso", "Primero elija un registro de la tabla")
        return
    valores = [e.get().strip() for e in m["entradas"]]     # lo que escribió la persona (sin espacios sobrantes)
    error = m["validar"](valores)                          # se revisan los datos
    if error:
        messagebox.showwarning("Validación", error)
        return
    datos = convertir(m, valores)
    if m["preparar"] is not None:
        try:
            datos = m["preparar"](datos)
        except Exception as e:                             # por si falla la conexión mientras se prepara
            mostrar_error(e)
            return
    if nuevo:
        sql = m["sql_ins"]
        if m["responsable"] is not None:
            datos.append(m["responsable"])                 # se agrega quién registró (la persona que inició sesión)
    else:
        sql = m["sql_mod"]
        datos.append(m["id"])                              # el id va al final, para el "where" del update
    try:
        ejecutar(sql, tuple(datos))
        messagebox.showinfo("Listo", "Registro guardado" if nuevo else "Registro modificado")
        limpiar_form(m)
        mostrar(m)
    except Exception as e:
        mostrar_error(e)


def eliminar(m):
    if m["id"] is None:
        messagebox.showwarning("Aviso", "Primero elija un registro de la tabla")
        return
    if not messagebox.askyesno("Confirmar", "¿Seguro que quiere eliminar este registro?"):
        return                                             # si responde "No", no se hace nada
    try:
        ejecutar(m["sql_del"], (m["id"],))
        messagebox.showinfo("Listo", "Registro eliminado")
        limpiar_form(m)
        mostrar(m)
    except Exception as e:
        mostrar_error(e)


# ============================================================
# 4) APORTE DE MATEMÁTICAS
# Solo LEE datos (select), así que no puede romper ninguna regla de la base de datos.
#   - Matrices B, D y A: turnos (filas) por días de la semana (columnas)
#   - Matriz T: qué días tiene turno cada persona
#   - Matriz H: horas realmente trabajadas (de la tabla asistencia)
#   - Porcentajes, promedio y derivada
# ============================================================
DIAS = ["Lun", "Mar", "Mié", "Jue", "Vie", "Sáb", "Dom"]
DIAS_LARGO = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]


def texto_matriz(titulo, nombres, matriz):
    # convierte una matriz en texto: una fila por nombre, una columna por día, y las sumas
    lineas = [titulo, ""]
    encabezado = " " * 18                                  # espacio para los nombres
    for dia in DIAS:
        encabezado = encabezado + dia.rjust(6)             # rjust = alinea a la derecha en 6 espacios
    lineas.append(encabezado + "Suma".rjust(7))
    sumas_columnas = [0] * 7                               # suma de cada columna (cada día)
    for nombre, fila in zip(nombres, matriz):
        linea = nombre[:17].ljust(18)                      # ljust = alinea a la izquierda en 18 espacios
        for j in range(7):
            linea = linea + str(round(fila[j], 1)).rjust(6)
            sumas_columnas[j] = sumas_columnas[j] + fila[j]
        lineas.append(linea + str(round(sum(fila), 1)).rjust(7))   # suma de la fila
    ultima = "Suma".ljust(18)                              # última fila: suma de cada columna
    for j in range(7):
        ultima = ultima + str(round(sumas_columnas[j], 1)).rjust(6)
    lineas.append(ultima + str(round(sum(sumas_columnas), 1)).rjust(7))
    return "\n".join(lineas)


def armar_matrices(turnos, filas, requeridas):
    # B = cobertura requerida, D = personas asignadas, A = D - B
    B = []
    D = []
    A = []
    for i in range(len(turnos)):                           # una fila por cada turno (Mañana, Tarde, Noche)
        B.append([requeridas] * 7)                         # 7 columnas (una por día), todas con lo requerido
        D.append([0] * 7)
        A.append([0] * 7)
    for nombre, dia, cantidad in filas:                    # filas = (turno, día de la semana 0-6, cantidad)
        D[turnos.index(nombre)][dia] = cantidad
    for i in range(len(turnos)):
        for j in range(7):
            A[i][j] = D[i][j] - B[i][j]                    # A = D - B
    return B, D, A


def armar_personas(asignaciones, horas):
    # T = 1 si la persona tiene turno ese día, 0 si no.   H = horas trabajadas ese día
    ids = []                                               # id de cada persona
    nombres = []
    T = []
    H = []
    for id_p, nombre, dia in asignaciones:
        if id_p not in ids:                                # la primera vez que aparece la persona se le crea su fila
            ids.append(id_p)
            nombres.append(nombre)
            T.append([0] * 7)
            H.append([0] * 7)
        T[ids.index(id_p)][dia] = 1
    for id_p, dia, h in horas:
        H[ids.index(id_p)][dia] = float(h)
    return nombres, T, H


def parte_porcentajes(edades, B, D):
    lineas = ["1. PORCENTAJES"]
    total = len(edades)
    if total == 0:
        lineas.append("No hay residentes registrados.")
    else:
        menos80 = 0
        de80a96 = 0
        de100 = 0
        for edad in edades:                                # se cuenta cuántos hay en cada grupo de edad
            if edad < 80:
                menos80 = menos80 + 1
            elif edad < 96:
                de80a96 = de80a96 + 1
            else:
                de100 = de100 + 1
        lineas.append(f"Residentes por edad (total {total}): porcentaje = parte ÷ total × 100")
        grupos = [("Menos de 80 años", menos80), ("80 a 95 años", de80a96), ("95 años o más", de100)]
        for nombre, cantidad in grupos:
            lineas.append(f"   {nombre}: {cantidad} ÷ {total} × 100 = {cantidad / total * 100:.1f} %")
    # cobertura: cuántos turnos de la semana tienen a todas las personas requeridas
    celdas = len(B) * 7
    if celdas > 0:
        completos = 0
        for i in range(len(B)):
            for j in range(7):
                if D[i][j] >= B[i][j]:
                    completos = completos + 1
        lineas.append(f"Cobertura de la semana: {completos} de {celdas} turnos completos = "
                      f"{completos / celdas * 100:.1f} %")
    return lineas


def parte_matrices_turnos(lunes, turnos, B, D, A, nombres, T):
    lineas = ["2. MATRICES DE TURNOS (turnos × 7 días)"]
    lineas.append(texto_matriz("Matriz B (cobertura requerida)", turnos, B))
    lineas.append("")
    lineas.append(texto_matriz("Matriz D (personas asignadas, por turno y día)", turnos, D))
    lineas.append("")
    lineas.append(texto_matriz("Matriz A = D - B  (0 = completo, negativo = falta personal)", turnos, A))
    faltas = []                                            # turnos donde falta personal (A negativo)
    for j in range(7):                                     # primero se recorren los días (en orden de fecha)
        for i in range(len(turnos)):                       # y dentro de cada día, sus turnos
            if A[i][j] < 0:
                fecha = lunes + timedelta(days=j)
                faltas.append(f"   - {DIAS_LARGO[j]} {fecha}, turno {turnos[i]}")   # solo: día, fecha y turno
    lineas.append("")
    if faltas:
        lineas.append("AVISO: falta personal en estos turnos (día, fecha y turno):")
        lineas = lineas + faltas
    else:
        lineas.append("Todos los turnos tienen el personal requerido.")
    if nombres:
        lineas.append("")
        lineas.append(texto_matriz("Matriz T (1 = tiene turno asignado ese día, 0 = no)", nombres, T))
        lineas.append("(la suma de cada fila son los días que trabaja la persona)")
    return lineas


def parte_horas(nombres, T, H):
    lineas = ["3. HORAS, PROMEDIO Y DERIVADA"]
    lineas.append(texto_matriz("Matriz H (horas realmente trabajadas, según la asistencia)", nombres, H))
    lineas.append("(las asistencias sin hora de salida todavía no suman horas)")
    lineas.append("")
    totales = []                                           # horas totales de cada persona en la semana
    for fila in H:
        totales.append(sum(fila))
    n = len(nombres)                                       # cantidad de personas
    promedio = sum(totales) / n
    lineas.append(f"Promedio de horas trabajadas por persona = {sum(totales):.1f} ÷ {n} = {promedio:.1f} horas")
    lineas.append("f(h) = (h - promedio)²      f'(h) = 2·(h - promedio)      f'(h) = 0  →  h = promedio")
    lineas.append("Persona".ljust(18) + "h".rjust(8) + "h-prom".rjust(9) + "f(h)".rjust(10) + "f'(h)".rjust(9))
    for k in range(n):
        h = totales[k]
        d = h - promedio                                   # cuánto se aleja de la media
        lineas.append(nombres[k][:17].ljust(18) + f"{h:.1f}".rjust(8) + f"{d:.1f}".rjust(9)
                      + f"{d * d:.1f}".rjust(10) + f"{2 * d:.1f}".rjust(9))
    turnos_total = 0                                       # total de turnos asignados (suma de la matriz T)
    for fila in T:
        turnos_total = turnos_total + sum(fila)
    base = turnos_total // n                               # // = división entera
    extra = turnos_total % n                               # % = lo que sobra de la división
    lineas.append("")
    if extra > 0:
        lineas.append(f"Reparto más justo de {turnos_total} turnos entre {n} personas: "
                      f"{extra} persona(s) con {base + 1} turnos y {n - extra} con {base} turnos.")
    else:
        lineas.append(f"Reparto más justo de {turnos_total} turnos entre {n} personas: todas con {base} turnos.")
    return lineas


def parte_donaciones(mes, donaciones):
    lineas = [f"4. DONACIONES DEL MES {mes.strftime('%Y-%m')}"]
    suma = 0
    for fuente, monto in donaciones:
        suma = suma + float(monto)                         # float convierte el Decimal de MySQL en número
    if suma > 0:
        lineas.append(f"Total del mes: Bs {suma:.2f}")
        for fuente, monto in donaciones:
            lineas.append(f"   {fuente}: {float(monto):.2f} ÷ {suma:.2f} × 100 = {float(monto) / suma * 100:.1f} %")
        lineas.append("(las donaciones en especie se cuentan con su valor aproximado)")
    else:
        lineas.append("No hay donaciones registradas en ese mes.")
    return lineas


def leer_datos_mate(f, requeridas):
    # lee de la base de datos TODO lo que necesitan las matemáticas y los reportes (solo select).
    # f = una fecha cualquiera de la semana que se quiere ver; requeridas = personas requeridas por turno
    lunes = f.date() - timedelta(days=f.weekday())         # cualquier fecha sirve: se toma el lunes de su semana
    domingo = lunes + timedelta(days=6)
    # edad de cada residente (calculada por MySQL)
    edades = [r[0] for r in ejecutar("select timestampdiff(year, fecha_nac, curdate()) from residente", (), True)]
    # nombres de los turnos (cada turno será una fila de las matrices B, D y A)
    turnos = [r[0] for r in ejecutar("select nombre_turno from turno order by hora_inicio", (), True)]
    # cuántas personas hay en cada turno y día de la semana (weekday: 0 = lunes ... 6 = domingo)
    filas_d = ejecutar("select t.nombre_turno, weekday(a.fecha), count(*) from asignacion_turno a "
                       "join turno t on a.id_turno = t.id_turno where a.fecha between %s and %s "
                       "group by t.nombre_turno, weekday(a.fecha)", (lunes, domingo), True)
    # qué persona tiene turno qué día (matriz T)
    asignaciones = ejecutar("select p.id_personal, concat(p.nombres,' ',p.apellidos), weekday(a.fecha) "
                            "from asignacion_turno a join personal p on a.id_personal = p.id_personal "
                            "where a.fecha between %s and %s order by p.id_personal", (lunes, domingo), True)
    # horas realmente trabajadas (matriz H): salida - ingreso; el mod sirve si pasó de medianoche
    horas = ejecutar("select a.id_personal, weekday(a.fecha), "
                     "mod(time_to_sec(s.hora_salida) - time_to_sec(s.hora_ingreso) + 86400, 86400) / 3600 "
                     "from asistencia s join asignacion_turno a on s.id_asignacion = a.id_asignacion "
                     "where a.fecha between %s and %s and s.hora_salida is not null", (lunes, domingo), True)
    # donaciones del mes, sumadas por fuente
    donaciones = ejecutar("select fu.nombre_fuente, sum(d.monto) from donacion d "
                          "join fuente_donacion fu on d.id_fuente = fu.id_fuente "
                          "where year(d.fecha) = %s and month(d.fecha) = %s "
                          "group by fu.nombre_fuente order by fu.nombre_fuente", (f.year, f.month), True)
    B, D, A = armar_matrices(turnos, filas_d, requeridas)
    nombres, T, H = armar_personas(asignaciones, horas)
    return {"mes": f, "lunes": lunes, "domingo": domingo, "requeridas": requeridas,
            "edades": edades, "turnos": turnos, "B": B, "D": D, "A": A,
            "nombres": nombres, "T": T, "H": H, "donaciones": donaciones}


def calcular_matematicas(mate):
    fecha_txt = mate["fecha"].get().strip()
    req_txt = mate["req"].get().strip()
    f = fecha_valida(fecha_txt)
    if f is None:
        messagebox.showwarning("Validación", "Fecha inválida. Use el formato AAAA-MM-DD.")
        return
    if not req_txt.isdigit() or int(req_txt) < 1:
        messagebox.showwarning("Validación", "Las personas por turno deben ser un número entero mayor a 0.")
        return
    requeridas = int(req_txt)
    try:
        datos = leer_datos_mate(f, requeridas)             # todas las consultas están en leer_datos_mate
    except Exception as e:
        mostrar_error(e)
        return
    lunes = datos["lunes"]
    domingo = datos["domingo"]
    edades = datos["edades"]
    turnos = datos["turnos"]
    B = datos["B"]
    D = datos["D"]
    A = datos["A"]
    nombres = datos["nombres"]
    T = datos["T"]
    H = datos["H"]
    donaciones = datos["donaciones"]
    # se arma el reporte como una lista de líneas de texto
    lineas = [f"SEMANA DEL {lunes} AL {domingo}  (personas requeridas por turno: {requeridas})", ""]
    lineas = lineas + parte_porcentajes(edades, B, D) + [""]
    lineas = lineas + parte_matrices_turnos(lunes, turnos, B, D, A, nombres, T) + [""]
    if nombres:
        lineas = lineas + parte_horas(nombres, T, H) + [""]
    else:
        lineas = lineas + ["No hay turnos asignados en esa semana, por eso no se calculan las matrices T y H.", ""]
    lineas = lineas + parte_donaciones(f, donaciones)
    caja = mate["caja"]
    caja.config(state="normal")                            # se habilita la caja para poder escribir en ella
    caja.delete("1.0", tk.END)                             # se borra el reporte anterior
    caja.insert("1.0", "\n".join(lineas))                  # se escribe el reporte nuevo
    caja.config(state="disabled")                          # se bloquea para que no se pueda editar


def crear_pestana_matematicas(cuaderno):
    marco = tk.Frame(cuaderno, padx=10, pady=10)
    cuaderno.add(marco, text="Estadísticas")
    tk.Label(marco, text="Fecha de la semana (AAAA-MM-DD)").grid(row=0, column=0, sticky="w")
    ent_fecha = tk.Entry(marco, width=20)
    ent_fecha.grid(row=0, column=1, sticky="w", pady=2)
    ent_fecha.insert(0, datetime.now().strftime("%Y-%m-%d"))     # por defecto, la fecha de hoy
    tk.Label(marco, text="Personas requeridas por turno").grid(row=1, column=0, sticky="w")
    ent_req = tk.Entry(marco, width=20)
    ent_req.grid(row=1, column=1, sticky="w", pady=2)
    ent_req.insert(0, "1")
    caja = tk.Text(marco, width=90, height=26, font=("Courier New", 9), wrap="none", state="disabled")
    barra = ttk.Scrollbar(marco, command=caja.yview)       # barra para subir y bajar el reporte
    caja.configure(yscrollcommand=barra.set)
    caja.grid(row=3, column=0, columnspan=2, sticky="nsew")
    barra.grid(row=3, column=2, sticky="ns")
    mate = {"fecha": ent_fecha, "req": ent_req, "caja": caja}
    fila_botones = tk.Frame(marco)
    fila_botones.grid(row=2, column=0, columnspan=2, pady=6)
    tk.Button(fila_botones, text="Calcular", width=10,
              command=lambda: calcular_matematicas(mate)).pack(side="left", padx=3)
    tk.Button(fila_botones, text="Reportes", width=10,
              command=lambda: abrir_reportes(marco.winfo_toplevel(), mate)).pack(side="left", padx=3)
    return mate


# ============================================================
# 5) REPORTES: GRÁFICAS DE LAS MATEMÁTICAS
# El botón "Reportes" abre una ventana con un botón por cada campo de matemáticas:
#   Porcentajes | Matrices | Horas trabajadas | Promedio y derivada | Donaciones
# Las gráficas se dibujan con el Canvas de Tkinter (no hace falta instalar nada más).
# Solo LEE datos (select), igual que la pestaña Estadísticas.
# ============================================================
COLORES = ["#1565C0", "#F28E2B", "#59A14F", "#E15759", "#76B7B2", "#EDC948", "#B07AA1", "#9C755F"]
ANCHO_G = 860                                              # ancho del lienzo donde se dibuja
ALTO_G = 480                                               # alto del lienzo (si hace falta más, aparece la barra)
TEXTO = "#333333"


def techo(v):
    # redondea hacia arriba a un número "bonito" para el eje (7.3 -> 10, 42 -> 50)
    if v <= 0:
        return 1
    magnitud = 10 ** math.floor(math.log10(v))
    for m in (1, 2, 2.5, 5, 10):
        if v <= m * magnitud:
            return m * magnitud
    return 10 * magnitud


def g_titulo(c, texto):
    c.create_text(ANCHO_G / 2, 20, text=texto, font=("Segoe UI", 13, "bold"), fill=TEXTO)


def g_vacio(c, mensaje):
    # mensaje en el centro cuando no hay datos para graficar
    c.create_text(ANCHO_G / 2, ALTO_G / 2, text=mensaje, font=("Segoe UI", 12), fill="#666666")


def g_leyenda(c, x, y, items):
    # items = [(color, texto)]: un cuadrito de color y su explicación, uno debajo del otro
    for k, (color, texto) in enumerate(items):
        c.create_rectangle(x, y + k * 18, x + 12, y + k * 18 + 12, fill=color, outline="")
        c.create_text(x + 18, y + k * 18 + 6, text=texto, anchor="w", font=("Segoe UI", 9), fill=TEXTO)


def g_torta(c, titulo, partes, cx, cy, r):
    # gráfica de torta. partes = [(nombre, valor)]; cada porción se muestra con su porcentaje
    c.create_text(cx, cy - r - 18, text=titulo, font=("Segoe UI", 11, "bold"), fill=TEXTO)
    total = sum(v for n, v in partes)
    if total <= 0:
        c.create_text(cx, cy, text="Sin datos", font=("Segoe UI", 11), fill="#666666")
        return
    angulo = 90                                            # se empieza arriba y se avanza en sentido horario
    leyenda = []
    for i, (nombre, valor) in enumerate(partes):
        color = COLORES[i % len(COLORES)]
        porcentaje = valor / total * 100                   # porcentaje = parte ÷ total × 100
        if valor > 0:
            extension = valor / total * 360
            if extension >= 359.99:                        # una sola porción = círculo completo
                c.create_oval(cx - r, cy - r, cx + r, cy + r, fill=color, outline="white", width=2)
            else:
                c.create_arc(cx - r, cy - r, cx + r, cy + r, start=angulo, extent=-extension,
                             fill=color, outline="white", width=2)
            if porcentaje >= 6:                            # el % dentro de la porción (si cabe)
                medio = math.radians(angulo - extension / 2)
                c.create_text(cx + 0.62 * r * math.cos(medio), cy - 0.62 * r * math.sin(medio),
                              text=f"{porcentaje:.1f}%", font=("Segoe UI", 9, "bold"), fill="white")
            angulo = angulo - extension
        valor_txt = str(valor) if isinstance(valor, int) else f"{valor:.2f}"
        leyenda.append((color, f"{nombre}: {valor_txt} ({porcentaje:.1f} %)"))
    g_leyenda(c, cx - r, cy + r + 18, leyenda)


def g_barras(c, titulo, etiquetas, series, x0, y0, ancho, alto, unidad="",
             nombres_series=None, maximo=None, color_fn=None):
    # gráfica de barras (agrupadas si hay varias series; admite valores negativos).
    # (x0, y0) = esquina de arriba a la izquierda del área de dibujo; ancho y alto = su tamaño.
    # series = lista de listas: una lista de valores por serie, del mismo largo que etiquetas.
    # devuelve la función py(valor) que convierte un valor en la posición vertical (sirve para dibujar líneas encima)
    c.create_text(x0 + ancho / 2, y0 - 22, text=titulo, font=("Segoe UI", 11, "bold"), fill=TEXTO)
    todos = [v for s in series for v in s]
    if maximo is not None:
        alto_v = maximo
    else:
        alto_v = techo(max(todos)) if todos and max(todos) > 0 else 0
    bajo_v = -techo(-min(todos)) if todos and min(todos) < 0 else 0
    if alto_v == 0 and bajo_v == 0:
        alto_v = 1

    def py(v):
        return y0 + alto - (v - bajo_v) / (alto_v - bajo_v) * alto

    for k in range(6):                                     # 6 líneas horizontales de guía con su número
        v = bajo_v + (alto_v - bajo_v) * k / 5
        c.create_line(x0, py(v), x0 + ancho, py(v), fill="#E3E3E3")
        c.create_text(x0 - 6, py(v), text=f"{round(v, 1):g}", anchor="e", font=("Segoe UI", 8), fill="#666666")
    c.create_line(x0, py(0), x0 + ancho, py(0), fill="#888888", width=2)      # línea del cero
    if unidad:
        c.create_text(x0 - 6, y0 - 10, text=unidad, anchor="e", font=("Segoe UI", 8), fill="#666666")
    n = len(etiquetas)
    ns = len(series)
    hueco = ancho / n                                      # espacio de cada grupo de barras
    ancho_barra = hueco * 0.7 / ns
    for i in range(n):
        x_base = x0 + i * hueco + hueco * 0.15
        for s in range(ns):
            v = series[s][i]
            color = color_fn(s, v) if color_fn else COLORES[s % len(COLORES)]
            xa = x_base + s * ancho_barra
            c.create_rectangle(xa, py(max(v, 0)), xa + ancho_barra, py(min(v, 0)), fill=color, outline="")
            if v != 0:                                     # el valor arriba de la barra (o debajo si es negativo)
                if v > 0:
                    c.create_text(xa + ancho_barra / 2, py(v) - 8, text=f"{round(v, 1):g}", font=("Segoe UI", 8), fill=TEXTO)
                else:
                    c.create_text(xa + ancho_barra / 2, py(v) + 8, text=f"{round(v, 1):g}", font=("Segoe UI", 8), fill=TEXTO)
        c.create_text(x0 + i * hueco + hueco / 2, y0 + alto + 14, text=etiquetas[i][:13], font=("Segoe UI", 8), fill=TEXTO)
    if nombres_series:
        g_leyenda(c, x0, y0 + alto + 32, [(COLORES[s % len(COLORES)], nombres_series[s]) for s in range(ns)])
    return py


def g_mapa(c, titulo, nombres, matriz, x0, y0, ancho_nombre, cw, ch, color_fn):
    # dibuja una matriz (filas × 7 días) como cuadros de colores con su número.
    # color_fn(valor) devuelve (color de fondo, color del texto). Devuelve la posición vertical donde termina.
    c.create_text(x0 + (ancho_nombre + 7 * cw) / 2, y0 - 26, text=titulo, font=("Segoe UI", 11, "bold"), fill=TEXTO)
    for j in range(7):
        c.create_text(x0 + ancho_nombre + j * cw + cw / 2, y0 - 10, text=DIAS[j], font=("Segoe UI", 8, "bold"), fill=TEXTO)
    for i in range(len(nombres)):
        y = y0 + i * ch
        c.create_text(x0 + ancho_nombre - 6, y + ch / 2, text=nombres[i][:17], anchor="e", font=("Segoe UI", 8), fill=TEXTO)
        for j in range(7):
            x = x0 + ancho_nombre + j * cw
            fondo, letra = color_fn(matriz[i][j])
            c.create_rectangle(x, y, x + cw, y + ch, fill=fondo, outline="white", width=2)
            c.create_text(x + cw / 2, y + ch / 2, text=f"{round(matriz[i][j], 1):g}", font=("Segoe UI", 9, "bold"), fill=letra)
    return y0 + len(nombres) * ch


# ---- una función por cada campo de matemáticas: recibe el lienzo (c) y los datos (d) ----
def pagina_porcentajes(c, d):
    g_titulo(c, f"Porcentajes - semana del {d['lunes']} al {d['domingo']}")
    edades = d["edades"]
    menos80 = len([e for e in edades if e < 80])
    de80a96 = len([e for e in edades if 80 <= e < 96])
    de100 = len([e for e in edades if e >= 100])
    g_torta(c, "Residentes por grupo de edad", [("Menos de 80 años", menos80), ("80 a 96 años", de80a96),
                                                ("96 años o más", de100)], 215, 185, 100)
    B = d["B"]
    D = d["D"]
    if len(d["turnos"]) == 0:
        c.create_text(660, 220, text="No hay turnos registrados", font=("Segoe UI", 11), fill="#666666")
        return
    por_dia = []                                           # % de turnos completos de cada día
    completos_total = 0
    for j in range(7):
        completos = len([i for i in range(len(B)) if D[i][j] >= B[i][j]])
        completos_total = completos_total + completos
        por_dia.append(completos / len(B) * 100)
    g_barras(c, "Cobertura de turnos por día (%)", DIAS, [por_dia], 490, 80, 340, 280, "%", maximo=100)
    celdas = len(B) * 7
    c.create_text(660, 400, text=f"Cobertura de la semana: {completos_total} de {celdas} turnos completos = "
                                 f"{completos_total / celdas * 100:.1f} %", font=("Segoe UI", 10), fill=TEXTO)


def pagina_matrices(c, d):
    g_titulo(c, f"Matrices de turnos - semana del {d['lunes']} al {d['domingo']}")
    turnos = d["turnos"]
    B = d["B"]
    D = d["D"]
    A = d["A"]
    if len(turnos) == 0:
        g_vacio(c, "No hay turnos registrados.")
        return
    requeridas = [sum(B[i][j] for i in range(len(turnos))) for j in range(7)]   # suma de cada columna de B
    asignadas = [sum(D[i][j] for i in range(len(turnos))) for j in range(7)]    # suma de cada columna de D
    g_barras(c, "Personas requeridas (B) vs asignadas (D) por día", DIAS, [requeridas, asignadas],
             60, 80, 370, 150, "personas", ["Requeridas (B)", "Asignadas (D)"])

    def color_a(v):                                        # color según la matriz A = D - B
        if v < 0:
            return "#E15759", "white"
        if v == 0:
            return "#59A14F", "white"
        return "#EDC948", "#222222"

    fin = g_mapa(c, "Matriz A = D - B (turnos × días)", turnos, A, 480, 80, 90, 38, 28, color_a)
    g_leyenda(c, 480, fin + 14, [("#E15759", "Falta personal (negativo)"), ("#59A14F", "Completo (0)"),
                                 ("#EDC948", "Sobra personal (positivo)")])
    nombres = d["nombres"]
    T = d["T"]
    if len(nombres) == 0:
        c.create_text(ANCHO_G / 2, 340, text="No hay turnos asignados en esa semana (no hay matriz T).",
                      font=("Segoe UI", 11), fill="#666666")
        return
    fin = g_mapa(c, "Matriz T (1 = tiene turno ese día)", nombres, T, 60, 320, 130, 38, 22,
                 lambda v: ("#1565C0", "white") if v == 1 else ("#EEEEEE", "#888888"))
    g_leyenda(c, 520, 320, [("#1565C0", "Tiene turno (1)"), ("#EEEEEE", "Sin turno (0)")])
    return fin + 30                                        # alto que necesita el lienzo


def pagina_horas(c, d):
    g_titulo(c, f"Horas trabajadas - semana del {d['lunes']} al {d['domingo']}")
    nombres = d["nombres"]
    totales = [sum(fila) for fila in d["H"]]               # horas de cada persona en la semana (suma de su fila de H)
    if len(nombres) == 0 or sum(totales) == 0:
        g_vacio(c, "Todavía no hay asistencias con hora de salida en esta semana.")
        return
    promedio = sum(totales) / len(totales)
    py = g_barras(c, "Horas trabajadas por persona en la semana", nombres, [totales], 70, 90, 760, 290, "horas")
    c.create_line(70, py(promedio), 830, py(promedio), fill="#E15759", width=2, dash=(6, 3))
    c.create_text(828, py(promedio) - 10, text=f"promedio = {promedio:.1f} h", anchor="e",
                  font=("Segoe UI", 9, "bold"), fill="#E15759")
    c.create_text(ANCHO_G / 2, 430, text=f"Promedio = {sum(totales):.1f} ÷ {len(totales)} = {promedio:.1f} horas por persona",
                  font=("Segoe UI", 10), fill=TEXTO)


def pagina_derivada(c, d):
    g_titulo(c, f"Promedio y derivada - semana del {d['lunes']} al {d['domingo']}")
    nombres = d["nombres"]
    totales = [sum(fila) for fila in d["H"]]
    if len(nombres) == 0 or sum(totales) == 0:
        g_vacio(c, "Todavía no hay asistencias con hora de salida en esta semana.")
        return
    promedio = sum(totales) / len(totales)

    def f(h):                                              # f(h) = (h - promedio)²: qué tan lejos está de la media
        return (h - promedio) ** 2

    # ---- izquierda: la parábola f(h) con cada persona como un punto ----
    x0, y0, ancho, alto = 60, 90, 360, 290
    h_min = min(totales + [promedio])
    h_max = max(totales + [promedio])
    margen = (h_max - h_min) * 0.15 if h_max - h_min >= 1 else 2
    h_min = h_min - margen
    h_max = h_max + margen
    y_max = techo(max(f(h_min), f(h_max)))

    def px(h):
        return x0 + (h - h_min) / (h_max - h_min) * ancho

    def pyf(v):
        return y0 + alto - v / y_max * alto

    c.create_text(x0 + ancho / 2, y0 - 22, text="f(h) = (h - promedio)²", font=("Segoe UI", 11, "bold"), fill=TEXTO)
    for k in range(6):
        v = y_max * k / 5
        c.create_line(x0, pyf(v), x0 + ancho, pyf(v), fill="#E3E3E3")
        c.create_text(x0 - 6, pyf(v), text=f"{round(v, 1):g}", anchor="e", font=("Segoe UI", 8), fill="#666666")
    for k in range(5):
        h = h_min + (h_max - h_min) * k / 4
        c.create_text(px(h), y0 + alto + 14, text=f"{h:.1f}", font=("Segoe UI", 8), fill="#666666")
    c.create_text(x0 + ancho / 2, y0 + alto + 32, text="horas trabajadas (h)", font=("Segoe UI", 8), fill="#666666")
    puntos = []
    for k in range(61):                                    # 61 puntos para dibujar la curva
        h = h_min + (h_max - h_min) * k / 60
        puntos.append(px(h))
        puntos.append(pyf(f(h)))
    c.create_line(*puntos, fill="#1565C0", width=2)
    c.create_line(px(promedio), y0, px(promedio), y0 + alto, fill="#E15759", dash=(6, 3), width=2)
    c.create_text(px(promedio) + 4, y0 + 8, text="mínimo: f'(h) = 0", anchor="w", font=("Segoe UI", 8, "bold"), fill="#E15759")
    for k in range(len(nombres)):
        x = px(totales[k])
        y = pyf(f(totales[k]))
        c.create_oval(x - 5, y - 5, x + 5, y + 5, fill="#F28E2B", outline="white")
        c.create_text(x, y - 12 - (k % 2) * 10, text=nombres[k][:10], font=("Segoe UI", 8), fill=TEXTO)

    # ---- derecha: la derivada f'(h) = 2·(h - promedio) de cada persona ----
    derivadas = [2 * (h - promedio) for h in totales]
    g_barras(c, "f'(h) = 2·(h - promedio)", nombres, [derivadas], 500, 90, 330, 290, "",
             color_fn=lambda s, v: "#E15759" if v > 0 else "#1565C0")
    g_leyenda(c, 500, 430, [("#E15759", "f' > 0: trabaja más horas que el promedio"),
                            ("#1565C0", "f' < 0: trabaja menos horas que el promedio")])
    c.create_text(60, 440, text=f"Promedio = {promedio:.1f} h", anchor="w", font=("Segoe UI", 10), fill=TEXTO)


def pagina_donaciones(c, d):
    mes = d["mes"]
    g_titulo(c, f"Donaciones del mes {mes.strftime('%Y-%m')}")
    partes = [(fuente, float(monto)) for fuente, monto in d["donaciones"]]
    total = sum(v for n, v in partes)
    if total <= 0:
        g_vacio(c, "No hay donaciones registradas en ese mes.")
        return
    g_torta(c, "Porcentaje por fuente (Bs)", partes, 215, 185, 100)
    g_barras(c, "Monto por fuente (Bs)", [n for n, v in partes], [[v for n, v in partes]], 490, 80, 340, 280, "Bs")
    c.create_text(660, 400, text=f"Total del mes: Bs {total:.2f}", font=("Segoe UI", 10, "bold"), fill=TEXTO)


# ------------------------------------------------------------
# PARTE CONTABLE: PAGO AL PERSONAL (enfermeros/as y cuidadores/as) - SEMANAL Y MENSUAL
# Se calcula con las HORAS REALMENTE TRABAJADAS (tabla asistencia), igual que la matriz H de Estadísticas.
# Primero se calcula cada SEMANA (de lunes a domingo) por separado:
#   sueldo base  = horas de la semana × pago por hora
#   pago doble   = las horas de DOMINGO, de FERIADO y del turno de NOCHE se pagan el doble
#                  (si coinciden dos casos, el recargo se paga una sola vez)
#   extra        = horas dobles × pago por hora
#   total semana = sueldo base + extra
# Se guardan las horas y los montos de cada una de las 4 semanas seguidas (la semana de la fecha escrita en
# Reportes y las 3 siguientes). Cuando pasan las 4 semanas se SUMAN y se obtiene el TOTAL PAGO MENSUAL.
# Solo LEE datos (select), igual que el resto de Reportes.
# ------------------------------------------------------------
PAGO_ENFERMERO = 20                                        # Bs por hora de un enfermero/a
PAGO_CUIDADOR = 14                                         # Bs por hora de un cuidador/a (3.300 ÷ 240 horas = 13,75, redondeado a 14)
TURNO_NOCHE = "Noche"                                      # nombre del turno que se paga doble (el que está en la tabla turno)


def bs(valor):
    # escribe un monto como en Bolivia: 2.560,00 (punto para los miles y coma para los centavos)
    texto = f"{valor:,.2f}"                                # 2,560.00
    texto = texto.replace(",", "X")                        # 2X560.00
    texto = texto.replace(".", ",")                        # 2X560,00
    return texto.replace("X", ".")                         # 2.560,00


SEMANAS_PAGO = 4                                           # el pago mensual junta 4 semanas seguidas


def leer_pagos(lunes, texto_feriados):
    # calcula el pago de cada enfermero/a y cuidador/a, semana por semana, durante 4 semanas seguidas.
    # lunes = lunes de la primera semana.  Devuelve un diccionario con:
    #   "semanas": lista de 4 (lunes, domingo)
    #   "personas": una lista; cada persona es [nombre, cargo, pago por hora, datos de las 4 semanas]
    #   y los datos de cada semana son [horas, sueldo base, extra dom/noche, extra feriado, total semana]
    # (aquí se ALMACENAN las horas y los montos de cada semana para después sumarlos)
    semanas = []
    for k in range(SEMANAS_PAGO):
        ini_sem = lunes + timedelta(days=7 * k)
        semanas.append((ini_sem, ini_sem + timedelta(days=6)))
    ultimo_dia = semanas[-1][1]
    feriados = []                                          # fechas de los feriados de las 4 semanas
    if texto_feriados != "":
        for parte in texto_feriados.split(","):            # split corta el texto en cada coma
            parte = parte.strip()
            fer = fecha_valida(parte)                      # primero se prueba como AAAA-MM-DD
            if fer is not None:
                feriados.append(fer.date())
                continue
            encontrado = False
            for anio in sorted({lunes.year, ultimo_dia.year}):   # si no, MM-DD (puede caer en dos años distintos)
                fer = fecha_valida(str(anio) + "-" + parte)
                if fer is not None:
                    feriados.append(fer.date())
                    encontrado = True
            if not encontrado:
                raise ValueError("Feriado inválido: " + parte + ". Escriba mes y día, por ejemplo 12-25 o 01-01, 05-01")
    # los enfermeros/as primero y luego los cuidadores/as
    personas = ejecutar("select p.id_personal, concat(p.nombres,' ',p.apellidos), c.nombre_cargo "
                        "from personal p join cargo c on p.id_cargo = c.id_cargo "
                        "where c.nombre_cargo in ('Enfermero/a', 'Cuidador/a') "
                        "order by c.nombre_cargo desc, p.nombres", (), True)
    # cada asistencia de las 4 semanas que ya tiene hora de salida, con sus horas trabajadas (el mod sirve si pasó de medianoche)
    registros = ejecutar("select a.id_personal, a.fecha, t.nombre_turno, "
                         "mod(time_to_sec(s.hora_salida) - time_to_sec(s.hora_ingreso) + 86400, 86400) / 3600 "
                         "from asistencia s join asignacion_turno a on s.id_asignacion = a.id_asignacion "
                         "join turno t on a.id_turno = t.id_turno "
                         "where a.fecha between %s and %s and s.hora_salida is not null",
                         (lunes, ultimo_dia), True)
    resultado = []
    for id_p, nombre, cargo in personas:
        if cargo == "Enfermero/a":
            pago_hora = PAGO_ENFERMERO
        else:
            pago_hora = PAGO_CUIDADOR
        datos_semanas = []
        for ini_sem, fin_sem in semanas:                   # una vuelta por cada semana
            horas = 0                                      # todas las horas de la semana
            horas_dom_noche = 0                            # horas de domingo o de noche (se pagan dobles)
            horas_feriado = 0                              # horas de feriado que no son de domingo ni de noche
            for id_r, fecha, turno, h in registros:
                if id_r == id_p and ini_sem <= fecha <= fin_sem:    # solo esta persona y solo esta semana
                    h = float(h)                           # float convierte el Decimal de MySQL en número
                    horas = horas + h
                    if fecha.weekday() == 6 or turno == TURNO_NOCHE:    # weekday: 6 = domingo
                        horas_dom_noche = horas_dom_noche + h
                    elif fecha in feriados:                # si ya es domingo o noche, el doble no se repite
                        horas_feriado = horas_feriado + h
            sueldo_base = horas * pago_hora
            extra_dom_noche = horas_dom_noche * pago_hora
            extra_feriado = horas_feriado * pago_hora
            total = sueldo_base + extra_dom_noche + extra_feriado
            datos_semanas.append([round(horas, 1), round(sueldo_base, 2), round(extra_dom_noche, 2),
                                  round(extra_feriado, 2), round(total, 2)])
        resultado.append([nombre, cargo, pago_hora, datos_semanas])
    return {"semanas": semanas, "personas": resultado}


def filas_semana(pagos, k):
    # filas de la semana k (0 a 3): [nombre, cargo, horas, pago por hora, sueldo base, extra dom/noche, extra feriado, total]
    filas = []
    for nombre, cargo, pago_hora, sem in pagos["personas"]:
        s = sem[k]
        filas.append([nombre, cargo, s[0], pago_hora, s[1], s[2], s[3], s[4]])
    return filas


def sumar_columnas(filas):
    # suma horas, sueldo base, extra dom/noche, extra feriado y total de una lista de filas (columnas 2, 4, 5, 6 y 7)
    t = [0, 0, 0, 0, 0]
    for f in filas:
        t[0] = t[0] + f[2]
        t[1] = t[1] + f[4]
        t[2] = t[2] + f[5]
        t[3] = t[3] + f[6]
        t[4] = t[4] + f[7]
    return [round(t[0], 1), round(t[1], 2), round(t[2], 2), round(t[3], 2), round(t[4], 2)]


def resumen_mensual(pagos):
    # suma las 4 semanas de cada persona. Cada fila: [nombre, cargo, monto s1, s2, s3, s4, horas del mes, total del mes]
    filas = []
    for nombre, cargo, pago_hora, sem in pagos["personas"]:
        horas_mes = 0
        total_mes = 0
        montos = []
        for s in sem:
            horas_mes = horas_mes + s[0]
            total_mes = total_mes + s[4]
            montos.append(s[4])
        filas.append([nombre, cargo] + montos + [round(horas_mes, 1), round(total_mes, 2)])
    return filas


def pagina_pagos(c, d, texto_feriados):
    # gráfica de Reportes: 4 tablas semanales y al final el resumen con el TOTAL PAGO MENSUAL (c = lienzo, d = datos)
    g_titulo(c, "Parte contable - Pago del personal (4 semanas = 1 mes)")
    try:
        pagos = leer_pagos(d["lunes"], texto_feriados)
    except ValueError as e:                                # un feriado mal escrito
        messagebox.showwarning("Validación", str(e))
        return
    except Exception as e:
        mostrar_error(e)
        return
    if len(pagos["personas"]) == 0:
        g_vacio(c, "No hay enfermeros/as ni cuidadores/as registrados en Personal.")
        return
    c.create_text(ANCHO_G / 2, 42, anchor="center", font=("Segoe UI", 9), fill="#555555",
                  text="Periodo: del " + fecha_bo(pagos["semanas"][0][0]) + " al " + fecha_bo(pagos["semanas"][-1][1]))
    # columnas de las tablas semanales: (título, posición horizontal, lado). "w" = texto a la izquierda y "e" = a la derecha
    columnas = [("Persona", 15, "w"), ("Cargo", 205, "w"), ("Horas", 340, "e"), ("Bs/hora", 405, "e"),
                ("Sueldo base", 500, "e"), ("Extra dom/noche", 615, "e"), ("Extra feriado", 725, "e"),
                ("Total semana", 840, "e")]
    y = 60
    for k in range(SEMANAS_PAGO):
        ini_sem, fin_sem = pagos["semanas"][k]
        c.create_text(15, y, anchor="w", font=("Segoe UI", 10, "bold"), fill=TEXTO,
                      text="SEMANA " + str(k + 1) + "  (" + fecha_bo(ini_sem) + " al " + fecha_bo(fin_sem) + ")")
        y = y + 24
        c.create_rectangle(8, y - 14, 852, y + 14, fill="#1565C0", outline="")     # franja azul de los títulos
        for titulo, x, lado in columnas:
            c.create_text(x, y, text=titulo, anchor=lado, font=("Segoe UI", 9, "bold"), fill="white")
        filas = filas_semana(pagos, k)
        for fila in filas:
            y = y + 24
            textos = [fila[0][:26], fila[1], f"{fila[2]:.1f}", str(fila[3]), bs(fila[4]), bs(fila[5]), bs(fila[6]), bs(fila[7])]
            for j in range(8):
                titulo, x, lado = columnas[j]
                c.create_text(x, y, text=textos[j], anchor=lado, font=("Segoe UI", 9), fill=TEXTO)
        t = sumar_columnas(filas)
        y = y + 28
        c.create_line(8, y - 14, 852, y - 14, fill=TEXTO)  # línea antes de la fila de totales
        textos = ["TOTAL SEMANA " + str(k + 1), "", f"{t[0]:.1f}", "", bs(t[1]), bs(t[2]), bs(t[3]), bs(t[4])]
        for j in range(8):
            titulo, x, lado = columnas[j]
            c.create_text(x, y, text=textos[j], anchor=lado, font=("Segoe UI", 9, "bold"), fill=TEXTO)
        y = y + 50
    # ---- resumen: se suman las 4 semanas ----
    c.create_text(15, y, anchor="w", font=("Segoe UI", 11, "bold"), fill=TEXTO,
                  text="RESUMEN: SUMA DE LAS 4 SEMANAS")
    y = y + 26
    col2 = [("Persona", 15, "w"), ("Cargo", 190, "w"), ("Semana 1", 360, "e"), ("Semana 2", 450, "e"),
            ("Semana 3", 540, "e"), ("Semana 4", 630, "e"), ("Horas mes", 720, "e"), ("Total mes", 840, "e")]
    c.create_rectangle(8, y - 14, 852, y + 14, fill="#1565C0", outline="")
    for titulo, x, lado in col2:
        c.create_text(x, y, text=titulo, anchor=lado, font=("Segoe UI", 9, "bold"), fill="white")
    resumen = resumen_mensual(pagos)
    tot = [0, 0, 0, 0, 0, 0]                               # monto s1, s2, s3, s4, horas del mes, total del mes
    for fila in resumen:
        y = y + 24
        textos = [fila[0][:26], fila[1], bs(fila[2]), bs(fila[3]), bs(fila[4]), bs(fila[5]), f"{fila[6]:.1f}", bs(fila[7])]
        for j in range(8):
            titulo, x, lado = col2[j]
            c.create_text(x, y, text=textos[j], anchor=lado, font=("Segoe UI", 9), fill=TEXTO)
        for j in range(6):
            tot[j] = tot[j] + fila[2 + j]
    y = y + 28
    c.create_line(8, y - 14, 852, y - 14, fill=TEXTO)
    textos = ["TOTAL", "", bs(tot[0]), bs(tot[1]), bs(tot[2]), bs(tot[3]), f"{tot[4]:.1f}", bs(tot[5])]
    for j in range(8):
        titulo, x, lado = col2[j]
        c.create_text(x, y, text=textos[j], anchor=lado, font=("Segoe UI", 9, "bold"), fill=TEXTO)
    y = y + 45
    c.create_text(15, y, text=f"TOTAL PAGO MENSUAL (4 semanas): Bs {bs(tot[5])}", anchor="w",
                  font=("Segoe UI", 13, "bold"), fill=TEXTO)
    explicacion = ["Sueldo base = horas de la semana × pago por hora (enfermeros/as Bs " + str(PAGO_ENFERMERO)
                   + ", cuidadores/as Bs " + str(PAGO_CUIDADOR) + ").",
                   "Se pagan dobles las horas de domingo, feriado y turno de noche (si coinciden dos casos, se paga una sola vez).",
                   "Extra = horas dobles × pago por hora.     Total semana = sueldo base + extras.",
                   "Total pago mensual = suma de las 4 semanas.     Solo cuentan las asistencias que ya tienen hora de salida."]
    if texto_feriados == "":
        explicacion.append("Feriados: ninguno.")
    else:
        explicacion.append("Feriados: " + texto_feriados)
    for linea in explicacion:
        y = y + 24
        c.create_text(15, y, text=linea, anchor="w", font=("Segoe UI", 9), fill="#555555")
    return y + 30                                          # alto que necesita el lienzo


# ------------------------------------------------------------
# EXCEL: DESCARGAR E IMPRIMIR EL REPORTE
# En la ventana de Reportes hay dos botones:
#   "Descargar Excel" -> guarda un archivo .xlsx con una hoja por cada campo de matemáticas
#                        (Porcentajes, Matrices, Horas trabajadas, Promedio y derivada, Donaciones y Pagos semanales + total mensual)
#   "Imprimir"        -> arma el mismo archivo y lo manda a la impresora
# Se usa la librería openpyxl. Se instala una sola vez abriendo el CMD y escribiendo:  pip install openpyxl
# Las fechas salen como en Bolivia (día/mes/año) y los montos en bolivianos (Bs).
# Solo LEE datos (select), igual que el resto de Reportes.
# ------------------------------------------------------------
COLOR_ENCABEZADO = "4E79A7"                                # azul de los títulos de las tablas


def fecha_bo(f):
    # escribe la fecha como se usa en Bolivia: día/mes/año (ejemplo 01/12/2026)
    return f.strftime("%d/%m/%Y")


def poner_titulo(hoja, titulo, d):
    # escribe el título y la semana en las dos primeras filas de la hoja
    hoja["A1"] = titulo
    hoja["A1"].font = Font(bold=True, size=14)             # letra negrita y grande
    hoja["A2"] = "Hogar San Ramón - Semana del " + fecha_bo(d["lunes"]) + " al " + fecha_bo(d["domingo"])


def poner_subtitulo(hoja, fila, texto):
    # escribe un texto en negrita (el nombre de la tabla) en la columna A
    hoja.cell(row=fila, column=1, value=texto).font = Font(bold=True)


def poner_encabezado(hoja, fila, titulos):
    # escribe la fila de títulos de las columnas: fondo azul y letra blanca
    columna = 1
    for texto in titulos:
        celda = hoja.cell(row=fila, column=columna, value=texto)
        celda.font = Font(bold=True, color="FFFFFF")
        celda.fill = PatternFill(start_color=COLOR_ENCABEZADO, end_color=COLOR_ENCABEZADO, fill_type="solid")
        celda.alignment = Alignment(horizontal="center")
        columna = columna + 1


def poner_fila(hoja, fila, valores, negrita=False):
    # escribe una fila de datos: un valor en cada celda, de izquierda a derecha
    columna = 1
    for v in valores:
        celda = hoja.cell(row=fila, column=columna, value=v)
        if negrita:
            celda.font = Font(bold=True)
        columna = columna + 1


def poner_tabla(hoja, fila, titulos, filas):
    # escribe una tabla completa (títulos + datos) y devuelve la primera fila libre debajo de ella
    poner_encabezado(hoja, fila, titulos)
    fila = fila + 1
    for valores in filas:
        poner_fila(hoja, fila, valores)
        fila = fila + 1
    return fila


def poner_matriz(hoja, fila, titulo, primera, nombres, matriz):
    # escribe una matriz: una fila por nombre, una columna por día, y la suma de cada fila y de cada columna
    poner_subtitulo(hoja, fila, titulo)
    poner_encabezado(hoja, fila + 1, [primera] + DIAS + ["Suma"])
    fila = fila + 2
    sumas = [0] * 7                                        # suma de cada columna (cada día)
    for nombre, valores in zip(nombres, matriz):
        linea = [nombre]
        for j in range(7):
            linea.append(round(valores[j], 1))
            sumas[j] = sumas[j] + valores[j]
        linea.append(round(sum(valores), 1))               # suma de la fila
        poner_fila(hoja, fila, linea)
        fila = fila + 1
    ultima = ["Suma"]                                      # última fila: suma de cada columna
    for j in range(7):
        ultima.append(round(sumas[j], 1))
    ultima.append(round(sum(sumas), 1))
    poner_fila(hoja, fila, ultima, True)
    return fila + 2                                        # deja una fila vacía para la siguiente tabla


def poner_grafico(hoja, tipo, titulo, fila_titulos, fila_final, donde):
    # dibuja un gráfico de Excel con la tabla que está en las columnas A (nombres) y B (números)
    # tipo = "torta" o "barras"; donde = celda donde se pone el gráfico (ejemplo "F4")
    if tipo == "torta":
        grafico = PieChart()
        grafico.dataLabels = DataLabelList()               # para que muestre el porcentaje de cada parte
        grafico.dataLabels.showPercent = True
        grafico.dataLabels.showVal = False                 # sin el número
        grafico.dataLabels.showCatName = False             # sin el nombre (ya está en la leyenda)
        grafico.dataLabels.showSerName = False
        grafico.dataLabels.showLeaderLines = False
    else:
        grafico = BarChart()
        grafico.x_axis.delete = False                      # para que se vean los ejes en Excel
        grafico.y_axis.delete = False
    grafico.title = titulo
    numeros = Reference(hoja, min_col=2, min_row=fila_titulos, max_row=fila_final)
    nombres = Reference(hoja, min_col=1, min_row=fila_titulos + 1, max_row=fila_final)
    grafico.add_data(numeros, titles_from_data=True)       # la primera celda de los números es el título
    grafico.set_categories(nombres)
    hoja.add_chart(grafico, donde)


def ajustar_hoja(hoja, ancho=19):
    # ancho de las columnas y configuración para imprimir
    hoja.column_dimensions["A"].width = 30
    for letra in "BCDEFGHI":
        hoja.column_dimensions[letra].width = ancho
    hoja.page_setup.orientation = "landscape"              # hoja horizontal
    hoja.page_setup.fitToWidth = 1                         # todas las columnas entran en una hoja de papel
    hoja.page_setup.fitToHeight = 0
    hoja.sheet_properties.pageSetUpPr = PageSetupProperties(fitToPage=True)


# ---- una función por cada hoja de Excel (son las mismas 5 gráficas de Reportes) ----
def excel_porcentajes(hoja, d):
    poner_titulo(hoja, "Porcentajes", d)
    edades = d["edades"]
    menos80 = 0
    de80a96 = 0
    de100 = 0
    for edad in edades:                                    # se cuenta cuántos residentes hay en cada grupo
        if edad < 80:
            menos80 = menos80 + 1
        elif edad < 96:
            de80a96 = de80a96 + 1
        else:
            de100 = de100 + 1
    total = len(edades)
    poner_subtitulo(hoja, 4, "Residentes por grupo de edad")
    if total == 0:
        hoja.cell(row=5, column=1, value="No hay residentes registrados.")
        fila = 7
    else:
        filas = []
        grupos = [("Menos de 80 años", menos80), ("80 a 96 años", de80a96), ("96 años o más", de100)]
        for nombre, cantidad in grupos:
            filas.append([nombre, cantidad, round(cantidad / total * 100, 1)])
        fila = poner_tabla(hoja, 5, ["Grupo de edad", "Residentes", "Porcentaje (%)"], filas)
        poner_grafico(hoja, "torta", "Residentes por grupo de edad", 5, fila - 1, "F4")
        poner_fila(hoja, fila, ["Total", total, 100], True)
        fila = fila + 3
    # cobertura: en cuántos turnos de cada día están todas las personas requeridas
    poner_subtitulo(hoja, fila, "Cobertura de turnos por día")
    turnos = d["turnos"]
    if len(turnos) == 0:
        hoja.cell(row=fila + 1, column=1, value="No hay turnos registrados.")
        return
    filas = []
    completos_total = 0
    for j in range(7):
        completos = 0
        for i in range(len(turnos)):
            if d["D"][i][j] >= d["B"][i][j]:               # D = asignadas, B = requeridas
                completos = completos + 1
        completos_total = completos_total + completos
        filas.append([DIAS_LARGO[j].capitalize(), completos, round(completos / len(turnos) * 100, 1)])
    fila = poner_tabla(hoja, fila + 1, ["Día", "Turnos completos", "Cobertura (%)"], filas)
    celdas = len(turnos) * 7
    poner_fila(hoja, fila, ["Semana", completos_total, round(completos_total / celdas * 100, 1)], True)


def excel_matrices(hoja, d):
    poner_titulo(hoja, "Matrices de turnos", d)
    turnos = d["turnos"]
    if len(turnos) == 0:
        hoja.cell(row=4, column=1, value="No hay turnos registrados.")
        return
    fila = poner_matriz(hoja, 4, "Matriz B (personas requeridas)", "Turno", turnos, d["B"])
    fila = poner_matriz(hoja, fila, "Matriz D (personas asignadas)", "Turno", turnos, d["D"])
    fila = poner_matriz(hoja, fila, "Matriz A = D - B  (0 = completo, negativo = falta personal)", "Turno", turnos, d["A"])
    poner_subtitulo(hoja, fila, "Turnos donde falta personal")
    fila = fila + 1
    faltas = 0
    for i in range(len(turnos)):
        for j in range(7):
            if d["A"][i][j] < 0:
                fecha = d["lunes"] + timedelta(days=j)
                texto = DIAS_LARGO[j] + " " + fecha_bo(fecha) + ", " + turnos[i] + ": faltan " + str(-d["A"][i][j]) + " persona(s)"
                hoja.cell(row=fila, column=1, value=texto)
                fila = fila + 1
                faltas = faltas + 1
    if faltas == 0:
        hoja.cell(row=fila, column=1, value="Todos los turnos tienen el personal requerido.")
        fila = fila + 1
    if len(d["nombres"]) == 0:
        hoja.cell(row=fila + 1, column=1, value="No hay turnos asignados en esa semana (no hay matriz T).")
    else:
        poner_matriz(hoja, fila + 1, "Matriz T (1 = tiene turno ese día, 0 = no)", "Persona", d["nombres"], d["T"])


def excel_horas(hoja, d):
    poner_titulo(hoja, "Horas trabajadas", d)
    nombres = d["nombres"]
    totales = []                                           # horas de cada persona en la semana
    for fila_h in d["H"]:
        totales.append(sum(fila_h))
    if len(nombres) == 0 or sum(totales) == 0:
        hoja.cell(row=4, column=1, value="Todavía no hay asistencias con hora de salida en esta semana.")
        return
    fila = poner_matriz(hoja, 4, "Matriz H (horas realmente trabajadas, según la asistencia)", "Persona", nombres, d["H"])
    poner_subtitulo(hoja, fila, "Horas trabajadas por persona en la semana")
    filas = []
    for k in range(len(nombres)):
        filas.append([nombres[k], round(totales[k], 1)])
    inicio = fila + 1
    fila = poner_tabla(hoja, inicio, ["Persona", "Horas en la semana"], filas)
    promedio = sum(totales) / len(totales)
    poner_fila(hoja, fila, ["Promedio por persona", round(promedio, 1)], True)
    poner_grafico(hoja, "barras", "Horas trabajadas por persona", inicio, fila - 1, "E" + str(inicio))


def excel_derivada(hoja, d):
    poner_titulo(hoja, "Promedio y derivada", d)
    nombres = d["nombres"]
    totales = []
    for fila_h in d["H"]:
        totales.append(sum(fila_h))
    if len(nombres) == 0 or sum(totales) == 0:
        hoja.cell(row=4, column=1, value="Todavía no hay asistencias con hora de salida en esta semana.")
        return
    n = len(nombres)
    promedio = sum(totales) / n
    hoja.cell(row=4, column=1, value="Promedio = " + str(round(sum(totales), 1)) + " ÷ " + str(n) + " = "
              + str(round(promedio, 1)) + " horas por persona")
    hoja.cell(row=5, column=1, value="f(h) = (h - promedio)²      f'(h) = 2·(h - promedio)      f'(h) = 0  →  h = promedio")
    filas = []
    for k in range(n):
        h = totales[k]
        diferencia = h - promedio                          # cuánto se aleja de la media
        if diferencia > 0:
            significado = "Trabaja más que el promedio"
        elif diferencia < 0:
            significado = "Trabaja menos que el promedio"
        else:
            significado = "Está en el promedio"
        filas.append([nombres[k], round(h, 1), round(diferencia, 1), round(diferencia * diferencia, 1),
                      round(2 * diferencia, 1), significado])
    fila = poner_tabla(hoja, 7, ["Persona", "h (horas)", "h - promedio", "f(h)", "f'(h)", "Significado"], filas)
    hoja.column_dimensions["F"].width = 32
    # reparto más justo de los turnos entre las personas
    turnos_total = 0                                       # total de turnos asignados (suma de la matriz T)
    for fila_t in d["T"]:
        turnos_total = turnos_total + sum(fila_t)
    base = turnos_total // n                               # // = división entera
    extra = turnos_total % n                               # % = lo que sobra de la división
    if extra > 0:
        texto = (str(extra) + " persona(s) con " + str(base + 1) + " turnos y " + str(n - extra)
                 + " con " + str(base) + " turnos.")
    else:
        texto = "todas con " + str(base) + " turnos."
    hoja.cell(row=fila + 1, column=1, value="Reparto más justo de " + str(turnos_total) + " turnos entre "
              + str(n) + " personas: " + texto)


def excel_donaciones(hoja, d):
    poner_titulo(hoja, "Donaciones", d)
    hoja["A2"] = "Hogar San Ramón - Donaciones del mes " + d["mes"].strftime("%m/%Y")
    total = 0
    for fuente, monto in d["donaciones"]:
        total = total + float(monto)                       # float convierte el Decimal de MySQL en número
    if total <= 0:
        hoja.cell(row=4, column=1, value="No hay donaciones registradas en ese mes.")
        return
    filas = []
    for fuente, monto in d["donaciones"]:
        filas.append([fuente, round(float(monto), 2), round(float(monto) / total * 100, 1)])
    fila = poner_tabla(hoja, 4, ["Fuente", "Monto (Bs)", "Porcentaje (%)"], filas)
    poner_fila(hoja, fila, ["Total del mes", round(total, 2), 100], True)
    for fila_monto in range(5, fila + 1):                  # los montos se ven con 2 decimales (300.00)
        hoja.cell(row=fila_monto, column=2).number_format = "0.00"
    poner_grafico(hoja, "torta", "Porcentaje por fuente (Bs)", 4, fila - 1, "F4")
    hoja.cell(row=fila + 2, column=1, value="(las donaciones en especie se cuentan con su valor aproximado)")


def excel_pagos(hoja, d):
    poner_titulo(hoja, "Parte contable - Pago al personal (semanal y mensual)", d)
    pagos = d["pagos"]
    hoja["A2"] = ("Hogar San Ramón - 4 semanas, del " + fecha_bo(pagos["semanas"][0][0]) + " al "
                  + fecha_bo(pagos["semanas"][-1][1]) + " (enfermeros/as y cuidadores/as)")
    if len(pagos["personas"]) == 0:
        hoja.cell(row=4, column=1, value="No hay enfermeros/as ni cuidadores/as registrados en Personal.")
        return
    titulos = ["Persona", "Cargo", "Horas de la semana", "Pago por hora (Bs)", "Sueldo base (Bs)",
               "Extra dom/noche (Bs)", "Extra feriado (Bs)", "Total semana (Bs)"]
    fila = 4
    for k in range(SEMANAS_PAGO):                          # una tabla por cada semana
        ini_sem, fin_sem = pagos["semanas"][k]
        poner_subtitulo(hoja, fila, "SEMANA " + str(k + 1) + " (" + fecha_bo(ini_sem) + " al " + fecha_bo(fin_sem) + ")")
        primera = fila + 1
        filas = filas_semana(pagos, k)
        fila = poner_tabla(hoja, primera, titulos, filas)
        t = sumar_columnas(filas)
        poner_fila(hoja, fila, ["TOTAL SEMANA " + str(k + 1), "", t[0], "", t[1], t[2], t[3], t[4]], True)
        for fila_monto in range(primera + 1, fila + 1):    # los montos se ven con 2 decimales
            for columna in (4, 5, 6, 7, 8):
                hoja.cell(row=fila_monto, column=columna).number_format = "#,##0.00"
        fila = fila + 3
    # ---- resumen: suma de las 4 semanas ----
    poner_subtitulo(hoja, fila, "RESUMEN: SUMA DE LAS 4 SEMANAS")
    titulos2 = ["Persona", "Cargo", "Semana 1 (Bs)", "Semana 2 (Bs)", "Semana 3 (Bs)", "Semana 4 (Bs)",
                "Horas del mes", "Total mes (Bs)"]
    primera = fila + 1
    resumen = resumen_mensual(pagos)
    fila = poner_tabla(hoja, primera, titulos2, resumen)
    tot = [0, 0, 0, 0, 0, 0]
    for r in resumen:
        for j in range(6):
            tot[j] = tot[j] + r[2 + j]
    poner_fila(hoja, fila, ["TOTAL", "", round(tot[0], 2), round(tot[1], 2), round(tot[2], 2), round(tot[3], 2),
                            round(tot[4], 1), round(tot[5], 2)], True)
    for fila_monto in range(primera + 1, fila + 1):
        for columna in (3, 4, 5, 6, 8):
            hoja.cell(row=fila_monto, column=columna).number_format = "#,##0.00"
    hoja.cell(row=fila + 2, column=1, value="TOTAL PAGO MENSUAL (4 semanas): Bs " + bs(tot[5])).font = Font(bold=True, size=12)
    notas = ["Sueldo base = horas de la semana × pago por hora (enfermeros/as Bs " + str(PAGO_ENFERMERO)
             + ", cuidadores/as Bs " + str(PAGO_CUIDADOR) + ").",
             "Se pagan dobles las horas de domingo, feriado y turno de noche (si coinciden dos casos, se paga una sola vez).",
             "Extra = horas dobles × pago por hora.     Total semana = sueldo base + extras.",
             "Total pago mensual = suma de las 4 semanas.     Solo cuentan las asistencias que ya tienen hora de salida."]
    if d["feriados"] == "":
        notas.append("Feriados: ninguno.")
    else:
        notas.append("Feriados: " + d["feriados"])
    fila = fila + 4
    for nota in notas:
        hoja.cell(row=fila, column=1, value=nota)
        fila = fila + 1
    # espacio para las firmas cuando se imprime la planilla
    hoja.cell(row=fila + 3, column=1, value="Elaborado por: ____________________")
    hoja.cell(row=fila + 3, column=5, value="Revisado por: ____________________")


def crear_excel_pagos(d, ruta):
    # arma un archivo Excel con una sola hoja: los pagos de las 4 semanas y el total mensual (para imprimir solo la planilla)
    libro = Workbook()
    hoja = libro.active
    hoja.title = "Pagos"
    excel_pagos(hoja, d)
    ajustar_hoja(hoja, 22)
    libro.save(ruta)


def crear_excel(d, ruta):
    # arma el archivo Excel con las 6 hojas y lo guarda en "ruta"
    libro = Workbook()
    hoja1 = libro.active                                   # el libro nuevo ya trae una hoja
    hoja1.title = "Porcentajes"
    hoja2 = libro.create_sheet("Matrices")
    hoja3 = libro.create_sheet("Horas trabajadas")
    hoja4 = libro.create_sheet("Promedio y derivada")
    hoja5 = libro.create_sheet("Donaciones")
    hoja6 = libro.create_sheet("Pagos")
    excel_porcentajes(hoja1, d)
    excel_matrices(hoja2, d)
    excel_horas(hoja3, d)
    excel_derivada(hoja4, d)
    excel_donaciones(hoja5, d)
    excel_pagos(hoja6, d)
    for hoja in (hoja1, hoja2, hoja3, hoja4, hoja5):
        ajustar_hoja(hoja)
    ajustar_hoja(hoja6, 22)                                # la hoja de pagos tiene títulos más largos
    hoja4.column_dimensions["F"].width = 32                # esta hoja tiene una columna de texto más ancha
    libro.save(ruta)


def datos_para_excel(ent_fecha, ent_req, ventana, texto_feriados):
    # revisa la fecha y las personas por turno de la ventana de Reportes y lee los datos de la base de datos
    # (incluye los pagos de las 4 semanas, que usan los feriados escritos en la ventana)
    if not HAY_EXCEL:
        messagebox.showwarning("Falta Excel", "Falta instalar la librería openpyxl.\n"
                               "Abra el CMD y escriba:  pip install openpyxl", parent=ventana)
        return None
    f = fecha_valida(ent_fecha.get().strip())
    if f is None:
        messagebox.showwarning("Validación", "Fecha inválida. Use el formato AAAA-MM-DD.", parent=ventana)
        return None
    req = ent_req.get().strip()
    if not req.isdigit() or int(req) < 1:
        messagebox.showwarning("Validación", "Las personas por turno deben ser un número entero mayor a 0.",
                               parent=ventana)
        return None
    try:
        datos = leer_datos_mate(f, int(req))
        datos["pagos"] = leer_pagos(datos["lunes"], texto_feriados)     # se agregan los pagos (4 semanas desde ese lunes)
        datos["feriados"] = texto_feriados
        return datos
    except ValueError as e:                                # un feriado mal escrito
        messagebox.showwarning("Validación", str(e), parent=ventana)
        return None
    except Exception as e:
        mostrar_error(e)
        return None


def abrir_archivo(ruta, para_imprimir):
    # abre el archivo con Excel, o lo manda directo a la impresora (esto funciona en Windows)
    try:
        if para_imprimir:
            os.startfile(ruta, "print")
        else:
            os.startfile(ruta)
    except (AttributeError, OSError):
        messagebox.showinfo("Aviso", "No se pudo abrir el archivo automáticamente.\nEstá guardado en:\n" + ruta
                            + "\nÁbralo con Excel y, para imprimir, presione Ctrl + P.")


def abrir_reportes(padre, mate):
    # ventana de reportes: arriba la fecha, en medio un botón por cada campo de matemáticas, abajo la gráfica
    ventana_r = tk.Toplevel(padre)
    ventana_r.title("Reportes - Estadísticas")
    ventana_r.geometry("920x680")

    arriba = tk.Frame(ventana_r, padx=10, pady=8)
    arriba.pack(fill="x")
    tk.Label(arriba, text="Fecha de la semana (AAAA-MM-DD)").pack(side="left")
    ent_fecha = tk.Entry(arriba, width=12)
    ent_fecha.pack(side="left", padx=(5, 15))
    ent_fecha.insert(0, mate["fecha"].get())               # se parte de lo que está escrito en la pestaña Estadísticas
    tk.Label(arriba, text="Personas requeridas por turno").pack(side="left")
    ent_req = tk.Entry(arriba, width=5)
    ent_req.pack(side="left", padx=5)
    ent_req.insert(0, mate["req"].get())

    botones = tk.Frame(ventana_r, padx=10)
    botones.pack(fill="x")
    centro = tk.Frame(ventana_r)
    centro.pack(fill="both", expand=True, padx=10, pady=8)
    lienzo = tk.Canvas(centro, width=ANCHO_G, height=ALTO_G, bg="white", highlightthickness=1,
                       highlightbackground=AZUL)
    barra = ttk.Scrollbar(centro, orient="vertical", command=lienzo.yview)
    lienzo.configure(yscrollcommand=barra.set)
    barra.pack(side="right", fill="y")
    lienzo.pack(side="left", fill="both", expand=True)
    estado = {"pagina": pagina_porcentajes}                # cuál gráfica se está mostrando

    def dibujar(pagina=None):
        if pagina is not None:
            estado["pagina"] = pagina
        f = fecha_valida(ent_fecha.get().strip())
        if f is None:
            messagebox.showwarning("Validación", "Fecha inválida. Use el formato AAAA-MM-DD.", parent=ventana_r)
            return
        req = ent_req.get().strip()
        if not req.isdigit() or int(req) < 1:
            messagebox.showwarning("Validación", "Las personas por turno deben ser un número entero mayor a 0.",
                                   parent=ventana_r)
            return
        try:
            datos = leer_datos_mate(f, int(req))
        except Exception as e:
            mostrar_error(e)
            return
        lienzo.delete("all")                               # se borra la gráfica anterior
        alto_necesario = estado["pagina"](lienzo, datos)   # algunas gráficas devuelven el alto que necesitan
        lienzo.configure(scrollregion=(0, 0, ANCHO_G, max(ALTO_G, alto_necesario or 0)))
        lienzo.yview_moveto(0)

    lista = [("Porcentajes", pagina_porcentajes), ("Matrices", pagina_matrices),
             ("Horas trabajadas", pagina_horas), ("Promedio y derivada", pagina_derivada),
             ("Donaciones", pagina_donaciones)]
    for texto, pagina in lista:
        tk.Button(botones, text=texto, width=18, command=lambda p=pagina: dibujar(p)).pack(side="left", padx=3)
    tk.Button(botones, text="Actualizar", width=10, command=dibujar).pack(side="left", padx=(15, 3))
    # ---- parte contable: pago al personal (la gráfica se dibuja con la función pagina_pagos) ----
    def pagina_pagos_ventana(c, datos):
        # pasa a pagina_pagos los feriados que están escritos en la caja de abajo
        return pagina_pagos(c, datos, ent_feriados.get().strip())

    def mostrar_pagos():
        dibujar(pagina_pagos_ventana)                      # dibujar revisa la fecha, lee los datos y muestra la tabla

    # ---- Excel: descargar e imprimir ----
    # solo_pagos=False -> el reporte completo (6 hojas).  solo_pagos=True -> solo la hoja de pagos (4 semanas y total mensual)
    def descargar(solo_pagos=False):
        datos = datos_para_excel(ent_fecha, ent_req, ventana_r, ent_feriados.get().strip())
        if datos is None:                                  # hubo un error o falta openpyxl
            return
        if solo_pagos:
            nombre = "pagos_mensual_hogar_" + datos["lunes"].strftime("%d-%m-%Y") + ".xlsx"
        else:
            nombre = "reporte_hogar_" + datos["lunes"].strftime("%d-%m-%Y") + ".xlsx"
        ruta = filedialog.asksaveasfilename(parent=ventana_r, title="Guardar reporte", initialfile=nombre,
                                            defaultextension=".xlsx", filetypes=[("Archivo de Excel", "*.xlsx")])
        if ruta == "":                                     # la persona cerró la ventana sin guardar
            return
        try:
            if solo_pagos:
                crear_excel_pagos(datos, ruta)
            else:
                crear_excel(datos, ruta)
        except PermissionError:
            messagebox.showerror("Error", "No se pudo guardar. Si ese archivo está abierto en Excel, ciérrelo "
                                 "e intente otra vez.", parent=ventana_r)
            return
        except Exception as e:
            messagebox.showerror("Error", "No se pudo crear el Excel: " + str(e), parent=ventana_r)
            return
        if messagebox.askyesno("Listo", "El reporte se guardó en:\n" + ruta + "\n\n¿Quiere abrirlo ahora?",
                               parent=ventana_r):
            abrir_archivo(ruta, False)

    def imprimir(solo_pagos=False):
        datos = datos_para_excel(ent_fecha, ent_req, ventana_r, ent_feriados.get().strip())
        if datos is None:
            return
        if solo_pagos:
            pregunta = "¿Mandar los pagos (4 semanas y total mensual) a la impresora?"
            nombre = "pagos_hogar_"
        else:
            pregunta = "¿Mandar el reporte a la impresora?"
            nombre = "reporte_hogar_"
        if not messagebox.askyesno("Imprimir", pregunta, parent=ventana_r):
            return
        # el archivo se guarda en la carpeta temporal de la computadora, solo para imprimirlo
        ruta = os.path.join(tempfile.gettempdir(), nombre + datetime.now().strftime("%H%M%S") + ".xlsx")
        try:
            if solo_pagos:
                crear_excel_pagos(datos, ruta)
            else:
                crear_excel(datos, ruta)
        except Exception as e:
            messagebox.showerror("Error", "No se pudo crear el Excel: " + str(e), parent=ventana_r)
            return
        abrir_archivo(ruta, True)

    def descargar_pagos():
        descargar(True)

    def imprimir_pagos():
        imprimir(True)

    fila_excel = tk.Frame(ventana_r, padx=10)
    fila_excel.pack(fill="x", before=centro)               # before=centro: la fila queda arriba del cuadro de la gráfica
    tk.Label(fila_excel, text="Reporte en Excel:").pack(side="left")
    tk.Button(fila_excel, text="Descargar Excel", width=16, command=descargar).pack(side="left", padx=(8, 3))
    tk.Button(fila_excel, text="Imprimir", width=10, command=imprimir).pack(side="left", padx=3)

    fila_pagos = tk.Frame(ventana_r, padx=10)
    fila_pagos.pack(fill="x", before=centro)
    tk.Label(fila_pagos, text="Parte contable (4 semanas desde la fecha):").pack(side="left")
    tk.Button(fila_pagos, text="Pagos del personal", width=16, command=mostrar_pagos).pack(side="left", padx=(8, 8))
    tk.Label(fila_pagos, text="Feriados (MM-DD, coma):").pack(side="left")
    ent_feriados = tk.Entry(fila_pagos, width=14)          # ejemplo: 12-25, 01-01
    ent_feriados.pack(side="left", padx=(4, 8))
    tk.Button(fila_pagos, text="Descargar pagos", width=15, command=descargar_pagos).pack(side="left", padx=3)
    tk.Button(fila_pagos, text="Imprimir pagos", width=13, command=imprimir_pagos).pack(side="left", padx=3)

    dibujar()                                              # al abrir, se muestran los porcentajes


# ============================================================
# 6) LOGIN
# ============================================================
def login():
    usuario = entry_user.get().strip()
    clave = entry_pass.get().strip()
    if usuario == "" or clave == "":
        messagebox.showwarning("Aviso", "Escriba usuario y contraseña")
        return
    # la contraseña se guarda encriptada, por eso se encripta igual antes de compararla
    clave_hash = hashlib.sha256(clave.encode()).hexdigest()
    try:
        fila = ejecutar("select id_personal, estado from usuario "
                        "where nombre_usuario = %s and contrasena = %s",
                        (usuario, clave_hash), True)
    except Exception as e:
        messagebox.showerror("Error", "No se pudo conectar: " + str(e))
        return
    if not fila:                                           # no se encontró ningún usuario con esos datos
        messagebox.showerror("Error", "Usuario o contraseña incorrectos")
    elif fila[0][1] != "activo":                           # fila[0][1] es el estado
        messagebox.showerror("Error", "El usuario está inactivo")
    else:
        ventana_login.destroy()                            # se cierra el login
        abrir_principal(fila[0][0])                        # se abre el sistema (fila[0][0] = id_personal)


# ============================================================
# 7) VENTANA PRINCIPAL: aquí se crean todas las pestañas
# ============================================================
def abrir_principal(id_personal):
    ventana = tk.Tk()
    pintar(ventana)
    ventana.title("Hogar San Ramón")
    cuaderno = ttk.Notebook(ventana)                       # el cuaderno contiene todas las pestañas
    cuaderno.pack(padx=20, pady=20)
    modulos = {}                                           # nombre de la pestaña -> su diccionario "m"

    modulos["Residentes"] = crear_modulo(
        cuaderno, "Residentes",
        [("CI (6 a 8 números + extensión opcional, ej. 1A)", "texto", None),
         ("Nombres", "texto", None),
         ("Apellidos", "texto", None),
         ("Fecha nac. (AAAA-MM-DD)", "texto", None),
         ("Habitación (número de 1 a 300)", "texto", None),
         ("Cama (máx. 4 por habitación)", "lista", ["a", "b", "c", "d"])],
        ["CI", "Nombres", "Apellidos", "Fecha nac.", "Habitación", "Cama"],
        "select r.id_residente, r.ci_residente, r.nombres, r.apellidos, r.fecha_nac, "
        "h.numero, r.cama "
        "from residente r join habitacion h on r.id_habitacion = h.id_habitacion order by r.id_residente",
        validar_residente,
        "insert into residente (ci_residente, nombres, apellidos, fecha_nac, id_habitacion, cama) "
        "values (%s, %s, %s, %s, %s, %s)",
        "update residente set ci_residente=%s, nombres=%s, apellidos=%s, fecha_nac=%s, id_habitacion=%s, cama=%s "
        "where id_residente=%s",
        "delete from residente where id_residente=%s",
        preparar=preparar_residente)

    # el responsable del cuidado es quien inició sesión (id_personal)
    modulos["Cuidados"] = crear_modulo(
        cuaderno, "Cuidados",
        [("Residente", "lista",
          "select id_residente, concat(nombres,' ',apellidos,' (CI ',ci_residente,')') from residente order by nombres"),
         ("Descripción (10-250)", "texto", None),
         ("Horarios (HH:MM, hasta 4 separados por coma)", "texto", None)],
        ["Residente", "Descripción", "Horarios", "Registrado por"],
        "select c.id_cuidado, concat(r.id_residente,' - ',r.nombres,' ',r.apellidos,' (CI ',r.ci_residente,')'), "
        "c.descripcion, c.horario, concat(p.nombres,' ',p.apellidos) "
        "from cuidado c join residente r on c.id_residente = r.id_residente "
        "join personal p on c.id_personal = p.id_personal order by c.id_cuidado",
        validar_cuidado,
        "insert into cuidado (id_residente, descripcion, horario, id_personal) values (%s, %s, %s, %s)",
        "update cuidado set id_residente=%s, descripcion=%s, horario=%s where id_cuidado=%s",
        "delete from cuidado where id_cuidado=%s",
        preparar=preparar_cuidado, responsable=id_personal)

    modulos["Plan de atención"] = crear_modulo(
        cuaderno, "Plan de atención",
        [("Descripción (5-200)", "texto", None),
         ("Fecha inicio (2020-01-01 a 2030-12-31)", "texto", None),
         ("Fecha fin (opcional)", "texto", None),
         ("Residente", "lista", "select id_residente, concat(nombres,' ',apellidos) from residente order by nombres")],
        ["Descripción", "Inicio", "Fin", "Residente"],
        "select pl.id_plan, pl.descripcion, pl.fecha_inicio, pl.fecha_fin, "
        "concat(r.id_residente,' - ',r.nombres,' ',r.apellidos) "
        "from plan_atencion pl join residente r on pl.id_residente = r.id_residente order by pl.id_plan",
        validar_plan,
        "insert into plan_atencion (descripcion, fecha_inicio, fecha_fin, id_residente) values (%s, %s, %s, %s)",
        "update plan_atencion set descripcion=%s, fecha_inicio=%s, fecha_fin=%s, id_residente=%s where id_plan=%s",
        "delete from plan_atencion where id_plan=%s")

    modulos["Personal"] = crear_modulo(
        cuaderno, "Personal",
        [("Nombres", "texto", None),
         ("Apellidos", "texto", None),
         ("Teléfono (8 dígitos, empieza con 6 o 7)", "texto", None),
         ("Cargo", "lista", "select id_cargo, nombre_cargo from cargo order by nombre_cargo")],
        ["Nombres", "Apellidos", "Teléfono", "Cargo"],
        "select p.id_personal, p.nombres, p.apellidos, p.telefono, concat(c.id_cargo,' - ',c.nombre_cargo) "
        "from personal p join cargo c on p.id_cargo = c.id_cargo order by p.id_personal",
        validar_personal,
        "insert into personal (nombres, apellidos, telefono, id_cargo) values (%s, %s, %s, %s)",
        "update personal set nombres=%s, apellidos=%s, telefono=%s, id_cargo=%s where id_personal=%s",
        "delete from personal where id_personal=%s")

    # turnos = horarios fijos (Mañana, Tarde, Noche). El día en que trabaja cada persona se elige en "Asignación"
    modulos["Turnos"] = crear_modulo(
        cuaderno, "Turnos",
        [("Nombre (4-15)", "texto", None),
         ("Hora inicio (HH:MM)", "texto", None),
         ("Hora fin (HH:MM)", "texto", None)],
        ["Nombre", "Inicio", "Fin"],
        "select id_turno, nombre_turno, time_format(hora_inicio,'%H:%i'), time_format(hora_fin,'%H:%i') "
        "from turno order by hora_inicio",
        validar_turno,
        "insert into turno (nombre_turno, hora_inicio, hora_fin) values (%s, %s, %s)",
        "update turno set nombre_turno=%s, hora_inicio=%s, hora_fin=%s where id_turno=%s",
        "delete from turno where id_turno=%s")

    # asignación = qué día trabaja cada persona y en qué turno (la columna "Día" la calcula MySQL con weekday)
    modulos["Asignación"] = crear_modulo(
        cuaderno, "Asignación",
        [("Fecha (MM-DD o AAAA-MM-DD)", "texto", None),
         ("Personal", "lista", "select id_personal, concat(nombres,' ',apellidos) from personal order by nombres"),
         ("Turno", "lista", "select id_turno, nombre_turno from turno order by hora_inicio")],
        ["Fecha", "Personal", "Turno", "Día"],
        "select a.id_asignacion, a.fecha, concat(p.id_personal,' - ',p.nombres,' ',p.apellidos), "
        "concat(t.id_turno,' - ',t.nombre_turno), "
        "elt(weekday(a.fecha) + 1, 'lunes', 'martes', 'miércoles', 'jueves', 'viernes', 'sábado', 'domingo') "
        "from asignacion_turno a join personal p on a.id_personal = p.id_personal "
        "join turno t on a.id_turno = t.id_turno order by a.fecha desc, t.hora_inicio",
        validar_asignacion,
        "insert into asignacion_turno (fecha, id_personal, id_turno) values (%s, %s, %s)",
        "update asignacion_turno set fecha=%s, id_personal=%s, id_turno=%s where id_asignacion=%s",
        "delete from asignacion_turno where id_asignacion=%s",
        preparar=preparar_fecha)

    # asistencia = la fecha ya está en la asignación; aquí solo se anotan las horas reales de ingreso y salida
    modulos["Asistencia"] = crear_modulo(
        cuaderno, "Asistencia",
        [("Asignación (fecha | persona | turno)", "lista",
          "select a.id_asignacion, concat(a.fecha,' | ',p.nombres,' ',p.apellidos,' | ',t.nombre_turno) "
          "from asignacion_turno a join personal p on a.id_personal = p.id_personal "
          "join turno t on a.id_turno = t.id_turno order by a.fecha desc, t.hora_inicio"),
         ("Hora ingreso (HH:MM)", "texto", None),
         ("Hora salida (opcional, distinta al ingreso)", "texto", None),
         ("Motivo (solo si trabajó menos de 6 h)", "lista", ["", "licencia", "permiso", "emergencia"])],
        ["Asignación", "Ingreso", "Salida", "Motivo", "Horas trabajadas"],
        "select s.id_asistencia, "
        "concat(a.id_asignacion,' - ',a.fecha,' | ',p.nombres,' ',p.apellidos,' | ',t.nombre_turno), "
        "time_format(s.hora_ingreso,'%H:%i'), time_format(s.hora_salida,'%H:%i'), s.motivo, "
        "round(mod(time_to_sec(s.hora_salida) - time_to_sec(s.hora_ingreso) + 86400, 86400) / 3600, 1) "
        "from asistencia s join asignacion_turno a on s.id_asignacion = a.id_asignacion "
        "join personal p on a.id_personal = p.id_personal join turno t on a.id_turno = t.id_turno "
        "order by a.fecha desc, s.hora_ingreso",
        validar_asistencia,
        "insert into asistencia (id_asignacion, hora_ingreso, hora_salida, motivo) values (%s, %s, %s, %s)",
        "update asistencia set id_asignacion=%s, hora_ingreso=%s, hora_salida=%s, motivo=%s where id_asistencia=%s",
        "delete from asistencia where id_asistencia=%s")

    modulos["Donaciones"] = crear_modulo(
        cuaderno, "Donaciones",
        [("Fecha (MM-DD o AAAA-MM-DD)", "texto", None),
         ("Monto en Bs (mayor a 0, máx. 500000)", "texto", None),
         ("Tipo", "lista", ["dinero", "especie"]),
         ("Fuente", "lista", "select id_fuente, nombre_fuente from fuente_donacion order by nombre_fuente"),
         ("Donante (opcional)", "texto", None),
         ("Detalle (obligatorio si es especie)", "texto", None)],
        ["Fecha", "Monto", "Tipo", "Fuente", "Donante", "Detalle", "Registrado por"],
        "select d.id_donacion, d.fecha, d.monto, d.tipo, concat(fu.id_fuente,' - ',fu.nombre_fuente), "
        "d.donante, d.detalle, concat(p.nombres,' ',p.apellidos) "
        "from donacion d join fuente_donacion fu on d.id_fuente = fu.id_fuente "
        "join personal p on d.id_personal = p.id_personal order by d.fecha desc, d.id_donacion desc",
        validar_donacion,
        "insert into donacion (fecha, monto, tipo, id_fuente, donante, detalle, id_personal) "
        "values (%s, %s, %s, %s, %s, %s, %s)",
        "update donacion set fecha=%s, monto=%s, tipo=%s, id_fuente=%s, donante=%s, detalle=%s where id_donacion=%s",
        "delete from donacion where id_donacion=%s",
        preparar=preparar_donacion, responsable=id_personal)

    # la contraseña va al final y no se muestra en la tabla (por eso el select no la trae)
    modulos["Usuarios"] = crear_modulo(
        cuaderno, "Usuarios",
        [("Usuario (4-15)", "texto", None),
         ("Estado", "lista", ["activo", "inactivo"]),
         ("Rol", "lista", "select id_rol, nombre_rol from rol order by nombre_rol"),
         ("Personal", "lista", "select id_personal, concat(nombres,' ',apellidos) from personal order by nombres"),
         ("Contraseña (mínimo 8)", "clave", None)],
        ["Usuario", "Estado", "Rol", "Personal"],
        "select u.id_usuario, u.nombre_usuario, u.estado, concat(r.id_rol,' - ',r.nombre_rol), "
        "concat(p.id_personal,' - ',p.nombres,' ',p.apellidos) "
        "from usuario u join rol r on u.id_rol = r.id_rol join personal p on u.id_personal = p.id_personal "
        "order by u.id_usuario",
        validar_usuario,
        "insert into usuario (nombre_usuario, estado, id_rol, id_personal, contrasena) values (%s, %s, %s, %s, %s)",
        "update usuario set nombre_usuario=%s, estado=%s, id_rol=%s, id_personal=%s, contrasena=%s where id_usuario=%s",
        "delete from usuario where id_usuario=%s",
        preparar=preparar_usuario)

    mate = crear_pestana_matematicas(cuaderno)

    # el botón Reportes está SOLO dentro de la pestaña Estadísticas (ver crear_pestana_matematicas)

    def al_cambiar_pestana(evento):
        # al cambiar de pestaña se vuelven a leer sus datos (así las listas desplegables siempre están al día)
        nombre = cuaderno.tab(cuaderno.select(), "text")
        if nombre in modulos:
            refrescar(modulos[nombre])
        elif nombre == "Estadísticas":
            calcular_matematicas(mate)
    cuaderno.bind("<<NotebookTabChanged>>", al_cambiar_pestana)

    refrescar(modulos["Residentes"])                       # al abrir, se muestran los residentes
    ventana.mainloop()                                     # mantiene la ventana abierta


# ============================================================
# VENTANA DE LOGIN (es lo primero que se ve al ejecutar el programa)
# ============================================================
FONDO = BEBE                                          # color de fondo (una sola variable para todo)

ventana_login = tk.Tk()
pintar(ventana_login)
ventana_login.title("Hogar San Ramón")
ventana_login.geometry("900x600")
ventana_login.configure(bg=FONDO)

contenedor = tk.Frame(ventana_login, bg=FONDO)             # marco que agrupa todo y se centra en la ventana
contenedor.place(relx=0.5, rely=0.5, anchor="center")

# Imagen del abuelito: el archivo abuelito.png debe estar en la misma carpeta que este programa
ruta_imagen = os.path.join(os.path.dirname(os.path.abspath(__file__)), "imagen_login.png")
try:
    foto = tk.PhotoImage(file=ruta_imagen)                 # Tkinter lee la imagen PNG
    etiqueta_foto = tk.Label(contenedor, image=foto, bg=FONDO)
    etiqueta_foto.pack(pady=(0, 10))                       # la pone arriba del login
except tk.TclError:
    pass                                                   # si no encuentra la imagen, el login se muestra igual

# Títulos
tk.Label(contenedor, text="Hogar San Ramón", font=("Segoe UI", 24), bg=FONDO).pack()
tk.Label(contenedor, text="Casa de albergue de abuelitos y abuelitas",
         font=("Segoe UI", 15), bg=FONDO, fg=AZUL).pack(pady=(0, 25))

# Usuario y contraseña (show="*" oculta lo que se escribe)
tk.Label(contenedor, text="Usuario", bg=FONDO).pack(anchor="w")
entry_user = ttk.Entry(contenedor, width=38)
entry_user.pack(ipady=3)

tk.Label(contenedor, text="Contraseña", bg=FONDO).pack(anchor="w", pady=(14, 0))
entry_pass = ttk.Entry(contenedor, width=38, show="*")
entry_pass.pack(ipady=3)

# Botón Ingresar: al hacer clic llama a la función login()
ttk.Button(contenedor, text="Ingresar", command=login).pack(pady=(22, 0), ipadx=14, ipady=4)

ventana_login.mainloop()                                   # mantiene el login abierto hasta que se entre
