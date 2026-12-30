# Finance export -> our columns

| Their column | Example | Ours | What we do |
|---|---|---|---|
| Voucher No | SV-0004 | voucher_no | nothing |
| Type | SALE, CREDIT | voucher_type | a credit is negative |
| Posted At (UTC) | 25/11/2026 18:55 | posted_day | day first; UTC to Indian time |
| Branch | BLR Koramangala | store_id | seed: finance_branch_map |
| Account No | A-2029 | customer_id | fde-match, then a person |
| Order Ref | ORD 1005 | order_id | last 4+ digits; N/A and - are empty |
| Currency | USD | (used, then INR) | seed: fx_rates, rate of that day |
| Net, GST, Gross | "1,072.25" | net_inr, gross_inr | remove commas; compare **gross** |

Asked and answered (FreshCart finance): amounts in the app include GST. Rates are finance's own.
