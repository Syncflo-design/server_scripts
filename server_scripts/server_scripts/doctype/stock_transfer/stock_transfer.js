// Copyright (c) 2026, Paul Christian Mata and contributors
// For license information, please see license.txt
//
// 2026-08-18 (Syncflo): folded in the site Client Script "Stock Transfer -
// Pretty UI" so the form ships styled instead of being patched per-site, and
// fixed four defects in the scanning path. The Client Script's item-search
// workaround is deliberately NOT carried over - in_stock_items now honours the
// text typed, so the shim that routed around it is no longer needed.

frappe.ui.form.on("Stock Transfer", {
    refresh(frm) {
        ast_inject_css();
        frm.$wrapper.addClass("ast-pretty");

        if (frm.is_new()) frm.set_value("date_issued", frappe.datetime.now_datetime());
        if (window.innerWidth <= 575) {
            frm.set_df_property("html_hria", "hidden", 1);
        }

        frm.set_query("source_warehouse", function () {
            return { filters: { company: frm.doc.company, is_group: 0 } };
        });

        // Register the item query here as well as on source_warehouse. Opening a
        // saved transfer never fires the warehouse handler, so without this the
        // picker fell back to an unfiltered item list.
        ast_set_item_query(frm);

        ast_label_sections(frm);
        ast_hide_empty_sections(frm);
        ast_render_banner(frm);
        ast_mark_required(frm);

        function show_scan() {
            frm.add_custom_button("Scan Barcode", () => {
                frm.set_df_property("scan_barcode", "hidden", 0);
                frm.remove_custom_button("Scan Barcode");
                cur_frm.fields.forEach((field) => {
                    frm.set_df_property(field.df.fieldname, "read_only", 1);
                });
                show_done_scan();
                setTimeout(() => {
                    frm.set_df_property("scan_barcode", "read_only", 0);
                    frm.fields_dict.scan_barcode.$input.focus();
                }, 300);
            });
        }

        function show_done_scan() {
            let done = frm.add_custom_button("Done Scanning", () => {
                frm.set_df_property("scan_barcode", "hidden", 1);
                frm.remove_custom_button("Done Scanning");
                show_scan();

                cur_frm.fields.forEach((field) => {
                    if (field.df.fieldname != "date_issued" && field.df.fieldname != "date_received") {
                        frm.set_df_property(field.df.fieldname, "read_only", 0);
                    }
                });
                frm.enable_save();
            });
            $(done).css({
                "background-color": "red",
                color: "white",
                "font-weight": "bold",
            });
        }

        if (frm.doc.workflow_state != "Received") show_scan();
    },

    company(frm) {
        frm.set_query("source_warehouse", function () {
            return { filters: { company: frm.doc.company, is_group: 0 } };
        });
        frm.set_query("target_warehouse", function () {
            return { filters: { company: frm.doc.company, is_group: 0 } };
        });
        frm.set_value("source_warehouse", "");
        frm.set_value("target_warehouse", "");
        ast_mark_required(frm);
    },

    source_warehouse(frm) {
        if (!frm.doc.company) {
            frappe.msgprint("Company is required.");
            frm.set_value("source_warehouse", "");
            return;
        }
        if (frm.doc.source_warehouse == frm.doc.target_warehouse && frm.doc.target_warehouse && frm.doc.source_warehouse) {
            frappe.msgprint("Source and target warehouse should not be the same.");
            frm.set_value("source_warehouse", "");
            return;
        }
        frm.set_query("target_warehouse", function () {
            return {
                filters: {
                    company: frm.doc.company,
                    is_group: 0,
                    name: ["!=", frm.doc.source_warehouse],
                },
            };
        });
        ast_set_item_query(frm);
        ast_render_banner(frm);
        ast_mark_required(frm);
    },

    target_warehouse(frm) {
        if (!frm.doc.company) {
            frappe.msgprint("Company is required.");
            frm.set_value("target_warehouse", "");
            return;
        }
        if (frm.doc.source_warehouse == frm.doc.target_warehouse && frm.doc.target_warehouse && frm.doc.source_warehouse) {
            frappe.msgprint("Source and target warehouse should not be the same.");
            frm.set_value("target_warehouse", "");
            return;
        }
        frm.set_query("source_warehouse", function () {
            return {
                filters: {
                    company: frm.doc.company,
                    is_group: 0,
                    name: ["!=", frm.doc.target_warehouse],
                },
            };
        });
        ast_render_banner(frm);
        ast_mark_required(frm);
    },

    workflow_state(frm) {
        ast_render_banner(frm);
        ast_mark_required(frm);
    },

    scan_barcode(frm) {
        if (!frm.doc.scan_barcode) return;
        if (!frm.doc.source_warehouse || !frm.doc.target_warehouse) {
            frappe.msgprint("Source and Target warehouse is required.");
            frm.set_value("scan_barcode", "");
            frm.fields_dict.scan_barcode.$input.focus();
            return;
        }
        let scanned_code = frm.doc.scan_barcode;

        frappe.call({
            method: "frappe.client.get_value",
            args: {
                doctype: "Item",
                // Was custom_item_barcode, which held a copy of the item code and
                // was only ever populated by a one-off backfill. Every item now
                // carries a generated custom_pos_barcode, which is what the
                // printed labels and the POS both scan against.
                filters: { custom_pos_barcode: scanned_code },
                fieldname: "name",
            },
            callback: async function (r) {
                if (r.message && Object.keys(r.message).length !== 0) {
                    let item_code = r.message.name;
                    let existing_row = frm.doc.items.find((row) => row.item === item_code);
                    let stock_qty = await frm.events.stock_balance(item_code, frm.doc.source_warehouse);

                    // Was stock_qty - 1 <= 0, which refused the last unit: one in
                    // stock gave 0 and read as "insufficient". Transferring the
                    // final piece is exactly what a gallery does.
                    let wanted = existing_row ? (existing_row.quantity || 0) + 1 : 1;
                    if (stock_qty >= wanted) {
                        if (existing_row) {
                            existing_row.quantity = wanted;
                        } else {
                            let row = frm.add_child("items");
                            row.item = item_code;
                            // Was row.qty - a field that does not exist on this child
                            // table. It only ever looked right because quantity
                            // defaults to 1.
                            row.quantity = 1;
                        }
                        frm.refresh_field("items");
                    } else {
                        frappe.msgprint(`Insufficient stock balance: ${stock_qty}.`);
                    }
                } else {
                    frappe.msgprint("Item not found for barcode: " + scanned_code);
                }

                frm.set_value("scan_barcode", "");
            },
        });
    },

    stock_balance: async function (item, warehouse) {
        let stock = 0;
        await frappe.call({
            method: "server_scripts.server_scripts.doctype.stock_transfer.stock_transfer.check_stock",
            args: { item_code: item, warehouse: warehouse },
            callback: function (r) {
                if (r.message !== undefined) {
                    if (r.message <= 0) {
                        frappe.msgprint("No stock available");
                    }
                    stock = r.message;
                }
            },
        });
        return stock;
    },
});

