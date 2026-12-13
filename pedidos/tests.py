from rest_framework import status
from rest_framework.test import APITestCase

from .models import Cliente, Pedido
from .serializers import PedidoSerializer


def criar_cliente(nome="Ana"):
    return Cliente.objects.create(
        nome=nome,
        telefone=f"119{Cliente.objects.count():08d}",
        endereco_padrao="Rua das Flores, 100",
    )


def dados_pedido(**alteracoes):
    cliente = alteracoes.pop("cliente", None) or criar_cliente()
    dados = {
        "cliente": cliente.pk,
        "endereco": "Rua das Flores, 100",
        "descricao": "X-Burger",
        "valor_total": "10.00",
    }
    dados.update(alteracoes)
    return dados


def criar_pedido(**alteracoes):
    dados = dados_pedido(**alteracoes)
    cliente_id = dados.pop("cliente")
    return Pedido.objects.create(cliente_id=cliente_id, **dados)


class RegrasDeValidacaoTests(APITestCase):
    def test_endereco_9_caracteres_rejeitado(self):
        serializer = PedidoSerializer(data=dados_pedido(endereco="123456789"))
        self.assertFalse(serializer.is_valid())
        self.assertIn("endereco", serializer.errors)

    def test_endereco_10_caracteres_aceito(self):
        serializer = PedidoSerializer(data=dados_pedido(endereco="1234567890"))
        self.assertTrue(serializer.is_valid(), serializer.errors)

    def test_endereco_obrigatorio(self):
        dados = dados_pedido()
        del dados["endereco"]
        serializer = PedidoSerializer(data=dados)
        self.assertFalse(serializer.is_valid())
        self.assertIn("endereco", serializer.errors)

    def test_valor_1_centavo_aceito(self):
        serializer = PedidoSerializer(data=dados_pedido(valor_total="0.01"))
        self.assertTrue(serializer.is_valid(), serializer.errors)

    def test_valor_zero_rejeitado(self):
        serializer = PedidoSerializer(data=dados_pedido(valor_total="0"))
        self.assertFalse(serializer.is_valid())
        self.assertIn("valor_total", serializer.errors)

    def test_valor_negativo_rejeitado(self):
        serializer = PedidoSerializer(data=dados_pedido(valor_total="-5"))
        self.assertFalse(serializer.is_valid())
        self.assertIn("valor_total", serializer.errors)

    def test_endereco_curto_mensagem_em_portugues(self):
        serializer = PedidoSerializer(data=dados_pedido(endereco="Rua A"))
        self.assertFalse(serializer.is_valid())
        self.assertIn("pelo menos 10 caracteres", serializer.errors["endereco"][0])

    def test_valor_zero_mensagem_em_portugues(self):
        serializer = PedidoSerializer(data=dados_pedido(valor_total="0"))
        self.assertFalse(serializer.is_valid())
        self.assertIn("maior que zero", serializer.errors["valor_total"][0])


