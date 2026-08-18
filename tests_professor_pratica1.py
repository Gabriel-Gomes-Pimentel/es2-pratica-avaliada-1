"""Testes do professor — Prática Avaliada 1 ES2.

Verificam o comportamento esperado da implementação do aluno em
pedidos.py. NÃO são os testes que o aluno deve escrever — esses são
exigidos como entregável separado (test_pedidos.py escrito pelo aluno).
"""

from unittest.mock import MagicMock

import pytest

from pedidos import CalculadoraDesconto, NotificadorEmail, Pedido, ProcessadorPedido


def _pedido(tipo: str, *itens: tuple[float, int]) -> Pedido:
    return Pedido(
        cliente_id="cli-1",
        tipo_cliente=tipo,
        itens=[{"preco": p, "quantidade": q} for p, q in itens],
    )


class TestCalculadoraDesconto:
    def setup_method(self) -> None:
        self.calc = CalculadoraDesconto()

    def test_pedido_vazio_sem_desconto(self) -> None:
        assert self.calc.calcular(_pedido("regular")) == 0

    def test_valor_negativo_levanta(self) -> None:
        with pytest.raises(ValueError):
            self.calc.calcular(_pedido("regular", (-10.0, 1)))

    def test_primeira_compra_dez_por_cento(self) -> None:
        assert self.calc.calcular(_pedido("primeira_compra", (100.0, 1))) == pytest.approx(10.0)

    def test_regular_abaixo_de_200_sem_desconto(self) -> None:
        assert self.calc.calcular(_pedido("regular", (50.0, 3))) == 0

    def test_regular_acima_de_200_cinco_por_cento(self) -> None:
        assert self.calc.calcular(_pedido("regular", (100.0, 3))) == pytest.approx(15.0)

    def test_vip_abaixo_de_500_dez_por_cento(self) -> None:
        assert self.calc.calcular(_pedido("vip", (100.0, 2))) == pytest.approx(20.0)

    def test_vip_acima_de_500_quinze_por_cento(self) -> None:
        assert self.calc.calcular(_pedido("vip", (200.0, 3))) == pytest.approx(90.0)

    def test_tipo_desconhecido_levanta(self) -> None:
        with pytest.raises(ValueError):
            self.calc.calcular(_pedido("ouro", (100.0, 1)))


class TestProcessadorPedido:
    def setup_method(self) -> None:
        self.calc = CalculadoraDesconto()
        self.notificador = MagicMock(spec=NotificadorEmail)
        self.notificador.enviar.return_value = True
        self.proc = ProcessadorPedido(self.calc, self.notificador)

    def test_processa_e_notifica(self) -> None:
        pedido = _pedido("vip", (200.0, 3))  # 600 brutos, 90 desconto, 510 final
        resultado = self.proc.processar(pedido)
        assert resultado["valor_bruto"] == pytest.approx(600.0)
        assert resultado["desconto"] == pytest.approx(90.0)
        assert resultado["valor_final"] == pytest.approx(510.0)
        assert resultado["notificado"] is True
        assert resultado["cliente_id"] == "cli-1"

    def test_notificador_recebe_destinatario_correto(self) -> None:
        pedido = _pedido("regular", (100.0, 1))
        self.proc.processar(pedido)
        args, kwargs = self.notificador.enviar.call_args
        destinatario = args[0] if args else kwargs["destinatario"]
        assert destinatario == "cli-1@exemplo.com"

    def test_mensagem_contem_valor_final_formatado(self) -> None:
        pedido = _pedido("vip", (100.0, 2))  # 200 brutos, 20 desc, 180 final
        self.proc.processar(pedido)
        args, kwargs = self.notificador.enviar.call_args
        mensagem = args[2] if len(args) >= 3 else kwargs["mensagem"]
        assert "R$ 180.00" in mensagem

    def test_assunto_eh_pedido_confirmado(self) -> None:
        pedido = _pedido("regular", (100.0, 1))
        self.proc.processar(pedido)
        args, kwargs = self.notificador.enviar.call_args
        assunto = args[1] if len(args) >= 2 else kwargs["assunto"]
        assert assunto == "Pedido confirmado"

    def test_erro_de_calculo_nao_notifica(self) -> None:
        pedido = _pedido("ouro", (100.0, 1))  # tipo inválido
        with pytest.raises(ValueError):
            self.proc.processar(pedido)
        self.notificador.enviar.assert_not_called()

    def test_pedido_vazio_processa_sem_desconto(self) -> None:
        pedido = _pedido("regular")
        resultado = self.proc.processar(pedido)
        assert resultado["valor_bruto"] == 0
        assert resultado["desconto"] == 0
        assert resultado["valor_final"] == 0
