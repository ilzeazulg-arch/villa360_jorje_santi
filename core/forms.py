from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import MensajeContacto


class ContactoForm(forms.ModelForm):
    class Meta:
        model = MensajeContacto
        fields = ["nombre", "email", "asunto", "mensaje"]
        widgets = {
            "nombre": forms.TextInput(attrs={"placeholder": "Tu nombre"}),
            "email": forms.EmailInput(attrs={"placeholder": "tu@correo.com"}),
            "asunto": forms.TextInput(attrs={"placeholder": "¿Sobre qué quieres escribirnos?"}),
            "mensaje": forms.Textarea(attrs={"rows": 5, "placeholder": "Cuéntanos…"}),
        }


class RegistroForm(UserCreationForm):
    email = forms.EmailField(
        required=True,
        label="Correo electrónico",
        widget=forms.EmailInput(attrs={"placeholder": "tu@correo.com"}),
    )

    class Meta:
        model = User
        fields = ("username", "email", "password1", "password2")
        labels = {"username": "Usuario"}
        widgets = {"username": forms.TextInput(attrs={"placeholder": "tu usuario"})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["password1"].widget.attrs.update({"placeholder": "Mínimo 8 caracteres"})
        self.fields["password2"].widget.attrs.update({"placeholder": "Repite la contraseña"})
