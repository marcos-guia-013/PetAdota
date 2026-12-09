
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, TemplateView, DetailView, DeleteView, UpdateView, FormView
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db import transaction
from django.db.models import Count, Q
from django.views.decorators.http import require_POST
from . import models
from .forms import AnimalForm, UsuarioForm, OfertaDoacaoForm, PedidoDoacaoForm, CadastroForm


class ListarAnimais(ListView):
    model = models.Animal
    template_name = "animais/listar_animais.html"
    context_object_name = "animais"

    def get_queryset(self):
        queryset = self.model.objects.filter(adotado=False)
        especie = self.request.GET.get("especie")

        if especie:
            queryset = queryset.filter(especie=especie)

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["Titulo"] = "Animais em doação"
        return context


class CriarAnimal(LoginRequiredMixin, CreateView):
    model = models.Animal
    form_class = AnimalForm
    template_name = "animais/cadastro_animal.html"
    success_url = reverse_lazy("polls:listar_animais")

    def form_valid(self, form):
        form.instance.responsavel = get_object_or_404(
            models.Usuario, conta=self.request.user
        )
        return super().form_valid(form)


class DetalhesAnimal(DetailView):
    model = models.Animal
    context_object_name = "animal"
    template_name = "animais/detalhes_animal.html"


class AtualizarAnimal(LoginRequiredMixin, UpdateView):
    model = models.Animal
    form_class = AnimalForm
    template_name = "animais/atualizar_animal.html"
    success_url = reverse_lazy("polls:listar_animais")

    def get_queryset(self):
        return models.Animal.objects.filter(
            responsavel__conta=self.request.user
        )


class DeletarAnimal(LoginRequiredMixin, DeleteView):
    model = models.Animal
    template_name = "animais/deletar_animal.html"
    success_url = reverse_lazy("polls:listar_animais")

    def get_queryset(self):
        return models.Animal.objects.filter(
            responsavel__conta=self.request.user
        ).exclude(ofertadoacao__isnull=False)


class CadastrarUsuario(TemplateView):

    def get(self, request):
        return redirect("polls:cadastro")

    def post(self, request):
        return redirect("polls:cadastro")


class AtualizarUsuario(LoginRequiredMixin, UpdateView):
    model = models.Usuario
    form_class = UsuarioForm
    template_name = "usuarios/atualizar_usuario.html"
    success_url = reverse_lazy("polls:listar_ofertas")

    def get_queryset(self):
        return models.Usuario.objects.filter(
            conta=self.request.user
        )


class ListarOfertas(ListView):
    model = models.OfertaDoacao
    template_name = "ofertas/listar_ofertas.html"
    context_object_name = "ofertas"

    def get_queryset(self):
        status = self.request.GET.get("status")
        if status:
            return self.model.objects.filter(status=status)
        return self.model.objects.all()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["Titulo"] = "OFERTAS DE DOAÇÃO"
        return context


class MinhasOfertas(LoginRequiredMixin, ListView):
    model = models.OfertaDoacao
    template_name = "ofertas/minhas_ofertas.html"
    context_object_name = "ofertas"

    def get_queryset(self):
        return (
            models.OfertaDoacao.objects
            .filter(doador__conta=self.request.user)
            .select_related("animal", "doador")
            .annotate(total_pedidos=Count("pedidodoacao"))
            .order_by("-data_criacao")
        )


class CriarOferta(LoginRequiredMixin, CreateView):
    model = models.OfertaDoacao
    form_class = OfertaDoacaoForm
    template_name = "ofertas/cadastro_oferta.html"
    success_url = reverse_lazy("polls:criar_oferta")

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        form.fields["animal"].queryset = models.Animal.objects.filter(
            responsavel__conta=self.request.user,
            adotado=False
        ).exclude(ofertadoacao__isnull=False)
        return form

    def form_valid(self, form):
        form.instance.doador = get_object_or_404(
            models.Usuario, conta=self.request.user
        )
        return super().form_valid(form)