class PedidoApiTests(APITestCase):
    def test_criar_endereco_curto_400(self):
        response = self.client.post(
            "/api/pedidos/", dados_pedido(endereco="Rua A"), format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("endereco", response.data)

    def test_criar_valor_zero_400(self):
        response = self.client.post(
            "/api/pedidos/", dados_pedido(valor_total="0"), format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("valor_total", response.data)

    def test_criar_valido_201(self):
        response = self.client.post("/api/pedidos/", dados_pedido(), format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_criar_nasce_como_recebido(self):
        response = self.client.post("/api/pedidos/", dados_pedido(), format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["status"], "recebido")

    def test_avancar_status(self):
        pedido = criar_pedido()
        url = f"/api/pedidos/{pedido.pk}/avancar/"

        for proximo_status in ("preparo", "a_caminho", "entregue"):
            with self.subTest(proximo_status=proximo_status):
                response = self.client.post(url)
                self.assertEqual(response.status_code, status.HTTP_200_OK)
                self.assertEqual(response.data["status"], proximo_status)
                pedido.refresh_from_db()
                self.assertEqual(pedido.status, proximo_status)

    def test_avancar_pedido_finalizado_400(self):
        for status_final in ("entregue", "cancelado"):
            with self.subTest(status_final=status_final):
                pedido = criar_pedido(status=status_final)
                response = self.client.post(f"/api/pedidos/{pedido.pk}/avancar/")
                self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
                pedido.refresh_from_db()
                self.assertEqual(pedido.status, status_final)

    def test_filtrar_por_status(self):
        for status_pedido in ("preparo", "a_caminho"):
            with self.subTest(status_pedido=status_pedido):
                pedido = criar_pedido(status=status_pedido)

                response = self.client.get("/api/pedidos/", {"status": status_pedido})
                self.assertEqual(response.status_code, status.HTTP_200_OK)
                self.assertEqual(
                    [item["id"] for item in response.data["results"]], [pedido.pk]
                )

    def test_resumo_por_status(self):
        criar_pedido(status="preparo")
        criar_pedido(status="a_caminho")

        response = self.client.get("/api/pedidos/resumo/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["em_preparo"], 1)
        self.assertEqual(response.data["a_caminho"], 1)

class PedidoCrudTests(APITestCase):
    def test_listar(self):
        criar_pedido()
        response = self.client.get("/api/pedidos/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_detalhe(self):
        pedido = criar_pedido()
        response = self.client.get(f"/api/pedidos/{pedido.pk}/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["id"], pedido.pk)
        self.assertEqual(response.data["cliente_nome"], pedido.cliente.nome)

    def test_detalhe_inexistente_404(self):
        response = self.client.get("/api/pedidos/9999/")
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_patch_endereco_curto_400(self):
        pedido = criar_pedido()
        response = self.client.patch(
            f"/api/pedidos/{pedido.pk}/", {"endereco": "Rua A"}, format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        pedido.refresh_from_db()
        self.assertEqual(pedido.endereco, "Rua das Flores, 100")

    def test_put_valor_zero_400(self):
        pedido = criar_pedido()
        response = self.client.put(
            f"/api/pedidos/{pedido.pk}/", dados_pedido(valor_total="0"), format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        pedido.refresh_from_db()
        self.assertEqual(pedido.valor_total, 10)

    def test_apagar(self):
        pedido = criar_pedido()
        response = self.client.delete(f"/api/pedidos/{pedido.pk}/")
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Pedido.objects.filter(pk=pedido.pk).exists())

    def test_put(self):
        pedido = criar_pedido()
        novo_cliente = criar_cliente(nome="Carlos")
        dados_atualizados = dados_pedido(cliente=novo_cliente, valor_total="20.00")
        response = self.client.put(
            f"/api/pedidos/{pedido.pk}/", dados_atualizados, format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        pedido.refresh_from_db()
        self.assertEqual(pedido.cliente, novo_cliente)

    def test_patch(self):
        pedido = criar_pedido()
        novo_cliente = criar_cliente(nome="Beatriz")
        response = self.client.patch(
            f"/api/pedidos/{pedido.pk}/",
            {"cliente": novo_cliente.pk},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        pedido.refresh_from_db()
        self.assertEqual(pedido.cliente, novo_cliente)

    def test_put_inexistente_404(self):
        response = self.client.put(
            "/api/pedidos/9999/", dados_pedido(), format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_resumo_nao_aceita_delete_405(self):
        response = self.client.delete("/api/pedidos/resumo/")
        self.assertEqual(response.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)


class PedidoSerializerValidacaoTest(APITestCase):
    def dados_validos(self):
        return {
            "endereco": "Rua das Flores, 123",
            "descricao": "2 pizzas",
            "valor_total": "50.00",
        }

    def test_dados_validos(self):
        cliente = criar_cliente(nome="Maria Silva")
        dados = self.dados_validos()
        dados["cliente"] = cliente.pk
        serializer = PedidoSerializer(data=dados)
        self.assertTrue(serializer.is_valid(), serializer.errors)

    def test_cliente_obrigatorio(self):
        dados = self.dados_validos()
        serializer = PedidoSerializer(data=dados)
        self.assertFalse(serializer.is_valid())
        self.assertIn("cliente", serializer.errors)

    def test_cliente_inexistente(self):
        dados = self.dados_validos()
        dados["cliente"] = 9999
        serializer = PedidoSerializer(data=dados)
        self.assertFalse(serializer.is_valid())
        self.assertIn("cliente", serializer.errors)

    def test_endereco_curto_invalido(self):
        dados = self.dados_validos()
        dados["endereco"] = "Rua A"
        serializer = PedidoSerializer(data=dados)
        self.assertFalse(serializer.is_valid())
        self.assertIn("endereco", serializer.errors)
