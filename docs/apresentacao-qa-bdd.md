# Guia de Apresentação: Refatoração de QA, BDD com Gherkin, Cypress e Selenium

Este documento reúne os conceitos, decisões arquiteturais, comparativos técnicos, resultados reais e um roteiro prático para apresentar as melhorias implementadas no projeto **CloudStudy**.

---

## 1. O Problema (Antes da Refatoração)

Anteriormente, o repositório mantinha código de produção e arquivos de teste misturados nos mesmos diretórios:

- `backend/` continha os módulos da AWS Lambda misturados com `test_*.py`.
- `frontend/` continha a aplicação web misturada com `*.test.js`.
- Existiam apenas testes unitários; não havia validação automatizada da jornada completa do usuário no navegador (End-to-End).
- Não havia documentação viva de comportamento conectando requisitos de negócio aos testes automatizados.

### Impactos desse modelo
- **Deploy poluído**: o workflow do GitHub Pages publica a pasta `frontend/` inteira — antes, os arquivos `*.test.js` iam junto para produção. O mesmo risco ocorre ao empacotar `backend/` para a AWS Lambda.
- **Baixa visibilidade para negócio**: testes unitários validam funções internas, mas não comunicam de forma legível quais fluxos do usuário estão protegidos.
- **Ausência de cobertura de interface**: regressões no DOM, diálogos, validações de formulário, upload de arquivos e integração visual não eram detectadas automaticamente.

---

## 2. A Solução (Depois da Refatoração)

O projeto foi reorganizado separando **código executável** de **engenharia de qualidade (`tests/`)**, estruturado em camadas alinhadas à **Pirâmide de Testes**:

```text
cloudstudy-chatbot/
├── backend/                     # Apenas código de produção (AWS Lambda)
├── frontend/                    # Apenas código de produção (Web / GitHub Pages)
└── tests/
    ├── unit/                    # Base da pirâmide: rápidos e isolados
    │   ├── backend/             # 193 testes unitários Python (unittest)
    │   └── frontend/            # 83 testes unitários JavaScript (node:test)
    ├── bdd/
    │   └── features/            # Especificações Gherkin compartilhadas (Single Source of Truth)
    ├── e2e-cypress/             # Topo da pirâmide (PoC 1): Cypress + Cucumber + POM
    └── e2e-selenium/            # Topo da pirâmide (PoC 2): Selenium + pytest-bdd + POM
```

### Principais ganhos arquiteturais
1. **Separação limpa de responsabilidades**: produção (`backend/`, `frontend/`) desacoplada de testes (`tests/`).
2. **Pirâmide de testes equilibrada**: base larga e instantânea (276 testes unitários executam em menos de 1 segundo) + camada E2E focada nos fluxos críticos do usuário (17 cenários de ponta a ponta).
3. **Documentação viva compartilhada**: um único conjunto de arquivos `.feature` alimenta **tanto** o Cypress quanto o Selenium.

---

## 3. BDD e Gherkin na Prática

### O que explicar na apresentação
- **BDD (Behavior-Driven Development)** é uma prática ágil que aproxima negócio, desenvolvimento e QA usando uma **linguagem ubíqua** para descrever como o sistema deve se comportar do ponto de vista do usuário.
- **Gherkin** é a sintaxe estruturada usada nos arquivos `.feature` (`Feature`, `Scenario`, `Given`, `When`, `Then`, `And`):
  - `Given` (Dado): pré-condição / estado inicial.
  - `When` (Quando): ação executada pelo usuário.
  - `Then` (Então): resultado observável esperado.

### Por que isso é importante?
Os cenários em `tests/bdd/features/` não mencionam seletores CSS, IDs HTML ou chamadas HTTP. Qualquer pessoa (gerente, PO, desenvolvedor ou QA) consegue ler e validar se o comportamento atende ao requisito.

