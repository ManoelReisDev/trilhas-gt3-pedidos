import re
from django.db.models import Count, Q
from django.db.models.deletion import ProtectedError
from rest_framework import status, viewsets
from rest_framework.decorators import action, api_view
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response

from .models import Cliente, ItemPedido, Pedido, Produto
from .serializers import (
    ClienteSerializer,
    ItemPedidoSerializer,
    PedidoSerializer,
    ProdutoSerializer,
)


# Exclusão de registros protegidos
class ExclusaoProtegidaMixin:

    mensagem_exclusao = "Não é possível excluir este registro."

    def destroy(self, request, *args, **kwargs):
        instancia = self.get_object()

        try:
            instancia.delete()
        except ProtectedError:
            return Response(
                {"erro": self.mensagem_exclusao},
                status=status.HTTP_409_CONFLICT,
            )

        return Response(status=status.HTTP_204_NO_CONTENT)


# CRUD de clientes
class ClienteViewSet(
    ExclusaoProtegidaMixin,
    viewsets.ModelViewSet,
):

    queryset = Cliente.objects.all()
    serializer_class = ClienteSerializer

    mensagem_exclusao = (
        "Não é possível excluir este cliente porque "
        "ele possui pedidos vinculados."
    )


# CRUD de produtos
class ProdutoViewSet(
    ExclusaoProtegidaMixin,
    viewsets.ModelViewSet,
):

    queryset = Produto.objects.all()
    serializer_class = ProdutoSerializer

    mensagem_exclusao = (
        "Não é possível excluir este produto porque "
        "ele possui itens de pedidos vinculados."
    )


# CRUD dos itens do pedido
class ItemPedidoViewSet(viewsets.ModelViewSet):

    queryset = ItemPedido.objects.select_related("pedido", "produto").all()
    serializer_class = ItemPedidoSerializer


# CRUD de pedidos
class PedidoViewSet(viewsets.ModelViewSet):

    queryset = Pedido.objects.select_related("cliente").all()
    serializer_class = PedidoSerializer

    # Filtro por status e por cliente
    def get_queryset(self):
        queryset = super().get_queryset()

        if self.action == "list":
            status_param = self.request.query_params.get("status")
            cliente_param = self.request.query_params.get("cliente")

            # Filtro por status
            if status_param:
                queryset = queryset.filter(status=status_param)

            # Filtro por cliente
            if cliente_param:
                # Verifica se o ID contém apenas números
                if not re.fullmatch(r"[0-9]+", cliente_param):
                    raise ValidationError({
                        "cliente": [
                            "Informe um ID de cliente válido "
                            "(número inteiro positivo)."
                        ]
                    })

                cliente_normalizado = cliente_param.lstrip("0")

                if (
                    not cliente_normalizado
                    or len(cliente_normalizado) > 19
                    or int(cliente_normalizado) > 9223372036854775807
                ):
                    raise ValidationError({
                        "cliente": [
                            "Informe um ID de cliente válido "
                            "(número inteiro positivo)."
                        ]
                    })

                cliente_id = int(cliente_normalizado)
                queryset = queryset.filter(cliente_id=cliente_id)

        return queryset

    @action(detail=True, methods=["post"])
    def avancar(self, request, pk=None):
        pedido = self.get_object()
        fluxo = {
            Pedido.Status.RECEBIDO: Pedido.Status.PREPARO,
            Pedido.Status.PREPARO: Pedido.Status.A_CAMINHO,
            Pedido.Status.A_CAMINHO: Pedido.Status.ENTREGUE,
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
        em_preparo=Count("pk", filter=Q(status=Pedido.Status.PREPARO)),
        a_caminho=Count("pk", filter=Q(status=Pedido.Status.A_CAMINHO)),
        entregues=Count("pk", filter=Q(status=Pedido.Status.ENTREGUE)),
        cancelados=Count("pk", filter=Q(status=Pedido.Status.CANCELADO)),
    )
    return Response(resumo)