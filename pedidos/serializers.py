from decimal import Decimal

from rest_framework import serializers

from .models import Pedido


class PedidoSerializer(serializers.ModelSerializer):
    status_display = serializers.CharField(
        source="get_status_display",
        read_only=True,
    )
    valor_total = serializers.DecimalField(
        max_digits=10,
        decimal_places=2,
        min_value=Decimal("0.01"),
        error_messages={"min_value": "O valor total deve ser maior que zero."},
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

    def validate_endereco(self, value):
        if len(value) < 10:
            raise serializers.ValidationError(
            "O endereço deve ter pelo menos 10 caracteres."
            )
        return value