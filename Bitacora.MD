# 11,12-11-2026
Proyecto integrador en programación.
utlizando MySQL Workbench creamos la base de datos para el hogar san ramon des pues de haber creado isismos las tablas que en total eran 6
eran cuidados, personal, turno, usuario, residente y asistencia con claramente con sus respectivos atributos y las claves foráneas creando así ya la base de datos
|tablas       |atributos                                                                             |
|-------------|--------------------------------------------------------------------------------------|
| cuidado     | id_cuidado,descripcion,horario,id_personal,id_residente                              |  
| personal    | id_personal,nombre,apellidos,cargo,telefoono                                         |
| turno       | id_turno,fecha;hora,id_personal,id_asitencia                                         |
| usuario     | id_usuario,nombre,contraseña,rol,estado                                              |
| resisdente  | id_residente,ci_residente,nombre,fecha_nac,num_habitacion,estado_salud,plan_atencion |
| asistencia  | id_asistencia,fecha,hora_ingreso,hora_salida,id_personal                             |


# 13-11-2026

ya despues de crear la base de datos lo normalizamos con las 3 normas primero lo convertimos en valores atomicos sin grupos repetivos y
con clave primaria y algunas correcciones que se realizo después hicimos que cada tabla tenga una llave primaria y quitamos los atributos que
dependen de otro atributo y no directamente de la clave primaria y al implmentar las normas nos dio el resultado de 10 tablas y son :
|tablas       |atributos                                                                        |
|-------------|---------------------------------------------------------------------------------|
| cuidado          | PK id_cuidado,descripcion,horario,FK id_personal,FK id_residente           |  
| personal         | PK id_personal,nombres,apellidos,telefono,FK id_cargo                      |
| cargo            | PK id_cargo,nombre_cargo                                                   |
| turno            | PK id_turno,fecha,hora_inicio,hora_fin,id_personal                         |
| usuario          | PK id_usuario,nombre_usuario,contraseña,estado,FK id_rol,FK id_personal    |
| resisdente       | PK id_residente,ci_residente,nombres,apellidos,fecha_nac,FK id_habitacion  |
| asistencia       | PK id_asistencia,hora_ingreso,hora_salida,FK id_turno                      |
| plan de atencion | PK id_plan,descripcion,fecha_inicio,fecha_fin,FK id_residente              |
| rol              | PK id_rol,nombre_rol                                                       |
| habitacion       | PK id_habitacion,numero                                                    |


# 14-11-2026
ya este dia vinculamos el MySQL Workbench con python mediante el siguinte comando:
import mysql.connector

con = mysql.connector.connect(
    host="localhost",
    port=3306,
    user="root",
    password="#########",
    database="hogar_san_ramon")
print("Conectado a MySQL")

cur = con.cursor()
cur.execute("SHOW TABLES")
for tabla in cur.fetchall():
    print(tabla[0])

con.close()
ya al realizar la vinculación realizamos los últimos arreglos de base de datos

# 15-11-2026
ya al terminar de arreglar algunos errores se hizo la ventanas con Python Ttinker y MySQL la primera ventana con 5 cajas para escribir
(carnet, nombre, apellidos, fecha de nacimiento y numero de habitación) y un botón para guardar al colocar en la cajas los datos se guardan automáticamente y si hay algunos errores hay una ventana dice error falta colocar restricciones a las cjas para que coloquen la informacion necesaria

# 19-11-2026
el dia de hoy colocamos limitaciones a las ventanas para que coloquen lo indicado en las ventanas y en la base de datos igual colocamos las restricciones para que no haiga ningún inconveniente en la base de datos la caja de nombre tiene un mínimo de 3 letras y un máximo de 15 letras y colocar fechas antes del 2000

# 20-11-2026
integramos ventanas nuevas al prototipo una ventana de login que permite entrar solo el administrador pueda ingresar con su usuario y su contraseña y Cuidados que de cada residente se busca por CI con descripción 
y horario y la ultima ventana es planes de atención de un residente que tiene fecha de inicio y fecha de fin opcional y salió falto colocar las restricciones necesarias pero aparte presento algunos fallos y lo estamos arreglando

# 22-11-2026
 al corregirlo y arreglar los fallos le colocamos restricciones y se ejecutarlo con éxito asimos las demás ventanas que son 3 y son personal que tiene las cajas de  Nombres, apellidos, teléfono y cargo la siguiente ventana es turnos y lleva las