### Cobertura implementada (4 features, 17 cenários)
| Arquivo `.feature` | Fluxos cobertos | Cenários |
|---|---|---:|
| `autenticacao.feature` | Tela de login sem sessão, sessão válida no cabeçalho, retorno de erro do Cognito (`?error=access_denied`) | 3 |
| `notebooks.feature` | Lista vazia, listagem de cards, criação com abertura automática, validação de nome obrigatório, edição e exclusão confirmada | 6 |
| `documentos.feature` | Estado vazio, listagem com status, upload de arquivo válido (`.txt`), recusa de formato inválido (`.exe`) e exclusão em dois cliques | 5 |
| `chat.feature` | Envio de pergunta com citações/fontes, limpeza com "Nova conversa" e tratamento visual de erro 500 | 3 |
| **Total** | | **17** |

---

## 4. Padrão Page Object Model (POM)

Tanto no módulo **Cypress** quanto no módulo **Selenium**, os testes não manipulam seletores diretamente nos *step definitions*. Foi aplicado o padrão **Page Object Model (POM)**:

- **Step Definitions** (`*.steps.js` / `test_*.py`): traduzem frases do Gherkin em ações de negócio (`notebooksPage.createNotebook(...)`).
- **Page Objects** (`LoginPage`, `NotebooksPage`, `DocumentsPage`, `ChatPage`): encapsulam os seletores e interações com a interface.

### Benefício para destacar ao gerente
Se amanhã o ID de um botão mudar de `#new-notebook-btn` para `#btn-criar-notebook`, alteramos **uma única linha** no Page Object, sem quebrar dezenas de testes nem alterar os arquivos `.feature`.

---

## 5. Isolamento da AWS (Zero Custo e Determinismo)

Um desafio clássico em testes E2E de aplicações cloud (Cognito, API Gateway, Lambda, DynamoDB, S3 e Bedrock) é evitar lentidão, flakiness e custos reais de nuvem durante a execução da suíte.

### Como foi resolvido em cada ferramenta
- **Sessão autenticada sem Cognito real**: nos dois módulos, um helper gera um ID token JWT estruturalmente válido (com `aud`, `iss`, `token_use: "id"` e `exp` futuro) e o grava em `sessionStorage` (`cloudstudy.tokens`) antes da inicialização do frontend.
- **API e S3 simulados**:
  - **No Cypress**: `cy.intercept()` intercepta nativamente as chamadas HTTP para a API e para o upload pré-assinado do S3, respondendo com um estado em memória (`mockState.js`) resetado a cada cenário.
  - **No Selenium**: como o Selenium WebDriver não intercepta requisições de rede da mesma forma que o Cypress, foi criado um servidor HTTP local em Python (`CloudStudyMockServer`) que serve o `frontend/`, injeta dinamicamente um `config.js` apontando `API_URL` para o mock local e simula todos os endpoints da API e S3 em memória.

Resultado: os testes rodam **100% offline/localmente**, com **custo zero na AWS** e comportamento determinístico.

---

## 6. Prova de Conceito: Cypress vs. Selenium

Os dois módulos executam exatamente os **mesmos 17 cenários Gherkin**, permitindo uma comparação prática e fundamentada:

| Critério | Cypress (`tests/e2e-cypress`) | Selenium (`tests/e2e-selenium`) |
|---|---|---|
| **Linguagem / Stack** | JavaScript (Node.js) + `@badeball/cypress-cucumber-preprocessor` | Python (`.venv`) + `pytest-bdd` + Selenium 4 |
| **Execução no navegador** | Roda dentro do próprio ciclo do navegador (Electron/Chrome/Firefox) | Controla o navegador externamente via protocolo WebDriver (geckodriver/chromedriver) |
| **Interceptação de rede** | Nativa e simples (`cy.intercept()`) | Requer servidor mock local ou proxy externo (`CloudStudyMockServer`) |
| **Esperas (Waits)** | Automáticas (retry embutido nos comandos e asserções) | Explícitas via `WebDriverWait` e `expected_conditions` |
| **Tempo real medido (17 cenários)** | **~11 segundos** | **~71 segundos** (inicia/encerra instância do navegador por cenário para isolamento total) |
| **Experiência de debug** | Time-travel visual, snapshots de DOM e log de rede no Cypress Runner | Execução visual (`HEADLESS=0`) + integração direta com ecossistema Python/pytest |
| **Melhor caso de uso** | Aplicações web modernas (SPAs/frontends JS) com feedback rápido em CI | Ambientes corporativos multi-linguagem, testes cross-browser amplos ou times Python/Java |

