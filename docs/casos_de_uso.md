# Casos de uso dos agentes (Fase 2)

Fonte única do conteúdo usado no relatório executivo. Números calculados por `src/executar_analise.py`.

## A1 Agente de SAC (SAC & Reviews)

**Área responsável:** Atendimento (SAC e CX)

### a) Objetivo
- Automatizar a triagem de 100% das avaliações e solicitações dos clientes.
- Responder mais rápido e de forma consistente, com o atendente aprovando cada resposta.
- Transformar o texto livre em informação de gestão: motivos de insatisfação por semana, vendedor e categoria.

### b) Problema resolvido
- **Dor:** As avaliações chegam como texto livre e dependem de leitura manual. Não há classificação de motivo, urgência ou responsável.
- **Impacto atual:** 14,7% das avaliações são notas 1 ou 2 e 75% delas trazem comentário: são 10.890 textos negativos no período. 43% citam atraso, 16% falta de retorno do vendedor, 14% defeito e 14% reembolso. Dois terços das notas baixas não têm relação com atraso.
- **Consequências:** Resposta lenta e desigual, casos graves (Procon, fraude) misturados aos simples, retrabalho do time e nenhuma visão consolidada para agir na causa.

### Benefício esperado
Resposta mais rápida e consistente ao cliente; visão semanal dos principais motivos de insatisfação; menos retrabalho no atendimento; sinais precoces de vendedores e categorias com problema.

### c) Usuários envolvidos
- **Cliente final:** Recebe a resposta e o encaminhamento
- **Atendente de SAC:** Revisa, edita e envia o rascunho
- **Supervisor de SAC:** Assume os casos críticos
- **Gestor de CX:** Usa o resumo semanal de motivos
- **Vendedor:** Recebe o problema classificado quando a causa é dele

### d) Dados utilizados
- **Tabelas do dataset:** order_reviews (nota, título, comentário, datas), orders (status e datas), order_items (itens e vendedor), products (categoria).
- **Informações relevantes:** Nota, texto do cliente, status do pedido, quantidade de itens, dias de atraso, categoria, vendedor e aviso de atraso enviado pelo Agente Logístico.
- **Dados externos:** Histórico de atendimento (tickets), políticas de troca e reembolso, base de conhecimento do SAC e status de rastreio da transportadora.

### e) Entradas e saídas
**Entradas:**
- Avaliação nova (nota e comentário)
- Solicitação do cliente no SAC
- Contexto do pedido
- Alerta de atraso do Agente Logístico

**Saídas:**
- Classificação (problema, urgência, sentimento)
- Resumo do caso e rascunho de resposta
- Alerta de caso crítico para o supervisor
- Aviso ao Suporte de Venda e bloqueio de oferta ao Retenção
- Painel semanal de motivos de insatisfação

### f) Indicadores impactados
| Indicador | Hoje (dataset) | Meta proposta |
|---|---|---|
| Tempo de primeira resposta (SLA) | Não medido no dataset | Até 4 horas úteis |
| % de notas 1 e 2 | 14,7% | Abaixo de 12% |
| Satisfação após o contato (CSAT) | A medir | +10 p.p. em 12 meses |
| % resolvido sem escalonamento | A medir | Acima de 70% |
| Acerto da classificação | A medir (amostra rotulada) | 85% ou mais |

**Riscos e cuidados:** Resposta inadequada ou promessa indevida; urgência mal classificada; dados pessoais nos comentários; comentário usado para manipular o agente. Mitigação: revisão humana, regras explícitas no prompt e mascaramento de dados.

## A2 Agente Logístico (Radar de Entregas)

**Área responsável:** Logística

### a) Objetivo
- Reduzir os atrasos percebidos pelo cliente.
- Avisar o cliente antes que ele precise reclamar.
- Apoiar a Logística na decisão sobre rotas, transportadoras e prazos prometidos.

### b) Problema resolvido
- **Dor:** O atraso só é descoberto quando o cliente reclama. Não existe monitoramento preventivo dos pedidos em trânsito.
- **Impacto atual:** 8,1% dos pedidos entregues atrasam (7.826 pedidos). A nota cai de 4,29 para 2,57 e 52,8% dos atrasados viram nota 1 ou 2, contra 9,1% dos pontuais. O gargalo é o transporte: 23,9 dias de mediana nos atrasados, contra 6,9 nos pontuais. AL (23,9%), MA (19,7%) e o Rio (13,5%) concentram o problema.
- **Consequências:** Avaliações negativas, mais contatos no SAC, menor recompra e pressão sobre a reputação da Olist nos canais de venda.

