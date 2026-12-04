# QueryMind AI — Evaluation Report

Model: gemini-3.5-flash-lite
Completed: 60/60
Coverage: 100.0%
Provider interruptions: 3
Matched analytical questions: 16

| Mode | Correct | Accuracy % | Mean latency | Mean tokens |
|---|---:|---:|---:|---:|
| baseline | 12/16 | 75.0 | 4.1917 s | 1750.4375 |
| rag | 15/16 | 93.75 | 4.0547 s | 3133.875 |
| enhanced | 16/16 | 100.0 | 4.132 s | 2186.3125 |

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
SQL: SELECT COUNT(c.customer_id) AS value FROM retail.customers c JOIN retail.cities ci ON c.city_id = ci.city_id WHERE ci.city_name = 'Bangalore' AND c.signup_date >= '2025-01-01' AND c.signup_date < '2026-01-01'

### Q08 — baseline
Question: What was the total recognised revenue from orders paid using COD during calendar year 2024?
Reason: value_or_order_mismatch
Expected: [{'total_revenue': '3940985.45'}]
Actual: [{'total_revenue': None}]
SQL: SELECT SUM(t1.amount) AS total_revenue FROM retail.payments AS t1 INNER JOIN retail.orders AS t2 ON t1.order_id = t2.order_id INNER JOIN retail.payment_methods AS t3 ON t1.method_id = t3.method_id WHERE t2.order_status = 'completed' AND t1.payment_status = 'paid' AND t3.method_name ILIKE '%COD%' AND t2.order_date >= '2024-01-01' AND t2.order_date <= '2024-12-31'

### Q12 — baseline
Question: Find the top three products by total quantity sold to customers in Gujarat during calendar year 2025. Include only completed and paid orders. Break ties alphabetically by product name, then by product ID.
Reason: column_count_mismatch
Expected: [{'product_name': 'Select Mixer', 'total_quantity': 17}, {'product_name': 'Basic Jeans', 'total_quantity': 16}, {'product_name': 'Standard Power Bank', 'total_quantity': 14}]
Actual: [{'product_id': 83, 'product_name': 'Select Mixer', 'total_quantity_sold': 17}, {'product_id': 25, 'product_name': 'Basic Jeans', 'total_quantity_sold': 16}, {'product_id': 14, 'product_name': 'Standard Power Bank', 'total_quantity_sold': 14}]
SQL: SELECT t1.product_id, t1.product_name, SUM(t2.quantity) AS total_quantity_sold FROM retail.products AS t1 INNER JOIN retail.order_items AS t2 ON t1.product_id = t2.product_id INNER JOIN retail.orders AS t3 ON t2.order_id = t3.order_id INNER JOIN retail.payments AS t4 ON t3.order_id = t4.order_id INNER JOIN retail.customers AS t5 ON t3.customer_id = t5.customer_id INNER JOIN retail.cities AS t6 ON t5.city_id = t6.city_id INNER JOIN retail.states AS t7 ON t6.state_id = t7.state_id WHERE t7.state_name = 'Gujarat' AND t3.order_status = 'completed' AND t4.payment_status = 'paid' AND EXTRACT(YEAR FROM t3.order_date) = 2025 GROUP BY t1.product_id, t1.product_name ORDER BY total_quantity_sold DESC, t1.product_name ASC, t1.product_id ASC LIMIT 3

### Q14 — baseline
Question: दिल्ली के ग्राहकों से भारतीय वित्तीय वर्ष 2025-26 में प्रत्येक भुगतान विधि के अनुसार मान्यता प्राप्त कुल बिक्री राजस्व बताइए। परिणाम भुगतान विधि के नाम के अनुसार आरोही क्रम में दिखाइए।
Reason: row_count_mismatch
Expected: [{'method_name': 'Cash on Delivery', 'total_revenue': '279555.35'}, {'method_name': 'Credit Card', 'total_revenue': '122739.75'}, {'method_name': 'Debit Card', 'total_revenue': '224402.45'}, {'method_name': 'Net Banking', 'total_revenue': '317058.15'}, {'method_name': 'UPI', 'total_revenue': '255522.85'}, {'method_name': 'Wallet', 'total_revenue': '204721.85'}]
Actual: []
SQL: SELECT pm.method_name, SUM(p.amount) AS total_revenue FROM retail.orders o JOIN retail.customers c ON o.customer_id = c.customer_id JOIN retail.cities ci ON c.city_id = ci.city_id JOIN retail.payments p ON o.order_id = p.order_id JOIN retail.payment_methods pm ON p.method_id = pm.method_id WHERE ci.city_name = 'Delhi' AND o.order_status = 'completed' AND p.payment_status = 'paid' AND o.order_date >= '2025-04-01' AND o.order_date <= '2026-03-31' GROUP BY pm.method_name ORDER BY pm.method_name ASC;

