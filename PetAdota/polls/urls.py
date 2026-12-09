
from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

app_name = "polls"

urlpatterns = [
    path("", views.home_view, name="home"),
    path("animais/categoria/<str:nome_categoria>/", views.lista_categoria, name="lista_categoria"),
    path("animais/", views.ListarAnimais.as_view(), name="listar_animais"),
    path("animais/cadastrar/", views.CriarAnimal.as_view(), name="cadastro_animal"),
    path("animais/<int:pk>/", views.detalhes_animal_view, name="detalhes_animal"),
    path("animais/<int:pk>/atualizar/", views.AtualizarAnimal.as_view(), name="atualizar_animal"),
    path("animais/<int:pk>/excluir/", views.DeletarAnimal.as_view(), name="deletar_animal"),
    path("usuarios/cadastrar/", views.CadastrarUsuario.as_view(), name="cadastrar_usuario"),
    path("usuarios/<int:pk>/atualizar/", views.AtualizarUsuario.as_view(), name="atualizar_usuario"),
    path("ofertas/", views.ListarOfertas.as_view(), name="listar_ofertas"),
    path("ofertas/cadastrar/", views.CriarOferta.as_view(), name="criar_oferta"),
    path("ofertas/minhas/", views.MinhasOfertas.as_view(), name="minhas_ofertas"),
    path("ofertas/<int:pk>/", views.DetalhesOferta.as_view(), name="detalhes_oferta"),
    path("ofertas/<int:pk>/atualizar/", views.AtualizarOferta.as_view(), name="atualizar_oferta"),
    path("pedidos/", views.ListarPedidos.as_view(), name="listar_pedidos"),
    path("pedidos/cadastrar/", views.CriarPedido.as_view(), name="criar_pedido"),
    path("pedidos/cadastrar/<int:oferta_pk>/", views.CriarPedido.as_view(), name="criar_pedido_oferta"),
    path("pedidos/<int:pk>/", views.DetalhesPedido.as_view(), name="detalhes_pedido"),
    path("pedidos/<int:pk>/aceitar/", views.aceitar_pedido, name="aceitar_pedido"),
    path("pedidos/<int:pk>/recusar/", views.recusar_pedido, name="recusar_pedido"),

    path("cadastro/", views.cadastrar_conta, name="cadastro"),
    path("login/", auth_views.LoginView.as_view(template_name="usuarios/login.html"), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
]
