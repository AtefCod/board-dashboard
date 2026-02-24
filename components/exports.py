"""
Export functionality for generating PDF and PowerPoint reports.
"""

import pandas as pd
from pathlib import Path
from datetime import datetime


def export_to_powerpoint(df, metrics):
    """
    Generate a PowerPoint report from the dashboard data.
    
    Args:
        df (pandas.DataFrame): Master dataframe with project data
        metrics (dict): Portfolio metrics
        
    Returns:
        str: Path to generated PowerPoint file
    """
    
    try:
        from pptx import Presentation
        from pptx.util import Inches, Pt
        from pptx.enum.text import PP_ALIGN
        from pptx.dml.color import RGBColor
        
        # Create presentation
        prs = Presentation()
        prs.slide_width = Inches(10)
        prs.slide_height = Inches(7.5)
        
        # Title Slide
        slide = prs.slides.add_slide(prs.slide_layouts[6])  # Blank layout
        
        # Add background color
        background = slide.background
        fill = background.fill
        fill.solid()
        fill.fore_color.rgb = RGBColor(31, 119, 180)
        
        # Title
        title_box = slide.shapes.add_textbox(Inches(0.5), Inches(2.5), Inches(9), Inches(1))
        title_frame = title_box.text_frame
        title_frame.text = "Board of Directors"
        title_frame.paragraphs[0].font.size = Pt(54)
        title_frame.paragraphs[0].font.bold = True
        title_frame.paragraphs[0].font.color.rgb = RGBColor(255, 255, 255)
        
        subtitle_box = slide.shapes.add_textbox(Inches(0.5), Inches(3.5), Inches(9), Inches(1))
        subtitle_frame = subtitle_box.text_frame
        subtitle_frame.text = "Weekly Project Review"
        subtitle_frame.paragraphs[0].font.size = Pt(40)
        subtitle_frame.paragraphs[0].font.color.rgb = RGBColor(255, 255, 255)
        
        date_box = slide.shapes.add_textbox(Inches(0.5), Inches(6.5), Inches(9), Inches(0.5))
        date_frame = date_box.text_frame
        date_frame.text = datetime.now().strftime("%B %d, %Y")
        date_frame.paragraphs[0].font.size = Pt(18)
        date_frame.paragraphs[0].font.color.rgb = RGBColor(255, 255, 255)
        
        # Executive Summary Slide
        slide = prs.slides.add_slide(prs.slide_layouts[1])
        title = slide.shapes.title
        title.text = "Executive Summary"
        
        content = slide.placeholders[1]
        text_frame = content.text_frame
        text_frame.clear()
        
        # Add metrics
        metrics_text = f"""
Portfolio Health Score: {metrics.get('portfolio_health', 0)}%

Financial Overview:
    • Total Portfolio Revenue: ${metrics.get('total_revenue', 0):,.2f}
    • Total Cost to Date: ${metrics.get('total_cost', 0):,.2f}
    • Net Cash Flow: ${metrics.get('net_cash_flow', 0):,.2f}
    • Revenue Variance: {metrics.get('revenue_variance', 0):.1f}%

Portfolio Composition:
    • Active Projects: {metrics.get('num_projects', 0)}
    • Cost Code Categories: {metrics.get('num_cost_codes', 0)}
        """
        
        for line in metrics_text.strip().split('\n'):
            p = text_frame.add_paragraph()
            p.text = line
            p.level = 0 if line.startswith('Portfolio') or line.startswith('Financial') else 1
            p.font.size = Pt(14)
        
        # Financial Details Slide
        slide = prs.slides.add_slide(prs.slide_layouts[1])
        title = slide.shapes.title
        title.text = "Financial Analysis"
        
        # Add table
        rows, cols = len(df.head(10)) + 1, 4
        left = Inches(0.5)
        top = Inches(1.5)
        width = Inches(9)
        height = Inches(5)
        
        table_shape = slide.shapes.add_table(rows, cols, left, top, width, height)
        table = table_shape.table
        
        # Header row
        table.cell(0, 0).text = 'Project'
        table.cell(0, 1).text = 'Budget'
        table.cell(0, 2).text = 'Cost to Date'
        table.cell(0, 3).text = 'Status'
        
        # Data rows
        for idx, (_, row) in enumerate(df.head(10).iterrows(), 1):
            table.cell(idx, 0).text = str(row.get('Prime Contract #', ''))
            table.cell(idx, 1).text = f"${row.get('Revised Contract Total', 0):,.0f}"
            table.cell(idx, 2).text = f"${row.get('Cost To Date Total', 0):,.0f}"
            
            cash_flow = row.get('Cash Flow Total', 0)
            status = 'At Risk' if cash_flow < 0 else 'On Track'
            table.cell(idx, 3).text = status
        
        # Output path
        output_dir = Path('output')
        output_dir.mkdir(exist_ok=True)
        
        output_file = output_dir / f"Board_Weekly_Report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pptx"
        prs.save(str(output_file))
        
        return str(output_file)
        
    except ImportError:
        print("python-pptx not installed. Install with: pip install python-pptx")
        return None
    except Exception as e:
        print(f"Error generating PowerPoint: {str(e)}")
        return None


