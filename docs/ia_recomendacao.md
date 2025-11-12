# Documentação — Sistema de Recomendação (MVP)

## Resumo
Este documento descreve a funcionalidade de recomendação implementada no aplicativo de locação de veículos. O objetivo do MVP foi entregar um componente que sugira veículos relevantes para o usuário no fluxo de busca e checkout, com integração mínima ao front-end e sem necessidade de infra de ML no primeiro momento.

## O que foi implementado
- Endpoint HTTP: `/api/recommendations` (GET)
  - Parâmetro opcional: `vehicle_id` (inteiro)
  - Retorna JSON do tipo: `{ "recommendations": [ {id, nome, valor, foto, motivo, score}, ... ] }`
- Frontend:
  - Componente de recomendações na `templates/index.html` (bloco "Recomendado para você").
  - Componente de recomendações no `templates/checkout.html` (bloco "Outras opções que podem te interessar").
- Lógica: rule-based (MVP)
  - Se `vehicle_id` informado: recomenda outros veículos da mesma categoria ordenados por proximidade de preço.
  - Se não informado: fallback que lista veículos com bom custo/valor (menor preço).

## Arquivos alterados / criados
- `locadora_veiculos/app.py`
  - Adicionadas funções: `_find_vehicle_and_category`, `recommend_for_selection` e rota `/api/recommendations`.
- `templates/index.html`
  - Inserido bloco de recomendações e script que consome `/api/recommendations` para renderizar cards.
- `templates/checkout.html`
  - Adicionado `aside#checkout-recommendations` com `data-vehicle-id` e script que busca `/api/recommendations?vehicle_id=...`.
- `static/style.css`
  - Adicionados estilos para `.recommendations-aside`, `.rec-list`, `.rec-item`, `.rec-info` para melhorar o design dos cards.
- `docs/ia_recomendacao.md`  (este arquivo)

## Tipo de "IA" utilizada e motivo
- Atualmente o componente é um sistema rule-based (regras), não um modelo de Machine Learning treinado.
- Motivo da escolha para o MVP:
  - Entrega rápida e sem necessidade de infraestrutura adicional.
  - Permite validar hipóteses de ux e aceitação (CTR, conversão) antes de investir em modelos.
  - Fácil de auditar e ajustar regras de negócio (ex.: priorizar upgrades, mostrar alternativas mais baratas).

Observação: no plano inicial foi proposto um sistema de recomendação híbrido (collaborative + content-based) para produção. Esse é o próximo passo após coleta de dados e métricas.

## Dados necessários para evoluir para ML (recomendação real)
- Histórico de aluguéis: `rental_id, user_id, vehicle_id, start_date, end_date, price_paid, cancellation_flag`.
- Perfil do usuário: `user_id, idade, cidade, tipo_cliente` (opcional, respeitar privacidade/LGPD).
- Feedback/ratings: `rental_id, rating (1-5), comentário`.
- Inventário/Disponibilidade: `vehicle_id, status, location, next_available_date`.
- Atributos do veículo: `vehicle_id, category, brand, model, year, seats, transmission, fuel_type, daily_price`.
- Dados temporais/exógenos (opcional): feriados locais, eventos, sazonalidade.

## Resultado prático atual
- Mostra 3 recomendações ao usuário no index e no checkout.
- Ajuda a reduzir fricção na escolha, oferece upgrades e alternativas, e pode aumentar conversões.

## Localização no site
- `templates/index.html` — bloco "Recomendado para você" na página inicial/categorias.
- `templates/checkout.html` — bloco "Outras opções que podem te interessar" ao final do checkout.

## Como executar localmente (teste)
1. Abra o terminal na pasta que contém `app.py`:

```powershell
cd C:\Users\allan\Downloads\locadora_veiculos\locadora_veiculos
python -m venv .venv
.\.venv\Scripts\Activate.ps1   # PowerShell
pip install -r requirements.txt
python app.py
```

2. Acesse no navegador:

http://127.0.0.1:5000/

Teste a página de checkout por id de veículo, ex:

http://127.0.0.1:5000/checkout/1

## Métricas e plano de validação
- Métricas iniciais a coletar:
  - Impressões de recomendações (quantas vezes um bloco foi mostrado).
  - CTR (click-through rate) nas recomendações.
  - Taxa de conversão (reservas originadas via recomendação).
  - Receita média por reserva (ARPR) para itens recomendados vs baseline.

- Plano:
  1. Implementar logging simples (arquivo ou endpoint) para registrar impressões e cliques.
  2. Rodar A/B test entre usuários com e sem recomendações (ou entre rule-based e modelo).
  3. Quando houver dados suficientes (algumas semanas/meses), treinar um modelo de ranking (LightGBM/XGBoost) ou embeddings + nearest neighbors (FAISS).

## Próximos passos (técnicos)
- Coletar eventos (impressões, cliques, reservas) em um log/BD.
- Implementar pipeline de extração de features e script de treino (ex.: `scripts/train_recommender.py`).
- Substituir rota `/api/recommendations` por um endpoint que carrega o modelo serializado e retorna recomendações em tempo real.
- Adicionar cache (Redis) e sistema de batch retraining (cron/dag).

## Privacidade e conformidade
- Evitar armazenar dados sensíveis sem consentimento.
- Implementar mecanismo de opt-out para personalização, se necessário.
- Anonimizar dados para análise e treino.

## Observações finais
Esta documentação descreve o MVP de recomendação já integrado ao app. Se desejar, eu posso:
- Implementar logging de eventos (impressões/cliques) para medir CTR (próximo passo altamente recomendado).
- Preparar o script de treinamento usando um dataset sintético ou os seus históricos reais.
- Migrar a lógica rule-based para um modelo ML quando os dados estiverem prontos.

---
Gerado em: 2025-11-11
