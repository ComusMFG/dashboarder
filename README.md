# Campaign Dashboard Generator

A Python script that generates professional, branded PDF dashboards from spreadsheet data.

## Features

- 📊 Reads data from CSV or Excel files
- 🎨 Professional design with customizable brand colors
- 📈 Automatic chart generation (line and bar charts)
- 🎯 Large KPI numbers prominently displayed
- 📱 Responsive 2-3 column card layout
- 🖼️ Logo and image support
- 😊 Sentiment indicators for metrics
- 📄 High-quality PDF output (11x8.5 inches landscape)

## Installation

1. Install Python dependencies:

```bash
pip install -r requirements.txt
```

## Quick Start

Generate a dashboard from the example data:

```bash
python dashboard_generator.py --input example_data.csv --output my_dashboard.pdf
```

## Usage

### Basic Usage

```bash
python dashboard_generator.py --input data.csv --output dashboard.pdf
```

### With All Options

```bash
python dashboard_generator.py \
  --input data.xlsx \
  --output Q4_report.pdf \
  --campaign "Q4 2024 Marketing Campaign" \
  --start-date "2024-10-01" \
  --end-date "2024-12-31" \
  --logo company_logo.png
```

### Command Line Options

- `--input`, `-i` (required): Input CSV or Excel file with metrics data
- `--output`, `-o` (required): Output PDF file path
- `--campaign`: Campaign name for dashboard header (default: "Campaign Dashboard")
- `--start-date`: Campaign start date in YYYY-MM-DD format
- `--end-date`: Campaign end date in YYYY-MM-DD format
- `--logo`: Path to logo image file (PNG or JPG)

## Data Format

### Required Columns

- **metric_name**: Name of the metric (e.g., "Total Impressions")
- **value**: The metric value to display (e.g., "2.4M", "45.2K", "4.8%")

### Optional Columns

- **description**: Additional context for the metric
- **chart_data**: Comma-separated numbers for trend visualization (e.g., "10,20,30,25,35")
- **chart_type**: Chart type - "line" or "bar" (default: "line")
- **sentiment**: Indicator color - "positive" (green), "negative" (red), or "neutral" (gray)

### Example CSV Structure

```csv
metric_name,value,description,chart_data,chart_type,sentiment
Total Impressions,2.4M,Total social media impressions,"100000,150000,180000,200000,240000",line,positive
Engagement Rate,4.8%,Average engagement rate,"3.2,3.8,4.1,4.5,4.8",line,positive
Conversions,1834,Total conversion events,"200,350,450,534,300",bar,positive
```

## Customization

### Customizing Brand Colors

Edit the `BrandColors` class in `dashboard_generator.py`:

```python
class BrandColors:
    # Primary colors
    TEAL_BACKGROUND = colors.HexColor('#2A8B8B')  # Main background
    NAVY_TEXT = colors.HexColor('#003366')        # Headings
    WHITE = colors.HexColor('#FFFFFF')            # Card backgrounds

    # Accent colors
    ACCENT_ORANGE = colors.HexColor('#FF8C42')    # Highlights
    SUCCESS_GREEN = colors.HexColor('#2ECC71')    # Positive indicators
    WARNING_RED = colors.HexColor('#E74C3C')      # Negative indicators
```

### Customizing Layout

To change the number of columns per row, modify the `cards_per_row` variable in the `generate_dashboard()` function:

```python
# Change from 3 to 2 for wider cards
cards_per_row = 2
```

To adjust card dimensions, modify the column widths in the card layout tables:

```python
# Make cards wider/narrower
card_table = Table(card_data, colWidths=[4*inch])  # Default: 3.2*inch
```

### Customizing Typography

Font sizes and styles can be adjusted in the style definitions:

```python
heading_style = ParagraphStyle(
    'CustomHeading',
    fontSize=14,  # Change font size
    fontName='Helvetica-Bold'  # Change font family
)
```

## Examples

### Marketing Campaign Dashboard

```bash
python dashboard_generator.py \
  --input marketing_metrics.csv \
  --output marketing_dashboard.pdf \
  --campaign "Summer 2024 Product Launch" \
  --start-date "2024-06-01" \
  --end-date "2024-08-31"
```

### Social Media Report

```bash
python dashboard_generator.py \
  --input social_metrics.xlsx \
  --output social_report.pdf \
  --campaign "Social Media Performance" \
  --logo brand_logo.png
```

### Monthly Performance Review

```bash
python dashboard_generator.py \
  --input november_data.csv \
  --output november_review.pdf \
  --campaign "November Performance Review" \
  --start-date "2024-11-01" \
  --end-date "2024-11-30"
```

## Template System

The script is designed as a template system - you can regenerate dashboards with different data simply by:

1. Updating your CSV/Excel file with new metrics
2. Running the same command again

The dashboard design and layout remain consistent while the data updates automatically.

## Troubleshooting

### Common Issues

**Error: "Input file not found"**
- Check that the file path is correct
- Use absolute paths if relative paths aren't working

**Error: "Data must contain columns: ['metric_name', 'value']"**
- Ensure your CSV/Excel file has the required column headers
- Check for typos in column names (they're case-sensitive)

**Warning: "Could not parse chart data"**
- Ensure chart_data is comma-separated numbers
- Example: "10,20,30,40" or "10.5,20.3,30.1"

**Warning: "Could not load logo"**
- Check that the logo file exists at the specified path
- Supported formats: PNG, JPG
- Dashboard will generate without logo if file is missing

### Getting Help

Run with `--help` to see all options:

```bash
python dashboard_generator.py --help
```

## Requirements

- Python 3.7+
- pandas
- reportlab
- openpyxl (for Excel support)
- Pillow (for image/logo support)

## License

This is an open-source template. Feel free to modify and customize for your needs.

## Contributing

Contributions welcome! Some ideas for enhancements:
- Additional chart types (pie charts, gauge charts)
- More layout options
- Custom icon support
- Export to other formats (HTML, PowerPoint)
- Data source integrations (APIs, databases)
