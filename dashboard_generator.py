#!/usr/bin/env python3
"""
Branded Campaign Dashboard Generator

This script generates professional PDF dashboards from spreadsheet data (CSV or Excel).
Features:
- Customizable brand colors
- Multiple chart types
- KPI cards with metrics
- Logo and image support
- Responsive layout

Usage:
    python dashboard_generator.py --input data.csv --output dashboard.pdf
    python dashboard_generator.py --input data.xlsx --output dashboard.pdf --logo logo.png
"""

import argparse
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple
import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, landscape
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.pdfgen import canvas
from reportlab.platypus import (
    SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer,
    Image, PageBreak, Frame, KeepTogether
)
from reportlab.graphics.shapes import Drawing, Rect, String
from reportlab.graphics.charts.linecharts import HorizontalLineChart
from reportlab.graphics.charts.barcharts import VerticalBarChart
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT


# ============================================================================
# COLOR CONFIGURATION
# ============================================================================
# Customize these colors to match your brand

class BrandColors:
    """Brand color palette - modify these values to customize your dashboard"""
    # Primary colors
    TEAL_BACKGROUND = colors.HexColor('#2A8B8B')  # Main background color
    NAVY_TEXT = colors.HexColor('#003366')        # Headings and key numbers
    WHITE = colors.HexColor('#FFFFFF')            # Card backgrounds

    # Accent colors
    LIGHT_GRAY = colors.HexColor('#F5F5F5')       # Secondary backgrounds
    DARK_GRAY = colors.HexColor('#666666')        # Body text
    ACCENT_ORANGE = colors.HexColor('#FF8C42')    # Highlights
    SUCCESS_GREEN = colors.HexColor('#2ECC71')    # Positive indicators
    WARNING_RED = colors.HexColor('#E74C3C')      # Negative indicators

    # Chart colors
    CHART_LINE = colors.HexColor('#003366')
    CHART_FILL = colors.HexColor('#A8DADC')


# ============================================================================
# UTILITY FUNCTIONS
# ============================================================================

def validate_file(filepath: str) -> Path:
    """Validate that the input file exists and is readable."""
    path = Path(filepath)
    if not path.exists():
        raise FileNotFoundError(f"Input file not found: {filepath}")
    if not path.is_file():
        raise ValueError(f"Path is not a file: {filepath}")
    return path


def load_data(filepath: Path) -> pd.DataFrame:
    """Load data from CSV or Excel file."""
    try:
        if filepath.suffix.lower() == '.csv':
            df = pd.read_csv(filepath)
        elif filepath.suffix.lower() in ['.xlsx', '.xls']:
            df = pd.read_excel(filepath)
        else:
            raise ValueError(f"Unsupported file format: {filepath.suffix}")

        print(f"✓ Loaded {len(df)} rows from {filepath.name}")
        return df
    except Exception as e:
        raise ValueError(f"Error loading file: {e}")


def parse_chart_data(chart_data_str: str) -> List[float]:
    """Parse chart data from string format (comma-separated numbers)."""
    if pd.isna(chart_data_str) or chart_data_str == '':
        return []
    try:
        # Handle different formats: "1,2,3" or "[1,2,3]" or "1;2;3"
        cleaned = str(chart_data_str).strip('[]').replace(';', ',')
        return [float(x.strip()) for x in cleaned.split(',') if x.strip()]
    except Exception as e:
        print(f"Warning: Could not parse chart data '{chart_data_str}': {e}")
        return []


# ============================================================================
# CHART GENERATION
# ============================================================================

def create_line_chart(data: List[float], width: float = 3*inch,
                     height: float = 1.5*inch) -> Drawing:
    """Create a simple line chart for trend visualization."""
    drawing = Drawing(width, height)

    if not data or len(data) < 2:
        # Return empty drawing if insufficient data
        return drawing

    chart = HorizontalLineChart()
    chart.x = 20
    chart.y = 20
    chart.height = height - 40
    chart.width = width - 40
    chart.data = [data]

    # Styling
    chart.lines[0].strokeColor = BrandColors.CHART_LINE
    chart.lines[0].strokeWidth = 2
    chart.fillColor = BrandColors.CHART_FILL

    # Axes
    chart.valueAxis.valueMin = min(data) * 0.9
    chart.valueAxis.valueMax = max(data) * 1.1
    chart.valueAxis.strokeColor = BrandColors.DARK_GRAY
    chart.categoryAxis.strokeColor = BrandColors.DARK_GRAY

    # Grid
    chart.valueAxis.visibleGrid = True
    chart.valueAxis.gridStrokeColor = BrandColors.LIGHT_GRAY

    drawing.add(chart)
    return drawing


