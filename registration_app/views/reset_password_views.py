from django.shortcuts import render, redirect
from django.core.mail import send_mail, BadHeaderError
from django.http import HttpResponse
from django.contrib.auth.forms import PasswordResetForm
from django.contrib.auth.models import User
from django.template.loader import render_to_string
from django.db.models.query_utils import Q
from django.utils.http import urlsafe_base64_encode
from django.contrib.auth.tokens import default_token_generator
from django.utils.encoding import force_bytes
from ..models import user_models

from django.core.mail import EmailMessage

def password_reset_request(request):
	if request.method == "POST":
		password_reset_form = PasswordResetForm(request.POST)
		
		if password_reset_form.is_valid():
			data = password_reset_form.cleaned_data['email']
			
			associated_users = user_models.Users.objects.filter(Q(email=data))
			
			if associated_users.exists():
				for user in associated_users:
					subject = "Password Reset Requested"
					email_template_name = "registration_app/resert_password/password_reset_email.txt"
					c = {
					"email":user.email,
					'domain':'127.0.0.1:8000',
					'site_name': 'Website',
					"uid": urlsafe_base64_encode(force_bytes(user.pk)),
					"user": user,
					'token': default_token_generator.make_token(user),
					'protocol': 'http',
					}
					email = render_to_string(email_template_name, c)
                    
					try:
						send_mail(subject, email, 'odell.hrm@gmail.com', [user.email], fail_silently=False)
					except BadHeaderError:
						return HttpResponse('Invalid header found.')
					return redirect ("/registration/password_reset/done/")
			else:
				return render(request, 'registration_app/resert_password/email_dose_not_exit.html')
	password_reset_form = PasswordResetForm()
	return render(request=request, template_name="registration_app/resert_password/password_reset.html", context={"password_reset_form":password_reset_form})









