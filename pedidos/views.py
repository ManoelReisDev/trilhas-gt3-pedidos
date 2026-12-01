# from rest_framework import viewsets, status
# from rest_framework.decorators import api_view, action
# from rest_framework.response import Response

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

#     # Avançar o status do pedido
#     @action(detail=True, methods=["post"])
#     def avancar(self, request, pk=None):

#         pedido = self.get_object()

#         fluxo = {
#             "recebido": "preparo",
#             "preparo": "a_caminho",
#             "a_caminho": "entregue"
#         }

#         # Regra de negócio (Pedido entregue ou cancelado)
#         if pedido.status not in fluxo:
#             return Response(
#                 {
#                     "erro": "Pedidos entregues ou cancelados não podem avançar."
#                 },
#                 status=status.HTTP_400_BAD_REQUEST
#             )

#         pedido.status = fluxo[pedido.status]
#         pedido.save()

#         serializer = PedidoSerializer(pedido)

#         return Response(
#             serializer.data,
#             status=status.HTTP_200_OK
#         )


# # Rota auxiliar utilizando api_view
# @api_view(["GET"])
# def pedido_resumo(request):

#     resumo = {
#         "total": Pedido.objects.count(),
#         "recebidos": Pedido.objects.filter(
#             status="recebido"
#         ).count(),
#         "em_preparo": Pedido.objects.filter(
#             status="preparo"
#         ).count(),
#         "a_caminho": Pedido.objects.filter(
#             status="a_caminho"
#         ).count(),
#         "entregues": Pedido.objects.filter(
#             status="entregue"
#         ).count(),
#         "cancelados": Pedido.objects.filter(
#             status="cancelado"
#         ).count()
#     }

#     return Response(
#         resumo,
#         status=status.HTTP_200_OK
#     )

