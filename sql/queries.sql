-- QUERY 1: TOP 5 FUNDS BY AUM
SELECT
    f.scheme_name,
    f.fund_house,
    p.aum_crore
FROM fact_performance p
JOIN dim_fund f ON p.amfi_code = f.amfi_code
ORDER BY p.aum_crore DESC
LIMIT 5;


-- QUERY 2: AVERAGE NAV PER MONTH
SELECT
    d.year,
    d.month,
    d.month_name,
    ROUND(AVG(n.nav), 4) AS average_nav
FROM fact_nav n
JOIN dim_date d ON n.date_key = d.date_key
GROUP BY d.year, d.month, d.month_name
ORDER BY d.year, d.month;


-- QUERY 3: MONTHLY SIP INFLOWS AND YOY GROWTH
SELECT
    month,
    sip_inflow_crore,
    active_sip_accounts_crore,
    yoy_growth_pct
FROM stg_monthly_sip_inflows
ORDER BY month;


-- QUERY 4: INVESTOR TRANSACTIONS BY STATE
SELECT
    state,
    COUNT(*) AS total_transactions,
    ROUND(SUM(amount_inr), 2) AS total_transaction_amount
FROM fact_transactions
GROUP BY state
ORDER BY total_transactions DESC;


-- QUERY 5: FUNDS WITH EXPENSE RATIO BELOW 1%
SELECT
    scheme_name,
    fund_house,
    category,
    expense_ratio_pct
FROM dim_fund
WHERE expense_ratio_pct < 1.0
ORDER BY expense_ratio_pct ASC;


-- QUERY 6: TOP 10 FUNDS BY 3-YEAR RETURNS
SELECT
    f.scheme_name,
    f.fund_house,
    p.return_3yr_pct,
    p.benchmark_3yr_pct,
    p.alpha
FROM fact_performance p
JOIN dim_fund f ON p.amfi_code = f.amfi_code
ORDER BY p.return_3yr_pct DESC
LIMIT 10;


-- QUERY 7: TRANSACTION COUNT BY TRANSACTION TYPE
SELECT
    transaction_type,
    COUNT(*) AS transaction_count,
    ROUND(SUM(amount_inr), 2) AS total_amount
FROM fact_transactions
GROUP BY transaction_type
ORDER BY transaction_count DESC;


-- QUERY 8: INVESTOR KYC STATUS BREAKDOWN
SELECT
    kyc_status,
    COUNT(DISTINCT investor_id) AS investor_count,
    COUNT(*) AS transaction_count
FROM fact_transactions
GROUP BY kyc_status
ORDER BY investor_count DESC;


-- QUERY 9: TOP 10 PORTFOLIO HOLDINGS BY MARKET VALUE
SELECT
    stock_name,
    stock_symbol,
    sector,
    ROUND(SUM(market_value_cr), 2) AS total_market_value_cr,
    ROUND(AVG(weight_pct), 2) AS average_weight_pct
FROM stg_portfolio_holdings
GROUP BY stock_symbol, stock_name, sector
ORDER BY total_market_value_cr DESC
LIMIT 10;


-- QUERY 10: MONTHLY BENCHMARK INDEX RETURNS
WITH monthly_prices AS (
    SELECT
        index_name,
        strftime('%Y-%m', date) AS year_month,
        MAX(date) AS month_end_date,
        close_value
    FROM stg_benchmark_indices
    GROUP BY index_name, strftime('%Y-%m', date)
),
monthly_returns AS (
    SELECT
        index_name,
        year_month,
        close_value,
        LAG(close_value) OVER (
            PARTITION BY index_name
            ORDER BY year_month
        ) AS previous_month_close
    FROM monthly_prices
)
SELECT
    index_name,
    year_month,
    close_value,
    ROUND(
        (close_value - previous_month_close) * 100.0
        / NULLIF(previous_month_close, 0),
        2
    ) AS monthly_return_pct
FROM monthly_returns
ORDER BY index_name, year_month;
