-- What the write-ahead log recorded since the slot was created (nothing consumed).
SELECT substring(data FROM ': (INSERT|UPDATE|DELETE):') AS op,
       substring(data FROM 'order_id\[bigint\]:(\d+)') AS order_id,
       substring(data FROM 'amount\[numeric\]:(\S+)') AS amount,
       substring(data FROM 'updated_at\[[^]]+\]:''([^'']+)''') AS updated_at
FROM pg_logical_slot_peek_changes('fc_cdc', NULL, NULL)
WHERE data LIKE 'table app.orders:%';
