# Tableau dashboard specification

Goal: one dashboard that tracks customer churn by tenure, contract type, services and payment method, and shows the monthly revenue behind it.

Data source: `tableau/data/telco_churn_scored.csv`. Calculated fields and parameters are defined in `calculated_fields.md`. Create them before building the sheets. A working interactive version of the same views is in `dashboard/telco_churn_dashboard.html`.

## Colours and formatting

The dashboard uses a dark console theme that matches `dashboard/telco_churn_dashboard.html`.

| Use | Colour |
|---|---|
| Dashboard background | `#0D0D0D` |
| Sheet background (chart panels) | `#1A1A19` |
| Filter sidebar background | `#121211` |
| Primary text | `#F0EFEC` |
| Secondary text, axis labels | `#C3C2B7` |
| Gridlines | `#2C2C2A`, solid, thin |
| Segments above the selection average | Blue `#3987E5` |
| Segments at or below the average | Grey `#4A4945` |
| Average line | `#C3C2B7` at 55% opacity, solid, thin |
| Risk tiers (one-hue ramp) | Low `#1C5CAB`, Medium `#3987E5`, High `#86B6EF` |
| Revenue meter | Fill `#3987E5` on track `#184F95` |

Use one sans-serif font throughout (Tableau Book or Segoe UI), no italics. Format churn rate as `0.0%` and money as `$#,##0.0,K`. Remove sheet borders, row and column dividers, and zebra banding. Use solid gridlines only, never dashed lines. Do not put borders or coloured edges on the headline figures: separate them with whitespace and a thin vertical divider.

## Sheets

| Sheet | Columns | Rows | Marks | Notes |
|---|---|---|---|---|
| Figure Churn Rate | none | none | Text: `Churn Rate`, `Churned Customers`, `Customers` | Lead figure. `Churn Rate` at 44 pt semibold, then "Churn rate", then "<Churned Customers> of <Customers> customers left in the last month" in secondary text. |
| Figure MRR | none | none | Text: `Total MRR` | 26 pt semibold, label "Monthly recurring revenue". |
| Figure Revenue Lost | none | none | Text: `Revenue at Risk (Churned MRR)`, `Revenue at Risk %` | 26 pt semibold, label "Revenue lost to churn", then "<Revenue at Risk %> of monthly recurring revenue". Place the Revenue Meter sheet below it. |
| Revenue Meter | `Revenue at Risk %` (fixed axis 0 to 1) | none | Bar, size thin, colour `#3987E5`, with a reference band 0 to 1 in `#184F95` | Hide headers and gridlines. |
| Figure Revenue at Risk | none | none | Text: `Active High-Risk MRR`, `Active High-Risk Customers` | 26 pt semibold, label "Revenue at risk", then "<Active High-Risk Customers> active customers in the High risk tier". |
| Churn by Contract | `Churn Rate` | `contract` | Horizontal bar, colour `Above Average` | Natural order (Month-to-month, One year, Two year). Label at the bar end. Average line: Analytics pane > Reference Line > Per Pane on `Selection Churn Rate`, line only, solid. Tooltip: customers, churned customers, revenue lost. |
| Churn by Tenure | `Tenure Band` | `Churn Rate` | Bar, colour `Above Average` | Natural order. Same label, average line and tooltip. |
| Churn by Payment Method | `Churn Rate` | `payment_method` | Horizontal bar, colour `Above Average` | Sort descending by churn rate. Same label, average line and tooltip. |
| Churn by Internet Service | `Churn Rate` | `internet_service` | Horizontal bar, colour `Above Average` | Sort descending. Same label, average line and tooltip. |
| Churn by Add-on Count | `Add-on Services Count` | `Churn Rate` | Bar, colour `Above Average` | Natural order 0 to 6. Same label, average line and tooltip. |
| Risk Tiers | `Risk Tier (Live)` sorted by `Risk Tier Sort` (Low, Medium, High) | `Churn Rate` | Bar, colour by risk tier with the one-hue ramp | Label with `Churn Rate`. Shows churn rising from Low to High. |

Set every bar to a fixed width so bars stay slim (Size slider at about one third) and keep at least one bar width of space between bars.

## Filters

Add these as dashboard filters applied to all worksheets that use the data source (right-click filter > Apply to Worksheets > All Using This Data Source).

