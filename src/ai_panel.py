
import threading
import queue
import customtkinter as ctk

from report_export import export_report as save_report
from report_renderer import render_report
from tkinter import messagebox, filedialog
from pathlib import Path
from datetime import datetime
from explain import practice_explanation, build_prompt
from ai_provider import generate_response, AIResponseError


class AIExplanationPanel:

    def __init__(self, parent):

        self.context = None
        self.generated_report = ""
        self.generated_product_id = None
        self.generated_provider = None

        self.busy = False
        self.results = queue.Queue()

        self.frame = ctk.CTkFrame(
            parent,
            fg_color="#1E293B",
            corner_radius=12
        )

        self.frame.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=15
        )

        self.build_interface()

    def build_interface(self):

        ctk.CTkLabel(
            self.frame,
            text="AI Price Change Explanation",
            font=("Segoe UI", 22, "bold")
        ).pack(anchor="w", padx=20, pady=(20, 5))

        ctk.CTkLabel(
            self.frame,
            text="Generate evidence-grounded procurement analysis.",
            text_color="#94A3B8"
        ).pack(anchor="w", padx=20, pady=(0, 15))

        self.product_label = ctk.CTkLabel(
            self.frame,
            text="No product selected",
            font=("Segoe UI", 16, "bold"),
            text_color="#60A5FA"
        )

        self.product_label.pack(
            anchor="w",
            padx=20,
            pady=10
        )

        self.mode_selector = ctk.CTkSegmentedButton(
            self.frame,
            values=["Practice Mode", "Live AI Mode"],
            command=self.change_mode,
            height=38
        )

        self.mode_selector.pack(
            fill="x",
            padx=20,
            pady=10
        )

        self.mode_selector.set("Practice Mode")

        self.mode_description = ctk.CTkLabel(
            self.frame,
            text="Practice mode operates offline without API charges.",
            text_color="#94A3B8",
            wraplength=650
        )

        self.mode_description.pack(
            anchor="w",
            padx=20,
            pady=5
        )

        self.generate_button = ctk.CTkButton(
            self.frame,
            text="Generate AI Explanation",
            command=self.start_generation,
            height=45,
            font=("Segoe UI", 15, "bold"),
            fg_color="#2563EB"
        )

        self.generate_button.pack(
            fill="x",
            padx=20,
            pady=15
        )

        self.export_button = ctk.CTkButton(
            self.frame,
            text="Export Generated Report",
            command=self.export_report,
            height=40,
            fg_color="#059669",
            hover_color="#047857",
            state="disabled"
        )

        self.export_button.pack(
            fill="x",
            padx=20,
            pady=(0, 10)
        )

        self.progress = ctk.CTkProgressBar(
            self.frame,
            mode="determinate"
        )

        self.progress.pack(
            fill="x",
            padx=20,
            pady=5
        )

        self.progress.set(0)

        self.status = ctk.CTkLabel(
            self.frame,
            text="Ready to generate explanation",
            text_color="#94A3B8"
        )

        self.status.pack(
            anchor="w",
            padx=20,
            pady=5
        )

        self.report_box = ctk.CTkTextbox(
            self.frame,
            height=500,
            fg_color="#0F172A",
            text_color="#E2E8F0",
            font=("Segoe UI", 13),
            wrap="word"
        )

        self.report_box.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=(10, 20)
        )

        self.set_report(
            "Select a product and click "
            "Generate AI Explanation."
        )


    def export_report(self):

        if (
            self.busy
            or not self.generated_report
            or self.context is None
            or self.generated_product_id
            != self.context["product_id"]
        ):

            messagebox.showwarning(
                "No Report Available",
                "Generate an explanation for the "
                "selected product before exporting."
            )

            return

        timestamp = datetime.now().strftime(
            "%Y%m%d_%H%M%S"
        )

        mode = (
            "practice"
            if self.generated_provider == "fake"
            else "live"
        )

        filename = (
            f"Randicor_{self.generated_product_id}_"
            f"{mode}_{timestamp}"
        )

        path = filedialog.asksaveasfilename(
            title="Export Procurement Report",
            initialfile=filename,
            defaultextension=".pdf",
            filetypes=[
                ("PDF Report", "*.pdf"),
                ("Word Report", "*.docx"),
                ("Markdown Report", "*.md"),
                ("Text Report", "*.txt")
            ]
        )

        if not path:
            return

        try:

            destination = Path(path)

            if destination.suffix.lower() not in (
                ".txt", ".md", ".pdf", ".docx"
            ):
                raise ValueError(
                    "Unsupported report format."
                )

            header = (
                "RANDICOR EPIC SDN BHD\n"
                "AI PRICE CHANGE EXPLAINER\n"
                "PROCUREMENT ANALYSIS REPORT\n"
                + "=" * 60 + "\n\n"
                f"Product ID: "
                f"{self.generated_product_id}\n"
                f"Product: "
                f"{self.context['product_name']}\n"
                f"Generation mode: {mode.upper()}\n"
                f"Exported: "
                f"{datetime.now():%Y-%m-%d %H:%M:%S}\n"
                f"Currency: MYR\n\n"
                + "=" * 60 + "\n\n"
            )

            save_report(
                destination,
                header + self.generated_report
            )

            messagebox.showinfo(
                "Export Successful",
                f"Report saved successfully:\n\n"
                f"{destination}"
            )

        except Exception as error:

            messagebox.showerror(
                "Export Failed",
                f"Unable to export report.\n\n"
                f"{type(error).__name__}"
            )


    def set_report(self, text):

        render_report(self.report_box, text)

    def change_mode(self, selection):

        if selection == "Live AI Mode":

            self.mode_description.configure(
                text=(
                    "Live mode sends product costing and "
                    "supplier evidence to the configured "
                    "AI provider. API charges may apply."
                ),
                text_color="#FBBF24"
            )

        else:

            self.mode_description.configure(
                text=(
                    "Practice mode operates offline "
                    "without API charges."
                ),
                text_color="#94A3B8"
            )

    def update(self, context):

        self.context = context

        self.product_label.configure(
            text=(
                f"{context['product_id']} - "
                f"{context['product_name']}"
            )
        )

        self.generated_report = ""
        self.generated_product_id = None
        self.generated_provider = None
        self.export_button.configure(
            state="disabled"
        )

        if self.busy:

            self.set_report(
                "A previous generation is still running. "
                "Please wait before generating another report."
            )

        else:

            self.set_report(
                "Product selected. Click Generate AI "
                "Explanation to begin."
            )

            self.status.configure(
                text="Ready to generate explanation",
                text_color="#94A3B8"
            )

    def start_generation(self):

        if self.busy or self.context is None:
            return

        mode = self.mode_selector.get()

        provider = (
            "openai"
            if mode == "Live AI Mode"
            else "fake"
        )

        if provider == "openai":

            confirmed = messagebox.askyesno(
                "Confirm Live AI Generation",
                "This request will send product costing "
                "and supplier evidence to the AI provider.\n\n"
                "API charges may apply.\n\n"
                "Continue only if you are authorized "
                "to share this data."
            )

            if not confirmed:
                return

        context = self.context

        self.busy = True
        self.generated_report = ""
        self.generated_product_id = None
        self.generated_provider = None
        self.export_button.configure(
            state="disabled"
        )

        self.generate_button.configure(
            state="disabled",
            text="Generating Explanation..."
        )

        self.mode_selector.configure(
            state="disabled"
        )

        self.status.configure(
            text="Processing explanation. Please wait...",
            text_color="#FBBF24"
        )

        self.set_report(
            "Generating explanation for "
            f"{context['product_name']}..."
        )

        self.progress.configure(mode="indeterminate")
        self.progress.start()

        worker = threading.Thread(
            target=self.generate_worker,
            args=(context, provider),
            daemon=True
        )

        worker.start()

        self.frame.after(
            100,
            self.poll_results
        )

    def generate_worker(self, context, provider):

        product_id = context["product_id"]

        try:

            if provider == "fake":

                report = practice_explanation(context)

            else:

                prompt = build_prompt(context)

                report = generate_response(
                    prompt,
                    provider=provider
                )

            self.results.put(
                (
                    "success",
                    product_id,
                    provider,
                    report
                )
            )

        except Exception as error:

            self.results.put(
                (
                    "error",
                    product_id,
                    provider,
                    str(error) if isinstance(error, AIResponseError) else type(error).__name__
                )
            )

    def poll_results(self):

        try:

            result = self.results.get_nowait()

        except queue.Empty:

            self.frame.after(
                100,
                self.poll_results
            )

            return

        self.finish_generation(*result)

    def finish_generation(
        self,
        status,
        product_id,
        provider,
        content
    ):

        self.busy = False

        self.progress.stop()
        self.progress.configure(mode="determinate")
        self.progress.set(0)

        self.generate_button.configure(
            state="normal",
            text="Generate AI Explanation"
        )

        self.mode_selector.configure(
            state="normal"
        )

        if self.context["product_id"] != product_id:

            self.set_report(
                f"Generation for product {product_id} "
                "has finished, but the selected product "
                "has changed.\n\n"
                "Generate a new explanation for the "
                "currently selected product."
            )

            self.status.configure(
                text="Ready for selected product",
                text_color="#94A3B8"
            )

            return

        if status == "success":

            self.generated_report = content
            self.generated_product_id = product_id
            self.generated_provider = provider
            self.export_button.configure(
                state="normal"
            )

            self.set_report(content)

            self.status.configure(
                text=(
                    "Explanation generated successfully "
                    f"| Product {product_id} | {provider}"
                ),
                text_color="#4ADE80"
            )

        else:

            self.set_report(
                f"Generation failed: {content}\n\n"
                "Check your API configuration, "
                "internet connection and provider availability."
            )

            self.status.configure(
                text="Explanation generation failed",
                text_color="#F87171"
            )
