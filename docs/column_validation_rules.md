
# Monthly Procurement CSV - Column Validation Rules

| Column | Validation rule |
|---|---|
| TXN_NO | Must not be empty; duplicate IDs must be flagged for review, not deleted. |
| TXN_DATE | Must be a valid date between 2025-12-01 and 2026-11-30. |
| TYPE | Must not be empty; must contain a text transaction type. |
| PARTY_CODE | May be empty; if present, must be text. |
| PARTY_NAME | May be empty; if present, must be text. Flag TEST/DEMO names. |
| MOBILE | May be empty; if present, must contain a valid numeric phone value. |
| VILLAGE | May be empty; if present, must be text. |
| VARIETY | Must not be empty; if present, must be text. |
| GRADE | May be empty; if present, must be text. |
| QTY | Must be numeric and greater than zero when present. |
| UNIT | Must not be empty; expected units include Kg, Man, and Qtl. |
| RATE | Must be numeric and greater than zero when present. |
| AMOUNT | Must be numeric and non-negative when present. |
| MARKET | May be empty; if present, must be text. |
| PAY_DATE | May be empty; if present, must be a valid date and should not precede TXN_DATE. |
| REMARKS | May be empty; if present, must be text. |
| MOISTURE | May be empty; accept numeric, percentage, or descriptive values such as High. |
| DEDUCTION_KG | May be empty; accept numeric or percentage values. Preserve original values. |