| Filter | Type | Default |
|---|---|---|
| contract | Single value list or multiple values (dropdown) | All |
| internet_service | Multiple values (dropdown) | All |
| payment_method | Multiple values (dropdown) | All |
| Tenure Band | Multiple values (dropdown) | All |
| Senior Citizen Label | Multiple values (dropdown) | All |
| Risk Tier (Live) | Multiple values (dropdown) | All |
| High Risk Threshold, Medium Risk Threshold | Parameter controls (slider) | 0.65 and 0.35 |

Also enable "Use as Filter" on the Churn by Contract, Churn by Payment Method and Risk Tiers sheets so a click on a bar filters the rest of the dashboard.

## Dashboard layout

Size: Fixed 1440 x 1500 for a desktop view.

```
+----------------+----------------------------------------------------------+
| Customer Churn | Who is leaving, and what it costs                        |
| (title, text)  +--------------+-------------+-------------+-------------+
|                | Churn Rate   | MRR         | Revenue     | Revenue     |
| Filters:       | (lead)       |             | Lost        | at Risk     |
|  Contract      +--------------+-------------+-------------+-------------+
|  Internet      | Churn by Contract          | Churn by Tenure           |
|  Payment       +----------------------------+---------------------------+
|  Tenure        | Churn by Payment Method    | Churn by Internet Service |
|  Customer type +----------------------------+---------------------------+
|  Risk tier     | Churn by Add-on Count      | Risk Tiers                |
+----------------+----------------------------+---------------------------+
```

## Build steps

1. Open Tableau and connect to Text file, then choose `tableau/data/telco_churn_scored.csv`.
2. On the Data Source page confirm that `customer_id`, `contract`, `internet_service`, `payment_method`, `tenure_band` and `risk_tier` are strings, `churn_flag`, `senior_citizen` and `addon_services` are numbers, and `monthly_charges` and `churn_probability` are decimals. Set `addon_services` and `senior_citizen` to Dimension if you plan to use them on axes.
3. Create the two parameters and every calculated field in `calculated_fields.md`. Check `Churn Rate` on a blank sheet: with no filters it must show 26.5%. Check `Revenue at Risk (Churned MRR)`: it must show $139,130.85, and `Revenue at Risk %` 30.5%.
4. Build each sheet in the table above. For every churn rate bar chart: put `Above Average` on Colour with the two colours from the table, add the label at the bar end, and add a reference line (Analytics pane > Reference Line > Per Pane, Value `Selection Churn Rate`, line only, solid, `#C3C2B7` at 55% opacity, label "Average <Value>").
5. Edit each tooltip to read: dimension value, then `Churn Rate`, `Customers`, `Churned Customers`, `Revenue at Risk (Churned MRR)`.
6. Build the headline figure sheets: drag the measures to Text on the Marks card, hide headers and borders, set the sheet background to the dashboard background, and format the numbers.
7. Create the dashboard: New Dashboard, set the size and the background colour, drag in a vertical container on the left for the title and filters (background `#121211`), a horizontal container for the four headline figures with a thin vertical divider between them, and vertical and horizontal containers for the chart grid as drawn above. Give chart panels the `#1A1A19` background with 16 px inner padding and 18 px outer spacing. Set all objects to Fit > Entire View.
8. Add filters: on one worksheet, drag each filter field to the Filters shelf, show the filter, and set Apply to Worksheets > All Using This Data Source. On the dashboard show each filter as Single Value (list) with "All" included, and place them in the left sidebar.
9. Show the parameter controls for the two risk thresholds.
10. Test: select Month-to-month in the contract filter. The Churn Rate figure should show 42.7% on 3,875 customers and every average line should move to 42.7%. Select Electronic check: 45.3% on 2,365 customers. Reset the filters.
11. Publish with File > Save to Tableau Public (or save as a packaged workbook, `.twbx`), and add the link to the project README.

## Validation values

| Selection | Customers | Churn rate |
|---|---|---|
| All customers | 7,043 | 26.5% |
| Month-to-month | 3,875 | 42.7% |
| One year | 1,473 | 11.3% |
| Two year | 1,695 | 2.8% |
| Fiber optic | 3,096 | 41.9% |
| Electronic check | 2,365 | 45.3% |
| High risk tier | 2,082 | 59.4% |
