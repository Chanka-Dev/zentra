from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError

from .models import InformacionEmpresa

Usuario = get_user_model()


class InformacionEmpresaForm(forms.ModelForm):
    """Validación de los datos institucionales de la empresa."""

    class Meta:
        model = InformacionEmpresa
        fields = (
            "razon_social",
            "nombre_comercial",
            "tipo_sociedad",
            "nit",
            "actividad_economica",
            "direccion",
            "telefono",
            "correo",
            "representante_legal",
        )

    def clean_nit(self):
        return self.cleaned_data["nit"].strip()

    def clean_correo(self):
        return self.cleaned_data["correo"].strip().lower()


class UsuarioCrearForm(forms.ModelForm):
    """Validación para crear usuarios desde el módulo de administración."""

    password = forms.CharField(max_length=128)
    password_confirmacion = forms.CharField(max_length=128)

    class Meta:
        model = Usuario
        fields = ("username", "first_name", "last_name", "email", "rol")

    def clean_username(self):
        username = self.cleaned_data["username"].strip()
        if Usuario.objects.filter(username__iexact=username).exists():
            raise forms.ValidationError("Ya existe un usuario con ese nombre.")
        return username

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if not email:
            raise forms.ValidationError("El correo electrónico es obligatorio.")
        if Usuario.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("Ya existe un usuario con ese correo.")
        return email

    def clean(self):
        datos = super().clean()
        password = datos.get("password") or ""
        confirmacion = datos.get("password_confirmacion") or ""
        if password and confirmacion and password != confirmacion:
            self.add_error("password_confirmacion", "Las contraseñas no coinciden.")
        if password:
            usuario_tmp = Usuario(
                username=datos.get("username", ""),
                email=datos.get("email", ""),
                first_name=datos.get("first_name", ""),
                last_name=datos.get("last_name", ""),
            )
            try:
                validate_password(password, user=usuario_tmp)
            except ValidationError as error:
                self.add_error("password", error)
        return datos

    def save(self, commit=True):
        usuario = super().save(commit=False)
        usuario.set_password(self.cleaned_data["password"])
        if commit:
            usuario.save()
        return usuario


class UsuarioEditarForm(forms.ModelForm):
    """Validación para editar datos, rol y contraseña opcional de un usuario."""

    password = forms.CharField(max_length=128, required=False)
    password_confirmacion = forms.CharField(max_length=128, required=False)

    class Meta:
        model = Usuario
        fields = ("first_name", "last_name", "email", "rol")

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if not email:
            raise forms.ValidationError("El correo electrónico es obligatorio.")
        if Usuario.objects.filter(email__iexact=email).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError("Ya existe un usuario con ese correo.")
        return email

    def clean(self):
        datos = super().clean()
        password = datos.get("password") or ""
        confirmacion = datos.get("password_confirmacion") or ""
        if password or confirmacion:
            if password != confirmacion:
                self.add_error("password_confirmacion", "Las contraseñas no coinciden.")
            else:
                try:
                    validate_password(password, user=self.instance)
                except ValidationError as error:
                    self.add_error("password", error)
        return datos

    def save(self, commit=True):
        usuario = super().save(commit=False)
        password = self.cleaned_data.get("password")
        if password:
            usuario.set_password(password)
        if commit:
            usuario.save()
        return usuario


class ZentraAuthenticationForm(AuthenticationForm):
    """Formulario de login con mensajes en español para la pantalla C-05."""

    error_messages = {
        "invalid_login": (
            "El usuario o la contraseña son incorrectos. "
            "Verifica tus datos e inténtalo de nuevo."
        ),
        "inactive": "Esta cuenta está desactivada. Contacta al administrador.",
    }
