
import json
import customtkinter as ctk

from explain import load_context
from charts import CostCharts
from analysis_tables import AnalysisTables
from ai_panel import AIExplanationPanel

from runtime_paths import CONTEXT_DIR
from tkinter import messagebox

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class PriceChangeApp(ctk.CTk):

    def __init__(self):

        super().__init__()

        self.title(
            "Randicor Epic | AI Price Change Explainer"
        )

        self.geometry("1200x800")
        self.minsize(1000, 650)
        self.configure(fg_color="#101827")

        self.products = self.load_products()
        self.current_context = None
        self.metric_labels = {}

        self.build_interface()

        first_product = list(self.products.keys())[0]

        self.product_selector.set(first_product)
        self.select_product(first_product)

    def load_products(self):

        products = {}

        for path in sorted(CONTEXT_DIR.glob("*.json")):

            if not path.stem.isdigit():
                continue

            with open(path, encoding="utf-8") as file:
                context = json.load(file)

            label = (
                f"{context['product_id']} - "
                f"{context['product_name']}"
            )

            products[label] = context["product_id"]

        if not products:
            raise RuntimeError("No product data found.")

        return products

    def build_interface(self):

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # SIDEBAR

        self.sidebar = ctk.CTkFrame(
            self,
            width=240,
            corner_radius=0,
            fg_color="#0B1120"
        )

        self.sidebar.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

        self.sidebar.grid_propagate(False)

        ctk.CTkLabel(
            self.sidebar,
            text="RANDICOR EPIC",
            font=("Segoe UI", 22, "bold"),
            text_color="#60A5FA"
        ).pack(pady=(35, 5))

        ctk.CTkLabel(
            self.sidebar,
            text="AI Price Change Explainer",
            font=("Segoe UI", 12),
            text_color="#94A3B8"
        ).pack(pady=(0, 35))

        ctk.CTkLabel(
            self.sidebar,
            text="PROCUREMENT SYSTEM",
            font=("Segoe UI", 11, "bold"),
            text_color="#64748B"
        ).pack(pady=10)

        self.nav_buttons = {}
        for name in ("Cost Dashboard", "Component Analysis",
                     "Supplier Evidence", "AI Explanation"):
            button = ctk.CTkButton(
                self.sidebar, text=name, height=42,
                fg_color="#1E293B", hover_color="#334155",
                command=lambda page=name: self.show_page(page)
            )
            button.pack(fill="x", padx=20, pady=6)
            self.nav_buttons[name] = button

        ctk.CTkLabel(
            self.sidebar,
            text="Scenario 1 | Version 0.1",
            font=("Segoe UI", 11),
            text_color="#64748B"
        ).pack(side="bottom", pady=25)

        # MAIN CONTENT

        self.main = ctk.CTkFrame(self, fg_color="#101827", corner_radius=0)
        self.main.grid(row=0, column=1, sticky="nsew", padx=15, pady=15)
        self.page_title = ctk.CTkLabel(
            self.main, text="Cost Analysis Dashboard",
            font=("Segoe UI", 28, "bold")
        )
        self.page_title.pack(anchor="w", padx=15, pady=(15, 5))

        # PRODUCT SELECTION

        ctk.CTkLabel(
            self.main,
            text="Select Product",
            font=("Segoe UI", 14, "bold")
        ).pack(anchor="w", padx=15)

        self.product_selector = ctk.CTkComboBox(
            self.main,
            values=list(self.products.keys()),
            command=self.select_product,
            state="readonly",
            height=42,
            font=("Segoe UI", 13)
        )

        self.product_selector.pack(
            fill="x",
            padx=15,
            pady=(5, 20)
        )

        self.page_host = ctk.CTkFrame(self.main, fg_color="transparent")
        self.page_host.pack(fill="both", expand=True)
        self.page_host.grid_rowconfigure(0, weight=1)
        self.page_host.grid_columnconfigure(0, weight=1)
        self.dashboard_page = ctk.CTkScrollableFrame(
            self.page_host, fg_color="#101827")
        self.component_page = ctk.CTkScrollableFrame(
            self.page_host, fg_color="#101827")
        self.supplier_page = ctk.CTkScrollableFrame(
            self.page_host, fg_color="#101827")
        self.ai_page = ctk.CTkScrollableFrame(
            self.page_host, fg_color="#101827")
        self.pages = {
            "Cost Dashboard": self.dashboard_page,
            "Component Analysis": self.component_page,
            "Supplier Evidence": self.supplier_page,
            "AI Explanation": self.ai_page,
        }
        for page in self.pages.values():
            page.grid(row=0, column=0, sticky="nsew")

        # METRIC CARDS

        cards = ctk.CTkFrame(
            self.dashboard_page,
            fg_color="transparent"
        )

        cards.pack(fill="x", padx=8)

        for column in range(2):
            cards.grid_columnconfigure(column, weight=1)

        metrics = [
            ("historical", "Historical BOM Cost"),
            ("current", "Current BOM Cost"),
            ("change", "Net Cost Change"),
            ("coverage", "Supplier Evidence Coverage")
        ]

        for index, (key, title) in enumerate(metrics):

            card = ctk.CTkFrame(
                cards,
                fg_color="#1E293B",
                corner_radius=12,
                height=110
            )

            card.grid(
                row=index // 2,
                column=index % 2,
                sticky="nsew",
                padx=7,
                pady=7
            )

            ctk.CTkLabel(
                card,
                text=title,
                text_color="#94A3B8",
                font=("Segoe UI", 13)
            ).pack(anchor="w", padx=20, pady=(18, 5))

            label = ctk.CTkLabel(
                card,
                text="--",
                font=("Segoe UI", 26, "bold")
            )

            label.pack(
                anchor="w",
                padx=20,
                pady=(0, 18)
            )

            self.metric_labels[key] = label

        # COST BREAKDOWN

        self.breakdown_frame = ctk.CTkFrame(
            self.dashboard_page,
            fg_color="#1E293B",
            corner_radius=12
        )

        self.breakdown_frame.pack(
            fill="x",
            padx=15,
            pady=15
        )

        ctk.CTkLabel(
            self.breakdown_frame,
            text="Cost Change Breakdown",
            font=("Segoe UI", 18, "bold")
        ).pack(anchor="w", padx=20, pady=15)

        self.breakdown_labels = {}

        for key, title in [
            ("price", "Supplier Price Effect"),
            ("fx", "Foreign Exchange Effect"),
            ("mix", "Supplier Mix Effect"),
            ("residual", "Precision Residual")
        ]:

            row = ctk.CTkFrame(
                self.breakdown_frame,
                fg_color="transparent"
            )

            row.pack(fill="x", padx=20, pady=5)

            ctk.CTkLabel(
                row,
                text=title,
                font=("Segoe UI", 14)
            ).pack(side="left")

            label = ctk.CTkLabel(
                row,
                text="--",
                font=("Segoe UI", 15, "bold")
            )

            label.pack(side="right")

            self.breakdown_labels[key] = label

        # COST VISUALIZATION CHARTS

        self.chart_frame = ctk.CTkFrame(
            self.dashboard_page,
            fg_color="#1E293B",
            corner_radius=12
        )

        self.chart_frame.pack(
            fill="x",
            padx=15,
            pady=15
        )

        ctk.CTkLabel(
            self.chart_frame,
            text="Cost Visualization",
            font=("Segoe UI", 18, "bold")
        ).pack(anchor="w", padx=20, pady=15)

        self.charts = CostCharts(self.chart_frame)
        # COMPONENT AND SUPPLIER ANALYSIS

        self.analysis_tables = AnalysisTables(self.component_page, self.supplier_page,
                                             on_supplier_open=lambda: self.show_page("Supplier Evidence"))
        # AI EXPLANATION PANEL

        self.ai_panel = AIExplanationPanel(self.ai_page)

        self.status_label = ctk.CTkLabel(
            self.main,
            text="System ready",
            text_color="#4ADE80",
            font=("Segoe UI", 12)
        )

        self.status_label.pack(
            anchor="w",
            padx=15,
            pady=15
        )

        self.show_page("Cost Dashboard")

    def show_page(self, name):
        for label, page in self.pages.items():
            if label == name:
                page.grid(row=0, column=0, sticky="nsew")
            else:
                page.grid_forget()
        self.page_title.configure(text=("Cost Analysis Dashboard"
                                        if name == "Cost Dashboard" else name))
        for label, button in self.nav_buttons.items():
            button.configure(fg_color="#2563EB" if label == name else "#1E293B")

    def show_dashboard(self):
        self.show_page("Cost Dashboard")

    def select_product(self, selection):

        product_id = self.products[selection]

        context = load_context(product_id)

        self.current_context = context

        summary = context["cost_summary"]
        evidence = context["evidence_summary"]

        self.metric_labels["historical"].configure(
            text=f"RM {summary['historical_total_myr']:.4f}"
        )

        self.metric_labels["current"].configure(
            text=f"RM {summary['current_total_myr']:.4f}"
        )

        change = summary["total_cost_change_myr"]
        percentage = summary["cost_change_pct"]

        self.metric_labels["change"].configure(
            text=f"RM {change:+.4f} ({percentage:+.2f}%)",
            text_color=(
                "#F87171" if change > 0
                else "#4ADE80" if change < 0
                else "#FFFFFF"
            )
        )

        self.metric_labels["coverage"].configure(
            text=f"{evidence['usable_reason_coverage_pct']:.2f}%",
            text_color="#4ADE80"
        )

        breakdown = {
            "price": summary["supplier_price_effect_myr"],
            "fx": summary["fx_effect_myr"],
            "mix": summary["supplier_mix_effect_myr"],
            "residual": summary["precision_residual_myr"]
        }

        for key, value in breakdown.items():

            self.breakdown_labels[key].configure(
                text=f"RM {value:+.4f}"
            )
        self.charts.update(context)
        self.analysis_tables.update(context)
        self.ai_panel.update(context)
        self.status_label.configure(
            text=(
                f"Product {product_id} loaded successfully | "
                f"{len(context['components'])} components"
            )
        )


if __name__ == "__main__":

    if not any(p.stem.isdigit() for p in CONTEXT_DIR.glob("*.json")):
        messagebox.showerror("Product data missing",
            f"Place authorized product JSON files in:\n{CONTEXT_DIR}")
    else:
        app = PriceChangeApp()
        app.mainloop()
