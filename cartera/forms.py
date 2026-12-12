from django import forms

from .models import Cliente, Proveedor


class ClienteForm(forms.ModelForm):
    class Meta:
        model = Cliente
        fields = (
            "nombre",
            "tipo",
            "nit",
            "ci",
            "telefono",
            "email",
            "direccion",
            "ciudad",
            "pais",
        )

    def clean_nombre(self):
        return self.cleaned_data["nombre"].strip()


class ProveedorForm(forms.ModelForm):
    class Meta:
        model = Proveedor
        fields = (
            "nombre",
            "nit",
            "ci",
            "telefono",
            "email",
            "direccion",
            "ciudad",
            "pais",
        )

    def clean_nombre(self):
        return self.cleaned_data["nombre"].strip()
