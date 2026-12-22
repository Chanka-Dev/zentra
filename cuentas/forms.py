from django import forms

from .models import PlanCuenta


class PlanCuentaForm(forms.ModelForm):
    subtipo = forms.ChoiceField(
        choices=(
            ("raiz", "Raíz"),
            ("grupo", "Grupo"),
            ("subgrupo", "Subgrupo"),
            ("detalle", "Detalle"),
        )
    )

    class Meta:
        model = PlanCuenta
        fields = (
            "codigo",
            "nombre",
            "tipo_cuenta",
            "subtipo",
            "nivel",
            "acepta_movimientos",
            "naturaleza",
            "cuenta_padre",
        )

    def clean_codigo(self):
        return self.cleaned_data["codigo"].strip()

    def clean_nombre(self):
        return self.cleaned_data["nombre"].strip()

    def clean(self):
        datos = super().clean()
        codigo = datos.get("codigo", "")
        padre = datos.get("cuenta_padre")
        nivel = datos.get("nivel")
        tipo_cuenta = datos.get("tipo_cuenta")
        subtipo = datos.get("subtipo")
        naturaleza = datos.get("naturaleza")
        acepta_movimientos = datos.get("acepta_movimientos")

        codigo_padre = codigo.rpartition(".")[0] if "." in codigo else ""
        if padre is None:
            if codigo_padre:
                self.add_error("cuenta_padre", "Selecciona la cuenta padre indicada por el código.")
            if nivel is not None and nivel != 1:
                self.add_error("nivel", "Una cuenta raíz debe tener nivel 1.")
            if subtipo and subtipo != "raiz":
                self.add_error("subtipo", "Una cuenta sin padre debe ser de tipo raíz.")
        else:
            if padre.pk == self.instance.pk:
                self.add_error("cuenta_padre", "Una cuenta no puede ser su propia cuenta padre.")
            if padre.codigo != codigo_padre:
                self.add_error(
                    "cuenta_padre",
                    "La cuenta padre no corresponde al código ingresado.",
                )
            if padre.acepta_movimientos:
                self.add_error(
                    "cuenta_padre",
                    "Una cuenta que acepta movimientos no puede tener subcuentas.",
                )
            if not padre.activa:
                self.add_error("cuenta_padre", "La cuenta padre debe estar activa.")
            if tipo_cuenta and padre.tipo_cuenta != tipo_cuenta:
                self.add_error("tipo_cuenta", "El tipo debe coincidir con el de la cuenta padre.")
            if nivel is not None and padre.nivel + 1 != nivel:
                self.add_error("nivel", "El nivel debe ser uno más que el de la cuenta padre.")
            if subtipo == "raiz":
                self.add_error("subtipo", "Una cuenta con padre no puede ser de tipo raíz.")

        if acepta_movimientos and subtipo != "detalle":
            self.add_error("acepta_movimientos", "Solo las cuentas de detalle aceptan movimientos.")
        if (
            self.instance.pk
            and codigo != self.instance.codigo
            and self.instance.subcuentas.exists()
        ):
            self.add_error(
                "codigo",
                "No se puede cambiar el código de una cuenta que tiene subcuentas.",
            )
        if self.instance.pk and self.instance.lineas_comprobante.exists():
            if codigo and codigo != self.instance.codigo:
                self.add_error(
                    "codigo",
                    "No se puede cambiar el código de una cuenta que ya tiene "
                    "movimientos contables.",
                )
            if tipo_cuenta and tipo_cuenta != self.instance.tipo_cuenta:
                self.add_error(
                    "tipo_cuenta",
                    "No se puede cambiar el tipo de una cuenta que ya tiene "
                    "movimientos contables.",
                )
            if naturaleza and naturaleza != self.instance.naturaleza:
                self.add_error(
                    "naturaleza",
                    "No se puede cambiar la naturaleza de una cuenta que ya tiene "
                    "movimientos contables.",
                )
            if not acepta_movimientos:
                self.add_error(
                    "acepta_movimientos",
                    "Una cuenta con movimientos contables debe seguir aceptando movimientos.",
                )

        return datos
