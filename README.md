# Server Scripts

Custom Frappe app for Ardmore Ceramics. Originally written by Paul Christian Mata;
maintained by Syncflo from August 2026.

The app name (`server_scripts`) and module name (`Server Scripts`) must not change —
every DocType and record on the live site is bound to them.

## What it provides

**Stock Transfer** (`Stock Transfer` + `Stock Transfer Items`)
A two-step warehouse transfer, gated by a workflow: *Issued* → *Received*. Stock does
not move on issue; submitting the receipt is what creates the underlying Stock Entry.
Both states are restricted to the **POS User A** role, shipped as a fixture.

Items can be picked by search or by scanning a barcode into the `scan_barcode` field.
Only items actually in stock in the source warehouse are offered.

**Item form artist links**
`item.js` limits the Sculptor, Thrower and Painter fields to people with that role.

**Item catalogue export**
`exporter.py` / `export.js` override Frappe's Data Export for Item, forcing a fixed
16-column layout and dropping all-blank rows.

## Changes, 2026-12-18 (Syncflo)

Removed `read_excel.py`. It rewrote the Item form's Size, Colour, Type, Design,
Collection and Base Cloth dropdowns from the Item Attribute records every time anyone
opened an Item, so every value added in Customize Form was wiped and items using it could
not be saved. Those lists are now kept in Customize Form only, like Sub Category.

## Changes, 2026-08-18 (Syncflo)

Removed as dead or superseded:

- `Item Importer` — replaced by the Home Fashion / Kiln Sheet importers on the site.
- `Job Tracker` and the `read_excel()` backfill — a one-off attribute seed that had
  already disabled its own scheduled job. Dropping it removed the pandas dependency.
- `POS User`, `POS User List`, `pos.js`, `pos.py` — a POS sales-rep dropdown that
  wrote to `custom_sales_representative`, a field that does not exist on Sales
  Invoice. It had never worked, and it stamped a debug string into the POS page on
  every load.

Fixed:

- **`in_stock_items` ignored the text typed.** It accepted `txt`, `start` and
  `page_len` and used none of them, returning every in-stock item unpaged on every
  keystroke. Users reported this twice as "the warehouse only contains ceramics" —
  the first page by sort order. Now filters on code and name, orders code matches
  first, and pages.
- **Item meta cache never cleared.** `get_item_attribute_values` cleared the cache for
  `Custom Field` rather than for `Item`, so a newly added attribute value did not
  reach the Item form's validation. 865 items could not be saved at all, each
  reporting a value that was in fact perfectly valid.
- **`quantity` was `Int`.** Fabric sells by the metre and 2.5 m could not be
  transferred. Now `Float`, 3 dp. Changing this in Customize Form is refused, and
  forcing it with a Property Setter silently rounds — it has to be done here.
- **Barcode scanning read `custom_item_barcode`**, a copy of the item code populated
  by the removed backfill. Now reads `custom_pos_barcode`, which every item carries
  and which the printed labels and the POS both use.
- **The last unit could never be scanned.** `stock_qty - 1 <= 0` rejected an item with
  one in stock. Likewise a row could not be set to an item's full stock.
- **A newly scanned row set `row.qty`**, which is not a field on this child table. It
  only ever looked correct because `quantity` defaults to 1.

Folded in: the site Client Script *Stock Transfer - Pretty UI* now ships with the app,
consolidated from four successive CSS override passes into one stylesheet. **Disable
that Client Script on the site after deploying**, or it will run twice.
