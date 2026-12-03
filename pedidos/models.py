from decimal import Decimal

from django.core.validators import MinValueValidator
from django.db import models


class Pedido(models.Model):
    class Status(models.TextChoices):
        RECEBIDO = "recebido", "Recebido"
        EM_PREPARO = "em_preparo", "Em preparo"
        SAIU_PARA_ENTREGA = "saiu_para_entrega", "Saiu para entrega"
        ENTREGUE = "entregue", "Entregue"
        CANCELADO = "cancelado", "Cancelado"

    cliente_nome = models.CharField(max_length=120)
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
        return f"Pedido {self.pk} - {self.cliente_nome} ({self.get_status_display()})"