frappe.ui.form.on("Stock Transfer Items", {
    item: async function (frm, cdt, cdn) {
        let row = locals[cdt][cdn];

        if (!frm.doc.source_warehouse || !frm.doc.target_warehouse) {
            frappe.msgprint("Source and Target warehouse is required.");
            row.item = "";
            return;
        }
        if (row.item) {
            let stock_qty = await frm.events.stock_balance(row.item, frm.doc.source_warehouse);
            // Was stock_qty - row.quantity <= 0, which rejected an item whose
            // entire stock you wanted to move.
            if (stock_qty < (row.quantity || 1)) {
                row.item = "";
                frappe.msgprint(`Insufficient stock balance: ${stock_qty}.`);
            }
        }
    },

    quantity: async function (frm, cdt, cdn) {
        let row = locals[cdt][cdn];
        if (!frm.doc.source_warehouse || !frm.doc.target_warehouse) {
            frappe.msgprint("Source and Target warehouse is required.");
            row.quantity = "";
            return;
        }

        if (row.item && row.quantity) {
            let stock_qty = await frm.events.stock_balance(row.item, frm.doc.source_warehouse);
            if (stock_qty < row.quantity) {
                row.quantity = "";
                frappe.msgprint(`Insufficient stock balance: ${stock_qty}.`);
            }
        }
    },
});

// Only items actually held in the source warehouse are offered, and the list
// narrows to whatever the user types. Both halves live in in_stock_items.
function ast_set_item_query(frm) {
    frm.set_query("item", "items", function () {
        return {
            query: "server_scripts.server_scripts.doctype.stock_transfer.stock_transfer.in_stock_items",
            filters: { warehouse: frm.doc.source_warehouse },
        };
    });
}

