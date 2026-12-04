from rest_framework import status
from rest_framework.test import APITestCase

from .models import Pedido
from .serializers import PedidoSerializer


def dados_pedido(**alteracoes):
    dados = {
        "cliente_nome": "Ana",
        "endereco": "Rua das Flores, 100",
        "descricao": "X-Burger",
        "valor_total": "10.00",
    }
    dados.update(alteracoes)
    return dados


class PedidoSerializerTests(APITestCase):
    def test_endereco_com_9_caracteres_e_invalido(self):
        serializer = PedidoSerializer(data=dados_pedido(endereco="123456789"))
        self.assertFalse(serializer.is_valid())
        self.assertIn("endereco", serializer.errors)

    def test_endereco_com_10_caracteres_e_valido(self):
        serializer = PedidoSerializer(data=dados_pedido(endereco="1234567890"))
        self.assertTrue(serializer.is_valid(), serializer.errors)

    def test_endereco_ausente_e_invalido(self):
        dados = dados_pedido()
        del dados["endereco"]
        serializer = PedidoSerializer(data=dados)
        self.assertFalse(serializer.is_valid())
        self.assertIn("endereco", serializer.errors)

    def test_valor_total_de_um_centavo_e_valido(self):
        serializer = PedidoSerializer(data=dados_pedido(valor_total="0.01"))
        self.assertTrue(serializer.is_valid(), serializer.errors)

    def test_valor_total_zero_e_invalido(self):
        serializer = PedidoSerializer(data=dados_pedido(valor_total="0"))
        self.assertFalse(serializer.is_valid())
        self.assertIn("valor_total", serializer.errors)

    def test_valor_total_negativo_e_invalido(self):
        serializer = PedidoSerializer(data=dados_pedido(valor_total="-5"))
        self.assertFalse(serializer.is_valid())
        self.assertIn("valor_total", serializer.errors)


class PedidoApiTests(APITestCase):
    def test_post_com_endereco_curto_retorna_400(self):
        response = self.client.post(
            "/api/pedidos/", dados_pedido(endereco="Rua A"), format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("endereco", response.data)

    def test_post_com_valor_zero_retorna_400(self):
        response = self.client.post(
            "/api/pedidos/", dados_pedido(valor_total="0"), format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("valor_total", response.data)

    def test_post_valido_retorna_201(self):
        response = self.client.post("/api/pedidos/", dados_pedido(), format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_avancar_usa_os_status_do_enunciado(self):
        pedido = Pedido.objects.create(**dados_pedido())
        url = f"/api/pedidos/{pedido.pk}/avancar/"

        for proximo_status in ("preparo", "a_caminho", "entregue"):
            with self.subTest(proximo_status=proximo_status):
                response = self.client.post(url)
                self.assertEqual(response.status_code, status.HTTP_200_OK)
                self.assertEqual(response.data["status"], proximo_status)
                pedido.refresh_from_db()
                self.assertEqual(pedido.status, proximo_status)

    def test_avancar_rejeita_status_terminais(self):
        for status_terminal in ("entregue", "cancelado"):
            with self.subTest(status_terminal=status_terminal):
                pedido = Pedido.objects.create(**dados_pedido(status=status_terminal))
                response = self.client.post(f"/api/pedidos/{pedido.pk}/avancar/")
                self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
                pedido.refresh_from_db()
                self.assertEqual(pedido.status, status_terminal)

    def test_filtra_e_contabiliza_os_status_do_enunciado(self):
        for status_pedido in ("preparo", "a_caminho"):
            with self.subTest(status_pedido=status_pedido):
                response = self.client.post(
                    "/api/pedidos/", dados_pedido(status=status_pedido), format="json"
                )
                self.assertEqual(response.status_code, status.HTTP_201_CREATED)
                pedido_id = response.data["id"]

                response = self.client.get("/api/pedidos/", {"status": status_pedido})
                self.assertEqual(response.status_code, status.HTTP_200_OK)
                self.assertEqual(
                    [pedido["id"] for pedido in response.data["results"]], [pedido_id]
                )

        response = self.client.get("/api/pedidos/resumo/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["em_preparo"], 1)
        self.assertEqual(response.data["a_caminho"], 1)

from django.test import SimpleTestCase

from .serializers import PedidoSerializer


class PedidoSerializerValidacaoTest(SimpleTestCase):
    def dados_validos(self):
        return {
            "cliente_nome": "Maria Silva",
            "endereco": "Rua das Flores, 123",
            "descricao": "2 pizzas",
            "valor_total": "50.00",
        }

    def test_dados_validos(self):
        serializer = PedidoSerializer(data=self.dados_validos())
        self.assertTrue(serializer.is_valid(), serializer.errors)

    def test_cliente_nome_curto_invalido(self):
        dados = self.dados_validos()
        dados["cliente_nome"] = "Al"
        serializer = PedidoSerializer(data=dados)
        self.assertFalse(serializer.is_valid())
        self.assertIn("cliente_nome", serializer.errors)

    def test_endereco_curto_invalido(self):
        dados = self.dados_validos()
        dados["endereco"] = "Rua A"
        serializer = PedidoSerializer(data=dados)
        self.assertFalse(serializer.is_valid())
        self.assertIn("endereco", serializer.errors)