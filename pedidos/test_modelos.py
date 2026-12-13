from django.db import IntegrityError, transaction
from django.db.models import ProtectedError
from django.test import TestCase

from pedidos.models import Cliente, ItemPedido, Pedido, Produto


def criar_cliente(**alteracoes):
    dados = {
        "nome": "Ana Souza",
        "telefone": "98987654321",
        "endereco_padrao": "Rua das Flores, 100",
    }
    dados.update(alteracoes)
    return Cliente.objects.create(**dados)


def criar_produto(**alteracoes):
    dados = {
        "nome": "X-Burger",
        "descricao": "Pao, hamburguer e queijo",
        "preco": "18.90",
        "categoria": Produto.Categoria.LANCHE,
    }
    dados.update(alteracoes)
    return Produto.objects.create(**dados)


def criar_pedido(cliente, **alteracoes):
    dados = {
        "endereco": "Rua das Flores, 100",
        "descricao": "X-Burger",
        "valor_total": "10.00",
    }
    dados.update(alteracoes)
    return Pedido.objects.create(cliente=cliente, **dados)


class IntegridadeDosModelsTests(TestCase):
    def test_apagar_cliente_com_pedido_e_bloqueado(self):
        cliente = criar_cliente()
        pedido = criar_pedido(cliente)

        with self.assertRaises(ProtectedError):
            cliente.delete()

        self.assertTrue(Cliente.objects.filter(pk=cliente.pk).exists())
        self.assertTrue(Pedido.objects.filter(pk=pedido.pk).exists())

    def test_apagar_produto_com_item_e_bloqueado(self):
        produto = criar_produto()
        pedido = criar_pedido(criar_cliente())
        ItemPedido.objects.create(
            pedido=pedido, produto=produto, quantidade=1, preco_unitario="18.90"
        )

        with self.assertRaises(ProtectedError):
            produto.delete()

        self.assertTrue(Produto.objects.filter(pk=produto.pk).exists())
        self.assertEqual(ItemPedido.objects.count(), 1)

    def test_apagar_pedido_apaga_itens_e_preserva_cliente_e_produto(self):
        cliente = criar_cliente()
        produto = criar_produto()
        pedido = criar_pedido(cliente)
        ItemPedido.objects.create(
            pedido=pedido, produto=produto, quantidade=2, preco_unitario="18.90"
        )

        pedido.delete()

        self.assertEqual(ItemPedido.objects.count(), 0)
        self.assertTrue(Cliente.objects.filter(pk=cliente.pk).exists())
        self.assertTrue(Produto.objects.filter(pk=produto.pk).exists())

    def test_mesmo_produto_nao_repete_no_pedido(self):
        produto = criar_produto()
        pedido = criar_pedido(criar_cliente())
        ItemPedido.objects.create(
            pedido=pedido, produto=produto, quantidade=1, preco_unitario="18.90"
        )

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                ItemPedido.objects.create(
                    pedido=pedido,
                    produto=produto,
                    quantidade=3,
                    preco_unitario="18.90",
                )

        self.assertEqual(ItemPedido.objects.count(), 1)

    def test_telefone_do_cliente_e_unico(self):
        criar_cliente(telefone="98987654321")

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                criar_cliente(nome="Outra Pessoa", telefone="98987654321")

        self.assertEqual(Cliente.objects.count(), 1)