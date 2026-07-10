from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.shortcuts import render, redirect, get_object_or_404
from .models import Company
from .forms import CompanyForm


@login_required
def company_list(request):
    query = request.GET.get('q', '')
    companies = Company.objects.filter(owner=request.user)
    if query:
        companies = companies.filter(name__icontains=query)
    return render(request, 'companies/company_list.html', {'companies': companies, 'query': query})


@login_required
def company_create(request):
    if request.method == 'POST':
        form = CompanyForm(request.POST, request.FILES)
        if form.is_valid():
            company = form.save(commit=False)
            company.owner = request.user
            company.save()
            messages.success(request, 'Company created successfully.')
            return redirect('companies:list')
    else:
        form = CompanyForm()
    return render(request, 'companies/company_form.html', {'form': form, 'title': 'Add Company'})


@login_required
def company_update(request, pk):
    company = get_object_or_404(Company, pk=pk, owner=request.user)
    if request.method == 'POST':
        form = CompanyForm(request.POST, request.FILES, instance=company)
        if form.is_valid():
            form.save()
            messages.success(request, 'Company updated successfully.')
            return redirect('companies:list')
    else:
        form = CompanyForm(instance=company)
    return render(request, 'companies/company_form.html', {'form': form, 'title': 'Edit Company'})


@login_required
def company_delete(request, pk):
    company = get_object_or_404(Company, pk=pk, owner=request.user)
    if request.method == 'POST':
        company.delete()
        messages.success(request, 'Company deleted.')
        return redirect('companies:list')
    return render(request, 'companies/company_confirm_delete.html', {'company': company})
