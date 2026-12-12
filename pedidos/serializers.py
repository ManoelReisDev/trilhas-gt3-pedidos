
import re

from django.utils import timezone
from rest_framework import serializers

from .models import Pedido, Cliente, Produto, ItemPedido


# Serializer de Cliente
class ClienteSerializer(serializers.ModelSerializer):

    class Meta:
        model = Cliente
        fields = [
            "id",
            "nome",
            "telefone",
            "email",
            "endereco",
            "data_nascimento",
            "cadastrado_em",
        ]
        read_only_fields = ["id", "cadastrado_em"]

    # Valida o nome do cliente
    def validate_nome(self, value):
        if len(value.strip()) < 3:
            raise serializers.ValidationError(
                "O nome deve ter pelo menos 3 caracteres."
            )
        return value

    # Valida o endereço
    def validate_endereco(self, value):
        if len(value) < 10:
            raise serializers.ValidationError(
                "O endereço deve ter pelo menos 10 caracteres."
            )
        return value

    # Valida o telefone
    def validate_telefone(self, value):
        if not re.fullmatch(r"[0-9]{10,11}", value):
            raise serializers.ValidationError(
                "O telefone deve ter 10 ou 11 dígitos."
            )
        return value

    # Não permite data de nascimento futura
    def validate_data_nascimento(self, value):
        if value and value > timezone.localdate():
            raise serializers.ValidationError(
                "A data de nascimento não pode ser futura."
            )
        return value


# Serializer de Produto
class ProdutoSerializer(serializers.ModelSerializer):

    categoria_display = serializers.CharField(
        source="get_categoria_display",
        read_only=True,
    )

    class Meta:
        model = Produto
        fields = [
            "id",
            "nome",
            "descricao",
            "preco",
            "categoria",
            "categoria_display",
            "disponivel",
            "criado_em",
        ]

        read_only_fields = [
            "id",
            "categoria_display",
            "criado_em",
        ]

        extra_kwargs = {
            "preco": {
                "error_messages": {
                    "min_value": "O preço deve ser maior que zero."
                }
            }
        }


# Serializer dos itens do pedido
class ItemPedidoSerializer(serializers.ModelSerializer):

    subtotal = serializers.SerializerMethodField()

    class Meta:
        model = ItemPedido
        fields = [
            "id",
            "pedido",
            "produto",
            "quantidade",
            "preco_unitario",
            "observacao",
            "subtotal",
            "adicionado_em",
        ]

        read_only_fields = [
            "id",
            "subtotal",
            "adicionado_em",
        ]

        extra_kwargs = {
            "preco_unitario": {
                "required": False,
            }
        }

        # Impede que o mesmo produto seja repetido no pedido
        validators = [
            serializers.UniqueTogetherValidator(
                queryset=ItemPedido.objects.all(),
                fields=["pedido", "produto"],
                message="Este produto já está vinculado ao pedido.",
            )
        ]

    # Calcula o subtotal do item
    def get_subtotal(self, obj):
        return format(
            obj.quantidade * obj.preco_unitario, ".2f"
        )

    # Verifica se o produto está disponível
    def validate(self, attrs):
        produto = attrs.get("produto")

        if self.instance is None:
            if produto and not produto.disponivel:
                raise serializers.ValidationError({
                    "produto": "Este produto está indisponível."
                })

        return attrs

    # Utiliza o preço do produto caso nenhum preço seja informado
    def create(self, validated_data):
        if "preco_unitario" not in validated_data:
            validated_data["preco_unitario"] = (
                validated_data["produto"].preco
            )

        return super().create(validated_data)


# Serializer de Pedido
class PedidoSerializer(serializers.ModelSerializer):

    status_display = serializers.CharField(
        source="get_status_display",
        read_only=True,
    )

    class Meta:
        model = Pedido
        fields = [
            "id",
            "cliente",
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
                "error_messages": {
                    "min_value": "O valor total deve ser maior que zero."
                },
            },

            "cliente": {
                "required": True,
                "allow_null": False,
                "error_messages": {
                    "does_not_exist": (
                        "Cliente com id {pk_value} não encontrado."
                    ),
                    "incorrect_type": (
                        "Informe o ID numérico do cliente."
                    ),
                    "required": "Informe o cliente do pedido.",
                    "null": "Informe o cliente do pedido.",
                },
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
