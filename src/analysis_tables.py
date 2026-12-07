
import customtkinter as ctk
from tkinter import ttk


class AnalysisTables:

    def __init__(self, component_parent, supplier_parent, on_supplier_open):

        self.context = None
        self.supplier_records = {}

        self.on_supplier_open = on_supplier_open
        self.component_tab = ctk.CTkFrame(component_parent, fg_color="#1E293B")
        self.supplier_tab = ctk.CTkFrame(supplier_parent, fg_color="#1E293B")
        for panel in (self.component_tab, self.supplier_tab):
            panel.pack(fill="both", expand=True, padx=15, pady=15)

        self.configure_style()
        self.build_component_table()
        self.build_supplier_table()

    def configure_style(self):

        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            "Analysis.Treeview",
            background="#1E293B",
            fieldbackground="#1E293B",
            foreground="#E2E8F0",
            rowheight=32,
            borderwidth=0,
            font=("Segoe UI", 10)
        )

        style.configure(
            "Analysis.Treeview.Heading",
            background="#334155",
            foreground="#FFFFFF",
            font=("Segoe UI", 10, "bold"),
            relief="flat"
        )

        style.map(
            "Analysis.Treeview",
            background=[("selected", "#2563EB")],
            foreground=[("selected", "#FFFFFF")]
        )

    def create_table(self, parent, columns):

        frame = ctk.CTkFrame(
            parent,
            fg_color="transparent"
        )

        frame.pack(
            fill="both",
            expand=True,
            padx=5,
            pady=10
        )

        frame.grid_columnconfigure(0, weight=1)
        frame.grid_rowconfigure(0, weight=1)

        table = ttk.Treeview(
            frame,
            columns=[c[0] for c in columns],
            show="headings",
            height=12,
            style="Analysis.Treeview"
        )

        for key, title, width in columns:

            table.heading(key, text=title)

            table.column(
                key,
                width=width,
                minwidth=70,
                anchor="w",
                stretch=False
            )

        vertical = ttk.Scrollbar(
            frame,
            orient="vertical",
            command=table.yview
        )

        horizontal = ttk.Scrollbar(
            frame,
            orient="horizontal",
            command=table.xview
        )

        table.configure(
            yscrollcommand=vertical.set,
            xscrollcommand=horizontal.set
        )

        table.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

        vertical.grid(
            row=0,
            column=1,
            sticky="ns"
        )

        horizontal.grid(
            row=1,
            column=0,
            sticky="ew"
        )

        table.tag_configure(
            "increase",
            foreground="#F87171"
        )

        table.tag_configure(
            "decrease",
            foreground="#4ADE80"
        )

        table.tag_configure(
            "high",
            foreground="#4ADE80"
        )

        table.tag_configure(
            "medium",
            foreground="#FBBF24"
        )

        table.tag_configure(
            "unverified",
            foreground="#F87171"
        )

        return table

    def build_component_table(self):

        ctk.CTkLabel(
            self.component_tab,
            text="Component-Level Cost Analysis",
            font=("Segoe UI", 18, "bold")
        ).pack(anchor="w", padx=10, pady=10)

        ctk.CTkLabel(
            self.component_tab,
            text="Ranked by absolute cost change. "
                 "Double-click a component to inspect suppliers.",
            text_color="#94A3B8"
        ).pack(anchor="w", padx=10)

        self.component_table = self.create_table(
            self.component_tab,
            [
                ("id", "Material ID", 100),
                ("name", "Component", 260),
                ("old", "Historical RM", 120),
                ("current", "Current RM", 120),
                ("change", "Change RM", 120),
                ("price", "Price Effect", 120),
                ("fx", "FX Effect", 120),
                ("residual", "Residual", 110),
                ("suppliers", "Suppliers", 90)
            ]
        )

        self.component_table.bind(
            "<Double-1>",
            self.inspect_component
        )

    def build_supplier_table(self):

        ctk.CTkLabel(
            self.supplier_tab,
            text="Supplier Evidence Analysis",
            font=("Segoe UI", 18, "bold")
        ).pack(anchor="w", padx=10, pady=10)

        self.filter_selector = ctk.CTkComboBox(
            self.supplier_tab,
            values=["All Components"],
            command=self.filter_suppliers,
            state="readonly",
            height=38
        )

        self.filter_selector.pack(
            fill="x",
            padx=10,
            pady=5
        )

        self.supplier_table = self.create_table(
            self.supplier_tab,
            [
                ("material", "Material ID", 100),
                ("vendor", "Vendor ID", 100),
                ("supplier", "Supplier", 250),
                ("currency", "Currency", 80),
                ("price", "Price Effect RM", 130),
                ("fx", "FX Effect RM", 120),
                ("confidence", "Confidence", 120),
                ("status", "Evidence Status", 270)
            ]
        )

        self.supplier_table.bind(
            "<<TreeviewSelect>>",
            self.show_supplier_details
        )

        self.evidence_count = ctk.CTkLabel(
            self.supplier_tab,
            text="",
            text_color="#94A3B8"
        )

        self.evidence_count.pack(
            anchor="w",
            padx=10,
            pady=5
        )

        ctk.CTkLabel(
            self.supplier_tab,
            text="Selected Supplier Evidence",
            font=("Segoe UI", 16, "bold")
        ).pack(anchor="w", padx=10, pady=10)

        self.details = ctk.CTkTextbox(
            self.supplier_tab,
            height=260,
            fg_color="#0F172A",
            font=("Consolas", 12),
            wrap="word"
        )

        self.details.pack(
            fill="both",
            expand=True,
            padx=10,
            pady=10
        )

        self.set_details(
            "Select a supplier to inspect its evidence."
        )

    def set_details(self, text):

        self.details.configure(state="normal")
        self.details.delete("1.0", "end")
        self.details.insert("1.0", text)
        self.details.configure(state="disabled")

    def clear_table(self, table):

        for item in table.get_children():
            table.delete(item)

    def update(self, context):

        self.context = context

        self.clear_table(self.component_table)

        components = sorted(
            context["components"],
            key=lambda c: abs(c["cost_change_myr"]),
            reverse=True
        )

        self.component_filters = {
            "All Components": None
        }

        for component in components:

            component_id = component["component_id"]
            description = component["description"]
            change = component["cost_change_myr"]

            label = f"{component_id} - {description}"

            self.component_filters[label] = component_id

            tag = (
                "increase" if change > 0
                else "decrease" if change < 0
                else ""
            )

            self.component_table.insert(
                "",
                "end",
                iid=component_id,
                values=(
                    component_id,
                    description,
                    f"{component['historical_cost_myr']:.4f}",
                    f"{component['current_cost_myr']:.4f}",
                    f"{change:+.4f}",
                    f"{component['supplier_price_effect_myr']:+.4f}",
                    f"{component['fx_effect_myr']:+.4f}",
                    f"{component['precision_residual_myr']:+.4f}",
                    component["supplier_count"]
                ),
                tags=(tag,)
            )

        self.filter_selector.configure(
            values=list(self.component_filters.keys())
        )

        self.filter_selector.set("All Components")

        self.filter_suppliers("All Components")

    def filter_suppliers(self, selection):

        self.clear_table(self.supplier_table)
        self.supplier_records = {}

        if self.context is None:
            return

        selected_id = self.component_filters.get(
            selection
        )

        count = 0

        for component in self.context["components"]:

            component_id = component["component_id"]

            if (
                selected_id is not None
                and component_id != selected_id
            ):
                continue

            for supplier in component["suppliers"]:

                confidence = supplier[
                    "evidence_confidence"
                ]

                tag = (
                    "high" if confidence == "HIGH"
                    else "medium" if confidence == "MEDIUM"
                    else "unverified"
                    if confidence == "UNVERIFIED"
                    else ""
                )

                row_id = str(count)

                self.supplier_records[row_id] = (
                    component,
                    supplier
                )

                self.supplier_table.insert(
                    "",
                    "end",
                    iid=row_id,
                    values=(
                        component_id,
                        supplier["vendor_id"],
                        supplier["supplier_name"],
                        supplier["currency"],
                        f"{supplier['weighted_price_effect_myr']:+.4f}",
                        f"{supplier['weighted_fx_effect_myr']:+.4f}",
                        confidence,
                        supplier["evidence_status"]
                    ),
                    tags=(tag,)
                )

                count += 1

        self.evidence_count.configure(
            text=f"{count} supplier records displayed"
        )

        self.set_details(
            "Select a supplier to inspect its evidence."
        )

    def inspect_component(self, event):

        component_id = self.component_table.identify_row(
            event.y
        )

        if not component_id:
            return

        for label, value in self.component_filters.items():

            if value == component_id:

                self.filter_selector.set(label)
                self.filter_suppliers(label)
                self.on_supplier_open()

                break

    def show_supplier_details(self, event=None):

        selected = self.supplier_table.selection()

        if not selected:
            return

        record = self.supplier_records.get(selected[0])

        if record is None:
            return

        component, supplier = record

        source = supplier.get("evidence_source") or {}
        historical = supplier.get("historical_source") or {}
        current = supplier.get("current_price_source") or {}

        reason = supplier.get("supplier_reported_reason")

        if not reason:
            reason = (
                "No usable supplier reason. "
                "Refer to the evidence status."
            )

        text = (
            f"COMPONENT: {component['description']}\n"
            f"Material ID: {component['component_id']}\n"
            f"Supplier: {supplier['supplier_name']}\n"
            f"Vendor ID: {supplier['vendor_id']}\n"
            f"Currency: {supplier['currency']}\n\n"

            "PRICE AND FX ANALYSIS\n"
            f"Historical normalized price: "
            f"{supplier['historical_normalized_price']:.6f}\n"
            f"Current normalized price: "
            f"{supplier['current_normalized_price']:.6f}\n"
            f"Historical FX rate: "
            f"{supplier['historical_fx_rate']:.6f}\n"
            f"Current FX rate: "
            f"{supplier['current_fx_rate']:.6f}\n"
            f"Weighted price effect: RM "
            f"{supplier['weighted_price_effect_myr']:+.4f}\n"
            f"Weighted FX effect: RM "
            f"{supplier['weighted_fx_effect_myr']:+.4f}\n\n"

            "SUPPLIER-REPORTED EVIDENCE\n"
            f"Status: {supplier['evidence_status']}\n"
            f"Confidence: {supplier['evidence_confidence']}\n"
            f"Reported reason: {reason}\n\n"

            "EVIDENCE SOURCE\n"
            f"File: {source.get('file') or 'Unavailable'}\n"
            f"Sheet: {source.get('sheet') or 'Unavailable'}\n"
            f"Row: {source.get('row') or 'Unavailable'}\n"
            f"Effective date: "
            f"{source.get('effective_date') or 'Unavailable'}\n\n"

            "HISTORICAL SOURCE\n"
            f"File: {historical.get('file')}\n"
            f"Sheet: {historical.get('sheet')}\n"
            f"Row: {historical.get('row')}\n\n"

            "CURRENT SAP SOURCE\n"
            f"File: {current.get('file')}\n"
            f"Valid from: {current.get('valid_from')}\n\n"

            "LIMITATIONS\n"
            "Supplier reasons are reported claims, "
            "not independently verified causes.\n"
            "Medium confidence indicates an inferred "
            "pricing quantity."
        )

        self.set_details(text)
