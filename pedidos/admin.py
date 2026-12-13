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