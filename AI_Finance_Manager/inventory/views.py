from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.shortcuts import render, redirect, get_object_or_404

from accounting.views import get_active_company
from .models import InventoryItem
from .forms import InventoryItemForm


@login_required
def item_list(request):
    company = get_active_company(request)
    items = InventoryItem.objects.filter(company=company) if company else InventoryItem.objects.none()
    low_stock_count = sum(1 for i in items if i.is_low_stock)
    return render(request, 'inventory/item_list.html', {
        'items': items, 'company': company, 'low_stock_count': low_stock_count,
    })


@login_required
def item_create(request):
    company = get_active_company(request)
    if not company:
        messages.warning(request, 'Please create a company first.')
        return redirect('companies:create')
    if request.method == 'POST':
        form = InventoryItemForm(request.POST)
        if form.is_valid():
            item = form.save(commit=False)
            item.company = company
            item.save()
            messages.success(request, 'Item added.')
            return redirect('inventory:item_list')
    else:
        form = InventoryItemForm()
    return render(request, 'inventory/item_form.html', {'form': form, 'title': 'Add Item'})


@login_required
def item_update(request, pk):
    company = get_active_company(request)
    item = get_object_or_404(InventoryItem, pk=pk, company=company)
    if request.method == 'POST':
        form = InventoryItemForm(request.POST, instance=item)
        if form.is_valid():
            form.save()
            messages.success(request, 'Item updated.')
            return redirect('inventory:item_list')
    else:
        form = InventoryItemForm(instance=item)
    return render(request, 'inventory/item_form.html', {'form': form, 'title': 'Edit Item'})


@login_required
def item_delete(request, pk):
    company = get_active_company(request)
    item = get_object_or_404(InventoryItem, pk=pk, company=company)
    if request.method == 'POST':
        item.delete()
        messages.success(request, 'Item deleted.')
        return redirect('inventory:item_list')
    return render(request, 'inventory/item_confirm_delete.html', {'item': item})
