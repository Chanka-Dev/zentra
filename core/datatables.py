from collections.abc import Mapping
from decimal import Decimal

from django.db.models import Q, Sum
from django.http import JsonResponse


def respuesta_datatable(
    request, queryset, columnas, campos_busqueda=(), transformar=None, filtros=None, totales=None
):
    """Genera la respuesta JSON estándar para DataTables 2 del lado del servidor.

    columnas: secuencia de campos ordenables en el orden visible de la tabla.
    campos_busqueda: campos donde se aplica el filtro icontains del buscador.
    transformar: función opcional objeto -> dict para personalizar cada fila.
    filtros: mapa opcional de parámetro GET a campo o lookup ORM permitido.
    totales: mapa opcional de alias JSON a campo ORM, o secuencia de campos a sumar.
    """

    def entero(clave, defecto):
        try:
            return int(request.GET.get(clave, defecto))
        except (TypeError, ValueError):
            return defecto

    draw = entero("draw", 1)
    inicio = max(entero("start", 0), 0)
    largo = entero("length", 10)
    total = queryset.count()

    busqueda = request.GET.get("search[value]", "").strip()
    if busqueda and campos_busqueda:
        filtro = Q()
        for campo in campos_busqueda:
            filtro |= Q(**{f"{campo}__icontains": busqueda})
        queryset = queryset.filter(filtro)

    for indice, campo in enumerate(columnas):
        if campo not in campos_busqueda:
            continue
        busqueda_columna = request.GET.get(f"columns[{indice}][search][value]", "").strip()
        if busqueda_columna:
            queryset = queryset.filter(**{f"{campo}__icontains": busqueda_columna})

    for parametro, campo in (filtros or {}).items():
        valor = request.GET.get(parametro, "").strip()
        if valor:
            queryset = queryset.filter(**{campo: valor})

    filtrados = queryset.count()

    resumen_totales = None
    if totales is not None:
        campos_totales = (
            dict(totales)
            if isinstance(totales, Mapping)
            else {
                campo: campo
                for campo in (totales if not isinstance(totales, str) else [totales])
            }
        )
        agregados = queryset.aggregate(
            **{alias: Sum(campo) for alias, campo in campos_totales.items()}
        )
        resumen_totales = {
            alias: str(valor if valor is not None else Decimal("0.00"))
            for alias, valor in agregados.items()
        }

    indice = request.GET.get("order[0][column]", "")
    if indice.isdigit() and int(indice) < len(columnas):
        campo = columnas[int(indice)]
        if request.GET.get("order[0][dir]") == "desc":
            campo = f"-{campo}"
        queryset = queryset.order_by(campo)

    if transformar is None:
        queryset = queryset.values(*columnas)
    pagina = queryset[inicio:] if largo < 0 else queryset[inicio : inicio + largo]
    datos = [transformar(objeto) for objeto in pagina] if transformar else list(pagina)

    respuesta = {
        "draw": draw,
        "recordsTotal": total,
        "recordsFiltered": filtrados,
        "data": datos,
    }
    if resumen_totales is not None:
        respuesta["totales"] = resumen_totales
    return JsonResponse(respuesta)
