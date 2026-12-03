from rest_framework import status
from rest_framework.test import APITestCase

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