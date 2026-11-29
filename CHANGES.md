# version-16 branch – changes

Base: `main` @ 4cde6b2. No data patches. No flow changes without approval.

## Included

### Needed for v16
- Removed `setup.py`, `requirements.txt`, `MANIFEST.in` – packaging is `pyproject.toml` only. (`distutils` import already commented out on `main`.)
- Upgrade HRMS to its v16 branch on the same bench. Test **RP Work Order** after upgrade (it reuses ERPNext's Work Order Item / Operation tables).

### Obvious typos
| File | Fix |
|---|---|
| `rnd_task.js` | `totalpercentage` declared (was commented out → RND Task could not be saved) |
| `sales_order.js` | `frappe.model_set_value` → `frappe.model.set_value` |
| `work_order.py` | `'staus'` → `'status'` (spec Status now copied from BOM) |
| `rnd_project.js` | `allow_purchase` → `is_purchase_item` (field does not exist on Item) |
| `print_estimation_scheme.html` | `'fieldtype':Date` → `'fieldtype':'Date'` |
| `work_order.js` | refresh calls used wrong field names (`items`, `custom_bags`, `custom_loose`, two-argument `refresh_field`) |
| `paint_estimation_scheme.js` | `refresh_field("quotaion")` → `"quotation"` |
| `stock_entry.js` | message "qulaity inspection template is created!" → "Quality Inspection created!" |

### Cleanup with no behaviour change (`hooks.py`)
- Removed the duplicate "Quality Inspection" hook and the "Production Plan" hook – both called functions that only contain `pass`.
- Letter Head fixture filter: three ANDed filters (matched nothing on export) → one filter. Affects only `bench export-fixtures`.

### Approved
- Sales Invoice print formats **Goa Paint Invoice** and **Goa Paints Invoice Final Format** disabled. Set the correct Default Print Format for Sales Invoice before deploying.
- Custom Quality Inspection follows ERPNext v16 defaults: Status no longer pre-set (ERPNext sets it from the readings), Inspection Type as ERPNext decides for Stock Entry (Manufacture → Incoming), Company set.
- Quotation no longer sets Opportunity status on every save – ERPNext handles it (on submit / cancel).

## Not done (by decision)
- Volume Solids % / Process Loss % stay as fractions (0.45). No data patch.

## Approved flow fixes (from review sheet)
| # | Item | Change |
|---|---|---|
| 1 | Blanket Order from Quotation | **Crash fix only**: `tc_name` / `terms` read with `.get()` (live v16 error `KeyError: 'tc_name'` on QTN-2627-0493-1). Customer ID and one-day validity still open (Option A or B). |
| 2 | Paint Estimation Scheme qty | Server and screen use the same formula incl. Touch-up % (blank = 100%); area not truncated; DFT 0 → clear error; whole-pack rounding (exact multiples stay); real errors shown; optional fields read safely. |
| 3 | Work Order specifications | Rebuilt from BOM only for a new WO, changed BOM or empty table. Last Batch includes batches with no reference. |
| 6 | Custom QI button | `stock_entry.js` only: custom button (and hiding ERPNext's button) only when Work Order is set and purpose = Manufacture. |
| 8 | Salary Slip Present Days | Present = 1, Half Day = 0.5, Work From Home not counted; always written (0 if none); commit and `after_insert` removed. |
| 10 | RND Project "Create RND Task" | New task linked to the project. |
| 11 | Divide-by-zero / decimal checks | BOM, RND Task, Work Order screens: 0 instead of NaN/Infinity; 100 ± 0.001 accepted. Values unchanged in meaning (fractions stay fractions). |
| 12 | Print helper | `@frappe.whitelist()` removed. |
| — | Paint Estimation Scheme Terms | Terms and Conditions dropdown shows only active templates with **Selling** ticked (requested). |
| 13 | Create Batch dialog | Item pre-filled; Item and Batch mandatory; server checks and returns the batch name. |

## Known issues – left unchanged (by decision)
- **4 BOM submit** – submitting a *default* BOM re-points all BOMs using that item (required behaviour). Use BOM Update Tool to refresh costs of older BOMs.
- **5 Item bundle UOM** – Bundle Size without UOM gives a save error; conversion factor not updated when Bundle Size changes.
- **7 Stock Entry Alias Qty** – changing Alias Qty resets the Items table. Enter Alias Qty first.
- **9 Opportunity → Paint Estimation Scheme** – repeat clicks create duplicates; Lead goes into Customer.

## How to apply
`git am --keep-cr goapaints_v16_fixes.patch` on a `version-16` branch from `main` (the `--keep-cr` matters), or unzip over a clean checkout. Then select `version-16` in the Frappe Cloud upgrade dialog and test on goapainttest first.