function ast_label_sections(frm) {
    const map = [
        ["company", "Transfer Details"],
        ["source_warehouse", "Transfer Route"],
        ["items", "Items to Move"],
    ];
    map.forEach(function (pair) {
        const ctrl = frm.$wrapper.find('[data-fieldname="' + pair[0] + '"]').first();
        if (!ctrl.length) return;
        const section = ctrl.closest(".form-section");
        section.find(".section-head.ast-injected").remove();
        if (section.find(".section-head").length === 0) {
            section.prepend('<div class="section-head ast-injected">' + pair[1] + "</div>");
        }
    });
}

function ast_hide_empty_sections(frm) {
    frm.$wrapper.find(".form-section").each(function () {
        const $s = $(this);
        const visible = $s.find(".frappe-control").filter(function () {
            return $(this).css("display") !== "none" && !$(this).hasClass("hide-control");
        });
        $s.toggleClass("ast-empty", visible.length === 0);
    });
}

function ast_render_banner(frm) {
    const layout = $(frm.layout.wrapper);
    layout.find(".ast-banner").remove();

    let status = "Draft";
    let cls = "draft";
    if (frm.doc.workflow_state) {
        status = frm.doc.workflow_state;
        cls = "submitted";
    } else if (frm.doc.docstatus === 1) {
        status = "Submitted";
        cls = "submitted";
    } else if (frm.doc.docstatus === 2) {
        status = "Cancelled";
        cls = "cancelled";
    }

    const clean = function (w) {
        return w ? frappe.utils.escape_html(w.replace(/ - [^-]+$/, "")) : "—";
    };
    const src = frm.doc.source_warehouse;
    const tgt = frm.doc.target_warehouse;
    let sub = "Move stock between warehouses";
    if (src || tgt) sub = clean(src) + " &nbsp;→&nbsp; " + clean(tgt);

    const banner =
        '<div class="ast-banner">' +
        '  <div class="ast-banner-left">' +
        '    <div class="ast-mark">' +
        '      <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">' +
        '        <path d="M3 8h13M13 4l4 4-4 4"/><path d="M21 16H8M11 20l-4-4 4-4"/>' +
        "      </svg>" +
        "    </div>" +
        "    <div>" +
        '      <p class="ast-title">Stock Transfer</p>' +
        '      <div class="ast-sub">' + sub + "</div>" +
        "    </div>" +
        "  </div>" +
        '  <span class="ast-badge ' + cls + '">' + frappe.utils.escape_html(status) + "</span>" +
        "</div>";
    layout.prepend(banner);
}

function ast_mark_required(frm) {
    ["company", "source_warehouse", "target_warehouse"].forEach(function (fn) {
        var f = frm.fields_dict[fn];
        if (!f || !f.$wrapper) return;
        var filled = !!frm.doc[fn];
        f.$wrapper.toggleClass("ast-need", !filled);
        f.$wrapper.toggleClass("ast-done", filled);
    });
}

