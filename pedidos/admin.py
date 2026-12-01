from django.contrib import admin
from .models import Pedido


@admin.register(Pedido)
class PedidoAdmin(admin.ModelAdmin):
    list_display = ("id", "cliente_nome", "status", "valor_total", "criado_em")
    list_filter = ("status", "criado_em")
    search_fields = ("cliente_nome", "endereco", "descricao")
    ordering = ("-criado_em",)
 
