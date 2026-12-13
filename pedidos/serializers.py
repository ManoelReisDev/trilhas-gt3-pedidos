import re
from decimal import Decimal
from rest_framework import serializers
from .models import Cliente, ItemPedido, Pedido, Produto

# Funções de validação 
def validar_nome_minimo(value):
    nome_limpo = value.strip()
    if len(nome_limpo) < 3:
        raise serializers.ValidationError(
            "O nome deve ter pelo menos 3 caracteres."
        )
    return nome_limpo


def validar_endereco_minimo(value):
    endereco_limpo = value.strip()
    if len(endereco_limpo) < 10:
        raise serializers.ValidationError(
            "O endereço deve ter pelo menos 10 caracteres."
        )
    return endereco_limpo


class ClienteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Cliente
        fields = ["id", "nome", "telefone", "email", "endereco_padrao"]
        read_only_fields = ["id"]

    def validate_nome(self, value):
        return validar_nome_minimo(value)

    def validate_endereco_padrao(self, value):
        return validar_endereco_minimo(value)

    def validate_telefone(self, value):
        telefone_limpo = value.strip()
        if not re.fullmatch(r"[0-9]{10,11}", telefone_limpo):
            raise serializers.ValidationError(
                "O telefone deve ter 10 ou 11 dígitos."
            )
        return telefone_limpo


class ProdutoSerializer(serializers.ModelSerializer):
    categoria_display = serializers.CharField(
        source="get_categoria_display", read_only=True,
    )

    class Meta:
        model = Produto
        fields = [
            "id", "nome", "descricao", "preco", "categoria",
            "categoria_display", "disponivel",
        ]
        read_only_fields = ["id", "categoria_display"]
        extra_kwargs = {
            "preco": {
                "error_messages": {
                    "min_value": "O preço deve ser maior que zero."
                }
            }
        }


class ItemPedidoSerializer(serializers.ModelSerializer):
    subtotal = serializers.SerializerMethodField()

    class Meta:
        model = ItemPedido
        fields = [
            "id", "pedido", "produto", "quantidade", "preco_unitario",
            "desconto", "observacao", "subtotal",
        ]
        read_only_fields = ["id", "subtotal"]
        extra_kwargs = {
            "preco_unitario": {"required": False, "allow_null": True},
        }
        validators = [
            serializers.UniqueTogetherValidator(
                queryset=ItemPedido.objects.all(),
                fields=["pedido", "produto"],
                message="Este produto já está vinculado ao pedido.",
            )
        ]

    # Subtotal com desconto aplicado ao valor total do item.
    def get_subtotal(self, obj):
        return format(obj.quantidade * obj.preco_unitario - obj.desconto, ".2f")

    def validate(self, attrs):
        produto = attrs.get("produto")
        if self.instance is None and produto and not produto.disponivel:
            raise serializers.ValidationError({
                "produto": "Este produto está indisponível."
            })

        if self.instance is None:
            preco = attrs.get("preco_unitario")
            if preco is None:
                preco = produto.preco
            quantidade = attrs["quantidade"]
            desconto = attrs.get("desconto", Decimal("0.00"))
        else:
            preco = attrs.get("preco_unitario")
            if preco is None:
                preco = self.instance.preco_unitario
            quantidade = attrs.get("quantidade", self.instance.quantidade)
            desconto = attrs.get("desconto", self.instance.desconto)

        if preco <= 0:
            raise serializers.ValidationError({
                "preco_unitario": "O preço deve ser maior que zero."
            })
        if desconto < 0 or desconto > quantidade * preco:
            raise serializers.ValidationError({
                "desconto": "O desconto deve estar entre zero e o valor do item."
            })
        return attrs

    def create(self, validated_data):
        if validated_data.get("preco_unitario") is None:
            validated_data["preco_unitario"] = validated_data["produto"].preco
        return super().create(validated_data)

    def update(self, instance, validated_data):
        if "preco_unitario" in validated_data and validated_data["preco_unitario"] is None:
            validated_data["preco_unitario"] = instance.preco_unitario
        return super().update(instance, validated_data)


class PedidoSerializer(serializers.ModelSerializer):
    status_display = serializers.CharField(
        source="get_status_display", read_only=True,
    )
    cliente_nome = serializers.CharField(source="cliente.nome", read_only=True)

    class Meta:
        model = Pedido
        fields = [
            "id", "cliente", "cliente_nome", "endereco", "descricao",
            "valor_total", "status", "status_display", "criado_em",
        ]
        read_only_fields = ["id", "cliente_nome", "status_display", "criado_em"]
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
                    "does_not_exist": "Cliente com id {pk_value} não encontrado.",
                    "incorrect_type": "Informe o ID numérico do cliente.",
                    "required": "Informe o cliente do pedido.",
                    "null": "Informe o cliente do pedido.",
                },
            },
        }

    def validate_endereco(self, value):
        return validar_endereco_minimo(value)
