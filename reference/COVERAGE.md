# Reference pack coverage

Pack premium-audit-reference-pack 2026.11.2: 3335 rows in 40 tables. Validation problems: 0. Lookups with no row: 0.

## Rows by how they are verified

Every row carries `verified`. public_fact: a public bureau page, filing or statute states the value. needs_licensed_confirmation: not yet confirmed against a licensed source, which includes figures set near published levels. design_decision: a value the project sets itself.

| Table | Rows | public_fact | needs_licensed_confirmation | design_decision |
| --- | --- | --- | --- | --- |
| audit_clock | 5 | 0 | 5 | 0 |
| audit_requirements | 2 | 2 | 0 | 0 |
| audit_type_rules | 3 | 0 | 3 | 0 |
| cancellation_rules | 8 | 0 | 8 | 0 |
| carrier_rating_values | 250 | 0 | 0 | 250 |
| class_codes | 73 | 37 | 36 | 0 |
| classification_correction | 9 | 0 | 9 | 0 |
| classification_rules | 2 | 0 | 2 | 0 |
| code_crosswalk | 9 | 6 | 3 | 0 |
| construction_wage_credit | 5 | 0 | 5 | 0 |
| date_rules | 2 | 0 | 0 | 2 |
| deductible_ler | 1638 | 0 | 1638 | 0 |
| expense_allowance | 14 | 0 | 14 | 0 |
| expense_constant_rules | 6 | 0 | 6 | 0 |
| gl_basis_definitions | 7 | 7 | 0 | 0 |
| gl_carrier_rules | 16 | 0 | 16 | 0 |
| gl_classes | 10 | 7 | 3 | 0 |
| gl_loss_costs | 10 | 0 | 10 | 0 |
| gl_sales_items | 6 | 0 | 6 | 0 |
| jurisdictions | 51 | 44 | 7 | 0 |
| loss_costs | 154 | 0 | 154 | 0 |
| noncompliance | 10 | 0 | 10 | 0 |
| ny_payroll_limitation | 3 | 0 | 3 | 0 |
| officer_limits | 90 | 1 | 89 | 0 |
| overtime_rules | 6 | 0 | 6 | 0 |
| payroll_rules | 201 | 150 | 51 | 0 |
| premium_algorithm | 207 | 117 | 90 | 0 |
| premium_credits | 3 | 0 | 3 | 0 |
| premium_discount | 376 | 0 | 0 | 376 |
| retro_tax_multipliers | 6 | 0 | 6 | 0 |
| rule_parameters | 8 | 0 | 2 | 6 |
| state_misc_values | 114 | 2 | 112 | 0 |
| statistical_codes | 14 | 14 | 0 | 0 |
| statistical_reporting | 5 | 0 | 5 | 0 |
| subcontractor_minimums | 3 | 3 | 0 | 0 |
| telecommuter_rules | 3 | 0 | 3 | 0 |
| uslh_percentages | 6 | 0 | 6 | 0 |

## Release 2 tables and the states they cover

The first group is new in release 2. The second group is extended. A table with no rows yet has its structure in place and waits for values that the specification does not state.

| Table | Rows | States |
| --- | --- | --- |
| overtime_rules | 6 | ALL, DE, PA |
| expense_allowance | 14 | ALL, CA, DE, IN, MA, MI, MN, MS, NC, NJ, NY, PA, TX, WI |
| el_increased_limits | 0 | no rows yet |
| waiver_of_subrogation | 0 | no rows yet |
| ny_payroll_limitation | 3 | NY |
| construction_wage_credit | 5 | NJ, PA |
| premium_credits | 3 | FL, PA |
| audit_clock | 5 | CA, GA, LA, NH, NY |
| audit_type_rules | 3 | CA, FL, NY |
| telecommuter_rules | 3 | ALL, WI |
| gl_sales_items | 6 | ALL |
| classification_rules | 2 | ALL, NC |
| classification_correction | 9 | ALL, CA, FL |
| cancellation_rules | 8 | AK, ALL, CA, NC |
| uslh_percentages | 6 | AL, CO, CT, MI, NC, NJ |
| expense_constant_rules | 6 | ALL |
| statistical_reporting | 5 | ALL, PA |
| gl_class_versions | 0 | no rows yet |
| payroll_rules | 201 | 48 states |
| state_misc_values | 114 | 17 states |
| officer_limits | 90 | 23 states |
| noncompliance | 10 | ALL, CA, FL, MA, MO, MT, NC, NH, NV, SC |

## Lookups by case

### W1 c01-summit-roofing

WC, policy effective 2025-03-01, Peachstate Mutual Insurance Company

| Lookup | Present | Value |
| --- | --- | --- |
| GA jurisdiction | yes | NCCI, loss_cost, cycle 03-01 |
| GA 5551 class | yes | Roofing—All Kinds & Drivers |
| GA 5551 carrier rate | yes | 16.33 |
| GA 8810 class | yes | Clerical Office Employees NOC |
| GA 8810 carrier rate | yes | 0.14 |
| GA 8742 class | yes | Salespersons, Collectors or Messengers—Outside |
| GA 8742 carrier rate | yes | 0.36 |
| GA expense constant | yes | 160 |
| GA premium discount type A | yes | 4 bands |
| GA premium algorithm | yes | 9 steps |
| GA officer limits | yes | 3 rows |
| GA overtime rule | yes | true |
| GA noncompliance charge | yes | multiple_of_premium 2 |
| GA terrorism advisory loss cost | yes | 0.005 |
| Rule 2-H minimums | yes | 3 types |

