"""Suite de testes da Pratica Avaliada 1 — ES2.

Organizacao:
- TestCalculadoraDesconto: testes de unidade das regras de desconto,
  incluindo casos de borda (pedido vazio, valor negativo, limiares exatos)
  e um teste parametrizado cobrindo todos os tipos de cliente.
- TestProcessadorPedido: testes do fluxo de orquestracao usando dubles
  (MagicMock) no lugar do NotificadorEmail.

Execucao:
    pytest test_pedidos.py -v
    pytest --cov=pedidos --cov-report=term-missing
"""

from __future__ import annotations

from unittest.mock import MagicMock

import pytest

from pedidos import CalculadoraDesconto, NotificadorEmail, Pedido, ProcessadorPedido

# --------------------------------------------------------------------------- #
# Helpers e fixtures
# --------------------------------------------------------------------------- #


def criar_pedido(
    tipo_cliente: str = "regular",
    *itens: tuple[float, int],
    cliente_id: str = "cli-1",
) -> Pedido:
    """Cria um Pedido a partir de pares (preco, quantidade).

    Mantem os testes legiveis: criar_pedido("vip", (200.0, 3)) descreve
    "um pedido VIP de 3 itens de R$ 200" sem poluir o teste com dicionarios.
    """
    return Pedido(
        cliente_id=cliente_id,
        tipo_cliente=tipo_cliente,
        itens=[{"preco": preco, "quantidade": qtd} for preco, qtd in itens],
    )


@pytest.fixture
def calculadora() -> CalculadoraDesconto:
    """Calculadora real, sem estado compartilhado entre testes."""
    return CalculadoraDesconto()


@pytest.fixture
def notificador_mock() -> MagicMock:
    """Duble do NotificadorEmail que reporta envio bem-sucedido.

    O `spec=NotificadorEmail` garante que o teste falhe se a implementacao
    chamar um metodo que nao existe na interface real (mock estrito).
    """
    mock = MagicMock(spec=NotificadorEmail)
    mock.enviar.return_value = True
    return mock


@pytest.fixture
def processador(calculadora: CalculadoraDesconto, notificador_mock: MagicMock) -> ProcessadorPedido:
    """Processador com calculadora real e notificador dublado."""
    return ProcessadorPedido(calculadora, notificador_mock)


# --------------------------------------------------------------------------- #
# Questao 2a + 2b — testes de unidade da CalculadoraDesconto
# --------------------------------------------------------------------------- #


