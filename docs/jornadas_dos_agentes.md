# Jornadas de funcionamento dos agentes

Cada fluxo mostra gatilho, entradas, decisão, ação do agente, interação humana e saída esperada. Os diagramas abaixo usam Mermaid (o GitHub renderiza automaticamente) e podem ser editados aqui ou importados no Miro/draw.io. As versões em imagem estão em `docs/fluxos/`.

## A1 Agente de SAC

**Gatilho:** Cliente registra uma avaliação ou abre um chamado (Evento, em tempo real)

![Agente de SAC](fluxos/fluxo_A1.png)

```mermaid
flowchart LR
  G["Gatilho: Cliente registra uma avaliação ou abre um chamado"] --> E["Entradas: Nota e comentário; Status, itens e datas do pedido; Alerta de atraso do Logístico"] --> A["Agente: Classifica problema, sentimento e urgência"]
  A --> D0{"Risco jurídico, fraude, dado pessoal ou reembolso"} --> X0["Agente: Marca como crítico e monta o resumo do caso"] --> H0["Pessoa: Supervisor do SAC assume o caso"] --> S0(["Caso crítico tratado por uma pessoa"])
  A --> D1{"Nota 1 a 3 com problema concreto"} --> X1["Agente: Gera rascunho de resposta e ação; avisa Suporte de Venda e bloqueia oferta"] --> H1["Pessoa: Atendente revisa, edita e envia"] --> S1(["Cliente respondido em minutos"])
  A --> D2{"Nota 4 ou 5 sem queixa"} --> X2["Agente: Registra elogio e libera o cliente para o Retenção"] --> H2["Pessoa: Nenhuma (automático)"] --> S2(["Entra no resumo semanal"])
```

| Decisão | Ação do agente | Interação humana | Saída |
|---|---|---|---|
| Risco jurídico, fraude, dado pessoal ou reembolso | Marca como crítico e monta o resumo do caso | Supervisor do SAC assume o caso | Caso crítico tratado por uma pessoa |
| Nota 1 a 3 com problema concreto | Gera rascunho de resposta e ação; avisa Suporte de Venda e bloqueia oferta | Atendente revisa, edita e envia | Cliente respondido em minutos |
| Nota 4 ou 5 sem queixa | Registra elogio e libera o cliente para o Retenção | Nenhuma (automático) | Entra no resumo semanal |

## A2 Agente Logístico

**Gatilho:** Varredura dos pedidos em trânsito ou evento de rastreio (A cada hora)

![Agente Logístico](fluxos/fluxo_A2.png)

```mermaid
flowchart LR
  G["Gatilho: Varredura dos pedidos em trânsito ou evento de rastreio"] --> E["Entradas: Datas de postagem e prazo; Dias em trânsito; Tempo normal e atraso da rota"] --> A["Agente: Compara o trânsito com a rota e o prazo prometido"]
  A --> D0{"Risco alto (passou do tempo da rota ou problema no rastreio)"} --> X0["Agente: Abre ocorrência, prepara aviso ao cliente e informa o SAC"] --> H0["Pessoa: Logística aprova quando o valor é alto ou há extravio"] --> S0(["Cliente avisado antes do prazo"])
  A --> D1{"Postagem fora do prazo pelo vendedor"} --> X1["Agente: Contata o vendedor e informa o Suporte de Venda"] --> H1["Pessoa: Gestor de vendedores acompanha"] --> S1(["Pedido postado e caso registrado"])
  A --> D2{"Risco médio"} --> X2["Agente: Coloca em monitoramento reforçado"] --> H2["Pessoa: Nenhuma (automático)"] --> S2(["Reavaliado na próxima hora"])
  A --> D3{"Entregue no prazo"} --> X3["Agente: Confirma a entrega ao Agente de Retenção"] --> H3["Pessoa: Nenhuma (automático)"] --> S3(["Janela de recompra aberta"])
```

| Decisão | Ação do agente | Interação humana | Saída |
|---|---|---|---|
| Risco alto (passou do tempo da rota ou problema no rastreio) | Abre ocorrência, prepara aviso ao cliente e informa o SAC | Logística aprova quando o valor é alto ou há extravio | Cliente avisado antes do prazo |
| Postagem fora do prazo pelo vendedor | Contata o vendedor e informa o Suporte de Venda | Gestor de vendedores acompanha | Pedido postado e caso registrado |
| Risco médio | Coloca em monitoramento reforçado | Nenhuma (automático) | Reavaliado na próxima hora |
| Entregue no prazo | Confirma a entrega ao Agente de Retenção | Nenhuma (automático) | Janela de recompra aberta |