def export_to_pdf(df, metrics):
    """
    Generate a PDF report from the dashboard data.
    
    Args:
        df (pandas.DataFrame): Master dataframe with project data
        metrics (dict): Portfolio metrics
        
    Returns:
        str: Path to generated PDF file
    """
    
    try:
        from fpdf import FPDF
        
        # Create PDF
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font('Arial', 'B', 16)
        
        # Title
        pdf.cell(0, 10, 'Board of Directors - Weekly Project Review', ln=True, align='C')
        pdf.cell(0, 10, datetime.now().strftime("%B %d, %Y"), ln=True, align='C')
        
        pdf.ln(10)
        
        # Executive Summary
        pdf.set_font('Arial', 'B', 14)
        pdf.cell(0, 10, 'Executive Summary', ln=True)
        
        pdf.set_font('Arial', '', 11)
        pdf.multi_cell(0, 5, f"""Portfolio Health Score: {metrics.get('portfolio_health', 0)}%

Financial Overview:
• Total Portfolio Revenue: ${metrics.get('total_revenue', 0):,.2f}
• Total Cost to Date: ${metrics.get('total_cost', 0):,.2f}
• Net Cash Flow: ${metrics.get('net_cash_flow', 0):,.2f}
• Revenue Variance: {metrics.get('revenue_variance', 0):.1f}%

Portfolio Composition:
• Active Projects: {metrics.get('num_projects', 0)}
• Cost Code Categories: {metrics.get('num_cost_codes', 0)}""")
        
        pdf.ln(5)
        
        # Project Details Table
        pdf.set_font('Arial', 'B', 12)
        pdf.cell(0, 10, 'Project Details', ln=True)
        
        pdf.set_font('Arial', '', 9)
        
        # Table header
        col_width = 50
        pdf.cell(col_width, 7, 'Project', border=1)
        pdf.cell(col_width, 7, 'Budget', border=1)
        pdf.cell(col_width, 7, 'Cost to Date', border=1)
        pdf.cell(col_width, 7, 'Cash Flow', border=1)
        pdf.ln()
        
        # Table data
        for _, row in df.head(15).iterrows():
            project = str(row.get('Prime Contract #', ''))[:20]
            budget = f"${row.get('Revised Contract Total', 0):,.0f}"[:20]
            cost = f"${row.get('Cost To Date Total', 0):,.0f}"[:20]
            cashflow = f"${row.get('Cash Flow Total', 0):,.0f}"[:20]
            
            pdf.cell(col_width, 7, project, border=1)
            pdf.cell(col_width, 7, budget, border=1)
            pdf.cell(col_width, 7, cost, border=1)
            pdf.cell(col_width, 7, cashflow, border=1)
            pdf.ln()
        
        # Output path
        output_dir = Path('output')
        output_dir.mkdir(exist_ok=True)
        
        output_file = output_dir / f"Board_Weekly_Report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        pdf.output(str(output_file))
        
        return str(output_file)
        
    except ImportError:
        print("fpdf not installed. Install with: pip install fpdf")
        return None
    except Exception as e:
        print(f"Error generating PDF: {str(e)}")
        return None