class TestCalculadoraDesconto:
    """Regras de desconto: casos felizes, bordas e entradas invalidas."""

    # ---------------------------- casos de borda --------------------------- #

    def test_pedido_vazio_nao_recebe_desconto(self, calculadora: CalculadoraDesconto) -> None:
        """Pedido sem itens tem valor bruto 0 e, portanto, desconto 0."""
        pedido = criar_pedido("regular")

        desconto = calculadora.calcular(pedido)

        assert desconto == 0, (
            f"Pedido vazio deveria ter desconto 0, mas retornou {desconto}."
        )

    def test_valor_bruto_negativo_levanta_value_error(
        self, calculadora: CalculadoraDesconto
    ) -> None:
        """Valor bruto negativo e entrada invalida e deve interromper o calculo."""
        pedido = criar_pedido("regular", (-10.0, 1))

        with pytest.raises(ValueError, match="negativo"):
            calculadora.calcular(pedido)

    def test_tipo_de_cliente_desconhecido_levanta_value_error(
        self, calculadora: CalculadoraDesconto
    ) -> None:
        """Tipo fora do dominio conhecido nao pode receber desconto silencioso."""
        pedido = criar_pedido("ouro", (100.0, 1))

        with pytest.raises(ValueError, match="desconhecido"):
            calculadora.calcular(pedido)

    # ---------------------------- casos felizes ---------------------------- #

    def test_primeira_compra_recebe_dez_por_cento(
        self, calculadora: CalculadoraDesconto
    ) -> None:
        """Cliente de primeira compra tem 10% independente do valor."""
        pedido = criar_pedido("primeira_compra", (100.0, 1))  # bruto 100

        desconto = calculadora.calcular(pedido)

        assert desconto == pytest.approx(10.0), (
            f"Primeira compra de R$ 100 deveria render R$ 10 de desconto, "
            f"mas rendeu R$ {desconto}."
        )

    def test_regular_abaixo_do_limiar_nao_recebe_desconto(
        self, calculadora: CalculadoraDesconto
    ) -> None:
        """Cliente regular so ganha desconto a partir de R$ 200."""
        pedido = criar_pedido("regular", (50.0, 3))  # bruto 150

        desconto = calculadora.calcular(pedido)

        assert desconto == 0, (
            f"Pedido regular de R$ 150 (abaixo de R$ 200) nao deveria ter "
            f"desconto, mas teve R$ {desconto}."
        )

    def test_regular_acima_do_limiar_recebe_cinco_por_cento(
        self, calculadora: CalculadoraDesconto
    ) -> None:
        """Cliente regular com R$ 300 recebe 5% = R$ 15."""
        pedido = criar_pedido("regular", (100.0, 3))  # bruto 300

        desconto = calculadora.calcular(pedido)

        assert desconto == pytest.approx(15.0), (
            f"Pedido regular de R$ 300 deveria render R$ 15 (5%), "
            f"mas rendeu R$ {desconto}."
        )

    def test_vip_abaixo_do_limiar_recebe_dez_por_cento(
        self, calculadora: CalculadoraDesconto
    ) -> None:
        """VIP abaixo de R$ 500 recebe a taxa padrao de 10%."""
        pedido = criar_pedido("vip", (100.0, 2))  # bruto 200

        desconto = calculadora.calcular(pedido)

        assert desconto == pytest.approx(20.0), (
            f"VIP com R$ 200 deveria render R$ 20 (10%), mas rendeu R$ {desconto}."
        )

    def test_vip_acima_do_limiar_recebe_quinze_por_cento(
        self, calculadora: CalculadoraDesconto
    ) -> None:
        """VIP a partir de R$ 500 sobe para 15%."""
        pedido = criar_pedido("vip", (200.0, 3))  # bruto 600

        desconto = calculadora.calcular(pedido)

        assert desconto == pytest.approx(90.0), (
            f"VIP com R$ 600 deveria render R$ 90 (15%), mas rendeu R$ {desconto}."
        )

    # ------------------------- bordas dos limiares ------------------------- #

    @pytest.mark.parametrize(
        ("tipo_cliente", "preco", "quantidade", "desconto_esperado", "cenario"),
        [
            ("regular", 199.99, 1, 0.0, "1 centavo abaixo do limiar de R$ 200"),
            ("regular", 200.0, 1, 10.0, "exatamente no limiar de R$ 200 (5%)"),
            ("vip", 499.99, 1, 50.0, "1 centavo abaixo do limiar de R$ 500 (10%)"),
            ("vip", 500.0, 1, 75.0, "exatamente no limiar de R$ 500 (15%)"),
        ],
    )
    def test_limiares_sao_inclusivos(
        self,
        calculadora: CalculadoraDesconto,
        tipo_cliente: str,
        preco: float,
        quantidade: int,
        desconto_esperado: float,
        cenario: str,
    ) -> None:
        """Os limiares usam >=, entao o valor exato ja recebe a taxa maior."""
        pedido = criar_pedido(tipo_cliente, (preco, quantidade))

        desconto = calculadora.calcular(pedido)

        assert desconto == pytest.approx(desconto_esperado), (
            f"Cenario '{cenario}': esperado R$ {desconto_esperado}, "
            f"obtido R$ {desconto}."
        )

    # ------------- Questao 2b: teste parametrizado por tipo ---------------- #

    @pytest.mark.parametrize(
        ("tipo_cliente", "itens", "desconto_esperado"),
        [
            # (tipo, [(preco, quantidade), ...], desconto esperado)
            ("primeira_compra", [(80.0, 1)], 8.0),        # 80 bruto  -> 10%
            ("primeira_compra", [(300.0, 2)], 60.0),      # 600 bruto -> 10% (sem faixa)
            ("regular", [(30.0, 5)], 0.0),                # 150 bruto -> abaixo de 200
            ("regular", [(120.0, 2)], 12.0),              # 240 bruto -> 5%
            ("vip", [(150.0, 2)], 30.0),                  # 300 bruto -> 10%
            ("vip", [(400.0, 2)], 120.0),                 # 800 bruto -> 15%
            ("vip", [(100.0, 3), (250.0, 1)], 82.5),      # 550 bruto -> 15%, varios itens
        ],
        ids=[
            "primeira_compra_valor_baixo",
            "primeira_compra_valor_alto",
            "regular_abaixo_do_limiar",
            "regular_acima_do_limiar",
            "vip_abaixo_do_limiar",
            "vip_acima_do_limiar",
            "vip_com_multiplos_itens",
        ],
    )
    def test_desconto_por_tipo_de_cliente(
        self,
        calculadora: CalculadoraDesconto,
        tipo_cliente: str,
        itens: list[tuple[float, int]],
        desconto_esperado: float,
    ) -> None:
        """Matriz de regras: cada tipo de cliente em cada faixa de valor."""
        pedido = criar_pedido(tipo_cliente, *itens)

        desconto = calculadora.calcular(pedido)

        assert desconto == pytest.approx(desconto_esperado), (
            f"Cliente '{tipo_cliente}' com bruto R$ {pedido.valor_bruto}: "
            f"esperado desconto R$ {desconto_esperado}, obtido R$ {desconto}."
        )

    @pytest.mark.parametrize(
        "tipo_invalido",
        ["ouro", "VIP", "", "premium", "regular "],
        ids=["ouro", "vip_maiusculo", "string_vazia", "premium", "espaco_no_fim"],
    )
    def test_tipos_invalidos_sempre_levantam(
        self, calculadora: CalculadoraDesconto, tipo_invalido: str
    ) -> None:
        """A validacao e estrita: nem variacao de caixa nem espaco extra passam."""
        pedido = criar_pedido(tipo_invalido, (100.0, 1))

        with pytest.raises(ValueError):
            calculadora.calcular(pedido)

    def test_desconto_nunca_excede_o_valor_bruto(
        self, calculadora: CalculadoraDesconto
    ) -> None:
        """Propriedade geral: o desconto e sempre uma fracao do valor bruto."""
        pedido = criar_pedido("vip", (999.99, 7))

        desconto = calculadora.calcular(pedido)

        assert 0 <= desconto <= pedido.valor_bruto, (
            f"Desconto R$ {desconto} fora do intervalo valido "
            f"[0, {pedido.valor_bruto}]."
        )


