# Assistente de IA no Suporte Técnico

Assistente de IA para analistas de suporte técnico. Ele responde dúvidas em linguagem natural usando **somente** o histórico de Ordens de Serviço (OS) encerradas da própria empresa e informa quais OS fundamentaram cada resposta. A solução usa a arquitetura **RAG** (Retrieval-Augmented Generation) e uma interface desktop em Python.

> **Projeto acadêmico.** Curso Superior de Tecnologia em Análise e Desenvolvimento de Sistemas (ULBRA EAD), disciplina Projeto Tecnológico em Desenvolvimento de Sistemas. Todos os dados de exemplo são anonimizados e/ou fictícios, criados apenas para testes e apresentação segura do projeto.

![Tela do chat](docs/img/chat.PNG)

![Tela de configurações](docs/img/config.PNG)

O design da interface se adapta automaticamente ao tema (claro ou escuro) configurado no Windows do usuário.

## Sumário

- [Visão geral](#visão-geral)
- [Funcionalidades](#funcionalidades)
- [Como funciona](#como-funciona)
- [Tecnologias](#tecnologias)
- [Uso rápido: pacote executável](#uso-rápido-pacote-executável)
- [Executando a partir do código](#executando-a-partir-do-código)
- [Configuração (.env)](#configuração-env)
- [Banco de dados](#banco-de-dados)
- [Sincronização](#sincronização)
- [Agendamento automático (Windows)](#agendamento-automático-windows)
- [API](#api)
- [Gerando o executável](#gerando-o-executável)
- [Estrutura do repositório](#estrutura-do-repositório)
- [Decisões de projeto e limitações](#decisões-de-projeto-e-limitações)
- [Solução de problemas](#solução-de-problemas)
- [Próximos passos](#próximos-passos)
- [Autoria e uso de IA](#autoria-e-uso-de-ia)
- [Licença](#licença)

## Visão geral

Em um suporte técnico, achar uma tarefa antiga costuma exigir lembrar o número da OS ou o nome do cliente, porque a busca do sistema de origem só funciona por dados exatos (ID, nome). Isso dificulta reaproveitar soluções já aplicadas a problemas parecidos.

Este projeto indexa o texto das OS encerradas (o **serviço solicitado** pelo cliente e o **serviço realizado** pelo técnico) em um índice vetorial. O analista descreve o problema com as próprias palavras e o assistente:

1. busca no índice as OS semanticamente mais próximas da pergunta;
2. envia essas OS, como único contexto, a um modelo de linguagem;
3. devolve a resposta junto com os **números das OS** usadas, para o analista conferir a origem.

Se nenhuma OS relevante for encontrada, o assistente diz isso e orienta a procurar um técnico de nível superior. Ele **não busca na web e não inventa soluções**.

## Funcionalidades

- Chat simples, sem login, com mensagens do usuário à direita e respostas à esquerda.
- Busca semântica por contexto no histórico de OS.
- Indicação das OS que fundamentaram cada resposta.
- Mensagem clara quando não há informação relevante.
- Fallback automático entre seis modelos Gemini em caso de falha ou indisponibilidade.
- Sincronização incremental entre o banco de dados e o índice vetorial (só processa OS ainda não indexadas), manual (botão na tela de configurações) ou agendada.
- Log da sincronização exibido em tempo real na tela de configurações.
- Consultas tratadas em memória, sem histórico persistente.
- Banco somente leitura: o sistema nunca altera os dados de origem.

## Como funciona

**Consulta (chat):**

```mermaid
flowchart LR
    A[Analista] -->|pergunta| B[Interface Flet]
    B -->|POST /query| C[API FastAPI]
    C -->|busca por similaridade| D[(Indice FAISS)]
    D -->|3 OS mais proximas| C
    C -->|contexto + pergunta| E[Modelo Gemini]
    E -->|resposta| C
    C -->|resposta + OS de origem| B
```

**Sincronização:**

```mermaid
flowchart LR
    G[Botao Sincronizar ou Agendador] --> H[sincronizacao.py]
    H -->|SELECT somente leitura| I[(Banco Firebird - OS_INFO)]
    H -->|OS ainda nao indexadas, em lotes| J[API de embeddings]
    J -->|vetores| K[(Indice FAISS)]
    H --> L[logs/log.txt]
```

Cada OS gera **um único vetor**, identificado pelo código da OS (`OS_CODI`), sem divisão do texto em trechos. O próprio índice é o registro das OS já sincronizadas.

## Tecnologias

| Componente | Tecnologia | Versão |
| --- | --- | --- |
| Linguagem | Python | 3.14 |
| Interface desktop | Flet | 1.0.4 |
| API | FastAPI + Uvicorn | 0.143.1 (FastAPI) |
| Pipeline RAG | LangChain (`langchain-community`, `langchain-core`, `langchain-google-genai`) | 0.4.2 / 1.6.10 / 4.4.2 |
| Índice vetorial | FAISS (CPU) | `faiss-cpu` 1.15.1 |
| Banco de origem | Firebird | 5.0.4 |
| Driver do banco | `firebird-driver` | 2.0.3 |
| Configuração | `python-dotenv` | 1.2.4 |
| Embeddings | Gemini Embedding | `gemini-embedding-001` |
| Modelos de linguagem | Gemini (cadeia de fallback, ver `backend/rag.py`) | n/a |
| Empacotamento | `flet pack` (PyInstaller) | n/a |

As versões exatas de todas as dependências estão em `requirements.txt`.

## Uso rápido: pacote executável

Para avaliar o sistema sem instalar nada além da própria aplicação.

**Requisitos:** Windows 10 ou 11 (64 bits) e acesso à internet (os modelos de IA são serviços externos do Google).

1. Baixe o arquivo `.zip` da página de **Releases** deste repositório e descompacte em qualquer pasta.
2. Abra o executável (`Assistente-IA-Suporte-Tecnico.exe`). A janela abre em alguns segundos, quando o servidor interno termina de iniciar.
3. Se o Windows exibir o aviso *"O Windows protegeu seu computador"*, clique em **Mais informações** e depois em **Executar assim mesmo**. Isso acontece porque o executável não é assinado digitalmente.
4. Clique na engrenagem (canto superior direito) e em **Sincronizar Manualmente**. O log aparece na tela. Se o índice estiver vazio ou incompleto, a sincronização cria o que falta (a pausa entre lotes torna o processo mais lento, é esperado).
5. Volte ao chat (seta no canto superior esquerdo) e faça uma pergunta. Exemplos para a base fictícia: *"Como resolver duplicidade de chave de acesso?"*, *"Como instalar certificado digital?"*

O pacote já inclui o banco de dados fictício, o motor embarcado do Firebird e o arquivo `.env`. Não é preciso instalar Python, Firebird ou qualquer outra ferramenta.

## Executando a partir do código

- **Pré-requisitos:** Python 3.14, Git, uma chave de API do Google AI (Gemini) e o Firebird 5.0.x (servidor instalado **ou** o kit `.zip` de 64 bits, que funciona em modo embarcado).
- **Banco de dados:** copie a pasta `dados/` do pacote da Release para a raiz do projeto, ou crie um banco vazio com `banco/schema.sql` e insira suas próprias OS.

```bash
git clone https://github.com/Xandeco145/assistente-de-ia-no-suporte-tecnico.git
cd assistente-de-ia-no-suporte-tecnico

python -m venv .venv
.venv\Scripts\activate          # PowerShell/CMD no Windows
pip install -r requirements.txt
```

**Configuração:** o `.env`, o `banco_faiss/` e o `logs/` ficam na raiz do projeto, ao lado do `iniciar.py`, a mesma estrutura do pacote executável.

```bash
copy .env.example .env
# edite o .env e preencha GOOGLE_API_KEY, DSN, DB_USER e DB_PASSWORD
```

**Banco de dados:** crie a tabela e carregue os dados fictícios (veja [Banco de dados](#banco-de-dados)).

**Execução, opção A (um comando):**

```bash
python iniciar.py
```

Sobe o servidor em segundo plano e abre a interface.

**Execução, opção B (processos separados):**

```bash
# terminal 1
cd backend
uvicorn main:app --reload

# terminal 2
cd frontend
python app_gui.py
```

A documentação interativa da API fica em `http://127.0.0.1:8000/docs`.

## Configuração (.env)

O arquivo `.env` guarda credenciais e parâmetros e **nunca deve ser versionado**. Use `.env.example`, na raiz do repositório, como modelo.

| Variável | Obrigatória | Padrão | Descrição |
| --- | --- | --- | --- |
| `GOOGLE_API_KEY` | Sim | n/a | Chave da API do Google AI (Gemini), usada para embeddings e respostas. |
| `DSN` | Sim | n/a | Banco Firebird. Aceita caminho relativo à pasta do programa (`dados/banco.fdb`), caminho absoluto (`C:/dados/banco.fdb`) ou servidor (`servidor:C:/dados/banco.fdb`). |
| `DB_USER` | Sim | n/a | Usuário do banco. Recomenda-se um usuário somente leitura. |
| `DB_PASSWORD` | Sim | n/a | Senha do banco. |
| `SINC_MESES` | Não | `6` | Janela, em meses, de OS encerradas lidas a cada sincronização. |
| `COOLDOWN_SEGUNDOS` | Não | `5` | Intervalo mínimo entre perguntas ao assistente. |

No pacote executável, o `.env` fica **na mesma pasta do `.exe`**.

## Banco de dados

O sistema consome uma base **existente** em Firebird 5.0.4, em modo somente leitura, e usa uma única tabela:

| Coluna | Tipo | Descrição |
| --- | --- | --- |
| `OS_CODI` | `INTEGER NOT NULL` (PK) | Código da OS. |
| `OS_SERV_SOLICITADO` | `BLOB SUB_TYPE TEXT` | Serviço solicitado pelo cliente. |
| `OS_SERV_REALIZADO` | `BLOB SUB_TYPE TEXT` | Serviço realizado pelo técnico. |
| `DATA_FECHAMENTO` | `DATE` | Data de fechamento. |
| `OS_ENCERRADA` | `CHAR(1)` | `'S'` quando a OS foi encerrada. Só estas são sincronizadas. |

Scripts do projeto:

- **Criação da tabela:** [`banco/schema.sql`](banco/schema.sql)
- Os dados de exemplo não fazem parte do repositório. O pacote da Release já traz um banco pronto, com dados fictícios, na pasta `dados/`.

### Firebird embarcado ou servidor

- **Embarcado (pacote executável):** descompacte o kit `.zip` do Firebird 5.0.x de 64 bits na pasta `firebird/`, ao lado do executável. O sistema aponta o driver para o `fbclient.dll` dessa pasta e abre o arquivo `.fdb` direto, sem instalar servidor nem serviço. O kit não faz parte do repositório.
- **Servidor:** instale o Firebird e use `servidor:caminho` no `DSN`. O cliente do Firebird precisa ser da versão 3 ou superior; clientes antigos (2.5) são recusados por servidores 5.0.

Observação: em modo embarcado, não abra o mesmo arquivo `.fdb` ao mesmo tempo pelo servidor do Firebird e pelo motor embarcado.

## Sincronização

A sincronização transforma as OS encerradas em vetores e os grava no índice FAISS (`banco_faiss/index.faiss` e `index.pkl`).

- **Incremental:** só processa OS cujo código ainda não está no índice. Uma sincronização interrompida é retomada sem reprocessar o que já foi indexado.
- **Em lotes:** 90 OS por requisição à API de embeddings, com pausa de 60 segundos entre lotes para respeitar os limites de uso. O índice é gravado a cada lote.
- **Novas tentativas:** em caso de falha, até 5 tentativas, com espera de 30 segundos que dobra a cada falha (limite de 30 minutos).
- **Uma por vez:** uma trava de arquivo (`logs/sincronizacao.lock`) impede duas sincronizações simultâneas, inclusive entre o botão e o agendador.
- **Log:** `logs/log.txt` registra início, andamento, conclusão ou falha e os números das OS sincronizadas. Ele guarda apenas o último ciclo: em caso de falha, as novas tentativas acrescentam linhas; o arquivo só é recomeçado quando uma nova sincronização inicia depois de um ciclo concluído com sucesso (a última linha de um ciclo bem-sucedido é `SINCRONIZAÇÃO CONCLUÍDA COM SUCESSO`).

A sincronização pode ser disparada pelo botão **Sincronizar Manualmente** (tela de configurações) ou pelo Agendador de Tarefas do Windows.

## Agendamento automático (Windows)

O próprio executável sincroniza sem abrir a interface quando recebe o argumento `--sincronizar`. Ele roda uma sincronização, grava o log e termina. Por isso o Agendador de Tarefas do Windows funciona sem precisar de Python na máquina.

Configuração da tarefa:

| Campo | Valor |
| --- | --- |
| Programa/script | Caminho completo do `Assistente-IA-Suporte-Tecnico.exe` |
| Adicione argumentos | `--sincronizar` |
| Iniciar em | A pasta onde está o `.exe` |
| Gatilho | Diário, preferencialmente de madrugada |
| Configurações | "Executar assim que possível se o horário agendado for perdido" |
| Condições | Desmarcar ‘Iniciar a tarefa somente se o computador estiver ligado na rede elétrica’ (em notebooks) |

Se o aplicativo estiver aberto durante a sincronização, não é preciso reabri-lo: as OS novas já ficam disponíveis no chat quando ela termina. Uma trava de arquivo impede duas sincronizações ao mesmo tempo, inclusive entre o agendador e o botão **Sincronizar Manualmente**.

A tarefa guarda o caminho absoluto do executável. Se a pasta do programa for movida, a tarefa precisa ser recriada.

   Na coluna "Resultado da última execução" do Agendador, `0x0` indica sucesso. Os detalhes de cada execução ficam em `logs/log.txt`.

## API

Documentação interativa (Swagger) em `/docs`.

| Método e rota | Descrição |
| --- | --- |
| `POST /query` | Corpo `{"query": "pergunta"}`. Resposta `{"answer": "...", "sources": [{"source_id": 123}]}`. Devolve `429` com `{"detail": "Aguarde Ns..."}` quando o intervalo mínimo entre perguntas não foi respeitado. |
| `POST /sincronizacao` | Dispara a sincronização em segundo plano. Resposta `{"status": "iniciada"}` ou `{"status": "em_andamento"}`. |
| `GET /sincronizacao/log` | Resposta `{"em_andamento": true, "log": "texto"}`. O campo `log` é `null` quando nunca houve sincronização. |

## Gerando o executável

Quem só quer usar o sistema baixa o `.zip` da Release e não precisa desta etapa.

O executável é gerado com `flet pack` (PyInstaller) e **precisa ser gerado no Windows**. Da raiz do repositório, com o ambiente virtual ativo:

1. Instale as dependências de desenvolvimento (inclui o PyInstaller):

   ```bash
   pip install -r requirements-dev.txt
   ```

2. Atualize o número da versão em `versao.py` (ex.: `VERSAO = "1.0.1"`).

3. Execute o script de build:

   ```bash
   .\compilar.ps1
   ```

O script lê a versão do `versao.py`, roda o `flet pack` e grava a versão nas propriedades do `.exe`. O resultado fica em `dist\Assistente-IA-Suporte-Tecnico\`. Antes de distribuir, copie para dentro dessa pasta a pasta `dados\`, a pasta `banco_faiss\` e o arquivo `.env`.

```
Assistente-IA-Suporte-Tecnico/
├─ Assistente-IA-Suporte-Tecnico.exe
├─ _internal/            (gerada pelo empacotador)
├─ .env
├─ dados/                (banco .fdb com dados fictícios)
├─ firebird/             (kit zip do Firebird 5.0.x, 64 bits, descompactado)
├─ banco_faiss/          (opcional: índice pré-gerado)
└─ logs/
```

Dicas:

- Teste o pacote num computador **sem Python e sem Firebird**, descompactado em uma pasta com espaço e acento no nome.
- Não publique o pacote com uma chave de API real. Use uma chave temporária e revogue-a depois.

## Estrutura do repositório

```
.
├─ backend/
│  ├─ main.py              # inicialização da API FastAPI
│  ├─ endpoints.py         # rotas: /query, /sincronizacao, /sincronizacao/log
│  ├─ rag.py               # índice FAISS, embeddings e cadeia de modelos
│  ├─ sincronizacao.py     # lógica da sincronização (log, tentativas, trava)
│  ├─ conexao_banco.py     # leitura das OS no Firebird
│  ├─ configuracao.py      # leitura do .env e caminhos do programa
│  └─ schemas/
│     └─ query.py          # modelos de requisição e resposta
├─ frontend/
│  ├─ app_gui.py           # telas do chat e de configurações (Flet)
│  └─ cliente_api.py       # cliente HTTP da API
├─ banco/
│  └─ schema.sql           # script de criação da tabela
├─ iniciar.py              # ponto de entrada do executável (servidor + interface)
├─ .env.example            # modelo de configuração
├─ icone.ico               # ícone do executável
├─ requirements.txt
├─ requirements-dev.txt
├─ LICENSE
├─ .gitignore
├─ README.md
├─ CHANGELOG.md            # histórico de versões
├─ versao.py               # versão do sistema
└─ compilar.ps1            # script de build do executável
```

Os módulos do backend usam imports "planos" (`from configuracao import ...`), por isso o servidor deve ser iniciado de dentro de `backend/` (ou com `--app-dir backend`).

## Decisões de projeto e limitações

- **Respostas fiéis às OS, mesmo quando vagas.** O assistente responde apenas com o que está nas OS recuperadas. Registros curtos geram respostas curtas, e isso reflete o dia a dia do suporte. A qualidade da resposta depende da qualidade do texto das OS. Os números das OS permitem ao analista abrir o registro original.
- **Três referências por consulta.** A busca traz as 3 OS mais próximas, para limitar o volume enviado ao modelo e o consumo da cota da API.
- **Sem autenticação nem usuários**, por estar fora do escopo definido para o projeto. Em produção seria necessário proteger a API.
- **Intervalo mínimo entre perguntas é global.** Hoje ele vale para todos os clientes de uma mesma API.
- **Dados enviados a serviço externo.** Na sincronização, o texto das OS vai à API de embeddings do Google. Na consulta, a pergunta e as OS recuperadas vão à API do modelo de linguagem. Por isso o projeto usa apenas dados **anonimizados e fictícios**. Em uso real, adote um plano de serviço cujos termos garantam que os dados não sejam retidos nem usados para treinar modelos, e anonimize dados pessoais antes da indexação, conforme a LGPD.
- **Consultas não são armazenadas.** Pergunta, resposta e OS recuperadas existem só em memória durante a requisição.
- **Modelos podem ser descontinuados.** Os modelos Gemini da cadeia de fallback podem mudar. A lista é configurada em `backend/rag.py`.
- **FAISS em CPU, com arquivos locais.** Adequado ao volume do projeto. Para grandes volumes e muitas consultas, considere FAISS em GPU ou um banco vetorial dedicado.

## Solução de problemas

| Sintoma | Causa provável e solução |
| --- | --- |
| O programa abre e o chat diz que não conseguiu conectar ao servidor | O servidor interno não iniciou, geralmente por falta do `.env` na pasta do executável ou porta 8000 ocupada por outro programa. |
| *"O Windows protegeu seu computador"* | Executável sem assinatura digital. Clique em **Mais informações** e **Executar assim mesmo**. |
| O chat responde *"Não encontrei resultados relevantes"* | O índice está vazio ou incompleto. Abra as configurações e clique em **Sincronizar Manualmente**. |
| Mensagem *"Aguarde Ns antes de enviar outra pergunta"* | Intervalo mínimo entre perguntas (`COOLDOWN_SEGUNDOS`). Aguarde e envie de novo. |
| No log: `function 'fb_get_master_interface' not found` | Foi carregada uma biblioteca cliente antiga do Firebird. Use o `fbclient.dll` do Firebird 5, na pasta `firebird/`. |
| Ferramentas gráficas de banco: `connection rejected by remote interface` | A ferramenta usa uma biblioteca cliente antiga ou de arquitetura diferente (32 e 64 bits). Aponte-a para o `fbclient.dll` do Firebird 5. |
| A sincronização falha | Consulte `logs/log.txt`: ele registra o motivo (por exemplo, arquivo do banco não encontrado ou chave de API inválida). |
| `ImportError` ao iniciar o backend pela IDE | Existe um pacote com o nome de um módulo do projeto instalado no ambiente (por exemplo `endpoints`). Desinstale-o e inicie o servidor de dentro de `backend/`. |

## Próximos passos

- Limite de requisições por cliente, em vez de global.
- Autenticação e perfis de acesso.
- Substituir `langchain-community` por pacotes de integração independentes (o pacote foi descontinuado).
- Anonimização de dados pessoais antes da indexação em produção, utilizando tecnologias como Regex e Named Entity Recognition (NER).

## Autoria e uso de IA

Desenvolvido por **Alexandre Bueno Nunes**. Ferramentas de IA foram usadas como apoio no desenvolvimento e na documentação; a declaração completa de uso consta no documento da avaliação.

## 📄 Licença

Este projeto está sob a licença **MIT**. Veja o arquivo [LICENSE](LICENSE) para mais detalhes.
