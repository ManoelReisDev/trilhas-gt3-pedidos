from django.urls import path, include
from rest_framework.routers import DefaultRouter

# from .views import PedidoViewSet, pedido_resumo

router = DefaultRouter()

# router.register("pedidos", PedidoViewSet)

urlpatterns = [
    # path("pedidos/resumo/", pedido_resumo, name="pedido_resumo"),
    path("", include(router.urls)),
]