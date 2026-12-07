
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg


BACKGROUND = "#1E293B"
TEXT = "#E2E8F0"
GRID = "#334155"
BLUE = "#60A5FA"
RED = "#F87171"
GREEN = "#4ADE80"
YELLOW = "#FBBF24"


class CostCharts:

    def __init__(self, parent):

        self.figure = Figure(
            figsize=(10, 8),
            dpi=100,
            facecolor=BACKGROUND
        )

        self.ax1 = self.figure.add_subplot(221)
        self.ax2 = self.figure.add_subplot(222)
        self.ax3 = self.figure.add_subplot(212)

        self.canvas = FigureCanvasTkAgg(
            self.figure,
            master=parent
        )

        self.canvas.get_tk_widget().pack(
            fill="both",
            expand=True,
            padx=10,
            pady=10
        )

    def style_axis(self, ax, title):

        ax.set_facecolor(BACKGROUND)

        ax.set_title(
            title,
            color=TEXT,
            fontsize=12,
            fontweight="bold",
            pad=15
        )

        ax.tick_params(
            colors=TEXT,
            labelsize=9
        )

        ax.xaxis.label.set_color(TEXT)
        ax.yaxis.label.set_color(TEXT)

        for spine in ax.spines.values():
            spine.set_color(GRID)

        ax.set_axisbelow(True)

    def update(self, context):

        summary = context["cost_summary"]

        for ax in [self.ax1, self.ax2, self.ax3]:
            ax.clear()

        # CHART 1: HISTORICAL VS CURRENT

        costs = [
            summary["historical_total_myr"],
            summary["current_total_myr"]
        ]

        bars = self.ax1.bar(
            ["FY2025", "Current 2026"],
            costs,
            color=[BLUE, YELLOW],
            width=0.5
        )

        self.style_axis(
            self.ax1,
            "Historical vs Current Cost"
        )

        self.ax1.set_ylabel("MYR")
        self.ax1.set_ylim(0, max(costs) * 1.20)

        self.ax1.bar_label(
            bars,
            fmt="%.4f",
            padding=5,
            color=TEXT,
            fontsize=10
        )

        self.ax1.grid(
            axis="y",
            color=GRID,
            alpha=0.5
        )

        # CHART 2: COST CONTRIBUTIONS

        effects = [
            summary["supplier_price_effect_myr"],
            summary["fx_effect_myr"],
            summary["supplier_mix_effect_myr"],
            summary["precision_residual_myr"]
        ]

        bars = self.ax2.bar(
            ["Price", "FX", "Mix", "Residual"],
            effects,
            color=[BLUE, YELLOW, GREEN, "#94A3B8"],
            width=0.55
        )

        self.style_axis(
            self.ax2,
            "Cost Change Contributions"
        )

        self.ax2.set_ylabel("MYR")
        self.ax2.margins(y=0.25)

        self.ax2.bar_label(
            bars,
            fmt="%+.4f",
            padding=4,
            color=TEXT,
            fontsize=9
        )

        self.ax2.axhline(
            0,
            color=TEXT,
            linewidth=0.7
        )

        self.ax2.grid(
            axis="y",
            color=GRID,
            alpha=0.5
        )

        # CHART 3: TOP FIVE COST DRIVERS

        components = sorted(
            context["components"],
            key=lambda c: abs(c["cost_change_myr"]),
            reverse=True
        )[:5]

        names = [
            f"{c['component_id']} - {c['description']}"
            for c in components
        ]

        changes = [
            c["cost_change_myr"]
            for c in components
        ]

        colors = [
            RED if value > 0
            else GREEN if value < 0
            else "#94A3B8"
            for value in changes
        ]

        bars = self.ax3.barh(
            names,
            changes,
            color=colors,
            height=0.5
        )

        self.style_axis(
            self.ax3,
            "Top Five Component Cost Drivers"
        )

        self.ax3.invert_yaxis()
        self.ax3.set_xlabel("Cost Change (MYR)")
        self.ax3.margins(x=0.25)

        self.ax3.bar_label(
            bars,
            fmt="%+.4f",
            padding=5,
            color=TEXT,
            fontsize=10
        )

        self.ax3.axvline(
            0,
            color=TEXT,
            linewidth=0.7
        )

        self.ax3.grid(
            axis="x",
            color=GRID,
            alpha=0.5
        )

        self.figure.tight_layout(pad=2.5)
        self.canvas.draw_idle()
