# EPI Assist — Agente inteligente para apoio à gestão de EPIs

Aplicação acadêmica desenvolvida em **Python**, **LangChain**, **Groq** e **Streamlit**. O EPI Assist recebe perguntas em linguagem natural e utiliza ferramentas específicas para consultar informações didáticas sobre Equipamentos de Proteção Individual (EPIs), consumo, estimativa de estoque e checklists administrativos relacionados à NR-6.

> **Aviso importante:** este projeto tem finalidade exclusivamente educacional. O catálogo de riscos, os dados de consumo e os prazos de revisão são referências fictícias/didáticas. As respostas não prescrevem EPIs, não determinam a validade ou a aptidão de um equipamento e não certificam conformidade com a NR-6. A seleção real deve considerar a avaliação de riscos, o PGR, o Certificado de Aprovação (CA), as orientações do fabricante e a análise do responsável técnico.

## 1. Informações do projeto

- **Nome:** EPI Assist
- **Domínio:** apoio didático à gestão de Equipamentos de Proteção Individual
- **Linguagem:** Python 3.12
- **Framework de agente:** LangChain
- **Modelo de linguagem:** Groq — `openai/gpt-oss-120b` (configurável por variável de ambiente)
- **Interface:** Streamlit
- **Hospedagem prevista:** Render
- **Repositório:** <https://github.com/iguw/epi-assist>
- **Aplicação publicada:** `https://epi-assist.onrender.com`

## 2. Objetivo e relação com os requisitos da atividade

O objetivo é desenvolver um agente inteligente com finalidade definida, capaz de interpretar solicitações, escolher ferramentas adequadas e apresentar respostas coerentes, com tratamento de erros.

| Requisito da atividade | Implementação no EPI Assist |
|---|---|
| Desenvolvimento em Python e LangChain | Agente implementado em `agente.py`, utilizando `create_agent` do LangChain. |
| LLM com chamadas a ferramentas | Integração com `ChatGroq`, com suporte a tool calling. |
| Instruções adequadas ao domínio | Prompt do agente delimita o uso educacional, orienta a seleção de ferramentas e impede afirmações de segurança ou conformidade. |
| Ferramentas relevantes e distintas | Cinco ferramentas com responsabilidades específicas, descritas na seção 4. |
| Interpretar solicitações e selecionar ferramentas | O LLM interpreta a pergunta e pode chamar uma ou mais ferramentas conforme a necessidade. |
| Resultados coerentes e tratamento de erros | Regras determinísticas, validação de entradas e mensagens de erro tratadas na aplicação. |
| Interface gráfica | Chat e modo de consulta manual implementados em Streamlit (`app.py`). |
| Publicação na Web | Configuração de deploy por Blueprint no Render (`render.yaml`). |
| Execução local | Dependências e comandos de instalação e execução documentados neste README. |
| Tutorial de reprodução | Este README apresenta configuração, desenvolvimento, testes, execução e publicação. |
| Repositório com código e dependências | Código-fonte, dados de demonstração, testes e `requirements.txt` no GitHub. |

## 3. Como a aplicação funciona

1. O usuário envia uma pergunta pela interface Streamlit.
2. O agente recebe a pergunta e as instruções de domínio.
3. O modelo Groq identifica se precisa consultar uma ferramenta e seleciona a ferramenta apropriada.
4. A ferramenta executa uma regra em `regras.py` e devolve o resultado ao agente.
5. O agente organiza a resposta em linguagem natural.
6. A interface apresenta a resposta e, quando houver chamadas, os nomes das ferramentas executadas.

A aplicação também oferece o modo **Consulta manual**. Nesse modo, o usuário seleciona uma das funções e consulta diretamente as regras locais, sem chamar o LLM. Esse modo facilita a demonstração das regras, mas não substitui o teste do agente inteligente.

### Arquitetura simplificada

