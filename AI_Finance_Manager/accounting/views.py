from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Sum

from companies.models import Company
from .models import Account, JournalEntry
from .forms import AccountForm, JournalEntryForm


def get_active_company(request):
    """Returns the user's currently selected company (session-based), or their first company."""
    company_id = request.session.get('active_company_id')
    company = None
    if company_id:
        company = Company.objects.filter(pk=company_id, owner=request.user).first()
    if not company:
        company = Company.objects.filter(owner=request.user).first()
        if company:
            request.session['active_company_id'] = company.pk
    return company


@login_required
def switch_company(request, pk):
    company = get_object_or_404(Company, pk=pk, owner=request.user)
    request.session['active_company_id'] = company.pk
    messages.success(request, f'Switched to {company.name}.')
    return redirect(request.META.get('HTTP_REFERER', 'dashboard:home'))


@login_required
def account_list(request):
    company = get_active_company(request)
    accounts = Account.objects.filter(company=company) if company else Account.objects.none()
    q = request.GET.get('q', '')
    account_type = request.GET.get('type', '')
    if q:
        accounts = accounts.filter(name__icontains=q)
    if account_type:
        accounts = accounts.filter(account_type=account_type)
    return render(request, 'accounting/account_list.html', {
        'accounts': accounts, 'company': company, 'q': q, 'account_type': account_type,
        'types': Account.AccountType.choices,
    })


@login_required
def account_create(request):
    company = get_active_company(request)
    if not company:
        messages.warning(request, 'Please create a company first.')
        return redirect('companies:create')
    if request.method == 'POST':
        form = AccountForm(request.POST)
        if form.is_valid():
            account = form.save(commit=False)
            account.company = company
            account.save()
            messages.success(request, 'Account added.')
            return redirect('accounting:account_list')
    else:
        form = AccountForm()
    return render(request, 'accounting/account_form.html', {'form': form, 'title': 'Add Account'})


@login_required
def account_update(request, pk):
    company = get_active_company(request)
    account = get_object_or_404(Account, pk=pk, company=company)
    if request.method == 'POST':
        form = AccountForm(request.POST, instance=account)
        if form.is_valid():
            form.save()
            messages.success(request, 'Account updated.')
            return redirect('accounting:account_list')
    else:
        form = AccountForm(instance=account)
    return render(request, 'accounting/account_form.html', {'form': form, 'title': 'Edit Account'})


@login_required
def account_delete(request, pk):
    company = get_active_company(request)
    account = get_object_or_404(Account, pk=pk, company=company)
    if request.method == 'POST':
        account.delete()
        messages.success(request, 'Account deleted.')
        return redirect('accounting:account_list')
    return render(request, 'accounting/account_confirm_delete.html', {'account': account})


@login_required
def journal_list(request):
    company = get_active_company(request)
    entries = JournalEntry.objects.filter(company=company) if company else JournalEntry.objects.none()
    return render(request, 'accounting/journal_list.html', {'entries': entries, 'company': company})


@login_required
def journal_create(request):
    company = get_active_company(request)
    if not company:
        messages.warning(request, 'Please create a company first.')
        return redirect('companies:create')
    if request.method == 'POST':
        form = JournalEntryForm(request.POST, company=company)
        if form.is_valid():
            entry = form.save(commit=False)
            entry.company = company
            entry.save()
            messages.success(
                request,
                'Journal entry saved. Debit and credit are equal by design '
                '(single amount posted to both accounts), so the books stay balanced.'
            )
            return redirect('accounting:journal_list')
    else:
        form = JournalEntryForm(company=company)
    return render(request, 'accounting/journal_form.html', {'form': form, 'title': 'New Journal Entry'})


@login_required
def general_ledger(request):
    company = get_active_company(request)
    accounts = Account.objects.filter(company=company) if company else Account.objects.none()
    ledger_data = []
    for account in accounts:
        entries = []
        running_balance = 0
        debit_entries = account.debit_entries.all().order_by('date', 'created_at')
        credit_entries = account.credit_entries.all().order_by('date', 'created_at')
        combined = sorted(
            [{'entry': e, 'type': 'DEBIT'} for e in debit_entries] +
            [{'entry': e, 'type': 'CREDIT'} for e in credit_entries],
            key=lambda x: (x['entry'].date, x['entry'].created_at)
        )
        for item in combined:
            e = item['entry']
            if item['type'] == 'DEBIT':
                running_balance += e.amount
            else:
                running_balance -= e.amount
            entries.append({
                'date': e.date, 'journal_no': e.pk, 'description': e.description,
                'debit': e.amount if item['type'] == 'DEBIT' else None,
                'credit': e.amount if item['type'] == 'CREDIT' else None,
                'balance': running_balance,
            })
        ledger_data.append({'account': account, 'entries': entries, 'closing_balance': running_balance})
    return render(request, 'accounting/general_ledger.html', {'ledger_data': ledger_data, 'company': company})


@login_required
def trial_balance(request):
    company = get_active_company(request)
    accounts = Account.objects.filter(company=company) if company else Account.objects.none()
    rows = []
    total_debit = 0
    total_credit = 0
    for account in accounts:
        debit_total = account.debit_entries.aggregate(total=Sum('amount'))['total'] or 0
        credit_total = account.credit_entries.aggregate(total=Sum('amount'))['total'] or 0
        net = debit_total - credit_total
        debit_col = net if net > 0 else 0
        credit_col = -net if net < 0 else 0
        total_debit += debit_col
        total_credit += credit_col
        rows.append({'account': account, 'debit': debit_col, 'credit': credit_col})
    return render(request, 'accounting/trial_balance.html', {
        'rows': rows, 'total_debit': total_debit, 'total_credit': total_credit,
        'balanced': total_debit == total_credit, 'company': company,
    })