def create_bar_chart(data: List[float], width: float = 3*inch,
                     height: float = 1.5*inch) -> Drawing:
    """Create a simple bar chart for comparison visualization."""
    drawing = Drawing(width, height)

    if not data:
        return drawing

    chart = VerticalBarChart()
    chart.x = 20
    chart.y = 20
    chart.height = height - 40
    chart.width = width - 40
    chart.data = [data]

    # Styling
    chart.bars[0].fillColor = BrandColors.NAVY_TEXT
    chart.valueAxis.valueMin = 0
    chart.valueAxis.valueMax = max(data) * 1.2 if data else 100

    drawing.add(chart)
    return drawing


# ============================================================================
# METRIC CARD GENERATION
# ============================================================================

def create_metric_card(metric_name: str, value: str, description: str = "",
                      chart_data: List[float] = None,
                      chart_type: str = "line",
                      sentiment: str = "neutral") -> List:
    """Create a styled metric card with KPI and optional chart."""

    elements = []

    # Card styling
    styles = getSampleStyleSheet()

    # Custom styles
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=12,
        textColor=BrandColors.NAVY_TEXT,
        spaceAfter=6,
        fontName='Helvetica-Bold'
    )

    value_style = ParagraphStyle(
        'ValueStyle',
        parent=styles['Normal'],
        fontSize=28,
        textColor=BrandColors.NAVY_TEXT,
        spaceAfter=6,
        fontName='Helvetica-Bold',
        alignment=TA_CENTER
    )

    desc_style = ParagraphStyle(
        'DescStyle',
        parent=styles['Normal'],
        fontSize=9,
        textColor=BrandColors.DARK_GRAY,
        spaceAfter=12
    )

    # Build card content
    card_data = []

    # Metric name (heading)
    card_data.append([Paragraph(metric_name, heading_style)])

    # Value (large KPI number)
    card_data.append([Paragraph(str(value), value_style)])

    # Description
    if description:
        card_data.append([Paragraph(description, desc_style)])

    # Chart (if data provided)
    if chart_data and len(chart_data) >= 2:
        if chart_type.lower() == 'bar':
            chart = create_bar_chart(chart_data)
        else:
            chart = create_line_chart(chart_data)
        card_data.append([chart])

    # Sentiment indicator
    if sentiment != "neutral":
        sentiment_color = (BrandColors.SUCCESS_GREEN if sentiment == "positive"
                          else BrandColors.WARNING_RED if sentiment == "negative"
                          else BrandColors.DARK_GRAY)
        indicator = Drawing(20, 20)
        indicator.add(Rect(0, 0, 20, 20, fillColor=sentiment_color,
                          strokeColor=None))
        card_data.append([indicator])

    # Create table for card layout
    card_table = Table(card_data, colWidths=[3.2*inch])
    card_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), BrandColors.WHITE),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('LEFTPADDING', (0, 0), (-1, -1), 15),
        ('RIGHTPADDING', (0, 0), (-1, -1), 15),
        ('TOPPADDING', (0, 0), (-1, -1), 12),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
        ('BOX', (0, 0), (-1, -1), 1, BrandColors.LIGHT_GRAY),
        ('ROUNDEDCORNERS', [5, 5, 5, 5]),
    ]))

    elements.append(card_table)
    elements.append(Spacer(1, 0.2*inch))

    return elements


# ============================================================================
# HEADER AND LAYOUT
# ============================================================================

def create_header(campaign_name: str, start_date: str, end_date: str,
                 logo_path: Optional[str] = None) -> List:
    """Create the dashboard header with campaign info and optional logo."""

    elements = []
    styles = getSampleStyleSheet()

    # Title style
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Title'],
        fontSize=24,
        textColor=BrandColors.WHITE,
        alignment=TA_CENTER,
        spaceAfter=6,
        fontName='Helvetica-Bold'
    )

    # Subtitle style
    subtitle_style = ParagraphStyle(
        'CustomSubtitle',
        parent=styles['Normal'],
        fontSize=12,
        textColor=BrandColors.WHITE,
        alignment=TA_CENTER,
        spaceAfter=12
    )

    header_data = []

    # Logo if provided
    if logo_path and Path(logo_path).exists():
        try:
            logo = Image(logo_path, width=1*inch, height=1*inch)
            header_data.append([logo])
        except Exception as e:
            print(f"Warning: Could not load logo: {e}")

    # Campaign name
    header_data.append([Paragraph(campaign_name, title_style)])

    # Date range
    date_range = f"{start_date} - {end_date}"
    header_data.append([Paragraph(date_range, subtitle_style)])

    # Create header table with teal background
    header_table = Table(header_data, colWidths=[7*inch])
    header_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), BrandColors.TEAL_BACKGROUND),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING', (0, 0), (-1, -1), 20),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 20),
    ]))

    elements.append(header_table)
    elements.append(Spacer(1, 0.3*inch))

    return elements


# ============================================================================
# MAIN PDF GENERATION
# ============================================================================

