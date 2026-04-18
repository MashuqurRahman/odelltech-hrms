from django import forms
from odelltech_app.models import development_planning_models, choices
from registration_app.models import user_models
from django_summernote.widgets import SummernoteWidget
class DevelopmentPlanningForm(forms.ModelForm):
    description = forms.CharField(widget=forms.Textarea(attrs={'rows': 1, 'cols': 1}), required=False)
    document = forms.FileField(widget=forms.ClearableFileInput(), required=False)
    class Meta:
        model = development_planning_models.DevelopmentPlannings
        fields = "__all__"
        labels = {
          
            'dev_start_date': "Dev Start Date",
            'dev_end_date': "Dev End Date",
            'tentitive_release_date': "Tentitive Release Date",
            'actual_release_date': "Actual Release Date",
            'delivery_message': "Delivery Message",
            'git_branch': "Git Branch",
            
            'task_status': "Task Status",
            
        }
        widgets = {
            'dev_start_date': forms.DateInput(attrs={'type':'date'}),
            'dev_end_date': forms.DateInput(attrs={'type':'date'}),
            'tentitive_release_date': forms.DateInput(attrs={'type':'date'}),
            'actual_release_date': forms.DateInput(attrs={'type':'date'}),
            'task': forms.Textarea(attrs={
                'rows': 1,
                'cols': 1,
            }),
            'delivery_message': forms.Textarea(attrs={
                'rows': 1,
                'cols': 1,
            }),
            'brs': forms.Textarea(attrs={
                'rows': 1,
                'cols': 1,
            })
        }

    def clean(self):
        cleaned_data = super().clean()
        dev_start_date = cleaned_data.get('dev_start_date')
        dev_end_date = cleaned_data.get('dev_end_date')
        tentitive_release_date = cleaned_data.get('tentitive_release_date')

        if dev_start_date and dev_end_date and dev_start_date > dev_end_date:
            self.add_error('dev_start_date', "Development start Date must be before the Development End Date.")
        if dev_start_date and tentitive_release_date and dev_start_date > tentitive_release_date:
            self.add_error('dev_start_date', "Development start Date must be before the Tentative Release Date.")
        if dev_end_date and tentitive_release_date and dev_end_date > tentitive_release_date:
            self.add_error('dev_end_date', "Development End Date must be before the Tentative Release Date.")
        
        return cleaned_data


    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
     
     


class PlanningForm(forms.ModelForm):
    class Meta:
        model = development_planning_models.Planning
        fields = ('description', 'document',)
        widgets = {
            'description': forms.Textarea(attrs={'rows': 1, 'cols': 1})
        }
class DevPlanAddToInitalRequirementsForm(forms.ModelForm):
    class Meta:
        model = development_planning_models.InitialRequirements
        fields = ('id',)

class DevPlanAddToInitalRequirementsFormRelease(forms.ModelForm):
    class Meta:
        model = development_planning_models.InitialRequirements
        fields = ('change_in_db','change_in_data_flow')

class DevCodeChoiceField(forms.ModelChoiceField):
    def label_from_instance(self, obj):
        return f"OTD - {obj.id}"


class developmentPlanningFilterForm(forms.Form):
    start_date = forms.DateField(required=False, widget=forms.DateInput(attrs={'type': 'date'}))
    end_date = forms.DateField(required=False, widget=forms.DateInput(attrs={'type': 'date'}))

    dev_code = DevCodeChoiceField(queryset=development_planning_models.DevelopmentPlannings.objects.all(), required=False, empty_label="--SELECT--")
    task_status = forms.ChoiceField(choices=choices.task_choices, required=False, label="Task Status")


class ResheduleDevelopmentPlanningForm(forms.ModelForm):
    class Meta:
        model = development_planning_models.DevelopmentPlannings
        fields = ('dev_start_date', 'dev_end_date', 'tentitive_release_date', 'actual_release_date',)
        labels = {
            'dev_start_date': "Dev Start Date",
            'dev_end_date': "Dev End Date",
            'tentitive_release_date': "Tentitive Release Date",
            'actual_release_date': "Actual Release Date",
        }
        widgets = {
            'dev_start_date': forms.DateInput(attrs={'type':'date'}),
            'dev_end_date': forms.DateInput(attrs={'type':'date'}),
            'tentitive_release_date': forms.DateInput(attrs={'type':'date'}),
            'actual_release_date': forms.DateInput(attrs={'type':'date'}),
        }


class DateUpDownForm(forms.Form):
    up_down = forms.ChoiceField(choices=choices.up_down_choices, required=False, label="Up/Down")
    days = forms.IntegerField(required=False)


class InitialRequirementsForm(forms.ModelForm):
    class Meta:
        model = development_planning_models.InitialRequirements
        fields = "__all__"
        labels = {
            'client_user': "Client User",
            'task_type': "Task Type",
        }
        widgets = {
            'task': forms.Textarea(attrs={
                'rows': 5,
                'cols': 1,
                'id': 'id_task',
                # 'style': 'display:none;',
            }),
            'why_this_req': forms.Textarea(attrs={
                'rows': 5,
                'cols': 1,
            })
        }
        widgets = {
            'task': SummernoteWidget(),
        }
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['client_user'].empty_label = "--SELECT--"
        self.fields['module'].empty_label = "--SELECT--"
        


class InitialPlanningFilterForm(forms.Form):
    user = forms.ModelChoiceField(queryset=user_models.Users.objects.all(),required=False)
    task_type = forms.ChoiceField(choices=development_planning_models.InitialRequirements._meta.get_field('task_type').choices,required=False)
    task_status = forms.ChoiceField(choices=development_planning_models.InitialRequirements._meta.get_field('task_status').choices,required=False)
    module = forms.ModelChoiceField(queryset=development_planning_models.Module.objects.all(),required=False)
    sub_module = forms.ModelChoiceField(queryset=development_planning_models.SubModule.objects.all(),required=False)

    start_date = forms.DateField(required=False, widget=forms.DateInput(attrs={'type': 'date'}))
    end_date = forms.DateField(required=False, widget=forms.DateInput(attrs={'type': 'date'}))
