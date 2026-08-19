from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import Interview, JobApplication


class JobApplicationForm(forms.ModelForm):
    tags_input = forms.CharField(
        required=False,
        label='Tags',
        help_text='Comma-separated, e.g. "remote, backend, dream-job"',
        widget=forms.TextInput(attrs={'placeholder': 'remote, backend, dream-job'}),
    )

    class Meta:
        model = JobApplication
        fields = [
            'company_name', 'position', 'job_description', 'job_url', 'location',
            'salary', 'status', 'application_date', 'deadline', 'notes',
        ]
        widgets = {
            'application_date': forms.DateInput(attrs={'type': 'date'}),
            'deadline': forms.DateInput(attrs={'type': 'date'}),
            'job_description': forms.Textarea(attrs={'rows': 6}),
            'notes': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk:
            self.fields['tags_input'].initial = ', '.join(
                self.instance.tags.values_list('name', flat=True)
            )

    def clean_salary(self):
        salary = self.cleaned_data.get('salary')
        if salary is not None and salary < 0:
            raise forms.ValidationError("Salary cannot be negative.")
        return salary

    def clean_notes(self):
        notes = self.cleaned_data.get('notes')
        if notes and len(notes) > 500:
            raise forms.ValidationError("Notes cannot exceed 500 characters.")
        return notes

    def clean(self):
        cleaned_data = super().clean()
        application_date = cleaned_data.get('application_date')
        deadline = cleaned_data.get('deadline')

        if application_date and deadline:
            if deadline < application_date:
                raise forms.ValidationError("Deadline cannot be earlier than the application date.")

        return cleaned_data

    def get_tag_names(self):
        raw = self.cleaned_data.get('tags_input', '')
        return [name.strip() for name in raw.split(',') if name.strip()]


class InterviewForm(forms.ModelForm):
    interview_date = forms.DateTimeField(
        input_formats=['%Y-%m-%dT%H:%M', '%Y-%m-%d %H:%M', '%Y-%m-%d %H:%M:%S'],
        widget=forms.DateTimeInput(attrs={'type': 'datetime-local'}, format='%Y-%m-%dT%H:%M'),
    )

    class Meta:
        model = Interview
        fields = ['interview_date', 'interview_type', 'meeting_link', 'notes']
        widgets = {
            'notes': forms.Textarea(attrs={'rows': 3}),
        }


class SignUpForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']
