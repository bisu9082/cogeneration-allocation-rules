# Decision rule for the inverse test, frozen before any new validation data were opened (2026-12-25)
Built on: Denmark coal, UK DUKES 7.1/7.3/7.4, US eGRID 2023 (development data; not reusable as confirmation).
Input: total fuel F, power P, heat H, published heat share s, at least 5 observations. Rule name is not an input.
1. Fit families A (s=H/(aF)), B (s=1-P/(bF)), C (s=H/(H+cP)) by least squares on s.
2. NONE if the smallest RMSE is above 5 percentage points.
3. NAME the best family if its RMSE is below half of the runner-up. Otherwise TIE.
4. Parameter check, only if named: implied constant within 20 % of the documented one (allowance for aggregation).
Unit of evidence: one source with one documented rule. Sub-panels are reported but do not count as independent.
Success: at least one independent new source named correctly and no wrong name in any new source. One wrong name = the rule fails and is reported as failed.
Sources are chosen by one test only: rule documented by the issuer, and F, P, H and the split all published. All sources that pass are reported, whatever the result. No observation is dropped after fitting; any data exclusion is written here first.

## Registered confirmation sources (written before their tables were opened; only search extracts of the method text were seen)
SE  Statistics Sweden EN0105 annual reports, CHP plants. Documented: energy method, C with c=1. Panel: all report years and CHP plant types that print F_el, F_heat, P, H.
SE2 Same reports, printed alternative-production shares (eta 0.40 / 0.90): C with c=2.25. Panel: all report years. Not independent of SE.
DE  AG Energiebilanzen evaluation tables section 5, CHP. Documented: Finnish method, C with c = eta_heat/eta_power of the stated references. Panel: total CHP, all years; general-supply CHP, all years.
US1 EIA Electric Power Annual, CHP useful thermal output, years up to 2003. Documented: heat at 80 % efficiency, rest to power, A with a=0.8.
US2 Same, 2004 onward. Documented: losses shared in proportion to output, C with c=1.
Fewer than 5 observations in a panel: reported as untestable. Independent sources: SE, DE, US (US1 and US2 are two rules from one issuer).

## Extraction choices (written after table layouts were seen, before any fit)
US: observation = CHP sector (electric power, commercial, industrial) x year x {natural gas, other gases}. Natural gas at a fixed 1.027 MMBtu/Mcf. Coal and petroleum excluded: printed in tons and barrels without heat content. Cells blank, zero or below 1,000 billion Btu fuel are not usable and are left out.
SE: main-activity CHP plants, CHP mode, report years 2014 to 2020: P gross and F_el from table 4A:1, H and F_heat from table 4B (flue-gas condensation excluded, as in the table). Industrial CHP prints no heat, so it cannot be used.
SE2: printed alternative-method shares with the same F, P, H.
DE: tables 5.1 and 5.3, 2003 to 2024 (2024 preliminary), net output.

## Deviation log
1. First run read US generation from a later table because the parser overwrote rows (28,271 instead of 72,882 GWh for industrial gas, 2005). It gave A for US 2004-2008. Fixed in the parser only; the decision rule was not changed. Both runs are reported.
2. The constant of family C was first taken from a grid with steps of 0.35 %. On 2026-12-26, during the author's check of the German values, it was replaced by the exact least-squares value. All analyses were run again. No verdict changed. Constants moved by at most 0.2 % in the confirmation panels, for example from 1.894 to 1.897 for Germany (all plants).

## Simulation plan for family B (written before running)
Purpose: no issuer with a documented B rule was found, so B is tested by imposing it on real F, P, H and hiding the label. Decision rule unchanged.
Base data: Denmark coal 1999-2025, UK national, UK technology x fuel, UK sectors, US eGRID plants, Germany (two panels), Sweden, US 1997-2008.
Imposed rules, at the level of the observation: A a = 0.80, 0.90, 1.25, 2.00; B b = 0.35, 0.40, 0.45, 0.50, 0.55; C c = 1, 1.5, 2, 3, 5. Shares are clipped to 0..1, as an agency would do. A base-rule pair is used only if at least 80 % of its shares lie strictly inside 0.02..0.98.
Noise: independent relative errors on F, P, H and s with sd 0, 0.5, 1, 2 %. Sample sizes 5, 10, 20 (consecutive years for series, random draws otherwise). 300 draws per cell, seed 20261225.
Primary cell: noise 1 %, n = 10 (all years where fewer exist, minimum 5). Averages give each base panel equal weight.
Pass for B: wrong names at most 5 % and right names at least 50 % in the primary cell. Wrong names above 10 %: the paper claims only A and C. In between: B claimed with a stated error rate.
Secondary: (i) the rule applied to eGRID plants, then summed to states; (ii) b drawn per plant with sd 5 %; (iii) Dubai and Abu Dhabi totals with each family imposed at its own best-fit constant, to see whether 5 to 6 years could ever decide.
