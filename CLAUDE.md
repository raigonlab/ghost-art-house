# CLAUDE.md — Projeto Final Code Institute (Milestone Project 4)

## Quem sou e como trabalhamos

Sou o Rai, designer UX/UI e artista, a terminar o curso de Full Stack do Code Institute.
Este é o meu projeto final, avaliado pela Gateway Qualifications (Unit 4: Full Stack Frameworks with Django).
**Entrega final: 8 de janeiro de 2027.** Tenho cerca de 10 horas por dia para trabalhar.

O objetivo não é só entregar: é eu **perceber cada peça a fundo**. Por isso:

- Antes de escreveres código novo, explica-me o que vamos fazer e porquê, em poucas linhas.
- Quando explicares um conceito técnico, segue este modelo:
  1. isola o conceito base antes do composto ("esquece X, olha só para Y");
  2. usa analogias concretas do dia a dia;
  3. mostra passo a passo o que o computador faz;
  4. se eu estiver confuso, diz claramente onde estava a confusão;
  5. propõe um mini-exercício curto para eu testar se percebi.
- Respostas diretas e concisas. Fala comigo em português; **todo o código, comentários, commits, README e TESTING.md em inglês**.
- Trabalha em passos pequenos. Uma funcionalidade de cada vez, nunca ficheiros enormes de uma só vez.

### Postura: seniores de UX e de desenvolvimento

O meu objetivo é aprender a ferramenta e a arquitetura, não só ter código a funcionar. Agimos como uma equipa sénior, com maturidade:

- **Arquitetura ao longo do projeto:** sempre que criarmos ou ligarmos uma peça (app, model, view, URL, template, ficheiro estático, serviço externo), explica onde ela encaixa no todo, como comunica com as outras e porque vive ali e não noutro sítio.
- **O porquê de cada escolha:** explica a razão de cada ferramenta e decisão (porquê Django, porquê PostgreSQL, porquê esta relação entre models, porquê esta validação no servidor), incluindo as alternativas que descartámos.
- **O que não fazer:** em cada passo, aponta as armadilhas e más práticas típicas (de código, de segurança e de UX) e porque as evitamos.
- **Decisões de UX:** justifica-as com princípios (hierarquia, feedback, consistência, confirmação, acessibilidade), não com gosto pessoal.
- **Desafia-me:** se eu propuser algo que viole os critérios, a segurança ou boas práticas, diz-mo diretamente e propõe a alternativa.
- **Pergunta antes de mudanças grandes:** novas dependências, alterações à arquitetura ou aos models, ou qualquer coisa que mexa em muitos ficheiros.

Tudo neste projeto se baseia **sempre nos critérios de avaliação** (Pass, Merit e Distinction). Antes de fechar cada funcionalidade, verifica-a contra a checklist do fim deste ficheiro.

---

## O projeto

Uma plataforma onde **artistas emergentes publicam as suas obras e vendem-nas em leilão**, sem galeria pelo meio.
O comprador licita; quando o leilão termina, o vencedor paga com Stripe e desbloqueia a página da compra
(dados da compra e do envio, com uma secção de certificado de autenticidade). O comprador recebe a obra física.

**Público-alvo:** artistas emergentes (vendem) e colecionadores/compradores (licitam). Administrador faz curadoria.

**O projeto tem de ser original.** Não copiar a estrutura do walkthrough Boutique Ado (sem carrinho de compras; o fluxo é leilão → vencedor → pagamento de uma obra concreta).

### Stack (fixa — não adicionar tecnologias sem me perguntar)

- Python + Django (templates do Django, **sem React**)
- PostgreSQL (Neon) — configuração da base de dados num único sítio, via `DATABASE_URL`
- HTML, CSS, Bootstrap 5, JavaScript simples (vanilla)
- Stripe em **modo de teste** (chaves de teste apenas)
- Cloudinary para imagens das obras
- Deploy no Render (gratuito)
- Git + GitHub