cajas de Fecha, hora de inicio, hora de fin y persona asignada y la ultima ventana es asistencia  que tiene las cajas de Hora de ingreso y de salida (opcional) de un turno salió con éxito pero fallo en la restricciones y lo estamos viendo

# 25-11-2026
en el día de hoy después de realizar las restricciones realizamos la ultimas ventana creo que es el de matemáticas que es un análisis de la semana y designación de turnos y también se agrego la parte del aporte de las matemáticas en nuestro programa de Python. interfaz grafica final.
# 26-11-2026
en el día de hoy se corrigió las tablas y se modifico la base de datos creando y llevando el código a uno nuevo por algunas fallas que hubo en la aplicación que utilizamos para crear nuestra base de datos en la nube y posteriormente se modifico algunas de las fallas que notamos en el programa y base de datos como la fecha de inicio en plan de atención, colocar limites, pusimos los demás campos en el cargo como cuidador, enfermero, doctor, etc. y solo un horario por día para que no se repita y demás y así demás cambios. 

# 04-12-2026
hoy ya estábamos terminando todo solo nos hacia falta el repositorio ya que ya habíamos acabado con el MySQL las tablas ya funcionaban desde el numero que les correspondía a las habitaciones y esas mismas habitaciones y luego el diagrama donde seria todo el adjuntado del sitema también lo de Python ya acabamos desde los datos de los ancianos cuidadores y enfermeros luego los horarios de los médicos cuidadores su hora para dar el medicamento a los ancianitos y de los ancianos su hora para consumir sus medicamentos luego los datos del anciano y el número de habitación que le toca a cada anciano para que funcione el albergue su fecha de cuando ingreso al albergue San Ramon y por parte de los médicos casi los mismo solo cuando fueron contratados 

# Dato extra_(11,18,27-11-2026)
Primeramente utilizamos para crear la base de datos el pc de un integrante del grupo y al ver que los compañeros no podrían conectarse desde casa. Fue así que utilizamos FreeSQl de la empresa de Francia lo cual era rápido no era retardado como el anterior pero lo malo fue que la duración gratuito era como un lapso de prueba gratuita y se colgó en la segunda semana no nos percatamos de eso. Así mismo decidimos cambiar de nube para nuestra base de datos lo cual esa nube pertenecía a una de las empresas en Tokio el que era gratuito pero al momento de pasar los datos códigos y demás y al rato de hacer correr el programa tardaba milésimas de segundos lo cual hacia que el programa tarde en correr por la razón de que la información iba hasta el sistema de la empresa luego volvía y era retardado lo cual se llamaba TiDB Cloud. Por lo tanto decidimos buscar otra nube para cambiar nuestra base de datos y lo cual este se llamaba clever cloud perteneciente a una de las empresas en parís lo cual se nos hizo mas cercano y por lo tanto cambiamos ahí y una vez traspasado los datos códigos y demás observamos que nuestro programa ya corría mas rápido y respondía con mayor rapidez es así que nos quedamos con esa nube. Por esa misma razón dedujimos que nuestro programa tardaba por la nube de base de datos y según su distancia.

# 03-12-2026 
El día de hoy realizamos mas validación con las correcciones de las tablas y programación y el docente pidió scripts de solo insert into para agregar o poner datos a las tablas directamente, también dijo que tiene que existir la parte de reportes para poder ver algunas graficas y demas.
posteriormente se procedió a la revisión de las clonaciones de nuestro repositorio de Git Hub.
Se agrego la tabla de asignación de turnos y también se hizo la validación de ellos y fuentes de donación y así también revisar la tabla de donaciones validaciones como tal.

# 04-12-2026
el día de hoy se dividió la parte de matemáticas con los reportes así ver también los cálculos del porcentaje y demás. se cambio en los residentes la parte de extensión de los ci para que puedan poner así es opcional se modifico la parte de la imagen del login que anteriormente se venia realizando y hoy lo añadimos como tal y se modifico las partes del programa y base de datos. así se quedo con el programa y base de datos conectado y ya con imagen en el login ósea la cara del software nuevas ventanas de donación y asignación y con la parte de reportes. 

# 10-12-2026
el día de hoy realizamos las correcciones finales al programa la parte de matemática lo cambiamos de nombre y le colocamos estadística también realizamos las ultimas pruebas con la parte de reportes para ver si todo cuadre y también realizamos la conexión de la hoja de Excel con el sistema con la parte de reportes y ultimo le colocamos colocare a la ventanas colocamos en el fondo el color celeste cada pestaña tiene color azul asa para que el programa sea presentable y lo probamos todo el programa y fue un éxito ya no resulto errores 
