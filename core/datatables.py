from django.db.models import Q
from django.http import JsonResponse


def respuesta_datatable(request, queryset, columnas, campos_busqueda=(), transformar=None):
    """Genera la respuesta JSON estándar para DataTables 2 del lado del servidor.

    columnas: secuencia de campos ordenables en el orden visible de la tabla.
    campos_busqueda: campos donde se aplica el filtro icontains del buscador.
    transformar: función opcional objeto -> dict para personalizar cada fila.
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
    filtrados = queryset.count()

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

    return JsonResponse(
        {
            "draw": draw,
            "recordsTotal": total,
            "recordsFiltered": filtrados,
            "data": datos,
        }
    )