### W2 c02-restaurant-group

WC, policy effective 2025-04-01, Peachstate Mutual Insurance Company

| Lookup | Present | Value |
| --- | --- | --- |
| TN jurisdiction | yes | NCCI, loss_cost, cycle 03-01 |
| TN 9082 class | yes | Restaurant NOC |
| TN 9082 carrier rate | yes | 1.06 |
| TN 9083 class | yes | Restaurant: Fast Food |
| TN 9083 carrier rate | yes | 0.85 |
| TN 8810 class | yes | Clerical Office Employees NOC |
| TN 8810 carrier rate | yes | 0.11 |
| TN expense constant | yes | 160 |
| TN premium discount type A | yes | 4 bands |
| TN premium algorithm | yes | 9 steps |
| TN officer limits | yes | 3 rows |
| TN overtime rule | yes | true |
| TN noncompliance charge | yes | multiple_of_premium 2 |
| TN terrorism advisory loss cost | yes | 0.005 |
| Rule 2-H minimums | yes | 3 types |

### W3 c03-restaurant-pennsylvania

WC, policy effective 2025-04-01, Allegheny Atlantic Insurance Company

| Lookup | Present | Value |
| --- | --- | --- |
| PA jurisdiction | yes | PCRB-PA, loss_cost, cycle 04-01 |
| PA 0899 class | yes | Restaurant |
| PA 0899 carrier rate | yes | 1.86 |
| PA 0897 class | yes | Fast Food Restaurant |
| PA 0897 carrier rate | yes | 1.57 |
| PA 0953 class | yes | Clerical Office Employees |
| PA 0953 carrier rate | yes | 0.21 |
| PA expense constant | yes | 160 |
| PA premium discount type A | yes | 4 bands |
| PA premium algorithm | yes | 9 steps |
| PA officer limits | yes | 1 rows |
| PA overtime rule | yes | false |
| PA noncompliance charge | yes | multiple_of_premium 2 |
| Rule 2-H minimums | yes | 3 types |

### W4 c04-electrical-california

WC, policy effective 2025-09-01, Pacific Crest Indemnity Company

| Lookup | Present | Value |
| --- | --- | --- |
| CA jurisdiction | yes | WCIRB-CA, pure_premium, cycle 09-01 |
| CA 5140 class | yes | Electrical Wiring — within buildings — including installation or repair of electrical fixtures — including shop, yard or storage operations — employees whose regular hourly wage equals or exceeds $36.00 per hour |
| CA 5140 carrier rate | yes | 5.03 |
| CA 5190 class | yes | Electrical Wiring — within buildings — including installation or repair of electrical fixtures — including shop, yard or storage operations — employees whose regular hourly wage does not equal or exceed $36.00 per hour |
| CA 5190 carrier rate | yes | 10.21 |
| CA 5195 class | yes | Communications Cabling |
| CA 5195 carrier rate | yes | 4.29 |
| CA 8810 class | yes | Clerical Office Employees |
| CA 8810 carrier rate | yes | 0.44 |
| CA 8742 class | yes | Salespersons — Outside |
| CA 8742 carrier rate | yes | 0.89 |
| CA expense constant | yes | 0 |
| CA premium discount type A | yes | 4 bands |
| CA premium algorithm | yes | 9 steps |
| CA officer limits | yes | 1 rows |
| CA overtime rule | yes | true |
| CA noncompliance charge | yes | audit_cost |
| Rule 2-H minimums | yes | 3 types |

### W5 c05-general-contractor-ny-gl

GL, policy effective 2025-06-01, Allegheny Atlantic Insurance Company

| Lookup | Present | Value |
| --- | --- | --- |
| NY jurisdiction | yes | NYCIRB-NY, loss_cost, cycle 10-01 |
| NY 91580 GL class | yes | payroll |
| NY 91580 GL loss cost | yes | 5.600 |
| NY 91342 GL class | yes | payroll |
| NY 91342 GL loss cost | yes | 15.200 |
| NY 91585 GL class | yes | total_cost |
| NY 91585 GL loss cost | yes | 1.440 |
| NY 92338 GL class | yes | payroll |
| NY 92338 GL loss cost | yes | 17.600 |
| NY 98305 GL class | yes | payroll |
| NY 98305 GL loss cost | yes | 9.920 |
| NY GL multiplier | yes | 1.450 |
| GL carrier rules | yes | 4 rules |

### W6 c06-trucking-multistate

WC, policy effective 2025-03-01, Peachstate Mutual Insurance Company