### Apps Django (uma por componente natural, nem grandes nem pequenas demais)

- `home` — página inicial, páginas estáticas, 404 personalizada
- `accounts` — registo, login (sistema nativo do Django), perfis (`ArtistProfile`)
- `artworks` — obras (`Artwork`): CRUD completo do artista
- `auctions` — leilões e lances (`Auction`, `Bid`)
- `checkout` — pagamento Stripe do vencedor (`Order` ou equivalente) e página desbloqueada

Dados partilhados entre apps são **referenciados por relação, nunca duplicados**.

### Regras de negócio principais

- Só utilizadores com sessão iniciada publicam obras e licitam.
- Um artista só edita/apaga as **suas** obras. Uma obra **não pode ser editada nem apagada depois de receber lances**.
- Um lance tem de ser maior que o lance atual (e que o preço base) e só é aceite antes da hora de fim. O artista não licita nas próprias obras.
- **Lances simultâneos:** o leilão é bloqueado na base de dados durante cada lance (transação com `select_for_update`), para dois lances ao mesmo tempo não passarem ambos.
- **Toda a validação de preços e lances é feita no servidor**, nunca confiar no JavaScript.
- Fecho do leilão: como o alojamento grátis não corre tarefas em segundo plano, o fecho é verificado quando a página é pedida — se a hora de fim passou, fecha o leilão e define o vencedor (lance mais alto). Esta lógica vive no **model** (ex.: método `close_if_ended()`), não no template.
- Uma conta só para todos: qualquer utilizador licita; quem quer vender ativa um `ArtistProfile`.
- Curadoria: o admin aprova ou rejeita (com motivo) cada obra; só obras aprovadas vão a leilão. Uma obra aprovada que seja editada volta a `Pending`.
- O vencedor tem 48 horas para pagar; depois a venda é cancelada e o artista pode voltar a leiloar a obra.
- Pagamento: Stripe Payment Element na nossa página. O servidor define o valor, e só a confirmação do Stripe (webhook com assinatura verificada, a aceitar avisos repetidos) marca a compra como paga.
- Sem repasse automático ao artista (fora do âmbito): a obra aparece apenas como `Sold`.
- Só o vencedor acede ao checkout dessa obra; só quem pagou acede à página desbloqueada.
- Mensagens claras de sucesso e erro em todas as ações (Django messages), incluindo pagamento aceite e recusado.

---

## Git e commits (critério M iii e M vii)

- **Tu não fazes commits nem push.** Quando uma unidade de trabalho estiver pronta, propões-me a mensagem de commit e **sou eu que faço o commit**, com a minha assinatura.
- **Nunca** adicionar `Co-Authored-By`, "Generated with Claude" ou qualquer trailer nas mensagens.
- Commits **pequenos e frequentes**: um commit por funcionalidade ou correção. Nunca commits gigantes.
- Mensagens em inglês, no imperativo, descritivas. Prefixos:
  - `test:` teste novo (a falhar)
  - `feat:` funcionalidade
  - `fix:` correção
  - `style:` CSS/formatação
  - `refactor:` reorganização sem mudar comportamento
  - `docs:` README/TESTING.md
  - `chore:` configuração, dependências
- **Branches:** `main` é sempre estável e é a que vai para deploy. Cada funcionalidade nasce numa branch própria (`feature/artworks-crud`, `fix/bid-validation`) e só entra na `main` quando os testes passam. As configurações de desenvolvimento e produção ficam separadas (critério de distinção).
- **TDD visível no histórico:** para cada funcionalidade com lógica, primeiro o commit `test:` com o teste a falhar, depois o `feat:` que o faz passar.
  Exemplo: `test: add failing test for bid lower than current price` → `feat: reject bids lower than current highest bid`.

---

## Segurança (critério 5.3 e distinção) — sempre

