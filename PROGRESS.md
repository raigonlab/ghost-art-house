# Diário de progresso

## 2026-12-08

### Feito
- Quadro do projeto, 7 milestones, labels MoSCoW e 6 issues criados no GitHub.
- Âmbito fechado (issue 1).
- README inicial.

### Decisões
1. O comprador recebe a obra física e uma página da compra com secção de certificado. Sem download nem PDF.
2. O vencedor tem 48h para pagar; depois o artista pode voltar a leiloar a obra.
3. Uma conta só para todos; quem vende ativa um `ArtistProfile`.
4. O admin aprova cada obra antes do leilão (`status` e `rejection_reason`); se for editada, volta a `Pending`.
5. Sem repasse automático ao artista; a obra aparece como `Sold`.
6. Login nativo do Django. Recuperação de senha por e-mail é `could-have`.
7. Stripe Payment Element na nossa página, com webhook.

Alvo: Distinction.

### Em aberto
- Confirmar com o mentor a política de IA, antes de começar o código.
- Conferir o plano com o documento oficial dos critérios.

### Próximo passo
- Escrever as user stories (issue 2).
