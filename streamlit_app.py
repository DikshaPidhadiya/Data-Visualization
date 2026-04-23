import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
import streamlit as st


CHART_TYPES = ["line plot", "bar", "scatter", "box", "histogram", "pie", "heatmap"]
CHART_MULTI_OPTIONS = ["all charts", *CHART_TYPES]


def chart_needs_x(chart_type: str) -> bool:
    return chart_type in ["line plot", "bar", "scatter", "pie"]


def chart_needs_y(chart_type: str) -> bool:
    return chart_type in ["line plot", "bar", "scatter", "box", "histogram", "pie"]


def get_manual_data() -> pd.DataFrame | None:
    st.subheader("Manual Data Input")
    x_text = st.text_area("Enter X values (comma separated)", placeholder="Jan,Feb,Mar,Apr")
    y_text = st.text_area("Enter Y values (comma separated)", placeholder="10,20,15,30")

    if not x_text or not y_text:
        st.info("Enter both X and Y values to continue.")
        return None

    x_values = [item.strip() for item in x_text.split(",") if item.strip()]
    y_raw = [item.strip() for item in y_text.split(",") if item.strip()]

    if len(x_values) != len(y_raw):
        st.warning("X and Y must have the same number of values.")
        return None

    try:
        y_values = [float(item) for item in y_raw]
    except ValueError:
        st.warning("Y values must be numeric.")
        return None

    return pd.DataFrame({"x": x_values, "y": y_values})


def get_uploaded_data() -> pd.DataFrame | None:
    uploaded_file = st.file_uploader("Upload CSV file", type=["csv"])
    if uploaded_file is None:
        return None

    try:
        df = pd.read_csv(uploaded_file)
    except Exception as exc:
        st.error(f"Could not read CSV file: {exc}")
        return None

    if df.empty:
        st.warning("Uploaded CSV is empty.")
        return None

    return df


def get_numeric_series(df: pd.DataFrame, column: str) -> pd.Series:
    return pd.to_numeric(df[column], errors="coerce")


def normalize_chart_selection(selected_options: list[str]) -> list[str]:
    if not selected_options:
        return []

    if "all charts" in selected_options:
        return CHART_TYPES.copy()

    return selected_options


def create_chart_figure(
    df: pd.DataFrame,
    chart_type: str,
    x_col: str | None,
    y_col: str | None,
    chart_width: float,
    chart_height: float,
) -> tuple[plt.Figure | None, str | None]:
    fig, ax = plt.subplots(figsize=(chart_width, chart_height))

    if chart_needs_x(chart_type) and not x_col:
        plt.close(fig)
        return None, f"{chart_type.title()} needs an X column."

    if chart_needs_y(chart_type) and not y_col:
        plt.close(fig)
        return None, f"{chart_type.title()} needs a Y column."

    y_numeric = get_numeric_series(df, y_col) if y_col else pd.Series(dtype=float)

    if chart_type == "line plot":
        ax.plot(df[x_col], df[y_col], marker="o", color="#1f77b4")
        ax.set_title("Line Plot")
        ax.set_xlabel(x_col)
        ax.set_ylabel(y_col)

    elif chart_type == "bar":
        ax.bar(df[x_col], df[y_col], color="#2ca02c")
        ax.set_title("Bar Chart")
        ax.set_xlabel(x_col)
        ax.set_ylabel(y_col)

    elif chart_type == "scatter":
        mask = y_numeric.notna()
        if not mask.any():
            plt.close(fig)
            return None, "Scatter plot needs numeric values in Y column."
        ax.scatter(df.loc[mask, x_col], y_numeric.loc[mask], color="#d62728")
        ax.set_title("Scatter Plot")
        ax.set_xlabel(x_col)
        ax.set_ylabel(y_col)

    elif chart_type == "box":
        box_data = y_numeric.dropna()
        if box_data.empty:
            plt.close(fig)
            return None, "Box plot needs numeric values in Y column."
        ax.boxplot(box_data, vert=True, patch_artist=True)
        ax.set_xticks([1])
        ax.set_xticklabels([y_col])
        ax.set_title("Box Plot")

    elif chart_type == "histogram":
        hist_data = y_numeric.dropna()
        if hist_data.empty:
            plt.close(fig)
            return None, "Histogram needs numeric values in Y column."
        ax.hist(hist_data, bins=10, color="#ff7f0e", edgecolor="black")
        ax.set_title("Histogram")

    elif chart_type == "pie":
        pie_data = y_numeric.fillna(0)
        if pie_data.sum() == 0:
            plt.close(fig)
            return None, "Pie chart needs non-zero numeric values in Y column."
        ax.pie(pie_data, labels=df[x_col], autopct="%1.1f%%", startangle=90)
        ax.set_title("Pie Chart")

    elif chart_type == "heatmap":
        numeric_df = df.select_dtypes(include="number")
        if numeric_df.empty:
            plt.close(fig)
            return None, "Heatmap needs at least one numeric column."
        sns.heatmap(numeric_df.corr(numeric_only=True), annot=True, cmap="YlGnBu", ax=ax)
        ax.set_title("Heatmap (Correlation)")

    for tick in ax.get_xticklabels():
        tick.set_rotation(30)

    plt.tight_layout()
    return fig, None


