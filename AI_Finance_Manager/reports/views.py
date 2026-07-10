from django.contrib.auth.decorators import login_required
from django.http import HttpResponse

from accounting.views import get_active_company
from accounting.models import Account
from django.db.models import Sum


@login_required
def trial_balance_pdf(request):
    """Export Trial Balance as PDF using ReportLab."""
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfgen import canvas

    company = get_active_company(request)
    accounts = Account.objects.filter(company=company) if company else Account.objects.none()

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="trial_balance.pdf"'

    p = canvas.Canvas(response, pagesize=A4)
    width, height = A4
    y = height - 50

    p.setFont('Helvetica-Bold', 14)
    p.drawString(50, y, f"Trial Balance - {company.name if company else ''}")
    y -= 30
    p.setFont('Helvetica-Bold', 10)
    p.drawString(50, y, "Code")
    p.drawString(120, y, "Account")
    p.drawString(350, y, "Debit")
    p.drawString(450, y, "Credit")
    y -= 15
    p.setFont('Helvetica', 10)

    total_debit = total_credit = 0
    for account in accounts:
        debit_total = account.debit_entries.aggregate(total=Sum('amount'))['total'] or 0
        credit_total = account.credit_entries.aggregate(total=Sum('amount'))['total'] or 0
        net = debit_total - credit_total
        debit_col = net if net > 0 else 0
        credit_col = -net if net < 0 else 0
        total_debit += debit_col
        total_credit += credit_col

        p.drawString(50, y, account.code)
        p.drawString(120, y, account.name[:35])
        p.drawString(350, y, str(debit_col))
        p.drawString(450, y, str(credit_col))
        y -= 15
        if y < 50:
            p.showPage()
            y = height - 50

    y -= 10
    p.setFont('Helvetica-Bold', 10)
    p.drawString(350, y, str(total_debit))
    p.drawString(450, y, str(total_credit))

    p.showPage()
    p.save()
    return response


@login_required
def trial_balance_excel(request):
    """Export Trial Balance as Excel using OpenPyXL."""
    import openpyxl
    from openpyxl.styles import Font

    company = get_active_company(request)
    accounts = Account.objects.filter(company=company) if company else Account.objects.none()

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Trial Balance"
    ws.append(["Code", "Account", "Debit", "Credit"])
    for cell in ws[1]:
        cell.font = Font(bold=True)

    total_debit = total_credit = 0
    for account in accounts:
        debit_total = account.debit_entries.aggregate(total=Sum('amount'))['total'] or 0
        credit_total = account.credit_entries.aggregate(total=Sum('amount'))['total'] or 0
        net = debit_total - credit_total
        debit_col = float(net) if net > 0 else 0
        credit_col = float(-net) if net < 0 else 0
        total_debit += debit_col
        total_credit += credit_col
        ws.append([account.code, account.name, debit_col, credit_col])

    ws.append(["", "TOTAL", total_debit, total_credit])

    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = 'attachment; filename="trial_balance.xlsx"'
    wb.save(response)
    return response
