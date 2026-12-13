from decimal import Decimal

from rest_framework import status
from rest_framework.test import APITestCase

from pedidos.models import ItemPedido, Produto
from pedidos.test_modelos import criar_cliente, criar_pedido, criar_produto


def ids_da_lista(response):
    return {item["id"] for item in response.data["results"]}


class FiltroPorClienteTests(APITestCase):
    def setUp(self):
        self.ana = criar_cliente(nome="Ana Souza", telefone="98987654321")
        self.beto = criar_cliente(nome="Beto Lima", telefone="98912345678")

    def test_filtra_so_os_pedidos_do_cliente(self):
        pedido_ana_1 = criar_pedido(self.ana)
        pedido_ana_2 = criar_pedido(self.ana)
        pedido_beto = criar_pedido(self.beto)

        response = self.client.get("/api/pedidos/", {"cliente": self.ana.pk})

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(ids_da_lista(response), {pedido_ana_1.pk, pedido_ana_2.pk})
        self.assertNotIn(pedido_beto.pk, ids_da_lista(response))

    def test_filtro_combinado_com_status(self):
        criar_pedido(self.ana, status="recebido")
        alvo = criar_pedido(self.ana, status="preparo")
        criar_pedido(self.beto, status="preparo")

        response = self.client.get(
            "/api/pedidos/", {"cliente": self.ana.pk, "status": "preparo"}
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(ids_da_lista(response), {alvo.pk})

    def test_cliente_sem_pedidos_devolve_lista_vazia(self):
        criar_pedido(self.ana)

        for cliente_id in (self.beto.pk, 9999):
            with self.subTest(cliente_id=cliente_id):
                response = self.client.get("/api/pedidos/", {"cliente": cliente_id})
                self.assertEqual(response.status_code, status.HTTP_200_OK)
                self.assertEqual(response.data["results"], [])

    def test_cliente_invalido_devolve_400(self):
        for valor in ("abc", "0", "-1", "1.5", "99999999999999999999"):
            with self.subTest(valor=valor):
                response = self.client.get("/api/pedidos/", {"cliente": valor})
                self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
                self.assertIn("cliente", response.data)

    def test_cliente_vazio_e_ignorado(self):
        criar_pedido(self.ana)
        criar_pedido(self.beto)

        response = self.client.get("/api/pedidos/", {"cliente": ""})

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["results"]), 2)

    def test_status_desconhecido_continua_devolvendo_lista_vazia(self):
        criar_pedido(self.ana)

        response = self.client.get("/api/pedidos/", {"status": "inexistente"})

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["results"], [])


class ExclusaoDeProdutoTests(APITestCase):
    def test_apagar_produto_ja_vendido_409(self):
        produto = criar_produto()
        pedido = criar_pedido(criar_cliente())
        ItemPedido.objects.create(
            pedido=pedido, produto=produto, quantidade=1, preco_unitario="18.90"
        )

        response = self.client.delete(f"/api/produtos/{produto.pk}/")

        self.assertEqual(response.status_code, status.HTTP_409_CONFLICT)
        self.assertIn("itens de pedidos vinculados", response.data["erro"])
        self.assertTrue(Produto.objects.filter(pk=produto.pk).exists())
        self.assertEqual(ItemPedido.objects.count(), 1)

    def test_apagar_produto_sem_item_204(self):
        produto = criar_produto()

        response = self.client.delete(f"/api/produtos/{produto.pk}/")

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Produto.objects.filter(pk=produto.pk).exists())


class ItemPedidoApiTests(APITestCase):
    def setUp(self):
        self.pedido = criar_pedido(criar_cliente())
        self.produto = criar_produto(preco="18.90")

    def dados_item(self, **alteracoes):
        dados = {
            "pedido": self.pedido.pk,
            "produto": self.produto.pk,
            "quantidade": 2,
        }
        dados.update(alteracoes)
        return dados

    def test_item_sem_preco_copia_o_preco_do_produto(self):
        response = self.client.post(
            "/api/itens-pedido/", self.dados_item(), format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        item = ItemPedido.objects.get()
        self.assertEqual(item.preco_unitario, Decimal("18.90"))
        self.assertEqual(response.data["subtotal"], "37.80")

    def test_subtotal_considera_o_desconto(self):
        response = self.client.post(
            "/api/itens-pedido/", self.dados_item(desconto="5.00"), format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["subtotal"], "32.80")

    def test_mesmo_produto_duas_vezes_no_pedido_400(self):
        ItemPedido.objects.create(
            pedido=self.pedido,
            produto=self.produto,
            quantidade=1,
            preco_unitario="18.90",
        )

        response = self.client.post(
            "/api/itens-pedido/", self.dados_item(), format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("já está vinculado", str(response.data))
        self.assertEqual(ItemPedido.objects.count(), 1)

    def test_produto_indisponivel_400(self):
        indisponivel = criar_produto(nome="Brownie", disponivel=False)

        response = self.client.post(
            "/api/itens-pedido/",
            self.dados_item(produto=indisponivel.pk),
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("produto", response.data)
        self.assertEqual(ItemPedido.objects.count(), 0)

    def test_desconto_maior_que_o_valor_do_item_400(self):
        response = self.client.post(
            "/api/itens-pedido/",
            self.dados_item(quantidade=1, desconto="50.00"),
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("desconto", response.data)
        self.assertEqual(ItemPedido.objects.count(), 0)