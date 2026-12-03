from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import PedidoViewSet, pedido_resumo

router = DefaultRouter()
router.register(r"pedidos", PedidoViewSet, basename="pedido")

urlpatterns = [
    path("pedidos/resumo/", pedido_resumo, name="pedido_resumo"),
    path("", include(router.urls)),
]
