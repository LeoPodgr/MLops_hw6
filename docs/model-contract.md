# Контракт ETA-модели (проектная реконструкция)

Контракт иллюстрирует входы/выходы выбранного процесса. Это не реальный публичный API Uber Eats.

## Вход

```json
{
  "request_id": "req-uuid",
  "restaurant_id": "restaurant-123",
  "delivery_zone_id": "zone-42",
  "basket_context": {
    "item_count": 4,
    "category_counts": {"main": 2, "side": 1, "drink": 1},
    "complexity_bucket": "medium"
  },
  "requested_at": "2026-10-01T11:30:00Z",
  "route_context": {
    "route_eta_minutes": 18,
    "traffic_index": 1.15
  },
  "restaurant_context": {
    "prep_median_7d_minutes": 14,
    "prep_mean_60m_minutes": 17,
    "active_order_backlog": 6
  },
  "marketplace_context": {
    "nearby_courier_supply": 8,
    "demand_pressure": 1.2
  }
}
```

### Признаки

- Категориальные: restaurant_id, delivery_zone_id, bucket состава корзины, временной слот.
- Числовые: route_eta, traffic_index, prep aggregates, backlog, supply, demand pressure.
- Идентификаторы запроса и зоны используются для трассировки/группировки; прямой адрес клиента не требуется передавать в модель в этой реконструкции.

## Выход

```json
{
  "prediction_id": "pred-uuid",
  "eta_p50_minutes": 36,
  "eta_p80_minutes": 44,
  "model_version": "demo-version-001",
  "inference_status": "ok",
  "feature_schema_version": "v3",
  "diagnostics": {
    "interval_width_minutes": 8,
    "inference_latency_ms": 42
  }
}
```

## Правила использования

1. Ответ принимается при успешном ответе online-serving в пределах 300 мс.
2. `eta_p80_minutes >= eta_p50_minutes`.
3. `eta_p80_minutes - eta_p50_minutes <= 12`.
4. При нарушении правила модельного ответа вызывается fallback.
5. Приложение показывает интервал P50–P80 в человекочитаемом виде.
6. `prediction_id` записывается вместе с используемой версией модели и временной меткой. При создании заказа свежая запись связывается с `order_id`.

Все перечисленные пороги и формат — допущения учебного проекта.
