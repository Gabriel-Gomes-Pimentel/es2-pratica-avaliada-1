# PRÁTICA AVALIADA 1 - ES2 (10 pontos)

**Módulo/Semana:** 4

**Conteúdo avaliado:** Módulos 1, 2 e 3 (Unidades 1, 2 e 3)

**Duração sugerida:** 2 horas

**Tipo:** Prática integradora avaliativa

**Linguagem:** Python 3.10+ com pytest

---

## CONTEXTUALIZAÇÃO

A **"AgileTech Solutions"** está desenvolvendo um sistema de e-commerce
e contratou você para garantir a qualidade do módulo de
**processamento de pedidos**. O time entregou uma versão inicial do
módulo (`pedidos.py`) com **classes e métodos especificados, mas sem
implementação**. Sua tarefa é:

1. Implementar a lógica de negócio descrita nos docstrings.
2. Escrever uma suíte completa de testes automatizados com **pytest**.
3. Validar que sua implementação está coberta por testes (mínimo 80%
   de cobertura).
4. Identificar um *code smell* presente no código base e justificar
   sua identificação.

---

## CÓDIGO BASE

O arquivo `pedidos.py` contém:

- `Pedido`: dataclass com `cliente_id`, `itens`, `tipo_cliente` e
  propriedade `valor_bruto`.
- `NotificadorEmail`: protocolo (interface) para envio de e-mails.
- `CalculadoraDesconto`: regras de desconto (a implementar — ver
  docstring).
- `ProcessadorPedido`: orquestra cálculo + notificação (a implementar
  — ver docstring).

Os docstrings descrevem **exatamente** o comportamento esperado.
Implemente conforme especificado — os testes do professor validarão
contra essa especificação.

---

## QUESTÃO 1: Implementação (3,0 pontos)

Implemente os métodos `CalculadoraDesconto.calcular` e
`ProcessadorPedido.processar` em `pedidos.py`, seguindo estritamente
os docstrings.

### Critérios de Avaliação

| Critério | Pontuação |
|---|---:|
| `CalculadoraDesconto` aplica corretamente as regras de cada tipo de cliente | 1,2 |
| `CalculadoraDesconto` valida entradas inválidas com `ValueError` | 0,4 |
| `ProcessadorPedido` calcula valor final corretamente | 0,6 |
| `ProcessadorPedido` chama o notificador com argumentos corretos | 0,5 |
| `ProcessadorPedido` propaga exceções sem notificar | 0,3 |

---

## QUESTÃO 2: Testes Automatizados (5,5 pontos)

Crie o arquivo `test_pedidos.py` com sua suíte de testes pytest
cobrindo a implementação que você fez.

### Requisitos obrigatórios

**a) (1,5 pontos)** Testes básicos de unidade (Unidade 1):
- Pelo menos **4 testes** de `CalculadoraDesconto` cobrindo casos
  felizes e de borda (pedido vazio, valor negativo, cada tipo de
  cliente).
- Pelo menos **2 testes** de `ProcessadorPedido` para o fluxo principal.
- Nomes de testes descritivos no padrão `test_<comportamento>`.
- Uso correto de `assert` e mensagens claras em caso de falha.

**b) (2,0 pontos)** Testes parametrizados (Unidade 2):
- Pelo menos **um teste usando `@pytest.mark.parametrize`** cobrindo
  os diferentes tipos de cliente da `CalculadoraDesconto`, com pelo
  menos 4 conjuntos de parâmetros.

**c) (1,5 pontos)** Testes com dublês (Unidade 2):
- Pelo menos **um teste de `ProcessadorPedido` usando `MagicMock`**
  (ou `unittest.mock.Mock`) para substituir o `NotificadorEmail`.
- Verificar via `assert_called_once_with` (ou equivalente) que o
  notificador foi chamado com os argumentos corretos.

**d) (0,5 pontos)** Cobertura mínima de 80% sobre `pedidos.py`,
verificada com:

```bash
pytest --cov=pedidos --cov-report=term-missing
```

### Critérios de Avaliação

| Critério | Pontuação |
|---|---:|
| Testes básicos cobrem casos felizes e de borda | 1,5 |
| Teste parametrizado correto com ≥4 conjuntos | 2,0 |
| Teste com mock verifica chamada ao notificador | 1,5 |
| Cobertura ≥ 80% atestada | 0,5 |

---

## QUESTÃO 3: Identificação de Code Smell (1,5 pontos)

Crie o arquivo `analise-smell.md` com:

**a) (0,8 pontos)** Identifique **um code smell** presente em
`pedidos.py` (após sua implementação). Pode ser na sua implementação
ou na estrutura herdada — o objetivo é praticar a identificação.

Nomeie o smell usando a terminologia do catálogo de Fowler (Long
Method, Primitive Obsession, Feature Envy, Magic Numbers, etc.).

**b) (0,7 pontos)** Justifique em 1–2 parágrafos:
- **Por que** o que você identificou é um smell.
- **Qual refatoração** (também nomeada — Extract Method, Replace Magic
  Number with Symbolic Constant, etc.) você aplicaria para resolvê-lo.

**Observação:** Você NÃO precisa aplicar a refatoração nesta prática.
Apenas identificar e propor.

### Critérios de Avaliação

| Critério | Pontuação |
|---|---:|
| Smell corretamente nomeado e localizado | 0,8 |
| Justificativa coerente + refatoração proposta nomeada | 0,7 |

---

## ESTRUTURA DE ARQUIVOS ESPERADA

```
es2-pratica-avaliada-1/
├── README.md
├── pedidos.py             (implementado por você)
├── test_pedidos.py        (criado por você)
├── analise-smell.md       (criado por você)
├── tests_professor_pratica1.py  (fornecido — não editar)
└── requirements.txt
```

---

## INSTRUÇÕES DE EXECUÇÃO

```bash
pip install -r requirements.txt

# Roda seus testes:
pytest test_pedidos.py -v

# Verifica cobertura:
pytest --cov=pedidos --cov-report=term-missing
```

---

## ENTREGA

1. **Repositório GitHub** com todos os arquivos da prática.
2. **Link do repositório** submetido na plataforma de ensino.
3. Os testes do professor (`tests_professor_pratica1.py`) serão
   executados automaticamente contra sua implementação — verifique
   antes de submeter que eles passam:

   ```bash
   pytest tests_professor_pratica1.py -v
   ```

### Prazos

- **Início:** Módulo/Semana 4
- **Entrega:** Final do Módulo/Semana 4
- **Feedback:** Módulo/Semana 5

---

## IMPORTANTE

- Esta é uma **avaliação individual**.
- Consulta aos materiais didáticos é **permitida e encorajada**.
- Plágio será **penalizado com nota zero**.
- A prática integra testes de unidade (Unidade 1), testes
  parametrizados e dublês (Unidade 2) e identificação de smells
  (Unidade 3).

---

## OBSERVAÇÕES SOBRE CORREÇÃO

- A implementação de `pedidos.py` é validada por
  `tests_professor_pratica1.py` (correção automática).
- A suíte de testes do aluno (`test_pedidos.py`) é avaliada
  manualmente pelos critérios de qualidade descritos na Questão 2.
- A análise de smell (`analise-smell.md`) é avaliada manualmente.
- A cobertura é verificada via `pytest-cov`.

---

## MATERIAL DIDÁTICO

- Plano de Estudos das Unidades 1, 2 e 3.
- Learning Check das Unidades 1, 2 e 3.
