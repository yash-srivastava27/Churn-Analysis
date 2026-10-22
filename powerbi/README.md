# Power BI Dashboard - Customer Churn

> **Why there is no `.pbix` in this folder:** Power BI Desktop is a Windows application, so the `.pbix` must be built
> on your own machine. Everything needed is here - it takes about 30-40 minutes. After you build it, save the file as
> `powerbi/Churn_Dashboard.pbix` and add a screenshot as `powerbi/dashboard_screenshot.png`
> (replace the layout preview used in the main README).

![Layout preview](dashboard_layout_preview.png)

## Files
| File | Purpose |
|---|---|
| `churn_powerbi_data.csv` | One row per customer: cleaned data + `churn_probability`, `risk_segment`, `tenure_group`, `Monthly Revenue At Risk`, `MonthlyCharges Band` |
| `measures.dax` | All KPI measures (Churn Rate %, High Risk Customers, Monthly Revenue Lost ...) |
| `churn_theme.json` | Colour theme (View > Themes > Browse for themes) |

## Build steps
1. **Get data:** Home > Get data > Text/CSV > `churn_powerbi_data.csv` > Transform data (check: `tenure`, `MonthlyCharges`, `churn_probability` are numbers) > Close & Apply. Rename the table to **churn**.
2. **Theme:** View > Themes > Browse for themes > `churn_theme.json`.
3. **Measures:** Modeling > New measure - paste each measure from `measures.dax`.
4. **Sort order:** select `tenure_group` > Column tools > Sort by column - or add an index column; sort `risk_segment` Low -> Medium -> High with a helper column.
5. **KPI cards (top row):** Total Customers, Churn Rate %, Monthly Revenue Lost, High Risk Customers.
6. **Charts:**
   - Clustered column: `Contract` x `Churn Rate %`
   - Clustered column: `tenure_group` x `Churn Rate %`
   - Bar: `InternetService` x `Churn Rate %`
   - Bar: `PaymentMethod` x `Churn Rate %`
   - Donut: `Churn` x `Total Customers`
   - Column: `risk_segment` x `Total Customers`
   - Scatter: x = `tenure`, y = `MonthlyCharges`, legend = `Churn`
   - Table: customerID, Contract, tenure, MonthlyCharges, churn_probability - filtered to `risk_segment = High` and `Churn = No` (the **retention target list**)
7. **Slicers:** `Contract`, `InternetService`, `tenure_group`, `risk_segment`, `PaymentMethod`, `SeniorCitizen`.
8. **Finish:** add a title, align objects, then **File > Save as** `Churn_Dashboard.pbix`. Publish to Power BI Service if you have an account.