### Benefício esperado
Menos atrasos percebidos pelo cliente; comunicação proativa; prazos mais realistas por rota; foco nas rotas e transportadoras com pior desempenho. Reduzir 25% dos atrasos evita cerca de 855 avaliações negativas (hipótese, capítulo 9).

### c) Usuários envolvidos
- **Cliente final:** Recebe o aviso proativo
- **Analista de Logística:** Aprova ações e acompanha rotas críticas
- **Transportadora:** Recebe a ocorrência priorizada
- **Atendente de SAC:** Já conhece o atraso quando o cliente liga
- **Vendedor:** É acionado quando a postagem está fora do prazo

### d) Dados utilizados
- **Tabelas do dataset:** orders (compra, postagem, prazo prometido, entrega), order_items (limite de postagem, frete, vendedor), customers e sellers (UF de destino e de origem), geolocation (distância).
- **Informações relevantes:** Dias em trânsito, tempo normal de cada rota, percentual de atraso da rota e do vendedor, valor do pedido e período de pico.
- **Dados externos:** API de rastreio das transportadoras, calendário comercial (Black Friday, datas especiais), feriados e ocorrências regionais.

### e) Entradas e saídas
**Entradas:**
- Pedido em trânsito (varredura a cada hora)
- Evento de rastreio (atraso, extravio, devolução)
- Histórico da rota e do vendedor

**Saídas:**
- Alerta de risco (baixo, médio, alto) com motivo
- Ocorrência para a transportadora
- Aviso proativo ao cliente
- Sinais para SAC, Suporte de Venda e Retenção
- Resumo diário por rota

### f) Indicadores impactados
| Indicador | Hoje (dataset) | Meta proposta |
|---|---|---|
| % de pedidos com atraso | 8,1% | 6,1% (redução de 25%) |
| Entregas no prazo (SLA) | 91,9% | 93,9% |
| Nota média dos pedidos atrasados | 2,57 | Acima de 3,0 com aviso proativo |
| % de atrasos avisados antes do prazo | 0% (não existe) | 80% ou mais |
| Precisão do alerta de risco alto | A medir | 70% ou mais |

**Riscos e cuidados:** Falsos alertas que geram ansiedade no cliente; dependência dos dados de rastreio; prazos longos demais que reduzem a conversão. Mitigação: calibrar o limiar por rota e revisar a precisão do alerta todo mês.

## A3 Agente de Suporte de Venda (Seller Support)

**Área responsável:** Relacionamento com Vendedores

### a) Objetivo
- Melhorar o desempenho operacional dos vendedores (despacho, atraso, nota).
- Dar atendimento personalizado a milhares de vendedores sem aumentar a equipe.
- Detectar cedo os vendedores em risco.

### b) Problema resolvido
- **Dor:** O acompanhamento de vendedores é manual e reativo. Não há um indicador único de saúde nem um plano de melhoria padronizado.
- **Impacto atual:** 10% dos vendedores geram 68% das vendas e 47% têm até 5 pedidos. Entre os 621 vendedores com 30 ou mais entregas, 61 têm mais de 15% de atrasos e 22 têm nota abaixo de 3,5. Nos pedidos atrasados, 27% tiveram postagem fora do prazo, contra 7% nos pontuais.
- **Consequências:** Atrasos e reclamações que nascem no vendedor chegam ao cliente como problema da Olist; vendedores relevantes pioram sem que ninguém perceba a tempo.

### Benefício esperado
Atendimento personalizado a milhares de vendedores sem aumentar a equipe; melhoria do despacho e da nota na origem do problema; detecção antecipada dos vendedores em risco.

### c) Usuários envolvidos
- **Gestor de relacionamento com vendedores:** Revisa e envia o diagnóstico
- **Vendedor (seller):** Recebe diagnóstico, plano e mensagem
- **Área de Qualidade:** Acompanha a lista de vendedores em risco
- **Executivo:** Vê a evolução da saúde da base

