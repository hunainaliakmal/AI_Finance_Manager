from datetime import date
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from companies.models import Company
from accounting.models import Account, JournalEntry

User = get_user_model()


class Command(BaseCommand):
    help = 'Creates a demo user, company, chart of accounts, and sample journal entries.'

    def handle(self, *args, **options):
        user, created = User.objects.get_or_create(
            username='demo',
            defaults={'email': 'demo@example.com', 'role': User.Role.COMPANY_OWNER},
        )
        if created:
            user.set_password('demo12345')
            user.save()
            self.stdout.write(self.style.SUCCESS('Created demo user -> username: demo / password: demo12345'))

        company, _ = Company.objects.get_or_create(
            owner=user, name='Demo Traders Pvt Ltd',
            defaults={
                'country': 'Pakistan', 'currency': 'PKR',
                'fiscal_year_start': date(2026, 1, 1), 'accounting_standard': 'IFRS',
            },
        )

        accounts_data = [
            ('1000', 'Cash', Account.AccountType.ASSET),
            ('1100', 'Accounts Receivable', Account.AccountType.ASSET),
            ('2000', 'Accounts Payable', Account.AccountType.LIABILITY),
            ('3000', "Owner's Equity", Account.AccountType.EQUITY),
            ('4000', 'Sales Revenue', Account.AccountType.REVENUE),
            ('5000', 'Office Expenses', Account.AccountType.EXPENSE),
        ]
        accounts = {}
        for code, name, acc_type in accounts_data:
            acc, _ = Account.objects.get_or_create(
                company=company, code=code, defaults={'name': name, 'account_type': acc_type}
            )
            accounts[code] = acc

        if not JournalEntry.objects.filter(company=company).exists():
            JournalEntry.objects.create(
                company=company, date=date(2026, 1, 5), description='Owner invested capital',
                debit_account=accounts['1000'], credit_account=accounts['3000'], amount=500000,
            )
            JournalEntry.objects.create(
                company=company, date=date(2026, 1, 10), description='Cash sale to customer',
                debit_account=accounts['1000'], credit_account=accounts['4000'], amount=75000,
            )
            JournalEntry.objects.create(
                company=company, date=date(2026, 1, 15), description='Paid office expenses',
                debit_account=accounts['5000'], credit_account=accounts['1000'], amount=12000,
            )
            self.stdout.write(self.style.SUCCESS('Sample journal entries created.'))

        self.stdout.write(self.style.SUCCESS('Demo data ready! Login with demo / demo12345'))
