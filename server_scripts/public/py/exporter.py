from frappe.core.doctype.data_export.exporter import DataExporter,reflags,re,is_virtual_doctype,make_access_log
import frappe
import types
@frappe.whitelist()
def export_data_custom(
	doctype=None,
	parent_doctype=None,
	all_doctypes=True,
	with_data=False,
	select_columns=None,
	file_type="CSV",
	template=False,
	filters=None,
	export_without_column_meta=False,
):
    _doctype = doctype
    if isinstance(_doctype, list):
        doctype = _doctype[0]
    make_access_log(
		doctype=_doctype,
		file_type=file_type,
		columns=select_columns,
		filters=filters,
		method=parent_doctype,
	)
    
    template_bool = template
    if isinstance(template, str):
        template_bool = template.lower() == "true"
        
    export_without_column_meta_bool = export_without_column_meta
    if isinstance(export_without_column_meta, str):
        export_without_column_meta_bool = export_without_column_meta.lower() == "true"
    
    exporter = DataExporter(
		doctype=doctype,
		parent_doctype=parent_doctype,
		all_doctypes=all_doctypes,
		with_data=with_data,
		select_columns=select_columns,
		file_type=file_type,
		template=template_bool,
		filters=filters,
		export_without_column_meta=export_without_column_meta_bool,
	)
    exporter.add_data = types.MethodType(add_data_custom, exporter)
    exporter.build_response()
def add_data_custom(self):
    from frappe.query_builder import DocType
    if self.template and not self.with_data:
        return

    frappe.permissions.can_export(self.parent_doctype, raise_exception=True)

    # sort nested set doctypes by `lft asc`
    order_by = None
    table_columns = frappe.db.get_table_columns(self.parent_doctype)
    if "lft" in table_columns and "rgt" in table_columns:
        order_by = f"`tab{self.parent_doctype}`.`lft` asc"
    # get permitted data only
    self.data = frappe.get_list(
        self.doctype, fields=["*"], filters=self.filters, limit_page_length=None, order_by=order_by
    )

    for doc in self.data:
        op = self.docs_to_export.get("op")
        names = self.docs_to_export.get("name")

        if names and op:
            if op == "=" and doc.name not in names:
                continue
            elif op == "!=" and doc.name in names:
                continue
        elif names:
            try:
                sflags = self.docs_to_export.get("flags", "I,U").upper()
                flags = 0
                for a in re.split(r"\W+", sflags):
                    flags = flags | reflags.get(a, 0)

                c = re.compile(names, flags)
                m = c.match(doc.name)
                if not m:
                    continue
            except Exception:
                if doc.name not in names:
                    continue
        # add main table
        rows = []

        self.add_data_row(rows, self.doctype, None, doc, 0)

        if self.all_doctypes:
            # add child tables
            for c in self.child_doctypes:
                if is_virtual_doctype(c["doctype"]):
                    continue
                child_doctype_table = DocType(c["doctype"])
                data_row = (
                    frappe.qb.from_(child_doctype_table)
                    .select("*")
                    .where(child_doctype_table.parent == doc.name)
                    .where(child_doctype_table.parentfield == c["parentfield"])
                    .orderby(child_doctype_table.idx)
                )
                for ci, child in enumerate(data_row.run(as_dict=True)):
                    self.add_data_row(rows, c["doctype"], c["parentfield"], child, ci)
        for row in rows:
            is_only_blank = (
                len(row) > 0 and
                all(isinstance(v, str) and v.strip() == "" for v in row)
            )
            if not is_only_blank:
                self.writer.writerow(row)