### d) Dados utilizados
- **Tabelas do dataset:** order_items (vendedor, limite de postagem, preço), orders (datas de postagem e entrega), order_reviews (notas e comentários), sellers (cadastro), products (categoria).
- **Informações relevantes:** Pedidos, % de despacho fora do prazo, % de entregas atrasadas, nota média, % de notas 1 e 2, temas de reclamação e medianas da categoria.
- **Dados externos:** Estoque e catálogo do vendedor, tickets abertos pelo vendedor e histórico de planos anteriores.

### e) Entradas e saídas
**Entradas:**
- Rodada semanal de indicadores (90 dias)
- Reclamações classificadas pelo Agente de SAC
- Atrasos de despacho vindos do Agente Logístico

**Saídas:**
- Health Score (0 a 100) e semáforo
- Até 3 problemas prioritários com evidência
- Plano de 30 dias com responsável, meta e prazo
- Mensagem ao vendedor
- Lista de vendedores em risco

### f) Indicadores impactados
| Indicador | Hoje (dataset) | Meta proposta |
|---|---|---|
| % de vendedores relevantes no verde | 89% (554 de 621) | 92% |
| Despacho fora do prazo | 9,0% dos pedidos | Abaixo de 6% |
| Vendedores vermelho/amarelo com plano ativo | 0 (não existe) | 100% |
| Nota média dos vendedores com plano | Base do diagnóstico | +0,3 em 90 dias |

**Riscos e cuidados:** Recomendações genéricas que o vendedor ignora; percepção de punição; atribuir ao vendedor um atraso que é da transportadora. Mitigação: evidência numérica em cada problema, tom colaborativo e separação entre fato e hipótese.

## A4 Agente de Retenção (Recompra)

**Área responsável:** Marketing e CRM

### a) Objetivo
- Aumentar a recompra e o valor de cada cliente.
- Converter a boa experiência de entrega em uma nova compra.
- Proteger o cliente insatisfeito de ofertas inoportunas.

### b) Problema resolvido
- **Dor:** Não existe relacionamento ativo depois da entrega: o cliente compra uma vez e some.
- **Impacto atual:** Só 3,1% dos 96.096 clientes compraram mais de uma vez, e a recompra fica perto de 3% em qualquer nota do primeiro pedido (3,2% para nota 5). Entre quem volta, metade volta em até 68 dias.
- **Consequências:** Custo de aquisição pago de novo a cada venda, receita por cliente baixa e nenhuma fidelização para enfrentar a concorrência.

### Benefício esperado
Mais recompra e mais valor por cliente: cada ponto percentual a mais representa cerca de 961 clientes e R$ 155 mil por ciclo (hipótese, capítulo 9).

### c) Usuários envolvidos
- **Cliente final:** Recebe o convite no canal autorizado
- **Analista de Marketing/CRM:** Aprova campanhas e ofertas
- **Atendente de SAC:** Recebe os clientes a recuperar
- **Executivo:** Acompanha recompra e receita por cliente

### d) Dados utilizados
- **Tabelas do dataset:** customers (cliente único e UF), orders (datas e status), order_items (categoria e valor), payments (ticket e parcelas), order_reviews (nota), products (categoria).
- **Informações relevantes:** Número de pedidos, última categoria, ticket, nota e atraso do último pedido, bloqueio de oferta vindo do Agente de SAC e data do último contato.
- **Dados externos:** Consentimento e canais autorizados (CRM, LGPD), ofertas aprovadas pelo Marketing e, no futuro, navegação no site e no app.

### e) Entradas e saídas
**Entradas:**
- Entrega concluída (sinal do Agente Logístico)
- Nota do pedido e bloqueio do Agente de SAC
- Histórico e consentimento do cliente

**Saídas:**
- Decisão de convidar ou não
- Segmento, momento e canal
- Mensagem personalizada e oferta aprovada
- Lista de casos a recuperar para o SAC

### f) Indicadores impactados
| Indicador | Hoje (dataset) | Meta proposta |
|---|---|---|
| % de recompra | 3,1% | 4,1% (+1 p.p.) |
| Churn (clientes sem segunda compra no período) | 96,9% | 95,9% |
| Receita por cliente | R$ 161 (ticket médio) | +5% em 12 meses |
| Taxa de descadastro das mensagens | A medir | Abaixo de 0,5% |

**Riscos e cuidados:** Excesso de contato; oferta a quem teve problema; uso de dados sem consentimento (LGPD). Mitigação: bloqueio vindo do SAC, limite de um contato a cada 30 dias e uso apenas de canais autorizados.

