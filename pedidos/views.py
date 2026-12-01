# from rest_framework import viewsets

# from .models import Pedido
# from .serializers import PedidoSerializer


# # CRUD principal
# class PedidoViewSet(viewsets.ModelViewSet):

#     queryset = Pedido.objects.all()
#     serializer_class = PedidoSerializer

#     # Filtro por status
#     def get_queryset(self):

#         pedidos = Pedido.objects.all()

#         status_pedido = self.request.query_params.get("status")

#         if self.action == "list" and status_pedido:
#             pedidos = pedidos.filter(status=status_pedido)

#         return pedidos