def draw_selected_charts(
    df: pd.DataFrame,
    selected_charts: list[str],
    chart_columns: dict[str, dict[str, str | None]],
    chart_width: float,
    chart_height: float,
    charts_per_row: int,
) -> None:
    if not selected_charts:
        st.warning("Please select at least one chart.")
        return

    # Render selected charts in a responsive grid of Streamlit columns.
    for start_idx in range(0, len(selected_charts), charts_per_row):
        row_charts = selected_charts[start_idx : start_idx + charts_per_row]
        row_columns = st.columns(len(row_charts))

        for idx, chart_name in enumerate(row_charts):
            with row_columns[idx]:
                st.markdown(f"### {chart_name.title()}")
                fig, error_message = create_chart_figure(
                    df=df,
                    chart_type=chart_name,
                    x_col=chart_columns.get(chart_name, {}).get("x"),
                    y_col=chart_columns.get(chart_name, {}).get("y"),
                    chart_width=chart_width,
                    chart_height=chart_height,
                )

                if error_message:
                    st.warning(error_message)
                else:
                    st.pyplot(fig, use_container_width=True)
                    plt.close(fig)


def main() -> None:
    st.set_page_config(page_title="Data Visualization App", layout="wide")
    st.title("Data Visualization using Streamlit + Matplotlib")

    st.write("Upload CSV or enter manual data, select one or many charts, and view responsive plots.")

    st.sidebar.header("Display Settings")
    chart_width = st.sidebar.slider("Chart width", min_value=5.0, max_value=16.0, value=8.0, step=0.5)
    chart_height = st.sidebar.slider("Chart height", min_value=3.0, max_value=10.0, value=4.8, step=0.2)
    charts_per_row = st.sidebar.slider("Charts per row", min_value=1, max_value=3, value=2, step=1)

    data_mode = st.radio("Choose data input method", ["Upload CSV", "Manual Input"], horizontal=True)

    if data_mode == "Upload CSV":
        df = get_uploaded_data()
    else:
        df = get_manual_data()

    if df is None:
        return

    st.subheader("Data Preview")
    st.dataframe(df.head(30), use_container_width=True)

    columns = list(df.columns)
    if not columns:
        st.warning("No columns found in data.")
        return

    col1, col2, col3 = st.columns(3)
    with col1:
        selected_options = st.multiselect(
            "Select chart(s)",
            CHART_MULTI_OPTIONS,
            default=["line plot"],
            help="Select one, many, or choose 'all charts'.",
            key="chart_select",
        )

    if "all charts" in selected_options and len(selected_options) > 1:
        selected_options = ["all charts"]
        st.info("When 'all charts' is selected, other chart options are disabled.")

    selected_charts = normalize_chart_selection(selected_options)
    chart_columns: dict[str, dict[str, str | None]] = {}

    if selected_options == ["all charts"]:
        with col2:
            global_x = st.selectbox("X Column (for all charts)", columns, index=0)
        with col3:
            y_default = 1 if len(columns) > 1 else 0
            global_y = st.selectbox("Y Column (for all charts)", columns, index=y_default)

        for chart_name in selected_charts:
            chart_columns[chart_name] = {"x": global_x, "y": global_y}

    elif selected_charts:
        st.subheader("Chart-wise Column Selection")
        st.caption("For each selected chart, choose X/Y columns only when that chart needs them.")

        for chart_name in selected_charts:
            with st.expander(f"{chart_name.title()} Settings", expanded=False):
                selected_x: str | None = None
                selected_y: str | None = None

                if chart_needs_x(chart_name):
                    selected_x = st.selectbox(
                        f"X Column for {chart_name.title()}",
                        columns,
                        index=0,
                        key=f"{chart_name}_x",
                    )

                if chart_needs_y(chart_name):
                    y_default = 1 if len(columns) > 1 else 0
                    selected_y = st.selectbox(
                        f"Y Column for {chart_name.title()}",
                        columns,
                        index=y_default,
                        key=f"{chart_name}_y",
                    )

                chart_columns[chart_name] = {"x": selected_x, "y": selected_y}

    if st.button("Show Selected Charts", type="primary", use_container_width=True):
        draw_selected_charts(
            df=df,
            selected_charts=selected_charts,
            chart_columns=chart_columns,
            chart_width=chart_width,
            chart_height=chart_height,
            charts_per_row=charts_per_row,
        )


if __name__ == "__main__":
    main()