### Conclusão técnica para apresentar
Para o **CloudStudy**, o **Cypress** entrega feedback cerca de 6x mais rápido e mocking de rede nativo, sendo excelente para o dia a dia de CI/CD. Já o **Selenium + pytest-bdd** demonstra domínio do ecossistema Python (mesma linguagem do backend do projeto) e flexibilidade para automação cross-browser em pipelines corporativos.

---

## 7. Resultados Validados

Todas as suítes foram instaladas em ambiente isolado (`.venv` para Python e `node_modules` local em `tests/e2e-cypress`) e executadas com **100% de aprovação**:

| Camada de Teste | Ferramenta | Executados | Aprovados | Tempo |
|---|---|---:|---:|---:|
| Unitários Backend | Python `unittest` | 193 | 193 | ~0,15 s |
| Unitários Frontend | Node.js `node:test` | 83 | 83 | ~0,38 s |
| E2E BDD (PoC 1) | Cypress + Cucumber | 17 | 17 | ~11 s |
| E2E BDD (PoC 2) | Selenium + `pytest-bdd` | 17 | 17 | ~71 s |
| **Total** | | **310** | **310 (100%)** | |

---

## 8. Roteiro para Demonstração ao Vivo (5 a 8 minutos)

### Passo 1: Mostrar a estrutura limpa (1 min)
- Exibir `backend/` e `frontend/` contendo apenas código de produção.
- Abrir `tests/bdd/features/notebooks.feature` e ler um cenário em voz alta, mostrando como a regra de negócio fica clara para qualquer pessoa.

### Passo 2: Rodar os testes unitários (1 min)
Na raiz do projeto:
```bash
# Unitários Frontend (83 testes)
node --test tests/unit/frontend/*.test.js

# Unitários Backend (193 testes)
.venv/bin/python -m unittest discover -s tests/unit/backend -v
```

### Passo 3: Rodar o módulo Cypress BDD (2 min)
```bash
npm --prefix tests/e2e-cypress test
```
*Dica de impacto visual*: para mostrar a interface interativa do Cypress passo a passo, rode `npm --prefix tests/e2e-cypress run serve` em um terminal e `npm --prefix tests/e2e-cypress run cy:open` em outro.

### Passo 4: Rodar o módulo Selenium BDD (2 min)
Em modo headless (rápido para CI):
```bash
cd tests/e2e-selenium
../../.venv/bin/pytest
```
*Dica de impacto visual*: para mostrar o navegador abrindo e executando um cenário ao vivo na tela (ex.: apenas o fluxo de chat ou notebooks):
```bash
cd tests/e2e-selenium
HEADLESS=0 ../../.venv/bin/pytest tests/test_chat.py
```

---

## 9. Perguntas Frequentes (Prep para Q&A com o Gerente)

**1. "Por que mantivemos Cypress e Selenium se eles testam os mesmos cenários?"**
> Foi uma decisão intencional de Prova de Conceito (PoC) para demonstrar domínio nas duas ferramentas líderes de mercado, mantendo **uma única fonte de verdade em Gherkin (`tests/bdd/features/`)**. Isso permite avaliar métricas reais de velocidade, manutenção e aderência ao time antes de padronizar uma delas em produção.

**2. "Os testes E2E consomem créditos da AWS (Bedrock/DynamoDB/S3)?"**
> Não. Todos os testes E2E rodam isolados com sessão JWT simulada e respostas da API/S3 mockadas em memória. Isso garante custo zero, execução rápida e estabilidade no CI/CD.

**3. "Como isso se integra com CI/CD (GitHub Actions)?"**
> Cada camada tem um comando único de execução em modo headless (`node --test`, `unittest`, `npm test` no Cypress e `pytest` no Selenium), pronto para rodar automaticamente a cada Pull Request antes do deploy.

**4. "Se um requisito mudar, precisamos reescrever tudo?"**
> Não. Alteramos o cenário no arquivo `.feature` (documentação viva) e ajustamos apenas o método correspondente no Page Object ou Step Definition. A separação em camadas reduz drasticamente o custo de manutenção.
