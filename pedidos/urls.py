from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    PedidoViewSet,
    ClienteViewSet,
    ProdutoViewSet,
    ItemPedidoViewSet,
    pedido_resumo,
)

router = DefaultRouter()

router.register(
    r"pedidos",
    PedidoViewSet,
    basename="pedido"
)

router.register(
    r"clientes",
    ClienteViewSet,
    basename="cliente"
)

router.register(
    r"produtos",
    ProdutoViewSet,
    basename="produto"
)

router.register(
    r"itens-pedido",
    ItemPedidoViewSet,
    basename="item-pedido"
)

urlpatterns = [
    path(
        "pedidos/resumo/",
        pedido_resumo,
        name="pedido_resumo"
    ),

    path("", include(router.urls)),
]