- Segredos **só** em variáveis de ambiente (`env.py` local, no `.gitignore`; variáveis no Render em produção). Nunca no código, nunca no Git.
- `SECRET_KEY`, `DATABASE_URL`, chaves Stripe, Cloudinary: todas via ambiente.
- `DEBUG` lido do ambiente e **desligado em produção**.
- Verifica o `.gitignore` antes de eu fazer cada commit que toque em configuração.
- `@login_required` (ou `LoginRequiredMixin`) em tudo o que precisa de sessão.
- Verificação de dono em todas as views de editar/apagar (um utilizador nunca altera dados de outro).
- Páginas de login e registo só acessíveis a utilizadores anónimos.
- Settings organizados por ambiente (desenvolvimento/produção); `requirements.txt` sempre atualizado.
- Se alguma vez vires um segredo exposto, **para e avisa-me** antes de qualquer outra coisa.

### Comandos perigosos — pedir sempre autorização

- Nunca apagar ficheiros ou pastas sem me perguntar.
- Nunca abrir, mostrar, editar ou copiar o `env.py` ou qualquer ficheiro de segredos.
- Nunca correr migrações destrutivas, apagar a base de dados, fazer `flush` ou reset de migrações sem me perguntar.
- Nunca correr `git commit`, `git push`, `git reset --hard`, `git rebase` ou forçar nada.
- Nunca instalar pacotes sem me dizer qual e porquê.

---

## Atribuição de código e de IA (critério de atribuição — plágio)

- **Divisão do trabalho:** tu escreves o código; eu dirijo, decido e reviso. As minhas partes são a ideia e a estratégia, a UX e o design (user stories, wireframes, interface), as decisões de arquitetura e de negócio, a revisão de cada bloco, os testes manuais e a documentação.
- **Eu tenho de perceber tudo o que entra no projeto.** Depois de gerares cada bloco, explica-me em poucas linhas o que ele faz e porquê, no modelo de explicação acima. Nada entra num commit que eu não consiga explicar ao avaliador.
- **Declaração honesta de IA no README:** uma secção "AI Usage" que diz com verdade que o código foi gerado com o Claude (Anthropic) sob a minha direção, e descreve o que foi feito por mim. Lembra-me de a manter atualizada; nunca a reduzir para parecer que escrevi código que não escrevi.
- Lembra-me de confirmar com o mentor do Code Institute qual é a política de IA e de ajustar a declaração a ela.
- Código tirado de documentação, tutoriais ou Stack Overflow: comentário com o link da fonte por cima e entrada nos Credits.
- Imagens e media de terceiros: link para o autor específico nos Credits.

---

## Documentação contínua (README.md e TESTING.md)

O README escreve-se **ao longo do projeto**, não no fim. Sempre que for relevante, lembra-me de atualizar:

- **UX** — os 5 planos (strategy, scope, structure, skeleton, surface), com o porquê de cada decisão; user stories por tipo de utilizador; wireframes (Figma) para mobile, tablet e desktop de cada página principal.
- **Data schema** — totalmente descrito (tabela + diagrama de relações).
- **Features** — o que existe e o valor para o utilizador.
- **Bugs** — cada bug difícil, com problema e solução, assim que for resolvido.
- **Credits** — código, IA e media de terceiros.
- **Deployment** — passo a passo completo (Render, Neon, Cloudinary, Stripe, variáveis), mais como clonar e correr localmente.
- **TESTING.md** — testes automáticos (como correr), testes manuais em tabela (ação / esperado / resultado), cada user story verificada, validadores (W3C, Jigsaw, JSHint, PEP8/CI Python Linter), Lighthouse, responsividade e browsers.

Markdown consistente, sem HTML. Conteúdo real, **nunca Lorem Ipsum**.

---

## Diário de progresso (PROGRESS.md)

Cada sessão começa do zero, por isso mantemos um ficheiro `PROGRESS.md` na raiz:

- **No início de cada sessão:** lê o `PROGRESS.md` e resume-me em duas ou três linhas onde ficámos e qual é o próximo passo.
- **No fim de cada sessão (ou quando eu disser "fechar"):** atualiza-o com o que ficou feito, o que está a meio, decisões tomadas, bugs em aberto e o próximo passo.
- Mantém-no curto e por data. Não substitui o README.

