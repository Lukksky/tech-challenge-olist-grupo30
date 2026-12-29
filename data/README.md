# Dados

Os dados não são versionados neste repositório (licença e tamanho). Para reproduzir:

1. Acesse <https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce> e baixe o arquivo zip.
2. Extraia os CSVs para `data/raw/`. Os nomes esperados são:
   - olist_orders_dataset.csv
   - olist_order_items_dataset.csv
   - olist_order_payments_dataset.csv
   - olist_order_reviews_dataset.csv
   - olist_customers_dataset.csv
   - olist_products_dataset.csv
   - olist_sellers_dataset.csv
   - olist_geolocation_dataset.csv (não usado no diagnóstico, reservado para as próximas fases)
   - product_category_name_translation.csv
3. Rode `python src/executar_analise.py`. As bases tratadas são gravadas em `data/processed/`.

Se você usar a planilha do grupo (valores monetários multiplicados por 100), exporte cada aba para CSV com os nomes acima: o script detecta e corrige a escala automaticamente.
