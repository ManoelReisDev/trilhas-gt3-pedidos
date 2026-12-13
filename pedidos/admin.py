from django.contrib import admin

from .models import Cliente, ItemPedido, Pedido, Produto


@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):
    list_display = ("id", "nome", "telefone", "email", "endereco_padrao")
    search_fields = ("nome", "telefone", "email")
    ordering = ("nome",)


@admin.register(Produto)
class ProdutoAdmin(admin.ModelAdmin):
    list_display = ("id", "nome", "categoria", "preco", "disponivel")
    list_filter = ("categoria", "disponivel")
    search_fields = ("nome", "descricao")
    ordering = ("nome",)


class ItemPedidoInline(admin.TabularInline):
    model = ItemPedido
    extra = 1
    autocomplete_fields = ("produto",)


@admin.register(Pedido)
class PedidoAdmin(admin.ModelAdmin):
    list_display = ("id", "cliente", "status", "valor_total", "criado_em")
    list_filter = ("status", "criado_em")
    search_fields = ("cliente__nome", "cliente__telefone", "endereco", "descricao")
    ordering = ("-criado_em",)
    inlines = [ItemPedidoInline]


@admin.register(ItemPedido)
class ItemPedidoAdmin(admin.ModelAdmin):
    list_display = ("id", "pedido", "produto", "quantidade", "preco_unitario", "desconto")
    list_filter = ("produto__categoria",)
    search_fields = ("pedido__id", "produto__nome", "pedido__cliente__nome")
    ordering = ("id",)