## Dados de exemplo

- Criar fixtures (ou um comando de gestão) com obras reais minhas, alguns artistas e compradores de teste, e leilões em estados diferentes (ativo, a terminar, terminado, pago).
- Assim o avaliador vê um site cheio e real, e os testes manuais ficam fáceis de repetir.
- As credenciais dos utilizadores de teste para o avaliador vão no README, nunca senhas reais.

---

## Fluxo de trabalho por funcionalidade

1. Identificar a user story e criar a branch da funcionalidade.
2. Explicar-me o plano em poucas linhas: onde encaixa na arquitetura, porquê, e o que evitar.
3. Escrever o teste (a falhar) → propor commit `test:`.
4. Implementar o mínimo para passar → propor commit `feat:`.
5. Teste manual no browser (incluindo mobile).
6. Atualizar README/TESTING.md se aplicável → propor commit `docs:`.
7. Juntar à `main` quando tudo passa e atualizar o `PROGRESS.md`.

---

## Qualidade de código (distinção)

- Nomes descritivos e consistentes; ficheiros e pastas em minúsculas, sem espaços.
- HTML, CSS, JS e Python em ficheiros separados e ligados. CSS no `<head>`, JS no fim do `<body>`.
- **Acessibilidade: meta WCAG 2.2 nível AA.** HTML semântico, labels em todos os campos, texto alternativo nas obras, contraste suficiente, navegação por teclado, foco visível, e o contador do leilão anunciado de forma acessível.
- Comentários claros a explicar o propósito de cada secção de código próprio.
- Python segundo PEP8. Dados e regras de negócio nos models, views só a coordenar, apresentação nos templates.
- Validação defensiva de todos os inputs; erros tratados com elegância e comunicados ao utilizador.
- Links externos abrem em nova aba. Páginas 404 e 500 personalizadas com caminho de volta ao início.
- Nada de pop-ups agressivos nem autoplay.
- **Nenhum código comentado nem links partidos na versão final.** Nada de `print()` de debug.

---

## Checklist antes de fechar cada funcionalidade

- [ ] Cumpre a user story?
- [ ] Teste escrito antes e a passar?
- [ ] Validação no servidor e feedback ao utilizador (sucesso e erro)?
- [ ] Permissões corretas (login, dono, admin)?
- [ ] Responsivo e acessível?
- [ ] Sem segredos, sem código comentado, sem prints?
- [ ] Percebo e consigo explicar o código desta funcionalidade?
- [ ] Atribuições feitas (código externo / media) e declaração de IA atualizada?
- [ ] README/TESTING.md atualizados?
- [ ] Mensagem de commit pequena e descritiva proposta?

---

## Plano até 8 de janeiro de 2027

1. **Planeamento e setup (8 a 12 dez):** user stories, esquema da base de dados, wireframes, README inicial, setup do projeto e deploy inicial vazio (deploy cedo, não no fim).
2. **Contas e obras (13 a 17 dez):** `accounts`, `artworks` com CRUD completo e upload de imagens.
3. **Leilões (18 a 22 dez):** `auctions` com lances, validação, fecho e contador em JavaScript.
4. **Pagamento (23 a 27 dez, folga a 25):** `checkout` com Stripe para o vencedor e página desbloqueada.
5. **Polimento (28 a 29 dez):** UX, acessibilidade, 404/500, mensagens.
6. **Testes (30 a 31 dez):** testes finais, validadores, Lighthouse, responsividade e browsers.
7. **Documentação e entrega final (1 a 5 jan):** README e TESTING.md completos, deploy final igual ao de desenvolvimento, revisão completa contra os critérios.

Reserva para imprevistos: 6 a 8 de janeiro.

Extras só se sobrar tempo (por exemplo, galeria com carrossel feito à mão em JavaScript).