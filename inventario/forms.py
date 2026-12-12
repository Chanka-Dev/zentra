from django import forms

from cuentas.models import TipoCuentaChoices

from .models import Producto


class ProductoForm(forms.ModelForm):
    class Meta:
        model = Producto
        fields = (
            "codigo",
            "nombre",
            "descripcion",
            "categoria",
            "tipo",
            "unidad_medida",
            "precio_compra",
            "precio_venta",
            "stock_minimo",
            "requiere_lote",
            "dias_caducidad",
            "dias_alerta_vencimiento",
            "perecedero",
            "cuenta_inventario",
            "cuenta_costo_venta",
            "cuenta_ingreso",
        )

    def clean_nombre(self):
        return self.cleaned_data["nombre"].strip()

    def clean(self):
        datos = super().clean()
        reglas_cuenta = (
            ("cuenta_inventario", TipoCuentaChoices.ACTIVO, "1.1.3"),
            ("cuenta_costo_venta", TipoCuentaChoices.GASTO, "6"),
            ("cuenta_ingreso", TipoCuentaChoices.INGRESO, "5"),
        )
        for campo, tipo, prefijo in reglas_cuenta:
            cuenta = datos.get(campo)
            if cuenta and (
                not cuenta.activa
                or not cuenta.acepta_movimientos
                or cuenta.tipo_cuenta != tipo
                or not cuenta.codigo.startswith(prefijo)
            ):
                self.add_error(campo, "Selecciona una cuenta activa y compatible.")
        return datos
