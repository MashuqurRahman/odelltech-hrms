from django.db import models
from django.core.validators import MinValueValidator
from registration_app.models import user_models
from . import choices

class Budgets(models.Model):
    name = models.CharField(max_length=250)
    month = models.CharField(max_length=200, choices=choices.select_month)
    year = models.CharField(max_length=20, choices=choices.select_year)
    created_by = models.ForeignKey(user_models.Users, on_delete=models.PROTECT, null=True, related_name='budgets_created')
    updated_by = models.ForeignKey(user_models.Users, on_delete=models.PROTECT, null=True, related_name='budgets_updated')

    def __str__(self):
        return self.name
    
class Earnings(models.Model):
    budgets = models.ForeignKey(Budgets, on_delete=models.PROTECT, related_name='earnings_budget')
    client = models.CharField(max_length=250)
    month = models.CharField(max_length=200, choices=choices.select_month)
    year = models.CharField(max_length=20, choices=choices.select_year)
    amount = models.FloatField(validators=[MinValueValidator(1)])
    invoice_no = models.CharField(max_length=250, verbose_name="Invoice No.")
    description = models.TextField()
    document = models.FileField(upload_to='earnings_documents/', blank=True, null=True)
    created_by = models.ForeignKey(user_models.Users, on_delete=models.PROTECT, null=True, related_name='earnings_created')
    updated_by = models.ForeignKey(user_models.Users, on_delete=models.PROTECT, null=True, related_name='earnings_updated')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.budgets.name}/{self.client}"
    
class ExpenseBudget(models.Model):
    budgets = models.ForeignKey(Budgets, on_delete=models.PROTECT, related_name='expense_budget')
    amount = models.FloatField(validators=[MinValueValidator(1)])
    responsible_person = models.ForeignKey(user_models.Users, on_delete=models.PROTECT, related_name='expense_budget_responsible_person')
    month = models.CharField(max_length=200, choices=choices.select_month)
    year = models.CharField(max_length=20, choices=choices.select_year)
    description = models.TextField()
    created_by = models.ForeignKey(user_models.Users, on_delete=models.PROTECT, null=True, related_name='expense_budget_created')
    updated_by = models.ForeignKey(user_models.Users, on_delete=models.PROTECT, null=True, related_name='expense_budget_updated')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.responsible_person}/{self.amount}"
    
class Expense(models.Model):
    expense_budget = models.ForeignKey(ExpenseBudget, on_delete=models.PROTECT, related_name='expense_budets')
    date = models.DateField()
    description = models.TextField()
    amount = models.FloatField(validators=[MinValueValidator(1)])
    invoice = models.FileField(upload_to='expense_doc/', blank=True, null=True)

    def __str__(self):
        return f'{self.expense_budget}'