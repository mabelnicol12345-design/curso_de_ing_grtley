import argparse
from servidor import db, iniciar
p=argparse.ArgumentParser(description="Consulta local de registros (solo datos ficticios)")
p.add_argument("--contacto",action="store_true")
args=p.parse_args()
iniciar()
with db() as con:
    if args.contacto:
        filas=con.execute("SELECT codigo,nombre,correo,asunto,mensaje FROM consultas ORDER BY id DESC")
    else:
        filas=con.execute("SELECT c.codigo,c.paciente,p.nombre,c.fecha,c.hora,c.estado FROM citas c JOIN profesionales p ON p.id=c.profesional_id ORDER BY c.fecha,c.hora")
    for f in filas: print(" | ".join(str(v) for v in f))
