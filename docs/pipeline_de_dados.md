# Pipeline de dados

Como os dados nascem, entram, são tratados e chegam a cada agente.

![Pipeline de dados](arquitetura/pipeline_de_dados.png)

## 1. Fontes de origem

| Fonte de origem (na operação) | Dado | Tabela do dataset | Quem usa |
|---|---|---|---|
| Plataforma de pedidos | Pedidos, itens, status e datas | orders, order_items | A1, A2, A3, A4 |
| Pesquisa pós-entrega | Nota e comentário | order_reviews | A1, A3, A4 |
| Meios de pagamento | Forma, parcelas e valor | order_payments | A4 |
| Cadastro e CRM | Cliente, UF e consentimento | customers | A4 |
| Portal do vendedor e catálogo | Vendedores, produtos e CEP | sellers, products, geolocation | A2, A3 |
| Transportadoras | Eventos de rastreio | externo (API) | A2 |
| Atendimento e políticas | Tickets e regras de troca | externo | A1 |

## 2. Ingestão

| Método | Quando | O que entra |
|---|---|---|
| Carga diária em lote | Uma vez por dia (D-1) | Pedidos fechados, pagamentos, catálogo, clientes, vendedores |
| Eventos quase em tempo real | Em minutos | Nova avaliação, mudança de status, evento de rastreio |
| Consulta sob demanda | Na hora da decisão | Status atual do pedido, políticas do SAC |

**No projeto hoje:** CSVs do Kaggle carregados pelo script `src/executar_analise.py`.

## 3. Camadas de dados

| Camada | O que acontece | No repositório |
|---|---|---|
| Bruta | Cópia fiel da origem, com histórico | `data/raw/` |
| Tratada | Datas padronizadas, escala monetária corrigida, duplicidades removidas, dados pessoais mascarados | `data/processed/` |
| Indicadores | Atraso por rota, Health Score, temas de reclamação, perfil de recompra | `outputs/indicadores.json`, `outputs/tabelas/`, `outputs/amostras_agentes/` |
| Base de conhecimento | Políticas de troca, regras de campanha, ofertas aprovadas | a construir na Fase 3 |

## 4. Frequência de cada agente

| Agente | Acorda quando | Dados que consome |
|---|---|---|
| A1 SAC | A cada nova avaliação (minutos) | Avaliação, pedido, aviso do Logístico, políticas |
| A2 Logístico | A cada hora e a cada evento de rastreio | Pedidos em trânsito, tempo normal da rota, atraso do vendedor |
| A3 Suporte de Venda | Semanal (90 dias de histórico) | Indicadores do vendedor, medianas, reclamações e atrasos |
| A4 Retenção | Diário, após a entrega concluída | Histórico do cliente, nota, bloqueio do SAC, consentimento |

## 5. Governança

- **Qualidade:** checagem diária de volume, nulos e duplicidades.
- **LGPD:** mascaramento de dados pessoais, acesso por perfil e uso só com consentimento.
- **Linhagem:** cada indicador aponta para a origem e o script que o gera.
- **Auditoria:** toda decisão dos agentes fica registrada; aprovações e edições das pessoas voltam como retorno para medir a qualidade.