class DetalhesOferta(DetailView):
    model = models.OfertaDoacao
    context_object_name = "oferta"
    template_name = "ofertas/detalhes_oferta.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        oferta = self.object
        usuario = self.request.user
        eh_doador = usuario.is_authenticated and oferta.doador.conta_id == usuario.id
        context["eh_doador"] = eh_doador

        if eh_doador:
            pedidos = list(
                oferta.pedidodoacao_set
                .select_related("id_usuario")
                .order_by("data_pedido")
            )
            context["pedidos"] = pedidos
            context["tem_pedido_aceito"] = any(
                p.status_pedido == models.PedidoDoacao.StatusPedido.ACEITO
                for p in pedidos
            )

        return context


class AtualizarOferta(LoginRequiredMixin, UpdateView):
    model = models.OfertaDoacao
    form_class = OfertaDoacaoForm
    template_name = "ofertas/atualizar_oferta.html"
    success_url = reverse_lazy("polls:listar_ofertas")

    def get_queryset(self):
        return models.OfertaDoacao.objects.filter(
            doador__conta=self.request.user
        )

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        form.fields["animal"].disabled = True
        return form


class ListarPedidos(LoginRequiredMixin, ListView):
    model = models.PedidoDoacao
    template_name = "pedidos/listar_pedido.html"
    context_object_name = "pedidos"

    def get_queryset(self):
        return (
            models.PedidoDoacao.objects
            .filter(id_usuario__conta=self.request.user)
            .select_related("id_ofertaDoacao__animal", "id_ofertaDoacao__doador")
            .order_by("-data_pedido")
        )


class CriarPedido(LoginRequiredMixin, CreateView):

    model = models.PedidoDoacao
    form_class = PedidoDoacaoForm
    template_name = "pedidos/criar_pedido.html"
    success_url = reverse_lazy("polls:listar_pedidos")

    def ofertas_disponiveis(self):
        return models.OfertaDoacao.objects.filter(
            status="DIS",
            animal__adotado=False
        ).exclude(doador__conta=self.request.user)

    def dispatch(self, request, *args, **kwargs):
        oferta_pk = kwargs.get("oferta_pk")

        if oferta_pk and request.user.is_authenticated:
            oferta = get_object_or_404(models.OfertaDoacao, pk=oferta_pk)
            motivo = self.motivo_indisponivel(oferta)

            if motivo:
                messages.error(request, motivo)
                return redirect("polls:detalhes_oferta", pk=oferta.pk)

        return super().dispatch(request, *args, **kwargs)

    def motivo_indisponivel(self, oferta):
        usuario = models.Usuario.objects.filter(conta=self.request.user).first()

        if usuario is None:
            return "Complete seu cadastro de usuário antes de solicitar uma adoção."

        if oferta.doador_id == usuario.pk:
            return "Você não pode solicitar a adoção da sua própria oferta."

        if oferta.status != "DIS" or oferta.animal.adotado:
            return "Esta oferta não está mais disponível para adoção."

        if models.PedidoDoacao.objects.filter(
            id_usuario=usuario,
            id_ofertaDoacao=oferta
        ).exists():
            return "Você já solicitou a adoção deste animal."

        return None

    def get_initial(self):
        initial = super().get_initial()
        oferta_pk = self.kwargs.get("oferta_pk")

        if oferta_pk:
            initial["id_ofertaDoacao"] = oferta_pk

        return initial

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        campo = form.fields["id_ofertaDoacao"]
        campo.queryset = self.ofertas_disponiveis()

        if self.kwargs.get("oferta_pk"):
            # A oferta é a da URL; o valor enviado no POST é ignorado.
            campo.disabled = True

        return form

    def form_valid(self, form):
        usuario = models.Usuario.objects.filter(
            conta=self.request.user
        ).first()

        if usuario is None:
            messages.error(
                self.request,
                "Complete seu cadastro de usuário antes de solicitar uma adoção."
            )
            return redirect("polls:listar_ofertas")

        oferta = form.cleaned_data["id_ofertaDoacao"]

        if models.PedidoDoacao.objects.filter(
            id_usuario=usuario,
            id_ofertaDoacao=oferta
        ).exists():
            form.add_error("id_ofertaDoacao", "Você já solicitou esta adoção.")
            return self.form_invalid(form)

        form.instance.id_usuario = usuario
        response = super().form_valid(form)
        messages.success(
            self.request,
            "Pedido de adoção enviado! Acompanhe o andamento em Pedidos."
        )
        return response