| Lookup | Present | Value |
| --- | --- | --- |
| AL jurisdiction | yes | NCCI, loss_cost, cycle 03-01 |
| AL 7228 class | yes | Trucking: Local Hauling Only—All Employees & Drivers |
| AL 7228 carrier rate | yes | 5.02 |
| AL 7229 class | yes | Trucking: Long Distance Hauling—All Employees & Drivers |
| AL 7229 carrier rate | yes | 6.35 |
| AL 8810 class | yes | Clerical Office Employees NOC |
| AL 8810 carrier rate | yes | 0.17 |
| AL expense constant | yes | 160 |
| AL premium discount type A | yes | 4 bands |
| AL premium algorithm | yes | 9 steps |
| AL officer limits | yes | 3 rows |
| AL overtime rule | yes | true |
| AL noncompliance charge | yes | multiple_of_premium 2 |
| AL terrorism advisory loss cost | yes | 0.005 |
| MS jurisdiction | yes | NCCI, loss_cost, cycle 03-01 |
| MS 7228 class | yes | Trucking: Local Hauling Only—All Employees & Drivers |
| MS 7228 carrier rate | yes | 4.65 |
| MS 7229 class | yes | Trucking: Long Distance Hauling—All Employees & Drivers |
| MS 7229 carrier rate | yes | 5.89 |
| MS expense constant | yes | 160 |
| MS premium discount type A | yes | 4 bands |
| MS premium algorithm | yes | 9 steps |
| MS officer limits | yes | 3 rows |
| MS overtime rule | yes | true |
| MS noncompliance charge | yes | multiple_of_premium 2 |
| MS terrorism advisory loss cost | yes | 0.005 |
| TN jurisdiction | yes | NCCI, loss_cost, cycle 03-01 |
| TN 7229 class | yes | Trucking: Long Distance Hauling—All Employees & Drivers |
| TN 7229 carrier rate | yes | 4.04 |
| TN expense constant | yes | 160 |
| TN premium discount type A | yes | 4 bands |
| TN premium algorithm | yes | 9 steps |
| TN officer limits | yes | 3 rows |
| TN overtime rule | yes | true |
| TN noncompliance charge | yes | multiple_of_premium 2 |
| TN terrorism advisory loss cost | yes | 0.005 |
| Rule 2-H minimums | yes | 3 types |

### W7 c07-retailer-mail-audit

GL, policy effective 2025-02-01, Prairie Shield Casualty Company

| Lookup | Present | Value |
| --- | --- | --- |
| MO jurisdiction | yes | NCCI, loss_cost, cycle 01-01 |
| MO 10100 GL class | yes | gross_sales |
| MO 10100 GL loss cost | yes | 1.200 |
| MO GL multiplier | yes | 1.450 |
| GL carrier rules | yes | 4 rules |

### W8 c08-cancelled-no-response

WC, policy effective 2025-01-01, Pacific Crest Indemnity Company

| Lookup | Present | Value |
| --- | --- | --- |
| AZ jurisdiction | yes | NCCI, loss_cost, cycle 01-01 |
| AZ 8017 class | yes | Store: Retail NOC |
| AZ 8017 carrier rate | yes | 1.22 |
| AZ 8810 class | yes | Clerical Office Employees NOC |
| AZ 8810 carrier rate | yes | 0.14 |
| AZ expense constant | yes | 160 |
| AZ premium discount type A | yes | 4 bands |
| AZ premium algorithm | yes | 9 steps |
| AZ officer limits | yes | 3 rows |
| AZ overtime rule | yes | true |
| AZ noncompliance charge | yes | multiple_of_premium 2 |
| AZ terrorism advisory loss cost | yes | 0.005 |
| Rule 2-H minimums | yes | 3 types |

### W9 c09-office-services

WC, policy effective 2025-04-01, Peachstate Mutual Insurance Company

| Lookup | Present | Value |
| --- | --- | --- |
| VA jurisdiction | yes | NCCI, loss_cost, cycle 04-01 |
| VA 8810 class | yes | Clerical Office Employees NOC |
| VA 8810 carrier rate | yes | 0.12 |
| VA 8742 class | yes | Salespersons, Collectors or Messengers—Outside |
| VA 8742 carrier rate | yes | 0.29 |
| VA 8803 class | yes | Auditors, Accountants or Factory Cost or Office Systems Consultants—Traveling |
| VA 8803 carrier rate | yes | 0.06 |
| VA expense constant | yes | 160 |
| VA premium discount type A | yes | 4 bands |
| VA premium algorithm | yes | 9 steps |
| VA officer limits | yes | 3 rows |
| VA overtime rule | yes | true |
| VA noncompliance charge | yes | multiple_of_premium 2 |
| VA terrorism advisory loss cost | yes | 0.005 |
| Rule 2-H minimums | yes | 3 types |

### W10 c10-manufacturer-staffing-il

WC, policy effective 2025-01-01, Prairie Shield Casualty Company

| Lookup | Present | Value |
| --- | --- | --- |
| IL jurisdiction | yes | NCCI, loss_cost, cycle 01-01 |
| IL 3632 class | yes | Machine Shop NOC |
| IL 3632 carrier rate | yes | 3.43 |
| IL 8810 class | yes | Clerical Office Employees NOC |
| IL 8810 carrier rate | yes | 0.22 |
| IL 8742 class | yes | Salespersons, Collectors or Messengers—Outside |
| IL 8742 carrier rate | yes | 0.54 |
| IL expense constant | yes | 160 |
| IL premium discount type A | yes | 4 bands |
| IL premium algorithm | yes | 9 steps |
| IL officer limits | yes | 3 rows |
| IL overtime rule | yes | true |
| IL noncompliance charge | yes | multiple_of_premium 2 |
| IL terrorism advisory loss cost | yes | 0.005 |
| Rule 2-H minimums | yes | 3 types |

### W11 c11-dock-repair-nj

WC, policy effective 2025-01-01, Allegheny Atlantic Insurance Company