def generate_dashboard(data: pd.DataFrame, output_path: str,
                      campaign_name: str = "Campaign Dashboard",
                      start_date: str = None, end_date: str = None,
                      logo_path: str = None):
    """Generate the complete PDF dashboard."""

    # Set default dates if not provided
    if not start_date:
        start_date = datetime.now().strftime("%Y-%m-%d")
    if not end_date:
        end_date = datetime.now().strftime("%Y-%m-%d")

    # Create PDF with landscape orientation for better card layout
    doc = SimpleDocTemplate(
        output_path,
        pagesize=landscape(letter),
        rightMargin=0.5*inch,
        leftMargin=0.5*inch,
        topMargin=0.5*inch,
        bottomMargin=0.5*inch,
        title=campaign_name
    )

    # Build content
    story = []

    # Add header
    story.extend(create_header(campaign_name, start_date, end_date, logo_path))

    # Process metrics data
    required_columns = ['metric_name', 'value']
    if not all(col in data.columns for col in required_columns):
        raise ValueError(f"Data must contain columns: {required_columns}")

    # Optional columns with defaults
    if 'description' not in data.columns:
        data['description'] = ''
    if 'chart_data' not in data.columns:
        data['chart_data'] = ''
    if 'chart_type' not in data.columns:
        data['chart_type'] = 'line'
    if 'sentiment' not in data.columns:
        data['sentiment'] = 'neutral'

    # Create metric cards in rows (3 columns)
    cards_per_row = 3
    card_row = []

    for idx, row in data.iterrows():
        chart_data = parse_chart_data(row.get('chart_data', ''))

        card = create_metric_card(
            metric_name=str(row['metric_name']),
            value=str(row['value']),
            description=str(row.get('description', '')),
            chart_data=chart_data,
            chart_type=str(row.get('chart_type', 'line')),
            sentiment=str(row.get('sentiment', 'neutral'))
        )

        card_row.append(card)

        # Create row of cards
        if len(card_row) == cards_per_row:
            row_table = Table([card_row], colWidths=[3.5*inch] * cards_per_row)
            row_table.setStyle(TableStyle([
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                ('LEFTPADDING', (0, 0), (-1, -1), 10),
                ('RIGHTPADDING', (0, 0), (-1, -1), 10),
            ]))
            story.append(row_table)
            story.append(Spacer(1, 0.2*inch))
            card_row = []

    # Add remaining cards if any
    if card_row:
        # Pad with empty cells
        while len(card_row) < cards_per_row:
            card_row.append('')
        row_table = Table([card_row], colWidths=[3.5*inch] * cards_per_row)
        row_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ]))
        story.append(row_table)

    # Add footer
    footer_style = ParagraphStyle(
        'Footer',
        fontSize=8,
        textColor=BrandColors.DARK_GRAY,
        alignment=TA_CENTER
    )
    story.append(Spacer(1, 0.3*inch))
    story.append(Paragraph(
        f"Generated on {datetime.now().strftime('%Y-%m-%d %H:%M')}",
        footer_style
    ))

    # Build PDF
    print(f"Generating PDF dashboard...")
    doc.build(story)
    print(f"✓ Dashboard saved to: {output_path}")


# ============================================================================
# COMMAND LINE INTERFACE
# ============================================================================

def main():
    """Main entry point for the dashboard generator."""

    parser = argparse.ArgumentParser(
        description='Generate branded campaign dashboards from spreadsheet data',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s --input data.csv --output dashboard.pdf
  %(prog)s --input data.xlsx --output report.pdf --campaign "Q4 2024 Campaign"
  %(prog)s --input data.csv --output dashboard.pdf --logo company_logo.png

Data Format:
  Required columns: metric_name, value
  Optional columns: description, chart_data, chart_type, sentiment

  chart_data format: comma-separated numbers (e.g., "10,20,30,25,35")
  chart_type: "line" or "bar"
  sentiment: "positive", "negative", or "neutral"
        """
    )

    parser.add_argument(
        '--input', '-i',
        required=True,
        help='Input CSV or Excel file with metrics data'
    )

    parser.add_argument(
        '--output', '-o',
        required=True,
        help='Output PDF file path'
    )

    parser.add_argument(
        '--campaign',
        default='Campaign Dashboard',
        help='Campaign name for the dashboard header'
    )

    parser.add_argument(
        '--start-date',
        help='Campaign start date (YYYY-MM-DD)'
    )

    parser.add_argument(
        '--end-date',
        help='Campaign end date (YYYY-MM-DD)'
    )

    parser.add_argument(
        '--logo',
        help='Path to logo image file (PNG, JPG)'
    )

    args = parser.parse_args()

    try:
        # Validate and load input file
        input_path = validate_file(args.input)
        data = load_data(input_path)

        # Generate dashboard
        generate_dashboard(
            data=data,
            output_path=args.output,
            campaign_name=args.campaign,
            start_date=args.start_date,
            end_date=args.end_date,
            logo_path=args.logo
        )

        print("\n✓ Dashboard generation complete!")
        return 0

    except Exception as e:
        print(f"\n✗ Error: {e}", file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
