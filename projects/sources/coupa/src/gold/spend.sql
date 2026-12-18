CREATE VIEW spend_by_currency AS
SELECT currency, sum(total_amount) AS total_amount,
       sum(invoice_count) AS invoice_count,
       try_divide(sum(total_amount), sum(invoice_count)) AS average_invoice
FROM supplier_spend
GROUP BY currency;