```text
Usuário
  |
  v
Streamlit (app.py)
  |
  +---- Agente inteligente -----------------------------+
  |       agente.py                                     |
  |       LangChain + ChatGroq                          |
  |              |                                      |
  |              v                                      |
  |       tools.py (5 ferramentas LangChain)            |
  |              |                                      |
  +---- Consulta manual                                 |
                 |                                      |
                 v                                      |
             regras.py                                  |
                 |                                      |
                 v                                      |
          data/consumo.csv                              |
```

## 4. Ferramentas do agente

As ferramentas são definidas em `tools.py` com o decorador `@tool`. Suas funções reutilizam as regras determinísticas de `regras.py`.

| Ferramenta | Parâmetros principais | Responsabilidade |
|---|---|---|
| `recomendar_epis` | `atividade_ou_risco` | Consulta categorias didáticas de proteção associadas a uma atividade ou risco. Não prescreve equipamentos. |
| `verificar_validade_epi` | `epi`, `data_entrega` | Calcula uma data fictícia de revisão a partir de uma referência didática. Não determina validade real, aptidão ou necessidade de troca. |
| `analisar_consumo` | `top_n`, `epi`, `funcao` | Consulta o ranking dos EPIs no CSV fictício e permite filtrar por EPI e/ou função. |
| `calcular_estoque_minimo` | `consumo_mensal`, `prazo_reposicao_dias`, `dias_seguranca` | Estima estoque de segurança e ponto de pedido com base nos parâmetros informados. |
| `gerar_checklist_nr6` | `funcao` | Gera um checklist administrativo preliminar para a função indicada, sem certificar conformidade. |

### Premissas do cálculo de estoque

- Consumo diário estimado = consumo mensal ÷ 30.
- Estoque de segurança = arredondamento para cima de (consumo diário × dias de segurança).
- Ponto de pedido = arredondamento para cima de (consumo diário × prazo de reposição) + estoque de segurança.
- A margem padrão é de 7 dias quando não for informada.

Exemplo: consumo de 120 unidades por mês, prazo de reposição de 15 dias e margem de segurança de 7 dias:

- Consumo diário: 4 unidades.
- Estoque de segurança: 28 unidades.
- Ponto de pedido: 88 unidades.

### Dados de demonstração

O arquivo `data/consumo.csv` contém registros fictícios e utiliza as colunas `epi`, `qtd`, `funcionario` e `funcao`, separadas por ponto e vírgula. Os dados servem apenas para demonstrar a ferramenta de análise de consumo.

## 5. Estrutura dos arquivos

```text
EPI-Assist-Final/
├── .github/
│   └── workflows/
│       └── testes.yml       # Executa os testes no GitHub Actions
├── data/
│   └── consumo.csv          # Dados fictícios de consumo
├── tests/
│   ├── test_integracao.py   # Testes do adaptador, tools e interface
│   └── test_regras.py       # Testes das regras de negócio
├── .env.example             # Modelo das variáveis de ambiente
├── .gitignore               # Evita publicar credenciais e arquivos locais
├── agente.py                # Integração LangChain + Groq e prompt do agente
├── app.py                   # Interface Streamlit
├── regras.py                # Regras determinísticas e validações
├── tools.py                 # Cinco ferramentas do LangChain
├── smoke_groq.py            # Teste opcional com chamadas reais à Groq
├── requirements.txt         # Dependências Python
├── render.yaml              # Configuração de deploy no Render
├── RESULTADO_TESTES.txt     # Registro de uma execução de testes
└── README.md                # Documentação e tutorial do projeto
```

## 6. Tecnologias e dependências

- **Python 3.12:** linguagem principal.
- **LangChain:** criação do agente e integração das ferramentas.
- **LangChain Groq:** integração do modelo Groq com o LangChain.
- **Groq:** provedor do modelo de linguagem.
- **Streamlit:** interface gráfica de interação.
- **python-dotenv:** leitura das variáveis de ambiente no desenvolvimento local.
- **unittest:** testes automatizados incluídos no Python.
- **GitHub Actions:** execução automática dos testes em atualizações do repositório.
- **Render:** publicação da aplicação na Web.

