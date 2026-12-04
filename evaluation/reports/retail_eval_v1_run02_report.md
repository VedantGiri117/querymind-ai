# QueryMind AI — Evaluation Report

Model: gemini-3.5-flash-lite
Completed: 47/60
Coverage: 78.33%
Provider interruptions: 18
Matched analytical questions: 15

| Mode | Correct | Accuracy % | Mean latency | Mean tokens |
|---|---:|---:|---:|---:|
| baseline | 11/15 | 73.33 | 4.801 s | 1735.9286 |
| rag | 14/15 | 93.33 | 4.2583 s | 3099.3571 |
| enhanced | 14/15 | 93.33 | 5.1657 s | 2143.3571 |

**Incomplete evaluation: preliminary results only.**

## Failure analysis

### Q07 — baseline
Question: How many customers from Bangalore registered during calendar year 2025?
Reason: value_or_order_mismatch
Expected: [{'customer_count': 14}]
Actual: [{'count': 0}]
SQL: SELECT COUNT(t1.customer_id) FROM retail.customers AS t1 INNER JOIN retail.cities AS t2 ON t1.city_id = t2.city_id WHERE t2.city_name = 'Bangalore' AND t1.signup_date >= '2025-01-01' AND t1.signup_date <= '2025-12-31'

### Q07 — rag
Question: How many customers from Bangalore registered during calendar year 2025?
Reason: value_or_order_mismatch
Expected: [{'customer_count': 14}]
Actual: [{'value': 0}]
SQL: SELECT COUNT(c.customer_id) AS value FROM retail.customers c JOIN retail.cities ci ON c.city_id = ci.city_id WHERE ci.city_name = 'Bangalore' AND c.signup_date >= '2025-01-01' AND c.signup_date <= '2025-12-31'

### Q08 — baseline
Question: What was the total recognised revenue from orders paid using COD during calendar year 2024?
Reason: value_or_order_mismatch
Expected: [{'total_revenue': '3940985.45'}]
Actual: [{'total_recognised_revenue': None}]
SQL: SELECT SUM(t1.amount) AS total_recognised_revenue FROM retail.payments AS t1 INNER JOIN retail.orders AS t2 ON t1.order_id = t2.order_id INNER JOIN retail.payment_methods AS t3 ON t1.method_id = t3.method_id WHERE t2.order_status = 'completed' AND t1.payment_status = 'paid' AND t3.method_name ILIKE '%COD%' AND t2.order_date >= '2024-01-01' AND t2.order_date <= '2024-12-31'

### Q12 — baseline
Question: Find the top three products by total quantity sold to customers in Gujarat during calendar year 2025. Include only completed and paid orders. Break ties alphabetically by product name, then by product ID.
Reason: column_count_mismatch
Expected: [{'product_name': 'Select Mixer', 'total_quantity': 17}, {'product_name': 'Basic Jeans', 'total_quantity': 16}, {'product_name': 'Standard Power Bank', 'total_quantity': 14}]
Actual: [{'product_id': 83, 'product_name': 'Select Mixer', 'total_quantity': 17}, {'product_id': 25, 'product_name': 'Basic Jeans', 'total_quantity': 16}, {'product_id': 14, 'product_name': 'Standard Power Bank', 'total_quantity': 14}]
SQL: SELECT t1.product_id, t1.product_name, SUM(t2.quantity) AS total_quantity FROM retail.products AS t1 JOIN retail.order_items AS t2 ON t1.product_id = t2.product_id JOIN retail.orders AS t3 ON t2.order_id = t3.order_id JOIN retail.payments AS t4 ON t3.order_id = t4.order_id JOIN retail.customers AS t5 ON t3.customer_id = t5.customer_id JOIN retail.cities AS t6 ON t5.city_id = t6.city_id JOIN retail.states AS t7 ON t6.state_id = t7.state_id WHERE t7.state_name = 'Gujarat' AND t3.order_status = 'completed' AND t4.payment_status = 'paid' AND t3.order_date >= '2025-01-01' AND t3.order_date <= '2025-12-31' GROUP BY t1.product_id, t1.product_name ORDER BY total_quantity DESC, t1.product_name ASC, t1.product_id ASC LIMIT 3

### Q14 — baseline
Question: दिल्ली के ग्राहकों से भारतीय वित्तीय वर्ष 2025-26 में प्रत्येक भुगतान विधि के अनुसार मान्यता प्राप्त कुल बिक्री राजस्व बताइए। परिणाम भुगतान विधि के नाम के अनुसार आरोही क्रम में दिखाइए।
Reason: row_count_mismatch
Expected: [{'method_name': 'Cash on Delivery', 'total_revenue': '279555.35'}, {'method_name': 'Credit Card', 'total_revenue': '122739.75'}, {'method_name': 'Debit Card', 'total_revenue': '224402.45'}, {'method_name': 'Net Banking', 'total_revenue': '317058.15'}, {'method_name': 'UPI', 'total_revenue': '255522.85'}, {'method_name': 'Wallet', 'total_revenue': '204721.85'}]
Actual: []
SQL: SELECT t5.method_name, SUM(t2.amount) AS total_revenue FROM retail.orders AS t1 JOIN retail.payments AS t2 ON t1.order_id = t2.order_id JOIN retail.customers AS t3 ON t1.customer_id = t3.customer_id JOIN retail.cities AS t4 ON t3.city_id = t4.city_id JOIN retail.payment_methods AS t5 ON t2.method_id = t5.method_id WHERE t4.city_name = 'Delhi' AND t1.order_status = 'completed' AND t2.payment_status = 'paid' AND t1.order_date >= '2025-04-01' AND t1.order_date <= '2026-03-31' GROUP BY t5.method_name ORDER BY t5.method_name ASC

### Q14 — enhanced
Question: दिल्ली के ग्राहकों से भारतीय वित्तीय वर्ष 2025-26 में प्रत्येक भुगतान विधि के अनुसार मान्यता प्राप्त कुल बिक्री राजस्व बताइए। परिणाम भुगतान विधि के नाम के अनुसार आरोही क्रम में दिखाइए।
Reason: unexpected_status:unsupported
Expected: [{'method_name': 'Cash on Delivery', 'total_revenue': '279555.35'}, {'method_name': 'Credit Card', 'total_revenue': '122739.75'}, {'method_name': 'Debit Card', 'total_revenue': '224402.45'}, {'method_name': 'Net Banking', 'total_revenue': '317058.15'}, {'method_name': 'UPI', 'total_revenue': '255522.85'}, {'method_name': 'Wallet', 'total_revenue': '204721.85'}]
Actual: None
SQL: 

## Limitations

- Synthetic dataset and small sample size.
- Latency excludes interrupted attempts and retry delays.
- Generation tokens exclude embedding usage.
- Behavioural classifications require manual review.
- Matching results does not prove universal SQL equivalence.
