
from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Animal, Usuario, OfertaDoacao, PedidoDoacao


class BootstrapFormMixin:
    """Adiciona as classes do Bootstrap 5 aos widgets de qualquer formulário."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for campo in self.fields.values():
            widget = campo.widget

            if isinstance(widget, forms.CheckboxInput):
                css = "form-check-input"
            elif isinstance(widget, (forms.Select, forms.SelectMultiple)):
                css = "form-select"
            else:
                css = "form-control"

            classes = widget.attrs.get("class", "")
            if css not in classes.split():
                widget.attrs["class"] = f"{classes} {css}".strip()



class AnimalForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Animal
        fields = [
            "especie",
            "porte",
            "data_nasc",
            "descricao",
            "adotado",
            "foto"
        ]
        widgets = {
            "data_nasc": forms.DateInput(
                format="%Y-%m-%d",
                attrs={"type": "date"}
            )
        }


class UsuarioForm(BootstrapFormMixin, forms.ModelForm):
    cpf = forms.CharField(
        label="CPF",
        min_length=11,
        max_length=11,
        widget=forms.TextInput(attrs={
            "placeholder": "00000000000",
            "inputmode": "numeric"
        })
    )

    numero = forms.CharField(
        label="Telefone",
        max_length=15,
        widget=forms.TextInput(attrs={
            "placeholder": "(88) 90292-1832",
            "inputmode": "numeric"
        })
    )

    def clean_numero(self):
        numero = self.cleaned_data["numero"]
        return numero.replace("(", "").replace(")", "").replace(" ", "").replace("-", "")

    class Meta:
        model = Usuario
        fields = [
            "cpf",
            "nome",
            "numero",
            "email"
        ]


class OfertaDoacaoForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = OfertaDoacao
        fields = [
            "animal",
            "endereco",
            "descricao"
        ]


class PedidoDoacaoForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = PedidoDoacao
        fields = [
            "id_ofertaDoacao"
        ]


class CadastroForm(BootstrapFormMixin, UserCreationForm):
    username = forms.CharField(
        label="Usuário",
        max_length=150
    )

    password1 = forms.CharField(
        label="Senha",
        widget=forms.PasswordInput
    )

    password2 = forms.CharField(
        label="Confirme sua senha",
        widget=forms.PasswordInput
    )

    class Meta:
        model = User
        fields = [
            "username",
            "password1",
            "password2"
        ]

class AtualizarPedidoForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = PedidoDoacao
        fields = [
            "status_pedido"
        ]