import json


def parsear_json(request):
    try:
        datos = json.loads(request.body.decode("utf-8") or "{}")
    except (UnicodeDecodeError, json.JSONDecodeError):
        return None
    return datos if isinstance(datos, dict) else None


def errores_formulario(form):
    return {campo: [str(msg) for msg in msgs] for campo, msgs in form.errors.items()}
