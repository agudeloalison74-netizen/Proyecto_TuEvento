"""Verificacion rapida de un despliegue de TuEvento (solo libreria estandar).

Uso:
    python scripts/verificar_despliegue.py https://tuevento-api.vercel.app \
        --frontend https://tuevento.vercel.app

No necesita credenciales y no modifica datos. Termina con codigo 1 si
alguna comprobacion critica falla.
"""

import argparse
import json
import sys
import urllib.error
import urllib.request

OK, FALLO, AVISO = "[ OK ]", "[FALLO]", "[AVISO]"
fallos = 0


def pedir(url, metodo="GET", datos=None, cabeceras=None):
    cuerpo = json.dumps(datos).encode() if datos is not None else None
    cab = {"Content-Type": "application/json", **(cabeceras or {})}
    req = urllib.request.Request(url, data=cuerpo, method=metodo, headers=cab)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, dict(r.headers), r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers), e.read().decode("utf-8", "replace")
    except Exception as e:  # red, DNS, TLS...
        return 0, {}, str(e)


def comprobar(nombre, condicion, detalle="", critico=True):
    global fallos
    if condicion:
        print(f"{OK} {nombre}")
    else:
        print(f"{FALLO if critico else AVISO} {nombre}  {detalle}")
        if critico:
            fallos += 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("api", help="URL base del backend, p. ej. https://tuevento-api.vercel.app")
    ap.add_argument("--frontend", help="URL del frontend, para probar CORS")
    a = ap.parse_args()
    api = a.api.rstrip("/")

    c, _, cuerpo = pedir(f"{api}/api/v1/health")
    comprobar("Backend responde y la base de datos conecta", c == 200 and '"ok"' in cuerpo,
              f"(HTTP {c}: {cuerpo[:120]})")

    c, _, cuerpo = pedir(f"{api}/api/v1/categorias/")
    try:
        n = len(json.loads(cuerpo))
    except Exception:
        n = -1
    comprobar("Catalogo de categorias cargado (seed ejecutado)", c == 200 and n > 0,
              f"(HTTP {c}, {n} categorias; ¿ejecutaste 8_SEED_PRODUCCION.sql?)")

    c, _, cuerpo = pedir(f"{api}/api/v1/departamentos/")
    try:
        n = len(json.loads(cuerpo))
    except Exception:
        n = -1
    comprobar("Departamentos cargados", c == 200 and n >= 30, f"(HTTP {c}, {n})")

    c, _, _ = pedir(f"{api}/api/v1/usuarios/")
    comprobar("Listado de usuarios exige autenticacion", c in (401, 403), f"(HTTP {c})")

    c, _, _ = pedir(f"{api}/api/v1/usuarios/auth/login", "POST",
                    {"correo_usuario": "admin.demo@example.com",
                     "contrasena_usuario": "DemoTuEvento2026!"})
    comprobar("La cuenta demo de administrador NO existe", c in (401, 404),
              f"(HTTP {c}: ¡se cargaron los datos demo en produccion!)")

    c, _, _ = pedir(f"{api}/docs")
    comprobar("Documentacion /docs oculta en produccion", c == 404,
              f"(HTTP {c})", critico=False)

    if a.frontend:
        origen = a.frontend.rstrip("/")
        c, cab, _ = pedir(f"{api}/api/v1/health", "OPTIONS", cabeceras={
            "Origin": origen, "Access-Control-Request-Method": "GET"})
        permitido = {k.lower(): v for k, v in cab.items()}.get("access-control-allow-origin")
        comprobar("CORS permite el origen del frontend", permitido == origen,
                  f"(devuelve {permitido!r}; revisa CORS_ORIGINS y redespliega)")
        c, cab, html = pedir(origen + "/login")
        comprobar("Frontend carga y las rutas de React funcionan (/login)",
                  c == 200 and "<div id=\"root\"" in html, f"(HTTP {c})")
        csp = {k.lower(): v for k, v in cab.items()}.get("content-security-policy")
        comprobar("Frontend envia cabeceras de seguridad (CSP)", bool(csp), critico=False)

    print()
    if fallos:
        print(f"{fallos} comprobacion(es) critica(s) fallaron.")
        sys.exit(1)
    print("Todo lo critico esta bien. Falta la prueba manual de subida de logo y correo (ver guia).")


if __name__ == "__main__":
    main()
