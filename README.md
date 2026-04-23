# Data Visualization Project (Streamlit + Matplotlib)

This project lets a user:

- Upload a CSV file, or
- Enter manual data,
- Choose a chart type,
- Display the selected chart using Matplotlib.

If the user selects **all**, it shows multiple charts together:

- Pie Chart
- Bar Graph
- Histogram
- Heatmap
- Line Chart
- Scatter Plot
- Box Plot

## Features

- Web app built with Streamlit
- CSV file upload support
- Manual data entry support
- Multi-chart selection using multiselect
- Responsive layout for different screen sizes
- Chart size controls (width and height)
- Data preview window
- "All charts" quick option
- If "all charts" is selected, other chart selections are disabled
- If individual charts are selected, column inputs are shown per chart (only when required)

## Project Files

- `streamlit_app.py` - main Streamlit web app
- `app.py` - Tkinter desktop version (optional)
- `requirements.txt` - required Python packages

## Install

```bash
pip install -r requirements.txt
```

## Run

```bash
streamlit run streamlit_app.py
```

## How to Use

1. Choose **Upload CSV** or **Manual Input**.
2. Select one or more chart types.
3. If you select **all charts**, choose one X and one Y column for all charts.
4. If you select one or more individual charts, choose X/Y per chart where required.
4. (Optional) Adjust chart width, height, and charts-per-row from the sidebar.
5. Click **Show Selected Charts**.

## Example CSV

Create a file like this:

```csv
month,sales,profit
Jan,120,30
Feb,140,45
Mar,100,20
Apr,160,50
```

Then choose:

- X Column: `month`
- Y Column: `sales` or `profit`

## Notes

- Histogram and pie chart need numeric Y values.
- Scatter and box plots need numeric Y values.
- Heatmap uses correlation of numeric columns.
- For best results in pie chart, use a small number of categories.
