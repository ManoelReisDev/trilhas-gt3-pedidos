from django.db.models import Count, Q
from rest_framework import status, viewsets
from rest_framework.decorators import action, api_view
from rest_framework.response import Response

from .models import Pedido
from .serializers import PedidoSerializer


class PedidoViewSet(viewsets.ModelViewSet):
    queryset = Pedido.objects.all()
    serializer_class = PedidoSerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        status_param = self.request.query_params.get("status")
        if self.action == "list" and status_param:
            queryset = queryset.filter(status=status_param)
        return queryset

    @action(detail=True, methods=["post"])
    def avancar(self, request, pk=None):
        pedido = self.get_object()
        fluxo = {
            Pedido.Status.RECEBIDO: Pedido.Status.EM_PREPARO,
            Pedido.Status.EM_PREPARO: Pedido.Status.SAIU_PARA_ENTREGA,
            Pedido.Status.SAIU_PARA_ENTREGA: Pedido.Status.ENTREGUE,
        }
        proximo_status = fluxo.get(pedido.status)

        if proximo_status is None:
            return Response(
                {"erro": "Pedidos entregues ou cancelados não podem avançar."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Só avança se o status ainda for o mesmo que esta requisição leu.
        atualizados = Pedido.objects.filter(pk=pedido.pk, status=pedido.status).update(
            status=proximo_status,
        )
        if not atualizados:
            return Response(
                {"erro": "O status do pedido mudou. Consulte o pedido e tente novamente."},
                status=status.HTTP_409_CONFLICT,
            )

        pedido.status = proximo_status
        return Response(self.get_serializer(pedido).data)


@api_view(["GET"])
def pedido_resumo(request):
    resumo = Pedido.objects.aggregate(
        total=Count("pk"),
        recebidos=Count("pk", filter=Q(status=Pedido.Status.RECEBIDO)),
        em_preparo=Count("pk", filter=Q(status=Pedido.Status.EM_PREPARO)),
        a_caminho=Count("pk", filter=Q(status=Pedido.Status.SAIU_PARA_ENTREGA)),
        entregues=Count("pk", filter=Q(status=Pedido.Status.ENTREGUE)),
        cancelados=Count("pk", filter=Q(status=Pedido.Status.CANCELADO)),
    )
    return Response(resumo)
