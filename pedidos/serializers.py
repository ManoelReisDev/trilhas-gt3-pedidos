from rest_framework import serializers

from .models import Pedido


class PedidoSerializer(serializers.ModelSerializer):
    status_display = serializers.CharField(
        source="get_status_display",
        read_only=True,
    )

    class Meta:
        model = Pedido
        fields = [
            "id",
            "cliente_nome",
            "endereco",
            "descricao",
            "valor_total",
            "status",
            "status_display",
            "criado_em",
        ]
        read_only_fields = ["id", "criado_em"]