class DetalhesPedido(LoginRequiredMixin, DetailView):
    model = models.PedidoDoacao
    context_object_name = "pedido"
    template_name = "pedidos/detalhes_peidido.html"

    def get_queryset(self):
        return models.PedidoDoacao.objects.filter(
            Q(id_usuario__conta=self.request.user) |
            Q(id_ofertaDoacao__doador__conta=self.request.user)
        )


@login_required
@require_POST
def aceitar_pedido(request, pk):
    pedido = get_object_or_404(
        models.PedidoDoacao,
        pk=pk,
        id_ofertaDoacao__doador__conta=request.user
    )
    Status = models.PedidoDoacao.StatusPedido

    with transaction.atomic():
        oferta = models.OfertaDoacao.objects.select_for_update().get(
            pk=pedido.id_ofertaDoacao_id
        )
        pedido.refresh_from_db()

        if pedido.status_pedido != Status.PENDENTE:
            messages.error(request, "Apenas pedidos pendentes podem ser aceitos.")
        elif oferta.pedidodoacao_set.filter(status_pedido=Status.ACEITO).exists():
            messages.error(request, "Você já aceitou um pedido para esta oferta.")
        else:
            pedido.status_pedido = Status.ACEITO
            pedido.save(update_fields=["status_pedido"])
            oferta.status = "PRC"
            oferta.save(update_fields=["status"])
            messages.success(request, "Pedido aceito com sucesso.")

    return redirect("polls:detalhes_oferta", pk=oferta.pk)


@login_required
@require_POST
def recusar_pedido(request, pk):
    pedido = get_object_or_404(
        models.PedidoDoacao,
        pk=pk,
        id_ofertaDoacao__doador__conta=request.user
    )
    Status = models.PedidoDoacao.StatusPedido

    if pedido.status_pedido != Status.PENDENTE:
        messages.error(request, "Apenas pedidos pendentes podem ser recusados.")
    else:
        pedido.status_pedido = Status.RECUSADO
        pedido.save(update_fields=["status_pedido"])
        messages.success(request, "Pedido recusado.")

    return redirect("polls:detalhes_oferta", pk=pedido.id_ofertaDoacao_id)


def home_view(request):
    return redirect("polls:listar_ofertas")


def detalhes_animal_view(request, pk):
    animal = get_object_or_404(models.Animal, pk=pk)
    contexto = {"animal": animal}
    return render(request, "animais/detalhes_animal.html", contexto)


def lista_categoria(request, nome_categoria):
    if nome_categoria == "gato":
        codigo = "GAT"
    elif nome_categoria == "cachorro":
        codigo = "CAC"
    elif nome_categoria == "outro":
        codigo = "OUT"
    else:
        codigo = ""

    animais = models.Animal.objects.filter(
        especie=codigo, adotado=False
    )
    contexto = {
        "lista_itens": animais,
        "categoria": nome_categoria
    }
    return render(request, "animais/lista_categoria.html", contexto)


def cadastrar_conta(request):
    if request.user.is_authenticated:
        return redirect("polls:listar_ofertas")

    if request.method == "POST":
        conta_form = CadastroForm(request.POST)
        usuario_form = UsuarioForm(request.POST)

        conta_valida = conta_form.is_valid()
        usuario_valido = usuario_form.is_valid()

        if conta_valida and usuario_valido:
            with transaction.atomic():
                conta = conta_form.save()
                usuario = usuario_form.save(commit=False)
                usuario.conta = conta
                usuario.save()

            login(request, conta)
            return redirect("polls:listar_ofertas")

    else:
        conta_form = CadastroForm()
        usuario_form = UsuarioForm()

    contexto = {
        "conta_form": conta_form,
        "usuario_form": usuario_form
    }

    return render(request, "usuarios/cadastro_conta.html", contexto)
