"""Pruebas del servidor local usando una base temporal sin tocar datos existentes."""
import tempfile, threading, urllib.request, urllib.error, json
from datetime import date, timedelta
from pathlib import Path
import servidor
with tempfile.TemporaryDirectory() as tmp:
    servidor.DB=Path(tmp)/"pruebas.db"; servidor.iniciar()
    http=servidor.ThreadingHTTPServer(("127.0.0.1",0),servidor.Handler)
    thread=threading.Thread(target=http.serve_forever,daemon=True);thread.start()
    base=f"http://127.0.0.1:{http.server_port}"
    def get(path):
        with urllib.request.urlopen(base+path) as r:return r.status,r.read()
    def post(path,data):
        req=urllib.request.Request(base+path,data=json.dumps(data).encode(),headers={"Content-Type":"application/json"})
        try:
            with urllib.request.urlopen(req) as r:return r.status,json.load(r)
        except urllib.error.HTTPError as e:return e.code,json.load(e)
    try:
        for page in ("index","nosotros","servicios","profesionales","citas","contacto"):
            status,content=get("/"+page+".html");assert status==200 and b'<main' in content
            print("OK HTML:",page)
        assert get("/css/estilos.css")[0]==200
        assert get("/js/app.js")[0]==200
        assert get("/img/atencion.jpg")[0]==200
        print("OK archivos estaticos")
        pros=json.loads(get("/api/profesionales")[1]);assert len(pros)==4
        f=date.today()+timedelta(days=1)
        while f.weekday()>4:f+=timedelta(days=1)
        ruta=f"/api/horarios?profesional=1&fecha={f}"
        horas=json.loads(get(ruta)[1]);assert len(horas)==8
        data={"nombre":"Paciente Prueba","correo":"prueba@example.test","telefono":"900000000","profesional":1,"fecha":str(f),"hora":horas[0]}
        status,r=post("/api/citas",data);assert status==201 and r["codigo"]
        assert post("/api/citas",data)[0]==409
        assert data["hora"] not in json.loads(get(ruta)[1])
        print("OK cita guardada, bloqueo de horario duplicado y disponibilidad actualizada")
        assert post("/api/citas",dict(data,correo="incorrecto"))[0]==400
        assert post("/api/contacto",{"nombre":"Demo Usuario","correo":"demo@example.test","asunto":"Consulta de prueba","mensaje":"Este mensaje verifica el formulario."})[0]==201
        with servidor.db() as con:
            assert con.execute("SELECT COUNT(*) FROM citas").fetchone()[0]==1
            assert con.execute("SELECT COUNT(*) FROM consultas").fetchone()[0]==1
        print("OK validacion de servidor y persistencia SQL")
        try:get("/sql/centro_medico.db");raise AssertionError("DB publica")
        except urllib.error.HTTPError as e:assert e.code==404
        print("OK base de datos no expuesta en el sitio")
        print("TODAS LAS PRUEBAS SUPERADAS")
    finally:http.shutdown();http.server_close();thread.join()