| Lookup | Present | Value |
| --- | --- | --- |
| NJ jurisdiction | yes | CRIB-NJ, rate, cycle 01-01 |
| NJ 6005 class | yes | Jetty or Breakwater Construction—All Operations to Completion & Drivers |
| NJ 6005 carrier rate | yes | 9.90 |
| NJ 5403 class | yes | Carpentry NOC |
| NJ 5403 carrier rate | yes | 8.80 |
| NJ 8810 class | yes | Clerical Office Employees NOC |
| NJ 8810 carrier rate | yes | 0.22 |
| NJ expense constant | yes | 160 |
| NJ premium discount type A | yes | 4 bands |
| NJ premium algorithm | yes | 9 steps |
| NJ officer limits | yes | 1 rows |
| NJ overtime rule | yes | true |
| NJ noncompliance charge | yes | multiple_of_premium 2 |
| Rule 2-H minimums | yes | 3 types |

### W12 c12-framing-florida

WC, policy effective 2025-01-01, Peachstate Mutual Insurance Company

| Lookup | Present | Value |
| --- | --- | --- |
| FL jurisdiction | yes | NCCI, rate, cycle 01-01 |
| FL 5645 class | yes | Carpentry—Detached One- or Two-Family Dwellings |
| FL 5645 carrier rate | yes | 8.70 |
| FL 8810 class | yes | Clerical Office Employees NOC |
| FL 8810 carrier rate | yes | 0.15 |
| FL expense constant | yes | 160 |
| FL premium discount type A | yes | 4 bands |
| FL premium algorithm | yes | 9 steps |
| FL officer limits | yes | 3 rows |
| FL overtime rule | yes | true |
| FL noncompliance charge | yes | multiple_of_premium 3 |
| FL terrorism advisory loss cost | yes | 0.005 |
| Rule 2-H minimums | yes | 3 types |

### W13 c13-holding-company-wi

WC, policy effective 2024-10-01, Prairie Shield Casualty Company

| Lookup | Present | Value |
| --- | --- | --- |
| WI jurisdiction | yes | WCRB-WI, rate, cycle 10-01 |
| WI 3632 class | yes | Machine Shop NOC |
| WI 3632 carrier rate | yes | 2.58 |
| WI 8810 class | yes | Clerical Office Employees NOC |
| WI 8810 carrier rate | yes | 0.16 |
| WI 8742 class | yes | Salespersons, Collectors or Messengers—Outside |
| WI 8742 carrier rate | yes | 0.40 |
| WI expense constant | yes | 160 |
| WI premium discount type A | yes | 4 bands |
| WI premium algorithm | yes | 9 steps |
| WI officer limits | yes | 1 rows |
| WI overtime rule | yes | true |
| WI noncompliance charge | yes | multiple_of_premium 2 |
| Rule 2-H minimums | yes | 3 types |

### W14 c14-retail-to-warehouse-ga

WC, policy effective 2025-03-01, Peachstate Mutual Insurance Company

| Lookup | Present | Value |
| --- | --- | --- |
| GA jurisdiction | yes | NCCI, loss_cost, cycle 03-01 |
| GA 8017 class | yes | Store: Retail NOC |
| GA 8017 carrier rate | yes | 1.28 |
| GA 8292 class | yes | Warehouse NOC |
| GA 8292 carrier rate | yes | 3.12 |
| GA 8810 class | yes | Clerical Office Employees NOC |
| GA 8810 carrier rate | yes | 0.14 |
| GA expense constant | yes | 160 |
| GA premium discount type A | yes | 4 bands |
| GA premium algorithm | yes | 9 steps |
| GA officer limits | yes | 3 rows |
| GA overtime rule | yes | true |
| GA noncompliance charge | yes | multiple_of_premium 2 |
| GA terrorism advisory loss cost | yes | 0.005 |
| Rule 2-H minimums | yes | 3 types |

### W15 c15-distributor-retro

WC, policy effective 2025-07-01, Prairie Shield Casualty Company

| Lookup | Present | Value |
| --- | --- | --- |
| TX jurisdiction | yes | NCCI, loss_cost, cycle 07-01 |
| TX 8018 class | yes | Store: Wholesale NOC |
| TX 8018 carrier rate | yes | 1.26 |
| TX 7380 class | yes | Drivers, Chauffeurs and Their Helpers NOC—Commercial |
| TX 7380 carrier rate | yes | 2.20 |
| TX 8810 class | yes | Clerical Office Employees NOC |
| TX 8810 carrier rate | yes | 0.09 |
| TX expense constant | yes | 160 |
| TX premium discount type A | yes | 4 bands |
| TX premium algorithm | yes | 9 steps |
| TX officer limits | yes | 3 rows |
| TX overtime rule | yes | true |
| TX noncompliance charge | yes | multiple_of_premium 2 |
| TX terrorism advisory loss cost | yes | 0.005 |
| OK jurisdiction | yes | NCCI, loss_cost, cycle 01-01 |
| OK 8018 class | yes | Store: Wholesale NOC |
| OK 8018 carrier rate | yes | 2.32 |
| OK 7380 class | yes | Drivers, Chauffeurs and Their Helpers NOC—Commercial |
| OK 7380 carrier rate | yes | 4.06 |
| OK expense constant | yes | 160 |
| OK premium discount type A | yes | 4 bands |
| OK premium algorithm | yes | 9 steps |
| OK officer limits | yes | 3 rows |
| OK overtime rule | yes | true |
| OK noncompliance charge | yes | multiple_of_premium 2 |
| OK terrorism advisory loss cost | yes | 0.005 |
| LA jurisdiction | yes | NCCI, loss_cost, cycle 05-01 |
| LA 8018 class | yes | Store: Wholesale NOC |
| LA 8018 carrier rate | yes | 2.73 |
| LA 7380 class | yes | Drivers, Chauffeurs and Their Helpers NOC—Commercial |
| LA 7380 carrier rate | yes | 4.77 |
| LA expense constant | yes | 160 |
| LA premium discount type A | yes | 4 bands |
| LA premium algorithm | yes | 9 steps |
| LA officer limits | yes | 3 rows |
| LA overtime rule | yes | true |
| LA noncompliance charge | yes | multiple_of_premium 2 |
| LA terrorism advisory loss cost | yes | 0.005 |
| Rule 2-H minimums | yes | 3 types |
| TX retro tax multiplier | yes | 1.035 |
| OK retro tax multiplier | yes | 1.045 |
| LA retro tax multiplier | yes | 1.050 |

