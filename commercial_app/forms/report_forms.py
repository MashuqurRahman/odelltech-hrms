from django import forms
from f_nd_b_app.models import files_models
from hr_app.models import employee_models

class FileWiseSummaryReportForm(forms.Form):
    file = forms.ModelChoiceField(queryset=files_models.Files.objects.all())

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['file'].empty_label = "--SELECT--"

class DocumentPendingReportForm(forms.Form):
    file = forms.ModelChoiceField(queryset=files_models.Files.objects.all(), required=False)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['file'].empty_label = "--SELECT--"

# from commercial_app.models import CommercialEmployee
class BLDocumentPendingReportForm(forms.Form):

    STATUS_CHOICES = (
        ('', '--SELECT--'),
        ('pending', 'Pending'),
        ('completed', 'Completed'),
    )
    START_FROM_CHOICES = (
        ('', '--SELECT--'),
        ('bl_collect', 'BL Collect'),
        ('ex_factory', 'Ex Factory'),
    )
    file = forms.ModelChoiceField(
        queryset=files_models.Files.objects.all(),
        required=False,
        empty_label="--SELECT--"
    )
    start_from = forms.ChoiceField(
        choices=START_FROM_CHOICES,
        required=True,
        label="Start From"
    )
    # commercial_employee = forms.ModelChoiceField(
    #     queryset=CommercialEmployee.objects.all(),
    #     required=False,
    #     empty_label="--SELECT EMPLOYEE--",
    #     label="Commercial Employee"
    # )
    commercial_employee = forms.ModelChoiceField(
        queryset=employee_models.Employees.objects.filter(department__id__in=[20,21,22,23,375], emplyment_status='running'),
        required=False,
        label="Commercial Employee",
        empty_label="--SELECT--"
    )
    status = forms.ChoiceField(
        choices=STATUS_CHOICES,
        required=True
    )

    from_date = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'type': 'date'}),
        label="From Date",
    )

    to_date = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'type': 'date'}),
        label="To Date",
    )
class BLRegularDocumentPendingReportForm(forms.Form):

    STATUS_CHOICES = (
        ('', '--SELECT--'),
        ('pending', 'Pending'),
        ('completed', 'Completed'),
    )
    START_FROM_CHOICES = (
        ('', '--SELECT--'),
        ('bl_collect', 'BL Collect'),
        ('ex_factory', 'Ex Factory'),
    )
    file = forms.ModelChoiceField(
        queryset=files_models.Files.objects.all(),
        required=False,
        empty_label="--SELECT--"
    )
    start_from = forms.ChoiceField(
        choices=START_FROM_CHOICES,
        required=True,
        label="Start From"
    )
    # commercial_employee = forms.ModelChoiceField(
    #     queryset=CommercialEmployee.objects.all(),
    #     required=False,
    #     empty_label="--SELECT EMPLOYEE--",
    #     label="Commercial Employee"
    # )
    # commercial_employee = forms.ModelChoiceField(
    #     queryset=employee_models.Employees.objects.filter(department__id__in=[20,21,22,23,375], emplyment_status='running'),
    #     required=False,
    #     label="Commercial Employee",
    #     empty_label="--SELECT--"
    # )
    status = forms.ChoiceField(
        choices=STATUS_CHOICES,
        required=True
    )

    from_date = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'type': 'date'}),
        label="From Date",
    )

    to_date = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'type': 'date'}),
        label="To Date",
    )
class BLPendingReportForm(forms.Form):

    STATUS_CHOICES = (
        ('', '--SELECT--'),
        ('pending', 'Pending'),
        ('completed', 'Completed'),
    )
    file = forms.ModelChoiceField(
        queryset=files_models.Files.objects.all(),
        required=False,
        empty_label="--SELECT--"
    )
    # commercial_employee = forms.ModelChoiceField(
    #     queryset=CommercialEmployee.objects.all(),
    #     required=False,
    #     empty_label="--SELECT EMPLOYEE--",
    #     label="Commercial Employee"
    # )
    commercial_employee = forms.ModelChoiceField(
        queryset=employee_models.Employees.objects.filter(department__id__in=[20,21,22,23,375], emplyment_status='running'),
        required=False,
        label="Commercial Employee",
        empty_label="--SELECT--"
    )
    status = forms.ChoiceField(
        choices=STATUS_CHOICES,
        required=True
    )

    from_date = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'type': 'date'}),
        label="From Date",
    )

    to_date = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'type': 'date'}),
        label="To Date",
    )
class BLRegularPendingReportForm(forms.Form):

    STATUS_CHOICES = (
        ('', '--SELECT--'),
        ('pending', 'Pending'),
        ('completed', 'Completed'),
    )
    file = forms.ModelChoiceField(
        queryset=files_models.Files.objects.all(),
        required=False,
        empty_label="--SELECT--"
    )
    # commercial_employee = forms.ModelChoiceField(
    #     queryset=CommercialEmployee.objects.all(),
    #     required=False,
    #     empty_label="--SELECT EMPLOYEE--",
    #     label="Commercial Employee"
    # )
    # commercial_employee = forms.ModelChoiceField(
    #     queryset=employee_models.Employees.objects.filter(department__id__in=[20,21,22,23,375], emplyment_status='running'),
    #     required=False,
    #     label="Commercial Employee",
    #     empty_label="--SELECT--"
    # )
    status = forms.ChoiceField(
        choices=STATUS_CHOICES,
        required=True
    )

    from_date = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'type': 'date'}),
        label="From Date",
    )

    to_date = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'type': 'date'}),
        label="To Date",
    )