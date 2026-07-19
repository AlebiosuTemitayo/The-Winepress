from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth import get_user_model
from django.shortcuts import redirect, render
from django.urls import reverse

from .forms import EmailLoginForm, RegisterForm

User = get_user_model()


def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(
                request,
                "Account created. It's now pending Admin approval — "
                "you'll be able to log in once it's approved.",
            )
            return redirect('accounts:login')
    else:
        form = RegisterForm()

    return render(request, 'accounts/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = EmailLoginForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            password = form.cleaned_data['password']
            user = authenticate(request, username=email, password=password, email=email)

            if user is None:
                form.add_error(None, 'Incorrect email or password.')
            elif user.status == User.Status.PENDING:
                form.add_error(None, 'Your account is still pending Admin approval.')
            elif user.status == User.Status.REJECTED:
                form.add_error(None, 'This account has not been approved. Contact an Admin.')
            else:
                login(request, user)
                next_url = request.GET.get('next') or reverse('dashboard')
                return redirect(next_url)
    else:
        form = EmailLoginForm()

    return render(request, 'accounts/login.html', {'form': form})


def logout_view(request):
    logout(request)
    messages.info(request, "You've been logged out.")
    return redirect('accounts:login')


@login_required
def dashboard_view(request):
    return render(request, 'accounts/dashboard.html')
