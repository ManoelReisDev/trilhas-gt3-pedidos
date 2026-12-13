from decimal import Decimal

from django.core.validators import MinValueValidator
from django.db import models


class Cliente(models.Model):
    nome = models.CharField(max_length=120)
    telefone = models.CharField(max_length=15, unique=True)
    email = models.EmailField(blank=True)
    endereco_padrao = models.CharField(max_length=200)

    class Meta:
        ordering = ["nome"]

    def __str__(self):
        return self.nome


class Produto(models.Model):
    class Categoria(models.TextChoices):
        LANCHE = "lanche", "Lanche"
        BEBIDA = "bebida", "Bebida"
        SOBREMESA = "sobremesa", "Sobremesa"
        PORCAO = "porcao", "Porção"

    nome = models.CharField(max_length=100)
    descricao = models.TextField()
    preco = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
    )
    categoria = models.CharField(max_length=20, choices=Categoria.choices)
    disponivel = models.BooleanField(default=True)

    class Meta:
        ordering = ["nome"]

    def __str__(self):
        return self.nome


class Pedido(models.Model):
    class Status(models.TextChoices):
        RECEBIDO = "recebido", "Recebido"
        PREPARO = "preparo", "Em preparo"
        A_CAMINHO = "a_caminho", "Saiu para entrega"
        ENTREGUE = "entregue", "Entregue"
        CANCELADO = "cancelado", "Cancelado"

    cliente = models.ForeignKey(
        Cliente,
        on_delete=models.PROTECT,
        related_name="pedidos",
    )
    produtos = models.ManyToManyField(
        Produto,
        through="ItemPedido",
        related_name="pedidos",
    )
    endereco = models.CharField(max_length=255)
    descricao = models.TextField()
    valor_total = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
    )
    status = models.CharField(
        max_length=25,
        choices=Status.choices,
        default=Status.RECEBIDO,
    )
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-criado_em"]

    def __str__(self):
        return f"Pedido {self.pk} - {self.cliente.nome} ({self.get_status_display()})"


class ItemPedido(models.Model):
    pedido = models.ForeignKey(
        Pedido,
        on_delete=models.CASCADE,
        related_name="itens",
    )
    produto = models.ForeignKey(
        Produto,
        on_delete=models.PROTECT,
        related_name="itens_pedido",
    )
    quantidade = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    preco_unitario = models.DecimalField(max_digits=8, decimal_places=2)
    desconto = models.DecimalField(
        max_digits=8, decimal_places=2, default=Decimal("0.00")
    )
    observacao = models.CharField(max_length=200, blank=True)

    class Meta:
        ordering = ["id"]
        constraints = [
            models.UniqueConstraint(
                fields=["pedido", "produto"],
                name="unico_produto_por_pedido",
            )
        ]

    def __str__(self):
        return f"{self.quantidade}x {self.produto.nome} (pedido {self.pedido_id})"