# Análise de Code Smell — Prática Avaliada 1 (ES2)

**Arquivo analisado:** `pedidos.py`
**Autor:** Gabriel Pimentel

---

## a) Smell identificado

**Smell:** *Primitive Obsession* (Obsessão por Primitivos) — catálogo de Fowler,
capítulo "Bad Smells in Code".

**Localização:** dataclass `Pedido`, nos campos `tipo_cliente: str` e
`itens: list[dict]`, com efeito propagado para `CalculadoraDesconto.calcular`
e `CalculadoraDesconto._taxa_para`, que consomem esses primitivos.

```python
@dataclass
class Pedido:
    cliente_id: str
    itens: list[dict] = field(default_factory=list)   # <- dict cru como item
    tipo_cliente: str = "regular"                     # <- type code em string
```

Dois conceitos centrais do domínio estão representados por tipos primitivos da
linguagem em vez de tipos próprios:

1. **`tipo_cliente` é um *type code* em `str`.** O domínio tem exatamente três
   valores válidos (`"regular"`, `"vip"`, `"primeira_compra"`), mas o tipo
   declarado admite qualquer string.
2. **Cada item é um `dict` com chaves implícitas.** O contrato `{"preco": ...,
   "quantidade": ...}` só existe na cabeça de quem escreveu `valor_bruto` — não
   há nada no código que o declare ou o valide.

---

## b) Justificativa e refatoração proposta

### Por que isso é um smell

O problema central da obsessão por primitivos é que o **tipo não carrega as
regras do conceito que representa**, então essas regras precisam ser
reimplementadas em todo lugar que toca o dado. Como `tipo_cliente` é uma `str`
qualquer, nada impede a criação de `Pedido(cliente_id="x", tipo_cliente="VIP")`:
o objeto nasce inválido e só explode mais tarde, dentro de
`CalculadoraDesconto.calcular`, na forma de um `ValueError` em tempo de
execução. Isso empurra para runtime um erro que um tipo dedicado pegaria na
construção do objeto — e a suíte de testes evidencia a fragilidade: os casos
`"VIP"` (variação de caixa) e `"regular "` (espaço acidental) são rejeitados,
embora a intenção do chamador fosse claramente válida. Pior, a validação
`tipo not in TIPOS_VALIDOS` está hoje na calculadora, mas o mesmo conhecimento
terá de ser duplicado em qualquer outra regra futura que dependa do tipo de
cliente (cálculo de frete, programa de fidelidade, prazo de entrega). Essa
duplicação é exatamente o gatilho do *Shotgun Surgery*: acrescentar o tipo
`"ouro"` obrigaria a alterar vários pontos espalhados do sistema, quando
deveria ser uma mudança local. O mesmo raciocínio vale para `list[dict]`: um
erro de digitação em `"preco"` produz `KeyError` dentro de `valor_bruto`, e não
há onde alojar invariantes óbvias do domínio, como "quantidade deve ser
positiva".

### Refatoração proposta

Aplicaria **Replace Type Code with Subclasses** (ou, na formulação da 2ª edição
de Fowler, *Replace Type Code with State/Strategy*) sobre `tipo_cliente`,
começando pelo passo mais simples de **Replace Primitive with Object**:
substituir a `str` por um `enum.Enum` `TipoCliente`, o que move a validação para
a fronteira do sistema — um valor inválido deixa de existir depois da
construção, e a checagem `not in TIPOS_VALIDOS` desaparece da calculadora. Em
seguida, como cada tipo de cliente tem sua própria política de desconto, o passo
natural é **Replace Conditional with Polymorphism**, convertendo o encadeamento
de `if` de `_taxa_para` em uma estratégia por tipo: cada política encapsula sua
taxa e seu limiar, e incluir um tipo `"ouro"` passa a ser adicionar uma classe,
sem tocar no código existente (princípio aberto/fechado). Para os itens,
aplicaria **Replace Primitive with Object** criando uma dataclass `ItemPedido`
com `preco: float` e `quantidade: int`, que valida seus próprios invariantes no
`__post_init__` e expõe um `subtotal`; `valor_bruto` passaria a somar
`item.subtotal`, deixando de depender de chaves de dicionário não declaradas.

---

## Outros smells observados (registro complementar)

| Smell | Onde | Refatoração indicada | Situação |
|---|---|---|---|
| *Magic Numbers* | Percentuais (`0.05`, `0.10`, `0.15`) e limiares (`200`, `500`) das regras de desconto | **Replace Magic Number with Symbolic Constant** | Já aplicada nesta entrega: viraram as constantes `TAXA_REGULAR`, `LIMIAR_VIP` etc. em `CalculadoraDesconto` |
| *Magic Strings* | `"Pedido confirmado"` e o domínio `"exemplo.com"` em `ProcessadorPedido` | **Replace Magic Number with Symbolic Constant** (mesma técnica para literais) | Já aplicada: constantes `ASSUNTO` e `DOMINIO_EMAIL` |
| *Divergent Change* (latente) | `CalculadoraDesconto` concentra tanto as taxas quanto os limiares de todas as faixas | **Extract Class** para uma política de descontos configurável | Não aplicada — só faz sentido quando as regras começarem a variar por campanha ou região |

Conforme a Observação da Questão 3, nenhuma dessas refatorações estruturais foi
aplicada nesta prática: o objetivo aqui é identificar e propor. As únicas
mudanças efetivamente realizadas foram as de *Replace Magic Number with
Symbolic Constant*, adotadas já na escrita inicial da implementação.
