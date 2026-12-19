# Power BI Desktop implementation guide

**Build this after extracting the updated ZIP.** The dataset, 20 DAX measures and theme are ready. An actual .pbix is intentionally not included; use Windows Power BI Desktop. The supplied rendered PNGs are Python analytical outputs and not screenshots of a finished Power BI report.

## Step 1 - Import
1. Open Power BI Desktop > Blank report.
2. Home > Get data > Text/CSV. Browse to this folder and select `churn_powerbi_data.csv` (7,043 rows, 33 columns).
3. Click Transform Data. Confirm first row became headers. Rename query to **churn** (exact case used in measures).
4. Set customer_id, gender, contract, all services, payment_method, churn, tenure_group, monthly_charge_band, value_segment, retention_priority to Text.
5. Set senior_citizen, tenure, churn_flag, tenure_sort, addon_count, has_protection_service, autopay, charge_band_sort to Whole number.
6. Set monthly_charges, total_charges, avg_monthly_spend, charges_per_addon_proxy to Fixed decimal number (or Decimal number).
7. Close & Apply. In Data view confirm 7,043 rows. No joins are needed: this is one customer snapshot table.

## Step 2 - Theme and sorting
1. View > Themes > Browse for themes; select churn_theme.json.
2. In Report/Data view select tenure_group, Column tools > Sort by column > tenure_sort.
3. Repeat monthly_charge_band > charge_band_sort.
4. For customer IDs and text attributes, use Don't summarize. Hide helper sort columns if desired; do not delete them.

## Step 3 - Measures
Open measures.dax. Use Modeling > New measure. Copy **one named measure at a time** (including its name and expression; skip comment lines). Create in listed order. Format Churn Rate, Retained Customer Share, Churn Revenue Share, Overall Churn Benchmark, Churn Rate Difference, Churn Contribution and High Priority Share of Active as percentage (2 decimals). Difference is a decimal difference: 0.10 displays as 10 percentage points. Format counts as whole numbers with thousands separators; billing and ARPU as decimal 2. Do not add a specific currency symbol unless you have verified the source currency. For Dynamic Title use text.

Check all KPI cards with no filters against reports/kpis.json:
- Total Customers 7,043
- Churned Customers 1,869
- Retained Customers 5,174
- Churn Rate 26.54%
- Retained Customer Share 73.46%
- Total Monthly Charges 456,116.60
- Active Monthly Charges 316,985.75
- Churned Monthly Charges 139,130.85
- Churn Revenue Share 30.50%
- Active Customer ARPU 61.27
- High Priority Customers 970
- Priority Monthly Charges 47,785.05
- High Priority High Value Customers 51

These represent snapshot subscription charge proxies, not audited revenue, losses or future predictions.

## Step 4 - Page 1 Executive Overview
Rename page Executive Overview. Format canvas 16:9, white/light background and consistent spacing. Insert title and subtitle "IBM sample | customer snapshot".
- Top row cards: Total Customers, Churn Rate, Retained Customers, Churned Monthly Charges.
- Left: donut chart, Legend = churn, Values = Total Customers. Blue for No, orange for Yes; use explicit color mapping.
- Right: clustered bar chart, Y-axis = contract, X-axis = Churn Rate. Add Overall Churn Benchmark in tooltips; data labels percentage. Sort descending.
- Bottom: clustered column, X-axis = tenure_group, Y-axis = Churn Rate; sort tenure by helper.
- Slicers: contract, internet_service, tenure_group, gender. Do not add a churn status slicer to overview rate charts: filtering by outcome trivially changes denominator.
Checkpoint: clear all filters; compare KPI values. Select Month-to-month and verify churn rate 42.71%; clear filters.

## Step 5 - Page 2 Churn Drivers
Add a new page, rename Churn Drivers. Keep a consistent header and theme.
- Bar chart: internet_service on Y-axis; Churn Rate on X-axis; Customers and Churned Customers in tooltips.
- Bar chart: payment_method vs Churn Rate; sort descending.
- Bar chart: tech_support vs Churn Rate; include "No internet service" separately.
- Bar chart: online_security vs Churn Rate.
- Matrix: Rows contract, Columns tenure_group, Values Churn Rate. Conditional formatting > Background color gradient (low light blue / high orange); add counts in separate values or tooltips to show denominators.
- Scatter: X tenure, Y monthly_charges, Legend churn, Details customer_id (or field "Values" depending on Desktop version); use Don't summarize. If the plot is crowded, use monthly_charge_band vs churn rate as an accessible bar chart instead.
- Slicers: gender, payment_method, senior_citizen, contract, internet_service.
Checkpoint: select electronic check; compare 45.29% with reports/by_payment_method.csv. Confirm visuals respond to filters.

## Step 6 - Page 3 Revenue and Retention
Add new page Revenue and Retention, with subtitle "Billing proxies and rule-based outreach".
- Cards: Active Monthly Charges, Churned Monthly Charges, Active Customer ARPU, High Priority Customers.
- Bar chart: contract vs Churned Monthly Charges. Title "Monthly charges associated with churn".
- Column chart: value_segment vs Churn Rate; include Total Customers and Total Monthly Charges in tooltips.
- Donut: retention_priority vs Total Customers; apply visual-level filter churn = No so only active Standard / High Priority appear.
- Table: customer_id, contract, tenure, monthly_charges, value_segment, retention_priority. Apply visual-level retention_priority = High Priority. Sort monthly_charges descending and ensure fields are Don't summarize.
- Slicers: contract, value_segment, internet_service, tenure_group.
Checkpoint: no page filters; 970 high-priority customers, 51 high-priority high-value customers; all listed customers are active, monthly contracts and tenure <=12 months. The measure is a rule, not a prediction.

## Step 7 - Interactivity
- Add Page navigator (Insert > Buttons > Navigator > Page navigator) or three page buttons.
- Optional extra hidden drillthrough page Customer Details. Drag customer_id into Drillthrough filters, add customer information table/cards. Test by right-clicking a customer in the retention table > Drillthrough.
- Reset filters: clear slicers; View > Bookmarks > Add; name Reset filters. Enable Data for this bookmark. Insert button and set Action type Bookmark and the reset bookmark. Repeat per page if required.
- Tooltips: add Total Customers and Churned Customers to segment chart tooltip wells. Optional separate tooltip report page with small KPI cards.
- Dynamic title: visual title formatting > fx > Field value > Dynamic Title.
- Format > Edit interactions: verify selections filter/highlight other visuals as intended. Do not use an outcome slicer on core churn-rate charts.
- If you sync slicers across pages, test the cross-page filtering and reset buttons.

## Step 8 - Save and verify
1. File > Save as > powerbi/Churn_Dashboard.pbix. The ZIP does not contain a fake PBIX.
2. Capture screenshots only after the completed report exists. Place them under images/dashboard/ and update README.
3. Check all KPIs against the saved Python JSON and SQL results q01, q10, q12 and q14. No trend chart: dataset lacks historical dates.
4. On another PC, if refresh fails because local CSV path changed, Power Query > Data source settings > Change Source, point to the extracted CSV.
5. If publishing, review dataset license, access and privacy; no live Power BI Service deployment implemented.

Useful official docs:
- https://learn.microsoft.com/en-us/power-query/connectors/text-csv
- https://learn.microsoft.com/en-us/power-bi/create-reports/desktop-sort-by-column
- https://learn.microsoft.com/en-us/power-bi/create-reports/desktop-drillthrough
- https://learn.microsoft.com/en-us/power-bi/create-reports/desktop-bookmarks