As dependências estão listadas em `requirements.txt`.

## 7. Configuração e execução local

### 7.1. Pré-requisitos

Instale:

- [Python 3.12](https://www.python.org/downloads/)
- [Git](https://git-scm.com/downloads/)
- Um editor de código, como [Visual Studio Code](https://code.visualstudio.com/)
- Uma chave de API da Groq para utilizar o modo de agente inteligente: <https://console.groq.com/keys>

### 7.2. Baixar o projeto

Clone o repositório:

```bash
git clone https://github.com/iguw/epi-assist.git
cd epi-assist
```

Se o projeto já estiver baixado como ZIP, extraia-o e abra no terminal a pasta que contém `app.py` e `requirements.txt`.

### 7.3. Criar o ambiente virtual e instalar dependências

**Windows PowerShell:**

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

**Linux/macOS:**

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

### 7.4. Configurar a chave da Groq

Crie uma chave no painel da Groq. Na pasta principal do projeto, copie o arquivo de exemplo:

**Windows PowerShell:**

```powershell
Copy-Item .env.example .env
```

**Linux/macOS:**

```bash
cp .env.example .env
```

Edite o arquivo `.env` e informe sua chave:

```dotenv
GROQ_API_KEY=COLOQUE_SUA_CHAVE_AQUI
GROQ_MODEL=openai/gpt-oss-120b
```

O arquivo `.env` é privado e está listado no `.gitignore`. **Nunca publique, envie ou compartilhe esse arquivo ou sua chave de API.** O arquivo `.env.example` deve conter somente um texto de exemplo, nunca uma chave verdadeira.

### 7.5. Executar os testes

**Windows PowerShell:**

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

**Linux/macOS:**

```bash
.venv/bin/python -m unittest discover -s tests -v
```

Com as dependências instaladas, a suíte executa os testes das regras, dos adaptadores das ferramentas e da interface Streamlit. Os testes que dependem de LangChain e Streamlit são ignorados automaticamente se essas bibliotecas não estiverem instaladas.

### 7.6. Iniciar a aplicação

**Windows PowerShell:**

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

**Linux/macOS:**

```bash
.venv/bin/python -m streamlit run app.py
```

Abra o endereço local informado pelo Streamlit, normalmente <http://localhost:8501>.

Para encerrar a aplicação, pressione `Ctrl+C` no terminal.

### 7.7. Utilizar a aplicação sem chave de API

É possível selecionar **Consulta manual** na barra lateral para testar as regras locais sem Groq. O modo **Agente inteligente** exige uma variável `GROQ_API_KEY` válida.

## 8. Exemplos de utilização

No modo **Agente inteligente**, experimente perguntas como:

1. `Quais categorias de proteção avaliar para pintura?`
2. `Quais são os 5 EPIs mais consumidos?`
3. `Qual a data de revisão estimada de uma luva nitrílica entregue em 10/08/2026?`
4. `Calcule o estoque mínimo com consumo de 120 unidades por mês, 15 dias de reposição e 7 dias de segurança.`
5. `Gere um checklist NR-6 para eletricista.`

A interface apresenta a resposta e os nomes das ferramentas executadas pelo agente, quando houver chamadas.

## 9. Teste de integração real com a Groq

O arquivo `smoke_groq.py` executa cinco perguntas independentes e verifica se o agente chamou a ferramenta esperada. Esse teste exige dependências instaladas, uma chave Groq válida e conexão com a Internet. Ele pode consumir a cota da API.

Execute:

**Windows PowerShell:**

```powershell
.\.venv\Scripts\python.exe smoke_groq.py
```

**Linux/macOS:**

```bash
.venv/bin/python smoke_groq.py
```

O script termina com código de saída diferente de zero se alguma chamada esperada falhar. Além de verificar o resultado do script, revise as respostas produzidas pelo modelo.

## 10. Publicação no GitHub

O repositório do projeto é:

<https://github.com/iguw/epi-assist>

Para enviar alterações locais ao GitHub, abra o terminal na pasta principal do projeto e execute:

```bash
git add .
git status
git commit -m "Atualiza documentação do EPI Assist"
git push origin main
```

Antes do commit, confira a saída de `git status` e confirme que o arquivo `.env` não está sendo enviado. O `.env.example` pode ser publicado, desde que contenha somente valores de exemplo.

O workflow `.github/workflows/testes.yml` executa os testes automaticamente em eventos de `push` e `pull_request`.

## 11. Publicação no Render

O arquivo `render.yaml`, localizado na raiz do repositório, contém a configuração do serviço Web:

- Runtime: Python.
- Versão configurada: Python 3.12.12.
- Comando de build: instalação das dependências e execução dos testes.
- Comando de inicialização: Streamlit escutando na porta fornecida pelo Render.
- Verificação de saúde: `/_stcore/health`.
- Variáveis de ambiente: `PYTHON_VERSION`, `GROQ_MODEL` e `GROQ_API_KEY`.

### 11.1. Deploy por Blueprint

1. Acesse o [painel do Render](https://dashboard.render.com/).
2. Conecte a conta GitHub, se ainda não estiver conectada.
3. Selecione **New → Blueprint**.
4. Escolha o repositório `iguw/epi-assist` e a branch `main`.
5. Mantenha o caminho do Blueprint como `render.yaml`, localizado na raiz do repositório.
6. Quando solicitado, informe `GROQ_API_KEY` como variável secreta. Não coloque a chave diretamente no `render.yaml`.
7. Crie o serviço e acompanhe os eventos e logs do deploy.
8. Quando o serviço estiver com status **Live**, copie a URL pública apresentada pelo Render.
9. Abra a URL e teste as cinco perguntas da seção 8. Confirme também se as ferramentas executadas aparecem na interface.
10. Atualize o campo **Aplicação publicada** no início deste README com a URL real do serviço.

### 11.2. Configuração manual (alternativa)

Se optar por criar um Web Service manualmente, use:

| Configuração | Valor |
|---|---|
| Runtime | Python |
| Build Command | `pip install -r requirements.txt && python -m unittest discover -s tests -v` |
| Start Command | `streamlit run app.py --server.port $PORT --server.address 0.0.0.0 --server.headless true` |
| Health Check Path | `/_stcore/health` |

Adicione `GROQ_API_KEY` como variável de ambiente secreta no painel do Render. O plano gratuito, quando disponível, pode suspender o serviço após inatividade; o primeiro acesso posterior pode demorar.

## 12. Limitações e cuidados

- O catálogo de riscos é simplificado e didático; não substitui avaliação técnica de riscos.
- Os registros em `data/consumo.csv` são fictícios e não representam uma empresa real.
- Os prazos usados em `verificar_validade_epi` são referências fictícias de revisão. Não correspondem à validade do produto, à validade do CA ou a uma recomendação de substituição.
- O cálculo de estoque é uma estimativa simples e depende da qualidade dos valores informados. Não considera sazonalidade, variabilidade de demanda, atrasos de fornecedor ou criticidade operacional.
- O checklist é preliminar e não certifica conformidade com a NR-6.
- As respostas do LLM podem variar. Resultados importantes devem ser conferidos por pessoa qualificada.
- O modo de consulta manual executa regras locais, mas não demonstra o funcionamento do LLM ou da seleção automática de ferramentas.

## 13. Entregáveis da atividade

1. **Repositório GitHub:** código-fonte, dependências, dados fictícios, testes e arquivos de configuração.
2. **Aplicação publicada:** URL pública gerada pelo Render, informada no início deste documento.
3. **Tutorial:** este arquivo `README.md`, que descreve o domínio, arquitetura, configuração do ambiente, execução local, testes e publicação.

---

**Projeto acadêmico — EPI Assist**  
Desenvolvido para demonstrar a construção de uma aplicação baseada em agente inteligente com ferramentas especializadas.