### W16 c16-food-manufacturer-nc-gl

GL, policy effective 2025-04-01, Allegheny Atlantic Insurance Company

| Lookup | Present | Value |
| --- | --- | --- |
| NC jurisdiction | yes | NCRB-NC, loss_cost, cycle 04-01 |
| NC 53374 GL class | yes | gross_sales |
| NC 53374 GL loss cost | yes | 0.800 |
| NC GL multiplier | yes | 1.450 |
| GL carrier rules | yes | 4 rules |

### W17 c17-landscaping-mi

WC, policy effective 2025-01-01, Prairie Shield Casualty Company

| Lookup | Present | Value |
| --- | --- | --- |
| MI jurisdiction | yes | CAOM-MI, pure_premium, cycle 01-01 |
| MI 0042 class | yes | Landscape Gardening & Drivers |
| MI 0042 carrier rate | yes | 3.83 |
| MI 8810 class | yes | Clerical Office Employees NOC |
| MI 8810 carrier rate | yes | 0.13 |
| MI expense constant | yes | 160 |
| MI premium discount type A | yes | 4 bands |
| MI premium algorithm | yes | 9 steps |
| MI officer limits | yes | 1 rows |
| MI overtime rule | yes | true |
| MI noncompliance charge | yes | multiple_of_premium 2 |
| Rule 2-H minimums | yes | 3 types |

### W18 c18-software-mn

WC, policy effective 2025-01-01, Prairie Shield Casualty Company

| Lookup | Present | Value |
| --- | --- | --- |
| MN jurisdiction | yes | MWCIA-MN, pure_premium, cycle 01-01 |
| MN 8810 class | yes | Clerical Office Employees NOC |
| MN 8810 carrier rate | yes | 0.16 |
| MN 8742 class | yes | Salespersons, Collectors or Messengers—Outside |
| MN 8742 carrier rate | yes | 0.41 |
| MN 5191 class | yes | Office Machine or Appliance Installation, Inspection, Adjustment or Repair |
| MN 5191 carrier rate | yes | 1.45 |
| MN expense constant | yes | 160 |
| MN premium discount type A | yes | 4 bands |
| MN premium algorithm | yes | 9 steps |
| MN officer limits | yes | 1 rows |
| MN overtime rule | yes | true |
| MN noncompliance charge | yes | multiple_of_premium 2 |
| Rule 2-H minimums | yes | 3 types |

### W19 c19-hvac-ma-dispute

WC, policy effective 2025-07-01, Allegheny Atlantic Insurance Company

| Lookup | Present | Value |
| --- | --- | --- |
| MA jurisdiction | yes | WCRIBMA-MA, rate, cycle 07-01 |
| MA 5537 class | yes | Heating, Ventilation, Air-Conditioning and Refrigeration Systems—Installation, Service and Repair & Drivers |
| MA 5537 carrier rate | yes | 2.99 |
| MA 8810 class | yes | Clerical Office Employees NOC |
| MA 8810 carrier rate | yes | 0.15 |
| MA expense constant | yes | 160 |
| MA premium discount type A | yes | 4 bands |
| MA premium algorithm | yes | 9 steps |
| MA officer limits | yes | 1 rows |
| MA overtime rule | yes | true |
| MA noncompliance charge | yes | multiple_of_premium 2 |
| Rule 2-H minimums | yes | 3 types |

### W20 c20-restaurants-in-reporting

WC, policy effective 2025-01-01, Prairie Shield Casualty Company

| Lookup | Present | Value |
| --- | --- | --- |
| IN jurisdiction | yes | ICRB-IN, loss_cost, cycle 01-01 |
| IN 9082 class | yes | Restaurant NOC |
| IN 9082 carrier rate | yes | 0.91 |
| IN 9083 class | yes | Restaurant: Fast Food |
| IN 9083 carrier rate | yes | 0.72 |
| IN 8810 class | yes | Clerical Office Employees NOC |
| IN 8810 carrier rate | yes | 0.09 |
| IN expense constant | yes | 160 |
| IN premium discount type A | yes | 4 bands |
| IN premium algorithm | yes | 9 steps |
| IN officer limits | yes | 1 rows |
| IN overtime rule | yes | true |
| IN noncompliance charge | yes | multiple_of_premium 2 |
| Rule 2-H minimums | yes | 3 types |

