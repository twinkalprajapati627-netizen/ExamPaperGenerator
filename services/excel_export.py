import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from models.paper_question import PaperQuestion
from models.question import Question

def export_paper_to_excel(paper, filepath):
    """
    Exports a generated question paper into a beautifully formatted Excel sheet.
    """
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Question Paper"
    
    # Enable grid lines
    ws.views.sheetView[0].showGridLines = True
    
    # Styling definitions
    font_family = "Segoe UI"
    title_font = Font(name=font_family, size=16, bold=True, color="1A365D")
    meta_font = Font(name=font_family, size=10, bold=True)
    header_font = Font(name=font_family, size=11, bold=True, color="FFFFFF")
    section_font = Font(name=font_family, size=12, bold=True, color="1A365D")
    regular_font = Font(name=font_family, size=10)
    meta_tag_font = Font(name=font_family, size=8, italic=True, color="718096")
    
    header_fill = PatternFill(start_color="1A365D", end_color="1A365D", fill_type="solid")
    section_fill = PatternFill(start_color="EDF2F7", end_color="EDF2F7", fill_type="solid")
    
    thin_border = Border(
        left=Side(style='thin', color='CBD5E1'),
        right=Side(style='thin', color='CBD5E1'),
        top=Side(style='thin', color='CBD5E1'),
        bottom=Side(style='thin', color='CBD5E1')
    )
    
    # 1. Document Title
    ws.merge_cells('A1:C1')
    ws['A1'] = paper.term.upper() if paper.term else "ACADEMIC EXAMINATION"
    ws['A1'].font = title_font
    ws['A1'].alignment = Alignment(horizontal="center")
    ws.row_dimensions[1].height = 30
    
    # 2. Metadata
    ws['A3'] = f"Subject: {paper.subject.code} - {paper.subject.name}"
    ws['A3'].font = meta_font
    ws['C3'] = f"Max Marks: {paper.total_marks}"
    ws['C3'].font = meta_font
    ws['C3'].alignment = Alignment(horizontal="right")
    
    ws['A4'] = f"Duration: {paper.duration} Minutes"
    ws['A4'].font = meta_font
    ws['C4'] = "Date: _____________"
    ws['C4'].font = meta_font
    ws['C4'].alignment = Alignment(horizontal="right")
    
    ws.row_dimensions[3].height = 20
    ws.row_dimensions[4].height = 20
    
    # Divider Row
    ws.row_dimensions[5].height = 10
    
    # 3. Header row
    headers = ["Q. No.", "Question Details", "Marks"]
    for col_idx, h in enumerate(headers, 1):
        cell = ws.cell(row=6, column=col_idx, value=h)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border = thin_border
    ws.row_dimensions[6].height = 25
    
    current_row = 7
    
    # 4. Insert questions by sections
    paper_qs = paper.paper_questions.order_by(PaperQuestion.section, PaperQuestion.question_number).all()
    sections = {}
    for pq in paper_qs:
        if pq.section not in sections:
            sections[pq.section] = []
        sections[pq.section].append(pq)
        
    for sec in sorted(sections.keys()):
        # Section title row
        ws.merge_cells(start_row=current_row, start_column=1, end_row=current_row, end_column=3)
        sec_cell = ws.cell(row=current_row, column=1, value=f"SECTION {sec}")
        sec_cell.font = section_font
        sec_cell.fill = section_fill
        sec_cell.alignment = Alignment(vertical="center", indent=1)
        sec_cell.border = thin_border
        
        # Apply border to the merged range
        for c in range(1, 4):
            ws.cell(row=current_row, column=c).border = thin_border
            
        ws.row_dimensions[current_row].height = 25
        current_row += 1
        
        for pq in sections[sec]:
            q = pq.question
            
            # Question Number
            q_num_cell = ws.cell(row=current_row, column=1, value=f"Q{pq.question_number}")
            q_num_cell.font = regular_font
            q_num_cell.alignment = Alignment(horizontal="center", vertical="top")
            q_num_cell.border = thin_border
            
            # Question Text and details (CO, Bloom)
            details_text = f"{q.text}\n[CO: {q.co.code} | Bloom's: {q.bloom.level} | Diff: {q.difficulty.level}]"
            q_text_cell = ws.cell(row=current_row, column=2, value=details_text)
            q_text_cell.font = regular_font
            q_text_cell.alignment = Alignment(wrap_text=True, vertical="top")
            q_text_cell.border = thin_border
            
            # Marks
            marks_cell = ws.cell(row=current_row, column=3, value=q.marks)
            marks_cell.font = regular_font
            marks_cell.alignment = Alignment(horizontal="center", vertical="top")
            marks_cell.border = thin_border
            
            # Height estimate based on text length
            line_count = len(details_text.split('\n')) + int(len(details_text) / 80)
            ws.row_dimensions[current_row].height = max(35, line_count * 15)
            
            current_row += 1
            
    # Set Column widths
    ws.column_dimensions['A'].width = 8
    ws.column_dimensions['B'].width = 75
    ws.column_dimensions['C'].width = 12
    
    wb.save(filepath)


def export_question_bank_to_excel(questions, filepath):
    """
    Exports a list of questions (e.g. question bank) to an Excel sheet.
    """
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Question Bank"
    ws.views.sheetView[0].showGridLines = True
    
    headers = ["Question ID", "Question Text", "Marks", "Chapter Number", "CO Code", "Bloom Level", "Difficulty"]
    
    # Styling
    font_family = "Segoe UI"
    header_font = Font(name=font_family, size=11, bold=True, color="FFFFFF")
    header_fill = PatternFill(start_color="1A365D", end_color="1A365D", fill_type="solid")
    regular_font = Font(name=font_family, size=10)
    
    thin_border = Border(
        left=Side(style='thin', color='CBD5E1'),
        right=Side(style='thin', color='CBD5E1'),
        top=Side(style='thin', color='CBD5E1'),
        bottom=Side(style='thin', color='CBD5E1')
    )
    
    # Write headers
    for col_idx, h in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col_idx, value=h)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border = thin_border
        
    ws.row_dimensions[1].height = 25
    
    # Write data rows
    for row_idx, q in enumerate(questions, 2):
        ws.cell(row=row_idx, column=1, value=q.id).font = regular_font
        ws.cell(row=row_idx, column=2, value=q.text).font = regular_font
        ws.cell(row=row_idx, column=3, value=q.marks).font = regular_font
        ws.cell(row=row_idx, column=4, value=q.chapter.number).font = regular_font
        ws.cell(row=row_idx, column=5, value=q.co.code).font = regular_font
        ws.cell(row=row_idx, column=6, value=q.bloom.level).font = regular_font
        ws.cell(row=row_idx, column=7, value=q.difficulty.level).font = regular_font
        
        # Apply borders & alignments
        for c in range(1, 8):
            cell = ws.cell(row=row_idx, column=c)
            cell.border = thin_border
            if c in [1, 3, 4, 5, 6, 7]:
                cell.alignment = Alignment(horizontal="center")
            else:
                cell.alignment = Alignment(wrap_text=True)
                
        # Estimate row height
        ws.row_dimensions[row_idx].height = max(20, (len(q.text) // 80 + 1) * 15)
        
    # Auto-adjust column widths
    ws.column_dimensions['A'].width = 12
    ws.column_dimensions['B'].width = 65
    ws.column_dimensions['C'].width = 10
    ws.column_dimensions['D'].width = 15
    ws.column_dimensions['E'].width = 12
    ws.column_dimensions['F'].width = 15
    ws.column_dimensions['G'].width = 12
    
    wb.save(filepath)
