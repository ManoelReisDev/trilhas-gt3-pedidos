from rest_framework import status
from rest_framework.test import APITestCase

from pedidos.models import Cliente, Pedido
from pedidos.test_modelos import criar_cliente, criar_pedido


def dados_cliente(**alteracoes):
    dados = {
        "nome": "Ana Souza",
        "telefone": "98987654321",
        "email": "ana@example.com",
        "endereco_padrao": "Rua das Flores, 100",
    }
    dados.update(alteracoes)
    return dados


class ClienteApiTests(APITestCase):
    def test_criar_cliente_201(self):
        response = self.client.post("/api/clientes/", dados_cliente(), format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["nome"], "Ana Souza")
        self.assertEqual(Cliente.objects.count(), 1)

    def test_nome_curto_400(self):
        response = self.client.post(
            "/api/clientes/", dados_cliente(nome="Al"), format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("nome", response.data)
        self.assertEqual(Cliente.objects.count(), 0)

    def test_telefone_invalido_400(self):
        response = self.client.post(
            "/api/clientes/", dados_cliente(telefone="123"), format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("telefone", response.data)

    def test_telefone_repetido_400(self):
        criar_cliente(telefone="98987654321")
        response = self.client.post(
            "/api/clientes/", dados_cliente(nome="Outra Pessoa"), format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("telefone", response.data)
        self.assertEqual(Cliente.objects.count(), 1)

    def test_endereco_padrao_curto_400(self):
        response = self.client.post(
            "/api/clientes/", dados_cliente(endereco_padrao="Rua A"), format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("endereco_padrao", response.data)


class ExclusaoDeClienteTests(APITestCase):
    def test_apagar_cliente_com_pedido_409(self):
        cliente = criar_cliente()
        pedido = criar_pedido(cliente)

        response = self.client.delete(f"/api/clientes/{cliente.pk}/")

        self.assertEqual(response.status_code, status.HTTP_409_CONFLICT)
        self.assertIn("pedidos vinculados", response.data["erro"])
        self.assertTrue(Cliente.objects.filter(pk=cliente.pk).exists())
        self.assertTrue(Pedido.objects.filter(pk=pedido.pk).exists())

    def test_apagar_cliente_sem_pedido_204(self):
        cliente = criar_cliente()

        response = self.client.delete(f"/api/clientes/{cliente.pk}/")

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Cliente.objects.filter(pk=cliente.pk).exists())

    def test_apagar_cliente_inexistente_404(self):
        response = self.client.delete("/api/clientes/9999/")
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)