### W21 c21-oregon-washington-stopgap

WC, policy effective 2025-01-01, Pacific Crest Indemnity Company

| Lookup | Present | Value |
| --- | --- | --- |
| OR jurisdiction | yes | NCCI, loss_cost, cycle 01-01 |
| OR 5403 class | yes | Carpentry NOC |
| OR 5403 carrier rate | yes | 5.76 |
| OR 8810 class | yes | Clerical Office Employees NOC |
| OR 8810 carrier rate | yes | 0.14 |
| OR expense constant | yes | 160 |
| OR premium discount type A | yes | 4 bands |
| OR premium algorithm | yes | 9 steps |
| OR officer limits | yes | 3 rows |
| OR overtime rule | yes | true |
| OR noncompliance charge | yes | multiple_of_premium 2 |
| OR terrorism advisory loss cost | yes | 0.005 |
| Rule 2-H minimums | yes | 3 types |
| WA stop gap rate | yes | 0.120 |

### W22 c22-cleaning-texas-1099

WC, policy effective 2025-07-01, Prairie Shield Casualty Company

| Lookup | Present | Value |
| --- | --- | --- |
| TX jurisdiction | yes | NCCI, loss_cost, cycle 07-01 |
| TX 9014 class | yes | Janitorial Services by Contractors—No Window Cleaning Above Ground Level & Drivers |
| TX 9014 carrier rate | yes | 1.82 |
| TX 8810 class | yes | Clerical Office Employees NOC |
| TX 8810 carrier rate | yes | 0.09 |
| TX expense constant | yes | 160 |
| TX premium discount type A | yes | 4 bands |
| TX premium algorithm | yes | 9 steps |
| TX officer limits | yes | 3 rows |
| TX overtime rule | yes | true |
| TX noncompliance charge | yes | multiple_of_premium 2 |
| TX terrorism advisory loss cost | yes | 0.005 |
| Rule 2-H minimums | yes | 3 types |

### W23 c23-warehouse-peo-arizona

WC, policy effective 2025-01-01, Pacific Crest Indemnity Company

| Lookup | Present | Value |
| --- | --- | --- |
| AZ jurisdiction | yes | NCCI, loss_cost, cycle 01-01 |
| AZ 8292 class | yes | Warehouse NOC |
| AZ 8292 carrier rate | yes | 2.95 |
| AZ 8810 class | yes | Clerical Office Employees NOC |
| AZ 8810 carrier rate | yes | 0.14 |
| AZ expense constant | yes | 160 |
| AZ premium discount type A | yes | 4 bands |
| AZ premium algorithm | yes | 9 steps |
| AZ officer limits | yes | 3 rows |
| AZ overtime rule | yes | true |
| AZ noncompliance charge | yes | multiple_of_premium 2 |
| AZ terrorism advisory loss cost | yes | 0.005 |
| Rule 2-H minimums | yes | 3 types |

## Rows still to confirm, by table and source

The structure of these rows is in place. Each source line gives the number of rows that rest on it. A value, code, wording, rule or unit needs checking against the licensed source.

### audit_clock (5 rows)

- 11 NYCRR 161.10: 1
- Act 490 of 2025, R.S. 23:1172.3: 1
- California Insurance Code 481.5: 1
- Georgia assigned risk rules, as cited in the release 2 specification: 1
- RSA 412:35: 1

### audit_type_rules (3 rows)

- Fla. Admin. Code 69O-189.003: 1
- NYCIRB R.C. 2482 and 2617: 1
- WCIRB USRP Part 3 Section VI Rule 4: 1

### cancellation_rules (8 rows)

- Alaska Order R95-02: 1
- California short-rate table, as cited in the release 2 specification: 1
- NCCI Basic Manual Rule 3-A revision of 1 January 2013; North Carolina Basic Manual Rule 3-A-3: 5
- North Carolina Basic Manual Rule 3-A-3: 1

### class_codes (36 rows)

- Code and phraseology from published filings and cross-references. Hazard group to confirm against the bureau table: 36

### classification_correction (9 rows)

- NCCI Basic Manual Rule 1-F, as published by the North Carolina Rate Bureau. Premium audit primer Section 5: 6
- NCCI Item B-1438, Florida exhibit: 1
- WCIRB Bulletin 2017-11: 2

### classification_rules (2 rows)

- NCCI Basic Manual Rule 1-E: 1
- NCCI Basic Manual Rule 1-F-5 as published by the North Carolina Rate Bureau: 1

### code_crosswalk (3 rows)

- Published cross-references: 3

### construction_wage_credit (5 rows)

- NJCRIB CCPAP program information: 1
- NJCRIB CCPAP program information (changes from 1 January 2026): 1
- PCRB PCCPAP application (January 2026) and 2025 analysis of experience. Circular 1843, Filing 347, as cited by a broker: 2
- WorkCompCentral, 7 April 2026. Unconfirmed: NJCRIB Circular 2517 was not read. Decision D7: not to be used in any case until confirmed: 1

### deductible_ler (1638 rows)

- Shape of the Georgia table: 1638

### expense_allowance (14 rows)