## A3 Agente de Suporte de Venda

**Gatilho:** Rodada semanal ou piora brusca de um vendedor (Toda segunda-feira)

![Agente de Suporte de Venda](fluxos/fluxo_A3.png)

```mermaid
flowchart LR
  G["Gatilho: Rodada semanal ou piora brusca de um vendedor"] --> E["Entradas: Indicadores dos últimos 90 dias; Medianas da categoria; Reclamações (SAC) e atrasos (Logístico)"] --> A["Agente: Calcula o Health Score e o semáforo"]
  A --> D0{"Vermelho (abaixo de 60)"} --> X0["Agente: Diagnóstico com até 3 problemas e plano de 30 dias"] --> H0["Pessoa: Gestor liga para o vendedor e acompanha o plano"] --> S0(["Plano ativo e reavaliação em 30 dias"])
  A --> D1{"Amarelo (60 a 79)"} --> X1["Agente: Diagnóstico, plano e mensagem ao vendedor"] --> H1["Pessoa: Gestor revisa e envia"] --> S1(["Vendedor recebe o plano no portal"])
  A --> D2{"Menos de 30 pedidos"} --> X2["Agente: Orientação de boas práticas (diagnóstico preliminar)"] --> H2["Pessoa: Envio automático, com revisão por amostra"] --> S2(["Vendedor novo orientado"])
  A --> D3{"Verde (80 ou mais)"} --> X3["Agente: Mensagem de reconhecimento"] --> H3["Pessoa: Nenhuma (automático)"] --> S3(["Vendedor mantém o padrão"])
```

| Decisão | Ação do agente | Interação humana | Saída |
|---|---|---|---|
| Vermelho (abaixo de 60) | Diagnóstico com até 3 problemas e plano de 30 dias | Gestor liga para o vendedor e acompanha o plano | Plano ativo e reavaliação em 30 dias |
| Amarelo (60 a 79) | Diagnóstico, plano e mensagem ao vendedor | Gestor revisa e envia | Vendedor recebe o plano no portal |
| Menos de 30 pedidos | Orientação de boas práticas (diagnóstico preliminar) | Envio automático, com revisão por amostra | Vendedor novo orientado |
| Verde (80 ou mais) | Mensagem de reconhecimento | Nenhuma (automático) | Vendedor mantém o padrão |

## A4 Agente de Retenção

**Gatilho:** Entrega concluída, sinalizada pelo Agente Logístico (Diário)

![Agente de Retenção](fluxos/fluxo_A4.png)

```mermaid
flowchart LR
  G["Gatilho: Entrega concluída, sinalizada pelo Agente Logístico"] --> E["Entradas: Histórico e ticket do cliente; Nota e bloqueio do SAC; Consentimento e ofertas aprovadas"] --> A["Agente: Verifica se o cliente está apto a receber um convite"]
  A --> D0{"Nota 1 ou 2, ou bloqueio do SAC"} --> X0["Agente: Não envia oferta e devolve o caso ao SAC"] --> H0["Pessoa: SAC trata o cliente antes de qualquer oferta"] --> S0(["Cliente recuperado primeiro"])
  A --> D1{"Apto (entrega boa e canal autorizado)"} --> X1["Agente: Define segmento, momento (20 a 70 dias) e mensagem"] --> H1["Pessoa: Marketing aprova a campanha por amostra"] --> S1(["Convite enviado no canal autorizado"])
  A --> D2{"Sem consentimento ou contato há menos de 30 dias"} --> X2["Agente: Não envia e agenda nova avaliação"] --> H2["Pessoa: Nenhuma (automático)"] --> S2(["LGPD e limite de contato respeitados"])
```

| Decisão | Ação do agente | Interação humana | Saída |
|---|---|---|---|
| Nota 1 ou 2, ou bloqueio do SAC | Não envia oferta e devolve o caso ao SAC | SAC trata o cliente antes de qualquer oferta | Cliente recuperado primeiro |
| Apto (entrega boa e canal autorizado) | Define segmento, momento (20 a 70 dias) e mensagem | Marketing aprova a campanha por amostra | Convite enviado no canal autorizado |
| Sem consentimento ou contato há menos de 30 dias | Não envia e agenda nova avaliação | Nenhuma (automático) | LGPD e limite de contato respeitados |

