import random
from datetime import timedelta
from django.contrib.auth.models import User
from django.core.mail import send_mail
from django.shortcuts import render, redirect
from django.utils import timezone
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required


# =======================
# SIGNUP VIEW
# =======================
def signup_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        email = request.POST['email']
        password1 = request.POST['password1']
        password2 = request.POST['password2']

        if password1 != password2:
            messages.error(request, "Passwords do not match!")
            return redirect('signup')

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already taken!")
            return redirect('signup')

        User.objects.create_user(
            username=username,
            email=email,
            password=password1
        )

        messages.success(request, "Account created successfully!")
        return redirect('login')

    return render(request, 'accounts/signup.html')


# =======================
# LOGIN VIEW
# =======================
def login_view(request):

    if request.user.is_authenticated:
        logout(request)

    if request.method == "POST":
        username = request.POST['username']
        password = request.POST['password']

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect('dashboard')
        else:
            messages.error(request, "Invalid username or password")

    return render(request, "accounts/login.html")


# =======================
# DASHBOARD
# =======================
@login_required
def dashboard_view(request):
    return render(request, "accounts/dashboard.html")


# =======================
# LOGOUT
# =======================
def logout_view(request):
    logout(request)
    return redirect('login')


# =======================
# FORGOT PASSWORD (OTP SEND)
# =======================
def forgot_password_view(request):
    if request.method == "POST":
        email = request.POST.get("email")

        if not User.objects.filter(email=email).exists():
            messages.error(request, "Email not found!")
            return redirect("forgot_password")

        otp = str(random.randint(100000, 999999))

        request.session['reset_email'] = email
        request.session['otp'] = otp
        request.session['otp_time'] = str(timezone.now())

        send_mail(
            "Your OTP Code",
            f"Your OTP is {otp}. It is valid for 1 minute.",
            "yourgmail@gmail.com",
            [email],
            fail_silently=False,
        )

        messages.success(request, "OTP sent to your email")
        return redirect("verify_otp")

    return render(request, 'accounts/forgot_password.html')


# =======================
# VERIFY OTP
# =======================
def verify_otp(request):
    if request.method == "POST":
        user_otp = request.POST.get("otp")
        otp = request.session.get("otp")
        otp_time = request.session.get("otp_time")

        if not otp:
            messages.error(request, "OTP expired. Please resend.")
            return redirect("forgot_password")

        otp_time = timezone.datetime.fromisoformat(otp_time)

        if timezone.now() > otp_time + timedelta(minutes=1):
            messages.error(request, "OTP expired! Resend OTP.")
            return redirect("forgot_password")

        if user_otp == otp:
            return redirect("reset_password")
        else:
            messages.error(request, "Invalid OTP")

    return render(request, "accounts/verify_otp.html")


# =======================
# RESET PASSWORD
# =======================
def reset_password(request):
    if request.method == "POST":
        email = request.POST.get("email")

        user = User.objects.filter(email=email).first()

        if user:
            messages.success(request, "User found. Proceed to reset password.")
            return redirect("verify_otp")
        else:
            messages.error(request, "No user found with this email.")
            return redirect("reset_password")

    return render(request, "reset_password.html")