# --------------------------------------------------------------------------- #
# Questao 2a + 2c — testes do ProcessadorPedido com dubles
# --------------------------------------------------------------------------- #


class TestProcessadorPedido:
    """Fluxo de orquestracao: calculo, notificacao e formato do retorno."""

    def test_processa_pedido_vip_com_valores_corretos(
        self, processador: ProcessadorPedido
    ) -> None:
        """Fluxo principal: bruto 600, desconto 90 (15%), final 510."""
        pedido = criar_pedido("vip", (200.0, 3))

        resultado = processador.processar(pedido)

        assert resultado["valor_bruto"] == pytest.approx(600.0), (
            f"Valor bruto incorreto: {resultado['valor_bruto']}."
        )
        assert resultado["desconto"] == pytest.approx(90.0), (
            f"Desconto incorreto: {resultado['desconto']}."
        )
        assert resultado["valor_final"] == pytest.approx(510.0), (
            f"Valor final deveria ser bruto - desconto = 510, "
            f"mas foi {resultado['valor_final']}."
        )
        assert resultado["cliente_id"] == "cli-1"
        assert resultado["notificado"] is True

    def test_processa_pedido_regular_sem_desconto(
        self, processador: ProcessadorPedido
    ) -> None:
        """Fluxo principal sem desconto: valor final igual ao bruto."""
        pedido = criar_pedido("regular", (50.0, 2))  # bruto 100, abaixo de 200

        resultado = processador.processar(pedido)

        assert resultado["desconto"] == 0, (
            f"Pedido regular de R$ 100 nao deveria ter desconto, "
            f"mas teve R$ {resultado['desconto']}."
        )
        assert resultado["valor_final"] == pytest.approx(resultado["valor_bruto"]), (
            "Sem desconto, o valor final deve ser igual ao valor bruto."
        )

    def test_retorno_contem_todas_as_chaves_do_contrato(
        self, processador: ProcessadorPedido
    ) -> None:
        """O dicionario de retorno e o contrato publico do processador."""
        pedido = criar_pedido("primeira_compra", (100.0, 1))

        resultado = processador.processar(pedido)

        chaves_esperadas = {
            "cliente_id",
            "valor_bruto",
            "desconto",
            "valor_final",
            "notificado",
        }
        assert set(resultado) == chaves_esperadas, (
            f"Chaves do retorno divergem do contrato. "
            f"Faltando: {chaves_esperadas - set(resultado)}; "
            f"sobrando: {set(resultado) - chaves_esperadas}."
        )

    # --------------- Questao 2c: verificacao via MagicMock ----------------- #

    def test_notificador_recebe_argumentos_exatos(
        self, calculadora: CalculadoraDesconto
    ) -> None:
        """Verifica a chamada ao colaborador com assert_called_once_with.

        Pedido VIP de R$ 200 -> 10% -> valor final R$ 180,00. O duble permite
        checar destinatario, assunto e mensagem sem enviar e-mail de verdade.
        """
        notificador = MagicMock(spec=NotificadorEmail)
        notificador.enviar.return_value = True
        processador = ProcessadorPedido(calculadora, notificador)
        pedido = criar_pedido("vip", (100.0, 2), cliente_id="cli-42")

        processador.processar(pedido)

        notificador.enviar.assert_called_once_with(
            "cli-42@exemplo.com",
            "Pedido confirmado",
            "Ola, cli-42! Seu pedido foi confirmado. Total a pagar: R$ 180.00.",
        )

    def test_mensagem_contem_valor_final_formatado_em_reais(
        self, processador: ProcessadorPedido, notificador_mock: MagicMock
    ) -> None:
        """A mensagem precisa trazer o valor final no formato 'R$ X.XX'."""
        pedido = criar_pedido("vip", (100.0, 2))  # final 180.00

        processador.processar(pedido)

        mensagem = notificador_mock.enviar.call_args.args[2]
        assert "R$ 180.00" in mensagem, (
            f"Mensagem enviada nao contem o valor final formatado: {mensagem!r}."
        )

    def test_resultado_reflete_falha_do_notificador(
        self, calculadora: CalculadoraDesconto
    ) -> None:
        """Se o envio falhar, 'notificado' deve ser False — sem mascarar o erro."""
        notificador = MagicMock(spec=NotificadorEmail)
        notificador.enviar.return_value = False
        processador = ProcessadorPedido(calculadora, notificador)
        pedido = criar_pedido("regular", (100.0, 1))

        resultado = processador.processar(pedido)

        assert resultado["notificado"] is False, (
            "O campo 'notificado' deve espelhar o retorno de NotificadorEmail.enviar."
        )

    def test_erro_no_calculo_propaga_sem_notificar(
        self, processador: ProcessadorPedido, notificador_mock: MagicMock
    ) -> None:
        """Tipo invalido: a excecao sobe e nenhum e-mail e disparado."""
        pedido = criar_pedido("ouro", (100.0, 1))

        with pytest.raises(ValueError):
            processador.processar(pedido)

        notificador_mock.enviar.assert_not_called()

    def test_valor_negativo_propaga_sem_notificar(
        self, processador: ProcessadorPedido, notificador_mock: MagicMock
    ) -> None:
        """Mesma garantia para a outra entrada invalida (valor negativo)."""
        pedido = criar_pedido("regular", (-50.0, 2))

        with pytest.raises(ValueError):
            processador.processar(pedido)

        notificador_mock.enviar.assert_not_called()

    def test_pedido_vazio_e_processado_e_notificado(
        self, processador: ProcessadorPedido, notificador_mock: MagicMock
    ) -> None:
        """Pedido vazio e valido: zera tudo, mas ainda assim notifica."""
        pedido = criar_pedido("regular")

        resultado = processador.processar(pedido)

        assert resultado["valor_bruto"] == 0
        assert resultado["desconto"] == 0
        assert resultado["valor_final"] == 0
        notificador_mock.enviar.assert_called_once()

    def test_processador_delega_o_calculo_a_calculadora(self) -> None:
        """O processador nao recalcula regra de negocio: ele delega.

        Com a calculadora tambem dublada, um desconto arbitrario (R$ 7) deve
        aparecer intacto no resultado — prova de que nao ha regra duplicada
        dentro do ProcessadorPedido.
        """
        calculadora_mock = MagicMock(spec=CalculadoraDesconto)
        calculadora_mock.calcular.return_value = 7.0
        notificador = MagicMock(spec=NotificadorEmail)
        notificador.enviar.return_value = True
        processador = ProcessadorPedido(calculadora_mock, notificador)
        pedido = criar_pedido("regular", (100.0, 1))

        resultado = processador.processar(pedido)

        calculadora_mock.calcular.assert_called_once_with(pedido)
        assert resultado["desconto"] == pytest.approx(7.0)
        assert resultado["valor_final"] == pytest.approx(93.0), (
            "O valor final deve usar o desconto devolvido pela calculadora."
        )


# --------------------------------------------------------------------------- #
# Testes da dataclass Pedido (propriedade valor_bruto)
# --------------------------------------------------------------------------- #


class TestPedido:
    """A propriedade valor_bruto e a base de todo o calculo."""

    def test_valor_bruto_soma_preco_vezes_quantidade(self) -> None:
        """Soma ponderada de todos os itens."""
        pedido = criar_pedido("regular", (10.0, 3), (5.5, 2))

        assert pedido.valor_bruto == pytest.approx(41.0), (
            f"10*3 + 5.5*2 = 41, mas valor_bruto retornou {pedido.valor_bruto}."
        )

    def test_valor_bruto_de_pedido_sem_itens_e_zero(self) -> None:
        """Pedido recem-criado tem lista de itens vazia e bruto 0."""
        pedido = Pedido(cliente_id="cli-1")

        assert pedido.valor_bruto == 0
        assert pedido.tipo_cliente == "regular", (
            "O tipo padrao documentado na dataclass e 'regular'."
        )