- NCCI Item B-1433, restated by B-1448 for policies from 1 January 2024: 4
- NCCI Item B-1433, restated by B-1448 for policies from 1 January 2024 (Exhibit 6, ICRB Circular 2023-08, MWCIA Circular 23-1832): 2
- PCRB and DCRB Manual Section 1 Rule V F.1; New Jersey Manual 3:3-47.1: 3
- Release 2 specification work package 4: open, to confirm against the licensed source: 4
- WCIRB USRP Part 3 Section V: 1

### expense_constant_rules (6 rows)

- NCCI Basic Manual Rule 3-A-10. Premium audit primer Section 5: 6

### gl_carrier_rules (16 rows)

- Carrier rule: 4
- Carrier rule. Clerical office payroll is not rated under contractor classes: 4
- Carrier rule. ISO gross sales definition does not address intercompany sales: 4
- Common carrier practice. Carrier-specific: 4

### gl_classes (3 rows)

- Published class lists and cross-references. Exact ISO wording to confirm where flagged: 3

### gl_loss_costs (10 rows)

- Near published levels: 10

### gl_sales_items (6 rows)

- ISO Commercial Lines Manual Rule 24, through secondary training material, and the reference pack table gl_basis_definitions. Needs licensed confirmation. Research item D1 was not available: 6

### jurisdictions (7 rows)

- NCCI Anticipated Effective Dates by State; bureau circulars: 7

### loss_costs (154 rows)

- Near published levels for the class and state: 154

### noncompliance (10 rows)

- Cal. Ins. Code 11760.1: recovery of the cost of the audit: 1
- NCCI Item B-1429: up to two times the estimated annual premium, after at least two attempts to obtain records: 1
- Premium audit primer Section 2.2: 2
- Premium audit primer Section 2.2: a uniform charge: 1
- Release 2 specification work package 4: 1
- Release 2 specification work package 4: NC Rule 3-A-12-b, up to three times. The specification names North Carolina both as a multiple of premium and of payroll. Payroll is loaded, to confirm: 1
- Release 2 specification work package 4: up to three times estimated payroll: 1
- Release 2 specification work package 4; Fla. Stat. 440.381: 1
- Release 2 specification work package 4; RSA 412:35: 1

### ny_payroll_limitation (3 rows)

- NYCIRB R.C. 2601; New York Manual Rule V(G): 1
- NYCIRB R.C. 2633; New York Manual Rule V(G): 1
- NYCIRB R.C. 2659; New York Manual Rule V(G): 1

### officer_limits (89 rows)

- Near published NCCI-state levels: 78
- Near the 2026 California limits: 1
- Near the prior Pennsylvania value: 1
- Reported 2026 California limits. Confirm against the WCIRB USRP: 1
- Unit and value to confirm against the bureau table: 8

### overtime_rules (6 rows)

- NCCI Basic Manual Rule 2-C-2, as published by the North Carolina Rate Bureau. Premium audit primer Section 2.2: 4
- Premium audit primer Section 2.2: Pennsylvania and Delaware do not allow the exclusion: 2

### payroll_rules (51 rows)

- Basic Manual Rule 2-B-1-a. Premium audit primer Sections 2.2 and 5, and the coverage matrix of 29 November 2026: 1
- Basic Manual Rule 2-B-1-b. Premium audit primer Sections 2.2 and 5, and the coverage matrix of 29 November 2026: 1
- Basic Manual Rule 2-B-1-e. Premium audit primer Sections 2.2 and 5, and the coverage matrix of 29 November 2026: 1
- Basic Manual Rule 2-B-1-g. Premium audit primer Sections 2.2 and 5, and the coverage matrix of 29 November 2026: 1
- Basic Manual Rule 2-B-1-h. Premium audit primer Sections 2.2 and 5, and the coverage matrix of 29 November 2026: 1
- Basic Manual Rule 2-B-1-i to l. Premium audit primer Sections 2.2 and 5, and the coverage matrix of 29 November 2026: 1
- Basic Manual Rule 2-B-1-m. Premium audit primer Sections 2.2 and 5, and the coverage matrix of 29 November 2026: 1
- Basic Manual Rule 2-B-1-o. Premium audit primer Sections 2.2 and 5, and the coverage matrix of 29 November 2026: 1
- Basic Manual Rule 2-B-2-b. Premium audit primer Sections 2.2 and 5, and the coverage matrix of 29 November 2026: 1
- Basic Manual Rule 2-B-2-c. Premium audit primer Sections 2.2 and 5, and the coverage matrix of 29 November 2026: 1
- Basic Manual Rule 2-B-2-f. Premium audit primer Sections 2.2 and 5, and the coverage matrix of 29 November 2026: 1
- Basic Manual Rule 2-B-2-g. Premium audit primer Sections 2.2 and 5, and the coverage matrix of 29 November 2026: 1
- Basic Manual Rule 2-B-2-i. Premium audit primer Sections 2.2 and 5, and the coverage matrix of 29 November 2026: 1
- Basic Manual Rule 2-B-2-j. Premium audit primer Sections 2.2 and 5, and the coverage matrix of 29 November 2026: 1
- Basic Manual Rule 2-B-2-k. Premium audit primer Sections 2.2 and 5, and the coverage matrix of 29 November 2026: 1
- Basic Manual Rule 2-B-2-l. Premium audit primer Sections 2.2 and 5, and the coverage matrix of 29 November 2026: 1
- Basic Manual Rule 2-B-2-m. Premium audit primer Sections 2.2 and 5, and the coverage matrix of 29 November 2026: 1
- Basic Manual Rule 2-C-1. Premium audit primer Sections 2.2 and 5, and the coverage matrix of 29 November 2026: 2
- Basic Manual Rule 2-F-1. Premium audit primer Sections 2.2 and 5, and the coverage matrix of 29 November 2026: 1
- ICW Group payroll reporting instructions; NCCI payroll rule: 9
- NCCI Item B-1448. Premium audit primer Sections 2.2 and 5, and the coverage matrix of 29 November 2026. Applies to policies effective from 1 January 2024: 1
- NCCI Item B-1449. Premium audit primer Sections 2.2 and 5, and the coverage matrix of 29 November 2026. Applies to policies effective from 1 January 2024: 1
- NCCI payroll rule: 11
- NCCI payroll rule; bureau equivalents to confirm: 9

