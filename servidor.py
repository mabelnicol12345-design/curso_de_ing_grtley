"""Servidor local educativo: Python 3, SQLite y biblioteca estándar."""
import os, re, json, sqlite3, secrets
from datetime import date
from contextlib import contextmanager
from pathlib import Path
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

ROOT = Path(__file__).resolve().parent
DB = ROOT / "sql" / "centro_medico.db"
SCHEMA = ROOT / "sql" / "centro_medico.sql"
PUBLIC = {"/index.html","/nosotros.html","/servicios.html","/profesionales.html","/citas.html","/contacto.html"}
@contextmanager
def db():
    con = sqlite3.connect(DB, timeout=10)
    try:
        con.row_factory = sqlite3.Row
        con.execute("PRAGMA foreign_keys=ON")
        with con:
            yield con
    finally:
        con.close()
def iniciar():
    with db() as con:
        con.executescript(SCHEMA.read_text(encoding="utf-8-sig"))
def fecha_valida(s):
    try:
        d = date.fromisoformat(s)
        return d.isoformat() == s and d >= date.today() and d.weekday() < 5 and (d-date.today()).days <= 90
    except (ValueError, TypeError):
        return False
def tramos(p):
    start = int(p["horario"][:2])
    return [f"{h:02d}:{m:02d}" for h in range(start,start+4) for m in (0,30)]
def disponibles(con, pid, fecha):
    p=con.execute("SELECT * FROM profesionales WHERE id=?",(pid,)).fetchone()
    if not p or not fecha_valida(fecha): return []
    usados = {r[0] for r in con.execute("SELECT hora FROM citas WHERE profesional_id=? AND fecha=? AND estado<>'Cancelada'",(pid,fecha))}
    return [h for h in tramos(p) if h not in usados]
def correo_ok(s): return len(s)<=120 and re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+",s)
def campo(d,k,n=120):
    v = d.get(k,"")
    return v.strip() if isinstance(v,str) and len(v.strip())<=n else ""
class Handler(SimpleHTTPRequestHandler):
    def __init__(self,*a,**kw): super().__init__(*a,directory=str(ROOT),**kw)
    def end_headers(self):
        self.send_header("X-Content-Type-Options","nosniff")
        self.send_header("Referrer-Policy","same-origin")
        super().end_headers()
    def respuesta(self, status, data):
        b=json.dumps(data,ensure_ascii=False).encode()
        self.send_response(status); self.send_header("Content-Type","application/json; charset=utf-8")
        self.send_header("Content-Length",str(len(b))); self.send_header("Cache-Control","no-store"); self.end_headers(); self.wfile.write(b)
    def acceso_estatico(self):
        path=urlparse(self.path).path
        if path=="/": self.path="/index.html"; return True
        if path in PUBLIC: return True
        return bool(re.fullmatch(r"/(?:css|js|img)/[a-zA-Z0-9_.-]+", path))
    def do_HEAD(self):
        if self.acceso_estatico(): super().do_HEAD()
        else: self.send_error(404)
    def do_GET(self):
        u=urlparse(self.path); q=parse_qs(u.query)
        if u.path=="/api/profesionales":
            with db() as con:
                rows=con.execute("SELECT p.id,p.nombre,p.horario,p.dias,e.nombre AS especialidad FROM profesionales p JOIN especialidades e ON e.id=p.especialidad_id ORDER BY p.id").fetchall()
                return self.respuesta(200,[dict(r) for r in rows])
        if u.path=="/api/horarios":
            try: pid=int(q.get("profesional",["0"])[0]); f=q.get("fecha",[""])[0]
            except ValueError: return self.respuesta(400,{"error":"Profesional inválido."})
            with db() as con: return self.respuesta(200,disponibles(con,pid,f))
        if self.acceso_estatico(): return super().do_GET()
        self.send_error(404)
    def do_POST(self):
        path=urlparse(self.path).path
        if path not in ("/api/citas","/api/contacto"): return self.respuesta(404,{"error":"Ruta no encontrada."})
        if self.headers.get("Origin") and self.headers["Origin"] != "http://"+self.headers.get("Host",""):
            return self.respuesta(403,{"error":"Origen no permitido."})
        try:
            n=int(self.headers.get("Content-Length","0"))
            if not 0<n<=8192: raise ValueError()
            if "application/json" not in self.headers.get("Content-Type",""): raise ValueError()
            d=json.loads(self.rfile.read(n))
            if not isinstance(d,dict): raise ValueError()
        except (ValueError,UnicodeDecodeError): return self.respuesta(400,{"error":"Datos inválidos."})
        nombre=campo(d,"nombre"); correo=campo(d,"correo")
        if len(nombre)<3 or not correo_ok(correo): return self.respuesta(400,{"error":"Revisa tu nombre y correo."})
        codigo=("CMJ-" if path.endswith("citas") else "CON-")+secrets.token_hex(4).upper()
        try:
            with db() as con:
                if path.endswith("citas"):
                    tel=campo(d,"telefono",15); f=campo(d,"fecha",10); h=campo(d,"hora",5)
                    try: pid=int(d.get("profesional",0))
                    except (ValueError,TypeError): pid=0
                    if not re.fullmatch(r"[0-9+ -]{7,15}",tel) or not fecha_valida(f):
                        return self.respuesta(400,{"error":"Verifica el teléfono y la fecha (lunes a viernes, próximos 90 días)."})
                    con.execute("BEGIN IMMEDIATE")
                    if h not in disponibles(con,pid,f):
                        return self.respuesta(409,{"error":"Horario no disponible. Selecciona otro."})
                    con.execute("INSERT INTO citas(codigo,paciente,correo,telefono,profesional_id,fecha,hora) VALUES(?,?,?,?,?,?,?)",(codigo,nombre,correo,tel,pid,f,h))
                else:
                    asunto=campo(d,"asunto",100); msg=campo(d,"mensaje",800)
                    if len(asunto)<3 or len(msg)<10: return self.respuesta(400,{"error":"Completa el asunto y un mensaje de al menos 10 caracteres."})
                    con.execute("INSERT INTO consultas(codigo,nombre,correo,asunto,mensaje) VALUES(?,?,?,?,?)",(codigo,nombre,correo,asunto,msg))
            return self.respuesta(201,{"codigo":codigo,"mensaje":"Solicitud registrada correctamente."})
        except sqlite3.IntegrityError: return self.respuesta(409,{"error":"No se pudo registrar. Intenta otro horario."})
        except sqlite3.Error: return self.respuesta(500,{"error":"No se pudo guardar. Inténtalo nuevamente."})
if __name__=="__main__":
    iniciar()
    port=int(os.environ.get("PORT","8000"))
    print(f"Centro Médico Juli: http://127.0.0.1:{port}",flush=True)
    ThreadingHTTPServer(("127.0.0.1",port),Handler).serve_forever()