// One stylesheet. The site Client Script built this up as four successive
// override passes (base, density, tighten, contrast); only the final values
// survive, so they are stated once here.
function ast_inject_css() {
    if (document.getElementById("ast-stock-transfer-css")) return;
    const css = `
.ast-pretty .form-page{background:#EDE7DC;padding-top:2px;}

.ast-banner{display:flex;align-items:center;justify-content:space-between;gap:16px;
  background:linear-gradient(135deg,#23201C 0%,#332D26 100%);color:#fff;
  border-radius:12px;padding:9px 16px;margin:0 0 8px;box-shadow:0 8px 24px rgba(35,32,28,.14);}
.ast-banner-left{display:flex;align-items:center;gap:14px;min-width:0;}
.ast-mark{width:38px;height:38px;border-radius:10px;background:#1E6A52;
  display:flex;align-items:center;justify-content:center;flex:none;}
.ast-title{font-size:17px;font-weight:600;letter-spacing:.3px;margin:0;line-height:1.2;}
.ast-sub{font-size:12px;letter-spacing:.5px;text-transform:uppercase;opacity:.72;margin-top:3px;
  white-space:nowrap;overflow:hidden;text-overflow:ellipsis;}
.ast-badge{flex:none;font-size:11px;font-weight:600;letter-spacing:.7px;text-transform:uppercase;
  padding:6px 13px;border-radius:999px;}
.ast-badge.draft{background:#F1EADB;color:#8A6D3B;}
.ast-badge.submitted{background:#E3EFE9;color:#1E6A52;}
.ast-badge.cancelled{background:#F6E2DF;color:#A23A2E;}

.ast-pretty .form-section{background:#FFFFFF;border:1px solid #DCD3C4;border-radius:10px;
  padding:2px 14px 4px;margin-bottom:6px;box-shadow:0 1px 3px rgba(35,32,28,.08);}
.ast-pretty .form-section.ast-empty{display:none !important;}
.ast-pretty .section-head{color:#23201C;font-weight:600;font-size:11.5px;letter-spacing:.7px;
  text-transform:uppercase;border-left:4px solid #1E6A52;padding:2px 0 2px 11px;margin:4px 0 6px;}
.ast-pretty .form-column{padding:0 10px;}
.ast-pretty .row.form-section-body{margin-bottom:0;}

.ast-pretty .frappe-control{margin-bottom:2px !important;}
.ast-pretty .control-label{color:#4A443B;font-weight:500;font-size:11.5px;letter-spacing:.3px;margin-bottom:1px;}
.ast-pretty .control-value{padding-top:2px;}
.ast-pretty .help-box,.ast-pretty .control-description{display:none !important;}

.ast-pretty .form-control{border-radius:8px;border:1px solid #C9BFAE;background:#FFFFFF;color:#23201C;
  min-height:26px;height:auto;padding:3px 9px;font-size:13px;transition:border-color .15s,box-shadow .15s;}
.ast-pretty .form-control:focus{border-color:#1E6A52;box-shadow:0 0 0 3px rgba(30,106,82,.13);}
.ast-pretty .form-control[readonly],.ast-pretty .like-disabled-input{
  background:#EFEADF;border-color:#D5CCBC;color:#4A443B;}

.ast-pretty [data-fieldname="source_warehouse"],
.ast-pretty [data-fieldname="target_warehouse"]{background:#FBF8F2;border:1px solid #D5CCBC;
  border-radius:10px;padding:8px 10px;margin-bottom:0 !important;}
.ast-pretty [data-fieldname="source_warehouse"]{border-left:4px solid #B4A88E;}
.ast-pretty [data-fieldname="target_warehouse"]{border-left:4px solid #1E6A52;}

.ast-pretty [data-fieldname="html_hria"]{display:flex;align-items:center;justify-content:center;
  height:100%;padding:0 !important;}
.ast-pretty [data-fieldname="html_hria"] svg{max-width:160px;}
.ast-pretty [data-fieldname="html_hria"] svg line{stroke:#1E6A52 !important;}
.ast-pretty [data-fieldname="html_hria"] svg path{fill:#1E6A52 !important;}

.ast-pretty .grid-heading-row{background:#E4DCCC !important;border-radius:8px 8px 0 0;}
.ast-pretty .grid-heading-row .col{color:#4A443B !important;font-weight:600;text-transform:uppercase;
  font-size:10.5px;letter-spacing:.4px;}
.ast-pretty .grid-body .grid-row{padding-top:2px;padding-bottom:2px;border-bottom:1px solid #E7E0D3;}
.ast-pretty .grid-body .grid-row:nth-child(even){background:#FAF7F1;}
.ast-pretty .grid-body .grid-row:hover{background:#F4EFE7;}
.ast-pretty .grid-empty{padding:10px;font-size:12px;}
.ast-pretty .grid-footer .grid-add-row,
.ast-pretty .grid-footer .grid-add-multiple-rows{color:#1E6A52 !important;font-weight:500;}
.ast-pretty .grid-buttons .btn-success{background:#1E6A52;border-color:#1E6A52;}

/* Empty required field reads amber with a bar down its edge, and settles to
   green once answered. */
.ast-pretty .ast-need .form-control{background:#FFF4DA;border-color:#C08A2E;box-shadow:inset 3px 0 0 0 #C08A2E;}
.ast-pretty .ast-need .control-label{color:#8A6D3B;font-weight:600;}
.ast-pretty .ast-done .form-control{background:#FFFFFF;border-color:#9CC4B0;box-shadow:inset 3px 0 0 0 #1E6A52;}
.ast-pretty .ast-done .control-label{color:#1E6A52;}
`;
    $('<style id="ast-stock-transfer-css">' + css + "</style>").appendTo("head");
}
