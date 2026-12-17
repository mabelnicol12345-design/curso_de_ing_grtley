CENTRO MEDICO JULI - PROYECTO INTEGRADOR FINAL
Instituto de Educación Superior Público Juli
Unidad didáctica: Fundamentos de Desarrollo Web
Proyecto educativo ficticio. No representa un establecimiento médico real.

1. EJECUTAR EN WINDOWS
- Extrae completamente el ZIP.
- Necesitas Python 3.10 o superior (sin librerías adicionales).
- Abre INICIAR.bat. No cierres la ventana del servidor.
- Abre http://127.0.0.1:8000 en el navegador.
- Alternativa: abre CMD dentro de esta carpeta y escribe:
    python servidor.py
  Si tu equipo utiliza el lanzador de Windows:
    py -3 servidor.py
- Para detener el servidor, vuelve a la ventana de CMD y pulsa Ctrl+C.
- Si el puerto 8000 está ocupado, escribe en CMD:
    set PORT=8001
    python servidor.py
  Visita http://127.0.0.1:8001.

IMPORTANTE: no abras index.html directamente con doble clic si quieres que
funcionen las citas y el formulario. El servidor local es indispensable.
La carpeta incluye un motor SQL SQLite (no MySQL ni XAMPP).

2. PROBAR LA FUNCIONALIDAD
- En Profesionales, elige un profesional.
- En la página Citas, usa una fecha hábil futura dentro de 90 días.
- Selecciona una hora y llena solamente datos ficticios.
- Ejemplo: Ana Prueba, 900000000, ana@example.test.
- Registra y guarda el código presentado. El estado inicial es Solicitada.
- Intenta el mismo horario: ya no estará disponible.
- En Contacto, envía un mensaje ficticio; el sistema devuelve un código.
- Consulta registros desde CMD:
    python ver_registros.py
    python ver_registros.py --contacto
- Ejecuta las pruebas automáticas:
    python pruebas.py
  Las pruebas utilizan una base temporal independiente, no tu base real.

3. SQL
sql/centro_medico.sql: esquema, claves, índice único y datos iniciales.
sql/centro_medico.db: archivo SQLite creado automáticamente.
Puedes abrir el .db con un visor de SQLite si ya tienes uno instalado.
El servidor lo inicializa al arrancar; las citas se guardan entre sesiones.
Tablas: especialidades, profesionales, citas, consultas.
No se transmite información a servicios externos.

4. ARCHIVOS
index.html         Inicio
nosotros.html      Identidad, misión, visión, ubicación referencial
servicios.html     Especialidades
profesionales.html Profesionales y horarios
citas.html         Solicitudes de cita y disponibilidad
contacto.html      Consultas
css/estilos.css    Estilos, Grid, Flexbox, media queries
js/app.js          Navegación móvil, formularios y API
img/atencion.jpg   Imagen generada para el proyecto, optimizada
servidor.py        API HTTP y motor SQL
ver_registros.py   Consulta de registros desde CMD
pruebas.py         Pruebas automatizadas
documentacion/     Planificación, wireframes, informe y sustentación
evidencias/        Registro de pruebas HTTP y guía para capturas

5. PUBLICACION EN GITHUB (requisito del PDF)
Crea un repositorio nuevo en GitHub desde tu propia cuenta.
Puedes subir la carpeta de proyecto (no el ZIP) por la opción Add file/Upload
files. Revisa .gitignore: nunca publiques una base con registros personales.
Incluye HTML, CSS, JS, servidor.py, SQL, documentación y evidencias.
Alternativamente, con Git instalado:
    git init
    git add .
    git commit -m "Proyecto integrador Centro Médico Juli"
    git branch -M main
    git remote add origin URL_DE_TU_REPOSITORIO
    git push -u origin main
Sustituye URL_DE_TU_REPOSITORIO por la dirección real.
No se ha subido a GitHub porque se necesita tu cuenta y repositorio.
GitHub Pages puede servir HTML/CSS/JS, pero NO ejecuta Python/SQLite:
para mostrar la funcionalidad completa usa el servidor local.

6. ALCANCE Y PRIVACIDAD
Aplicación académica local, no lista para uso clínico real. Los profesionales,
la institución y los horarios son ficticios. No ingreses datos reales.
No envía correos ni confirma citas reales. Las reservas son solicitudes.
No uses el servidor en Internet; está vinculado exclusivamente a 127.0.0.1.

