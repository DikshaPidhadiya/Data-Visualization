import tkinter as tk
from tkinter import filedialog, messagebox, ttk

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns


CHART_TYPES = ["line plot", "bar", "scatter", "box", "histogram", "pie", "heatmap", "all"]


class DataVisualizationApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Data Visualization Project")
        self.root.geometry("900x600")

        self.df: pd.DataFrame | None = None
        self.current_data_source = tk.StringVar(value="No data loaded")

        self.chart_type_var = tk.StringVar(value=CHART_TYPES[0])
        self.x_col_var = tk.StringVar()
        self.y_col_var = tk.StringVar()

        self._build_ui()

    def _build_ui(self) -> None:
        title = tk.Label(
            self.root,
            text="Data Visualization using Matplotlib",
            font=("Segoe UI", 18, "bold"),
            pady=10,
        )
        title.pack()

        source_frame = ttk.LabelFrame(self.root, text="Step 1: Provide Data", padding=10)
        source_frame.pack(fill="x", padx=15, pady=10)

        tk.Button(source_frame, text="Upload CSV", command=self.load_csv, width=20).grid(
            row=0, column=0, padx=5, pady=5, sticky="w"
        )
        tk.Button(
            source_frame,
            text="Use Manual Data",
            command=self.load_manual_data,
            width=20,
        ).grid(row=0, column=1, padx=5, pady=5, sticky="w")

        tk.Label(source_frame, textvariable=self.current_data_source, fg="blue").grid(
            row=1, column=0, columnspan=4, sticky="w", padx=5, pady=5
        )

        select_frame = ttk.LabelFrame(self.root, text="Step 2: Select Chart Options", padding=10)
        select_frame.pack(fill="x", padx=15, pady=10)

        tk.Label(select_frame, text="Chart Type:").grid(row=0, column=0, padx=5, pady=5, sticky="w")
        chart_menu = ttk.Combobox(
            select_frame,
            textvariable=self.chart_type_var,
            values=CHART_TYPES,
            state="readonly",
            width=20,
        )
        chart_menu.grid(row=0, column=1, padx=5, pady=5, sticky="w")

        tk.Label(select_frame, text="X Column:").grid(row=1, column=0, padx=5, pady=5, sticky="w")
        self.x_col_menu = ttk.Combobox(select_frame, textvariable=self.x_col_var, state="readonly", width=20)
        self.x_col_menu.grid(row=1, column=1, padx=5, pady=5, sticky="w")

        tk.Label(select_frame, text="Y Column:").grid(row=1, column=2, padx=5, pady=5, sticky="w")
        self.y_col_menu = ttk.Combobox(select_frame, textvariable=self.y_col_var, state="readonly", width=20)
        self.y_col_menu.grid(row=1, column=3, padx=5, pady=5, sticky="w")

        action_frame = ttk.Frame(self.root, padding=10)
        action_frame.pack(fill="x", padx=15)

        tk.Button(
            action_frame,
            text="Show Chart",
            command=self.show_chart,
            bg="#2c7be5",
            fg="white",
            width=18,
        ).pack(side="left", padx=5)

        tk.Button(
            action_frame,
            text="Preview Data",
            command=self.preview_data,
            width=18,
        ).pack(side="left", padx=5)

        instructions = (
            "Tips:\n"
            "1) Upload CSV or enter manual data first.\n"
            "2) Pick chart type and columns.\n"
            "3) Select 'all' to show line, bar, scatter, box, histogram, pie, and heatmap charts together."
        )
        tk.Label(self.root, text=instructions, justify="left", anchor="w", padx=20, pady=10).pack(fill="x")

    def load_csv(self) -> None:
        file_path = filedialog.askopenfilename(
            title="Select CSV File",
            filetypes=[("CSV files", "*.csv")],
        )
        if not file_path:
            return

        try:
            self.df = pd.read_csv(file_path)
        except Exception as exc:
            messagebox.showerror("Error", f"Failed to read CSV file.\n{exc}")
            return

        if self.df.empty:
            messagebox.showwarning("No Data", "CSV file is empty.")
            return

        self.current_data_source.set(f"Loaded: {file_path}")
        self.update_column_selectors()

    def load_manual_data(self) -> None:
        manual_window = tk.Toplevel(self.root)
        manual_window.title("Enter Manual Data")
        manual_window.geometry("650x420")

        tk.Label(
            manual_window,
            text="Enter X values (comma separated):",
            anchor="w",
        ).pack(fill="x", padx=12, pady=(12, 5))
        x_entry = tk.Text(manual_window, height=4)
        x_entry.pack(fill="x", padx=12)

        tk.Label(
            manual_window,
            text="Enter Y values (comma separated):",
            anchor="w",
        ).pack(fill="x", padx=12, pady=(12, 5))
        y_entry = tk.Text(manual_window, height=4)
        y_entry.pack(fill="x", padx=12)

        tk.Label(
            manual_window,
            text=(
                "Example:\n"
                "X: Jan,Feb,Mar,Apr\n"
                "Y: 12,20,16,30"
            ),
            justify="left",
            fg="gray",
        ).pack(fill="x", padx=12, pady=(10, 5))

        def save_manual_data() -> None:
            x_raw = x_entry.get("1.0", "end").strip()
            y_raw = y_entry.get("1.0", "end").strip()

            if not x_raw or not y_raw:
                messagebox.showwarning("Missing Data", "Please enter both X and Y values.")
                return

            x_values = [value.strip() for value in x_raw.split(",") if value.strip()]
            y_values_raw = [value.strip() for value in y_raw.split(",") if value.strip()]

            if len(x_values) != len(y_values_raw):
                messagebox.showwarning(
                    "Length Mismatch",
                    "X and Y must have the same number of values.",
                )
                return

            try:
                y_values = [float(value) for value in y_values_raw]
            except ValueError:
                messagebox.showwarning("Invalid Number", "Y values must be numeric.")
                return

            self.df = pd.DataFrame({"x": x_values, "y": y_values})
            self.current_data_source.set("Manual data loaded")
            self.update_column_selectors()
            manual_window.destroy()

        tk.Button(
            manual_window,
            text="Save Data",
            command=save_manual_data,
            bg="#2ca25f",
            fg="white",
            width=15,
        ).pack(pady=12)

    def update_column_selectors(self) -> None:
        if self.df is None or self.df.empty:
            return

        columns = list(self.df.columns)
        self.x_col_menu["values"] = columns
        self.y_col_menu["values"] = columns

        if columns:
            self.x_col_var.set(columns[0])
            if len(columns) > 1:
                self.y_col_var.set(columns[1])
            else:
                self.y_col_var.set(columns[0])

    def preview_data(self) -> None:
        if self.df is None or self.df.empty:
            messagebox.showinfo("No Data", "Please upload or enter data first.")
            return

        preview_window = tk.Toplevel(self.root)
        preview_window.title("Data Preview")
        preview_window.geometry("700x400")

        text = tk.Text(preview_window, wrap="none")
        text.pack(fill="both", expand=True)
        text.insert("1.0", self.df.head(30).to_string(index=False))
        text.config(state="disabled")

    def _validate_for_plot(self) -> tuple[str, str] | None:
        if self.df is None or self.df.empty:
            messagebox.showwarning("No Data", "Please upload or enter data first.")
            return None

        x_col = self.x_col_var.get()
        y_col = self.y_col_var.get()

        if x_col not in self.df.columns or y_col not in self.df.columns:
            messagebox.showwarning("Invalid Columns", "Please select valid X and Y columns.")
            return None

        return x_col, y_col

    def show_chart(self) -> None:
        chart_type = self.chart_type_var.get().lower()

        validated = self._validate_for_plot()
        if validated is None:
            return

        x_col, y_col = validated

        try:
            if chart_type == "all":
                self.plot_all_charts(x_col, y_col)
            else:
                self.plot_single_chart(chart_type, x_col, y_col)
        except Exception as exc:
            messagebox.showerror("Plot Error", f"Could not create chart.\n{exc}")

    def _get_numeric_series(self, col_name: str) -> pd.Series:
        return pd.to_numeric(self.df[col_name], errors="coerce")

    def _set_axis_labels(self, ax, x_col: str, y_col: str) -> None:
        ax.set_xlabel(x_col)
        ax.set_ylabel(y_col)
        for tick in ax.get_xticklabels():
            tick.set_rotation(30)

    def plot_single_chart(self, chart_type: str, x_col: str, y_col: str) -> None:
        fig, ax = plt.subplots(figsize=(8, 5))
        y_numeric = self._get_numeric_series(y_col)

        if chart_type == "line plot":
            ax.plot(self.df[x_col], self.df[y_col], marker="o", color="#1f77b4")
            ax.set_title("Line Plot")

        elif chart_type == "bar":
            ax.bar(self.df[x_col], self.df[y_col], color="#2ca02c")
            ax.set_title("Bar Chart")

        elif chart_type == "scatter":
            valid_mask = y_numeric.notna()
            if not valid_mask.any():
                raise ValueError("Scatter plot requires numeric values in Y column.")
            ax.scatter(self.df.loc[valid_mask, x_col], y_numeric.loc[valid_mask], color="#d62728")
            ax.set_title("Scatter Plot")

        elif chart_type == "box":
            box_data = y_numeric.dropna()
            if box_data.empty:
                raise ValueError("Box plot requires numeric values in Y column.")
            ax.boxplot(box_data, vert=True, patch_artist=True)
            ax.set_xticks([1])
            ax.set_xticklabels([y_col])
            ax.set_title("Box Plot")

        elif chart_type == "histogram":
            histogram_data = y_numeric.dropna()
            if histogram_data.empty:
                raise ValueError("Selected Y column must contain numeric values for histogram.")
            ax.hist(histogram_data, bins=10, color="#ff7f0e", edgecolor="black")
            ax.set_title("Histogram")

        elif chart_type == "pie":
            pie_data = y_numeric.fillna(0)
            if pie_data.sum() == 0:
                raise ValueError("Pie chart requires non-zero numeric Y values.")
            ax.pie(pie_data, labels=self.df[x_col], autopct="%1.1f%%", startangle=90)
            ax.set_title("Pie Chart")

        elif chart_type == "heatmap":
            numeric_df = self.df.select_dtypes(include="number")
            if numeric_df.empty:
                raise ValueError("Heatmap requires at least one numeric column.")
            sns.heatmap(numeric_df.corr(numeric_only=True), annot=True, cmap="YlGnBu", ax=ax)
            ax.set_title("Heatmap (Correlation)")

        else:
            raise ValueError(f"Unsupported chart type: {chart_type}")

        if chart_type in ["line plot", "bar", "scatter"]:
            self._set_axis_labels(ax, x_col, y_col)

        plt.tight_layout()
        plt.show()

    def plot_all_charts(self, x_col: str, y_col: str) -> None:
        fig, axes = plt.subplots(3, 3, figsize=(18, 12))
        axes_flat = axes.flatten()
        y_numeric = self._get_numeric_series(y_col)
        numeric_series = y_numeric.dropna()

        axes_flat[0].plot(self.df[x_col], self.df[y_col], marker="o", color="#1f77b4")
        axes_flat[0].set_title("Line Plot")
        self._set_axis_labels(axes_flat[0], x_col, y_col)

        axes_flat[1].bar(self.df[x_col], self.df[y_col], color="#2ca02c")
        axes_flat[1].set_title("Bar Chart")
        self._set_axis_labels(axes_flat[1], x_col, y_col)

        scatter_mask = y_numeric.notna()
        if scatter_mask.any():
            axes_flat[2].scatter(self.df.loc[scatter_mask, x_col], y_numeric.loc[scatter_mask], color="#d62728")
            axes_flat[2].set_title("Scatter Plot")
            self._set_axis_labels(axes_flat[2], x_col, y_col)
        else:
            axes_flat[2].text(0.5, 0.5, "Scatter plot\nneeds numeric Y", ha="center", va="center")
            axes_flat[2].set_title("Scatter Plot")

        if not numeric_series.empty:
            axes_flat[3].hist(numeric_series, bins=10, color="#ff7f0e", edgecolor="black")
            axes_flat[3].set_title("Histogram")
        else:
            axes_flat[3].text(0.5, 0.5, "Histogram\nneeds numeric Y", ha="center", va="center")
            axes_flat[3].set_title("Histogram")

        pie_series = y_numeric.fillna(0)
        if pie_series.sum() != 0:
            axes_flat[4].pie(pie_series, labels=self.df[x_col], autopct="%1.1f%%", startangle=90)
            axes_flat[4].set_title("Pie Chart")
        else:
            axes_flat[4].text(0.5, 0.5, "Pie chart needs\nnon-zero numeric Y", ha="center", va="center")
            axes_flat[4].set_title("Pie Chart")

        numeric_df = self.df.select_dtypes(include="number")
        if not numeric_df.empty:
            sns.heatmap(numeric_df.corr(numeric_only=True), annot=True, cmap="YlGnBu", ax=axes_flat[5])
            axes_flat[5].set_title("Heatmap")
        else:
            axes_flat[5].text(0.5, 0.5, "Heatmap needs\nnumeric columns", ha="center", va="center")
            axes_flat[5].set_title("Heatmap")

        if not numeric_series.empty:
            axes_flat[6].boxplot(numeric_series, vert=True, patch_artist=True)
            axes_flat[6].set_xticks([1])
            axes_flat[6].set_xticklabels([y_col])
            axes_flat[6].set_title("Box Plot")
        else:
            axes_flat[6].text(0.5, 0.5, "Box plot\nneeds numeric Y", ha="center", va="center")
            axes_flat[6].set_title("Box Plot")

        axes_flat[7].axis("off")
        axes_flat[7].text(
            0.5,
            0.5,
            "All requested charts shown",
            ha="center",
            va="center",
            fontsize=12,
            color="gray",
        )

        axes_flat[8].axis("off")

        plt.tight_layout()
        plt.show()


