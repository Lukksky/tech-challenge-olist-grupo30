# Exemplos de interação

Entradas reais do dataset e a resposta esperada de cada agente, conforme os prompts de `docs/prompts/`.

## A1

_Avaliação real do dataset (nota 1, pedido de móveis e decoração, 3 itens, status “entregue”, entregue antes do prazo)_

**Entrada:** “Pedi 3 luminárias e recebi até o momento somente 2. Já reclamei para o entregador, porém não recebi ainda a luminária que está faltando.”

| Campo | Resposta esperada |
|---|---|
| Problema | Item faltando (entrega parcial) |
| Urgência | Média |
| Resumo | Cliente comprou 3 luminárias, recebeu 2 e já avisou o entregador. |
| Resposta ao cliente | Olá! Sentimos muito: você comprou 3 luminárias e recebeu apenas 2. Entendemos o incômodo, ainda mais depois de já ter avisado o entregador. Vamos verificar o envio do item que falta e retornamos com uma posição o quanto antes. |
| Ação recomendada | Confirmar com o vendedor o envio do item faltante. |
| Acionar pessoa | Não |
| Avisos | Suporte de Venda: problema do vendedor. Retenção: bloquear oferta. |

## A2

_Simulação com um pedido real do dataset (relógio, R$ 260,27, destino AL, postado em 20/02/2018, prazo 21/03/2018), avaliado em 12/03/2018_

**Entrada:** Dias em trânsito: 20 · Tempo normal da rota para AL: 18,1 dias · Atraso histórico da rota: 23,9% · Status do rastreio: em trânsito · Período de pico: não

| Campo | Resposta esperada |
|---|---|
| Risco | Alto |
| Motivo | Passou do tempo normal de uma rota com histórico de atraso acima de 20%. |
| Ação recomendada | Acionar a transportadora e avisar o cliente. |
| Aviso ao cliente | Olá! Seu pedido está a caminho, mas identificamos que a rota até sua cidade está mais lenta que o normal. Já acionamos a transportadora e vamos acompanhar de perto. Avisaremos você a cada novidade. |
| Acionar pessoa | Sim: valor acima de R$ 200 em rota crítica. |
| Avisos | SAC: alerta de atraso e aviso já enviado. |

No dataset, esse pedido foi entregue em 27/03/2018, seis dias depois do prazo. Com o agente, o cliente teria sido avisado nove dias antes.

## A3

_Vendedor real do dataset (SP, 966 entregas, 90% em móveis de escritório), comparado com a mediana dos 621 vendedores com 30 ou mais entregas_

**Entrada:** Despacho fora do prazo: 29,8% (mediana 5,0%) · Entregas atrasadas: 10,1% (6,7%) · Nota média: 3,50 (4,21) · Notas 1 e 2: 25,2% (11,4%) · Reclamações: atraso 34%, defeito 21%, entrega parcial 13%

| Campo | Resposta esperada |
|---|---|
| Diagnóstico geral | Health Score 73,4 · Amarelo · Volume alto e confiabilidade boa (966 entregas). |
| Problema 1 | Despacho: 29,8% fora do prazo, seis vezes a mediana. Hipótese: capacidade de separação abaixo do volume. |
| Problema 2 | Qualidade: 21% das reclamações citam defeito. Hipótese: embalagem insuficiente para móveis. |
| Problema 3 | Itens faltando em 13% das reclamações. Hipótese: falha na conferência de pedidos com várias peças. |
| Plano de 30 dias | 1) Postar em até 2 dias úteis (meta proposta: abaixo de 15% fora do prazo). 2) Revisar a embalagem dos 3 produtos mais reclamados. 3) Checklist de conferência para pedidos com 2 ou mais itens. |
| Mensagem ao vendedor | Olá! Seu volume de vendas é um dos maiores da Olist, parabéns. Vimos três pontos que podem elevar suas notas: agilizar a postagem, reforçar a embalagem e conferir os pedidos com várias peças. Preparamos um plano simples de 30 dias e estamos juntos para acompanhar. |

## A4

_Cliente real do dataset (primeira compra em cama, mesa e banho, São Paulo, nota 5, entregue no prazo em 30/07/2018)_

**Entrada:** Pedidos: 1 · Ticket: R$ 32,70 · Bloqueio do SAC: não · Canais autorizados: e-mail · Último contato: nenhum · Ofertas aprovadas (ilustrativas): frete grátis na segunda compra

| Campo | Resposta esperada |
|---|---|
| Enviar convite | Sim |
| Segmento | Primeira compra satisfeita |
| Momento e canal | 30 dias após a entrega, por e-mail |
| Mensagem | Que bom que sua compra chegou certinha! Que tal completar o enxoval da casa? Na sua próxima compra de cama, mesa e banho, o frete é por nossa conta. |
| Oferta | Frete grátis na segunda compra |
| Justificativa | Experiência positiva, canal autorizado e janela de recompra aberta. |