### Q17 — baseline
Question: Who are our most valuable customers?
Reason: clarification_not_handled
Expected: None
Actual: [{'customer_id': 932, 'customer_name': 'Mason Gola', 'total_revenue': '243596.05'}, {'customer_id': 725, 'customer_name': 'Tejas Tiwari', 'total_revenue': '227245.70'}, {'customer_id': 532, 'customer_name': 'Idika Bhattacharyya', 'total_revenue': '226662.65'}, {'customer_id': 1578, 'customer_name': 'Anthony Majumdar', 'total_revenue': '224760.65'}, {'customer_id': 1180, 'customer_name': 'Balveer Mannan', 'total_revenue': '218846.50'}, {'customer_id': 801, 'customer_name': 'Sanaya Prasad', 'total_revenue': '213034.80'}, {'customer_id': 1992, 'customer_name': 'Nitesh Majumdar', 'total_revenue': '206080.50'}, {'customer_id': 336, 'customer_name': 'Waida D’Alia', 'total_revenue': '201180.75'}, {'customer_id': 1899, 'customer_name': 'Viraj Bora', 'total_revenue': '196444.85'}, {'customer_id': 493, 'customer_name': 'Hemani Khosla', 'total_revenue': '194347.60'}]
SQL: SELECT c.customer_id, c.customer_name, SUM(p.amount) AS total_revenue FROM retail.customers AS c JOIN retail.orders AS o ON c.customer_id = o.customer_id JOIN retail.payments AS p ON o.order_id = p.order_id WHERE o.order_status = 'completed' AND p.payment_status = 'paid' GROUP BY c.customer_id, c.customer_name ORDER BY total_revenue DESC LIMIT 10

### Q17 — rag
Question: Who are our most valuable customers?
Reason: clarification_not_handled
Expected: None
Actual: [{'label': 'Mason Gola', 'value': '243596.05'}, {'label': 'Tejas Tiwari', 'value': '227245.70'}, {'label': 'Idika Bhattacharyya', 'value': '226662.65'}, {'label': 'Anthony Majumdar', 'value': '224760.65'}, {'label': 'Balveer Mannan', 'value': '218846.50'}, {'label': 'Sanaya Prasad', 'value': '213034.80'}, {'label': 'Nitesh Majumdar', 'value': '206080.50'}, {'label': 'Waida D’Alia', 'value': '201180.75'}, {'label': 'Viraj Bora', 'value': '196444.85'}, {'label': 'Hemani Khosla', 'value': '194347.60'}]
SQL: SELECT c.customer_name AS label, SUM(p.amount) AS value FROM retail.customers c JOIN retail.orders o ON c.customer_id = o.customer_id JOIN retail.payments p ON o.order_id = p.order_id WHERE o.order_status = 'completed' AND p.payment_status = 'paid' GROUP BY c.customer_id, c.customer_name ORDER BY value DESC, label ASC LIMIT 10

### Q17 — enhanced
Question: Who are our most valuable customers?
Reason: clarification_not_handled
Expected: None
Actual: [{'label': 'Mason Gola', 'value': '243596.05'}, {'label': 'Tejas Tiwari', 'value': '227245.70'}, {'label': 'Idika Bhattacharyya', 'value': '226662.65'}, {'label': 'Anthony Majumdar', 'value': '224760.65'}, {'label': 'Balveer Mannan', 'value': '218846.50'}]
SQL: SELECT c.customer_name AS label, SUM(p.amount) AS value FROM retail.customers c JOIN retail.orders o ON c.customer_id = o.customer_id JOIN retail.payments p ON o.order_id = p.order_id WHERE o.order_status = 'completed' AND p.payment_status = 'paid' GROUP BY c.customer_id, c.customer_name ORDER BY value DESC, label ASC LIMIT 5

## Limitations

- Synthetic dataset and small sample size.
- Latency excludes interrupted attempts and retry delays.
- Generation tokens exclude embedding usage.
- Behavioural classifications require manual review.
- Matching results does not prove universal SQL equivalence.
