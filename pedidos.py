"""Sistema de Gerenciamento de Pedidos — código base da PA1.

O aluno deve implementar os métodos marcados com `raise NotImplementedError`
e escrever testes pytest cobrindo os requisitos descritos no README.md.

Estrutura:
- Pedido: representa um pedido com itens, valor, tipo de cliente.
- CalculadoraDesconto: aplica regras de desconto.
- NotificadorEmail: interface para envio de e-mail (mockável).
- ProcessadorPedido: orquestra cálculo de desconto + notificação.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Protocol


@dataclass
class Pedido:
    cliente_id: str
    itens: list[dict] = field(default_factory=list)
    tipo_cliente: str = "regular"  # "regular", "vip", "primeira_compra"

    @property
    def valor_bruto(self) -> float:
        return sum(item["preco"] * item["quantidade"] for item in self.itens)


class NotificadorEmail(Protocol):
    def enviar(self, destinatario: str, assunto: str, mensagem: str) -> bool:
        ...


class CalculadoraDesconto:
    """Aplica regras de desconto sobre o valor bruto do pedido.

    Regras (a implementar):
    - Pedido vazio (valor_bruto == 0): desconto 0.
    - Valor bruto negativo: levantar ValueError.
    - Cliente "primeira_compra": 10% de desconto.
    - Cliente "regular": 5% se valor_bruto >= 200, senão 0%.
    - Cliente "vip": 15% se valor_bruto >= 500, senão 10%.
    - Tipo de cliente desconhecido: levantar ValueError.

    Retorna o **valor do desconto** (não o valor final).
    """

    # Percentuais e limiares das regras de negocio.
    TAXA_PRIMEIRA_COMPRA = 0.10
    TAXA_REGULAR = 0.05
    LIMIAR_REGULAR = 200.0
    TAXA_VIP_PADRAO = 0.10
    TAXA_VIP_ALTA = 0.15
    LIMIAR_VIP = 500.0

    CASAS_DECIMAIS = 2

    TIPOS_VALIDOS = frozenset({"regular", "vip", "primeira_compra"})

    def calcular(self, pedido: Pedido) -> float:
        """Retorna o valor do desconto aplicavel ao pedido.

        Raises:
            ValueError: se o valor bruto for negativo ou se o tipo de cliente
                nao for reconhecido.
        """
        valor_bruto = pedido.valor_bruto

        if valor_bruto < 0:
            raise ValueError(
                f"Valor bruto nao pode ser negativo (recebido: {valor_bruto})."
            )

        # A ordem das regras segue o docstring da especificacao: pedido vazio
        # resolve para desconto 0 antes de qualquer outra verificacao.
        if valor_bruto == 0:
            return 0.0

        if pedido.tipo_cliente not in self.TIPOS_VALIDOS:
            raise ValueError(
                f"Tipo de cliente desconhecido: {pedido.tipo_cliente!r}. "
                f"Esperado um de {sorted(self.TIPOS_VALIDOS)}."
            )

        taxa = self._taxa_para(pedido.tipo_cliente, valor_bruto)
        return round(valor_bruto * taxa, self.CASAS_DECIMAIS)

    def _taxa_para(self, tipo_cliente: str, valor_bruto: float) -> float:
        """Percentual de desconto aplicavel ao par (tipo de cliente, valor)."""
        if tipo_cliente == "primeira_compra":
            return self.TAXA_PRIMEIRA_COMPRA
        if tipo_cliente == "regular":
            return self.TAXA_REGULAR if valor_bruto >= self.LIMIAR_REGULAR else 0.0
        # Aqui tipo_cliente == "vip": os demais casos ja foram tratados/validados.
        return self.TAXA_VIP_ALTA if valor_bruto >= self.LIMIAR_VIP else self.TAXA_VIP_PADRAO


class ProcessadorPedido:
    """Orquestra o processamento de um pedido.

    Fluxo (a implementar):
    1. Calcular o desconto via CalculadoraDesconto.
    2. Calcular o valor final = valor_bruto - desconto.
    3. Notificar o cliente via NotificadorEmail com um resumo do pedido.
       - assunto: "Pedido confirmado"
       - mensagem deve conter o valor final formatado como "R$ X.XX"
       - destinatario: f"{pedido.cliente_id}@exemplo.com"
    4. Retornar um dicionário:
       {
           "cliente_id": ...,
           "valor_bruto": ...,
           "desconto": ...,
           "valor_final": ...,
           "notificado": True/False,  # resultado de notificador.enviar
       }

    Se a calculadora levantar ValueError, NÃO notificar e propagar a exceção.
    """

    ASSUNTO = "Pedido confirmado"
    DOMINIO_EMAIL = "exemplo.com"

    def __init__(
        self,
        calculadora: CalculadoraDesconto,
        notificador: NotificadorEmail,
    ) -> None:
        self.calculadora = calculadora
        self.notificador = notificador

    def processar(self, pedido: Pedido) -> dict:
        """Calcula o desconto, notifica o cliente e devolve o resumo do pedido.

        Raises:
            ValueError: propagado da calculadora, sem notificar o cliente.
        """
        # Se calcular() levantar ValueError, a excecao sobe daqui e nenhuma
        # notificacao chega a ser enviada.
        desconto = self.calculadora.calcular(pedido)
        valor_bruto = pedido.valor_bruto
        valor_final = valor_bruto - desconto

        notificado = self.notificador.enviar(
            f"{pedido.cliente_id}@{self.DOMINIO_EMAIL}",
            self.ASSUNTO,
            self._montar_mensagem(pedido, valor_final),
        )

        return {
            "cliente_id": pedido.cliente_id,
            "valor_bruto": valor_bruto,
            "desconto": desconto,
            "valor_final": valor_final,
            "notificado": notificado,
        }

    def _montar_mensagem(self, pedido: Pedido, valor_final: float) -> str:
        """Resumo enviado ao cliente, com o valor final no formato 'R$ X.XX'."""
        return (
            f"Ola, {pedido.cliente_id}! Seu pedido foi confirmado. "
            f"Total a pagar: R$ {valor_final:.2f}."
        )
