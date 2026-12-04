from rest_framework import serializers

from .models import Pedido


class PedidoSerializer(serializers.ModelSerializer):
    """Serializer do modelo Pedido.

    Expoe o status em texto legivel (status_display, somente leitura)
    e valida endereco e cliente_nome.
    """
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
        extra_kwargs = {
            "valor_total": {
                "error_messages": {"min_value": "O valor total deve ser maior que zero."},
            },
        }

    def validate_endereco(self, value):
        if len(value) < 10:
            raise serializers.ValidationError(
                "O endereço deve ter pelo menos 10 caracteres."
            )
        return value

    def validate_cliente_nome(self, value):
        if len(value.strip()) < 3:
            raise serializers.ValidationError(
                "O nome do cliente deve ter pelo menos 3 caracteres."
            )
        return value
