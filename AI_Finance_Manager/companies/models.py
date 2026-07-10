from django.conf import settings
from django.db import models


class Company(models.Model):
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='companies')
    name = models.CharField(max_length=200)
    country = models.CharField(max_length=100)
    currency = models.CharField(max_length=10, default='USD')
    fiscal_year_start = models.DateField()
    accounting_standard = models.CharField(
        max_length=20,
        choices=[('IFRS', 'IFRS'), ('GAAP', 'GAAP'), ('OTHER', 'Other')],
        default='IFRS',
    )
    logo = models.ImageField(upload_to='company_logos/', blank=True, null=True)
    address = models.CharField(max_length=255, blank=True)
    phone = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = 'Companies'
        ordering = ['-created_at']

    def __str__(self):
        return self.name