### premium_algorithm (90 rows)

- Step order and codes from statistical plans and issued policy schedules. Bureau algorithms to confirm: 90

### premium_credits (3 rows)

- Release 2 specification work package 4: Florida drug-free workplace credit: 1
- Release 2 specification work package 4: Florida safety program credit, up to 2 percent: 1
- Release 2 specification work package 4: Pennsylvania safety committee credit: 1

### retro_tax_multipliers (6 rows)

- Near published retrospective tax multipliers: 6

### rule_parameters (2 rows)

- Fair Labor Standards Act, 29 U.S.C. 206(a)(1)(C), in force since 24 July 2009. To confirm by reading the statute text: 1
- The premium part of overtime paid at time and a half is one third of the overtime pay. NCCI Basic Manual Rule 2-C, as described in the premium audit primer Section 2.2. To confirm against the licensed manual: 1

### state_misc_values (112 rows)

- Connecticut NCCI filing, as cited in the release 2 specification. The 2025 value: 3
- Florida NCCI filing, as cited in the release 2 specification: 1
- NCCI Item B-1397: 1
- Near the Georgia miscellaneous values page: 104
- Near the PA State Workers Insurance Fund value: 3

### statistical_reporting (5 rows)

- NCCI Statistical Plan as published by the North Carolina Rate Bureau; PCRB, WCIRB and WCRIBMA statistical pages: 4
- PCRB Statistical Plan Section II: 1

### telecommuter_rules (3 rows)

- NCCI Basic Manual Rule 1-B-2-a: 1
- NCCI Basic Manual Rule 1-B-2-a and Item B-1451. Premium audit primer Section 5: 1
- NCRB Circular C-25-9 and WCRB Circular 3267, as cited in the release 2 specification: 1

### uslh_percentages (6 rows)

- Alabama assigned risk filing, as cited in the release 2 specification: 1
- Colorado filing, as cited in the release 2 specification: 1
- Connecticut filing, as cited in the release 2 specification: 1
- Michigan filing, as cited in the release 2 specification: 1
- New Jersey filing, as cited in the release 2 specification: 1
- North Carolina assigned risk filing, as cited in the release 2 specification: 1

## Defect coverage across built cases

| Case | Issues | Kinds |
| --- | --- | --- |
| W1 | 5 | conflicting, duplicated, missing, quality |
| W2 | 10 | conflicting, corrected, duplicated, missing, quality |
| W3 | 9 | conflicting, duplicated, quality |
| W4 | 5 | conflicting, missing |
| W5 | 5 | conflicting, duplicated, missing, quality |
| W6 | 6 | conflicting, duplicated, missing, quality |
| W7 | 3 | conflicting, missing |
| W8 | 0 |  |
| W9 | 1 | quality |
| W10 | 4 | conflicting, duplicated, quality |
| W11 | 3 | conflicting, missing, quality |
| W12 | 3 | conflicting, corrected |
| W13 | 3 | conflicting, duplicated, quality |
| W14 | 3 | conflicting, quality |
| W15 | 3 | conflicting, duplicated, quality |
| W16 | 3 | conflicting, duplicated, quality |
| W17 | 4 | conflicting, duplicated, missing |
| W18 | 3 | conflicting, quality |
| W19 | 2 | corrected, quality |
| W20 | 3 | conflicting, duplicated, quality |
| W21 | 3 | conflicting, duplicated, missing |
| W22 | 3 | conflicting, duplicated, quality |
| W23 | 3 | conflicting, duplicated, missing |

| Kind | Issues |
| --- | --- |
| missing | 12 |
| conflicting | 33 |
| duplicated | 14 |
| quality | 25 |
| corrected | 3 |

| Rule | Issues |
| --- | --- |
| 1 | 10 |
| 2 | 9 |
| 3 | 1 |
| 4 | 2 |
| 5 | 4 |
| 6 | 1 |
| 7 | 1 |
| 8 | 3 |
| 9 | 7 |
| 10 | 0 |
| 11 | 0 |
| 12 | 3 |
| 13 | 23 |
| 14 | 0 |
| 15 | 0 |
| 16 | 13 |
| 17 | 3 |
| 18 | 7 |

Rules 10, 11, 14 and 15 govern the system's own handling (citations, masking of identifiers, model proposals, schema versions). Every case tests them, and no planted defect is needed.

Document rules with no issue yet: none
