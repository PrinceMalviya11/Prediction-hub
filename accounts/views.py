from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings
from django.views.decorators.http import require_POST
from django.contrib.auth.hashers import make_password
from .forms import (
    UserRegistrationForm, UserLoginForm, UserProfileForm,
    CustomPasswordChangeForm, ForgotPasswordForm, OTPVerificationForm,
    ResetPasswordForm,
)
from .models import PasswordResetOTP


def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard:dashboard')

    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Welcome {user.username}! Your account has been created successfully.')
            return redirect('dashboard:dashboard')
    else:
        form = UserRegistrationForm()

    return render(request, 'accounts/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard:dashboard')

    if request.method == 'POST':
        form = UserLoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = authenticate(request, username=username, password=password)
            if user is not None:
                login(request, user)
                next_url = request.GET.get('next', 'dashboard:dashboard')
                messages.success(request, f'Welcome back, {user.username}!')
                return redirect(next_url)
            else:
                messages.error(request, 'Invalid username or password.')
    else:
        form = UserLoginForm()

    return render(request, 'accounts/login.html', {'form': form})


def logout_view(request):
    logout(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect('accounts:login')


@login_required
def profile_view(request):
    if request.method == 'POST':
        form = UserProfileForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('accounts:profile')
    else:
        form = UserProfileForm(instance=request.user)

    return render(request, 'accounts/profile.html', {'form': form})


@login_required
def change_password_view(request):
    if request.method == 'POST':
        form = CustomPasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)
            messages.success(request, 'Password updated successfully!')
            return redirect('accounts:profile')
    else:
        form = CustomPasswordChangeForm(request.user)

    return render(request, 'accounts/change_password.html', {'form': form})


# ============================================================
#  Forgot Password Flow: Email → OTP → Reset Password
# ============================================================

def _send_otp_email(user, otp_code):
    """Send the OTP code to the user's email."""
    subject = 'Prediction Hub — Password Reset OTP'
    message = (
        f'Hello {user.username},\n\n'
        f'Your one-time password (OTP) for resetting your Prediction Hub account password is:\n\n'
        f'    {otp_code}\n\n'
        f'This code is valid for 5 minutes. Do not share this code with anyone.\n\n'
        f'If you did not request a password reset, please ignore this email.\n\n'
        f'— Prediction Hub Team'
    )
    send_mail(
        subject,
        message,
        settings.DEFAULT_FROM_EMAIL,
        [user.email],
        fail_silently=False,
    )


def forgot_password_view(request):
    """Step 1: User enters their registered email to receive an OTP."""
    if request.user.is_authenticated:
        return redirect('dashboard:dashboard')

    if request.method == 'POST':
        form = ForgotPasswordForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']

            # Always show a generic message to prevent user enumeration
            generic_msg = 'If an account with that email exists, we have sent a verification code.'

            try:
                user = User.objects.get(email__iexact=email)
            except User.DoesNotExist:
                # Don't reveal whether email exists — show same message
                messages.success(request, generic_msg)
                return render(request, 'accounts/forgot_password.html', {'form': ForgotPasswordForm()})

            # Create OTP (invalidates any previous ones)
            otp_instance, plain_otp = PasswordResetOTP.create_for_user(user)

            # Send OTP email
            try:
                _send_otp_email(user, plain_otp)
            except Exception:
                messages.error(request, 'Unable to send email. Please try again later.')
                return render(request, 'accounts/forgot_password.html', {'form': form})

            # Store user reference in session for the next steps
            request.session['reset_user_id'] = user.pk
            request.session['reset_otp_id'] = otp_instance.pk

            messages.success(request, generic_msg)
            return redirect('accounts:verify_otp')
    else:
        form = ForgotPasswordForm()

    return render(request, 'accounts/forgot_password.html', {'form': form})


def verify_otp_view(request):
    """Step 2: User enters the 6-digit OTP received via email."""
    if request.user.is_authenticated:
        return redirect('dashboard:dashboard')

    # Ensure the user came through the forgot password flow
    otp_id = request.session.get('reset_otp_id')
    user_id = request.session.get('reset_user_id')

    if not otp_id or not user_id:
        messages.error(request, 'Please start the password reset process first.')
        return redirect('accounts:forgot_password')

    try:
        otp_instance = PasswordResetOTP.objects.get(pk=otp_id, user_id=user_id, is_verified=False)
    except PasswordResetOTP.DoesNotExist:
        messages.error(request, 'Invalid or expired session. Please try again.')
        _clear_reset_session(request)
        return redirect('accounts:forgot_password')

    # Check if OTP has expired
    if otp_instance.is_expired:
        messages.error(request, 'Your OTP has expired. Please request a new one.')
        otp_instance.delete()
        _clear_reset_session(request)
        return redirect('accounts:forgot_password')

    # Check if max attempts reached
    if otp_instance.is_max_attempts:
        messages.error(request, 'Maximum verification attempts exceeded. Please request a new OTP.')
        otp_instance.delete()
        _clear_reset_session(request)
        return redirect('accounts:forgot_password')

    if request.method == 'POST':
        form = OTPVerificationForm(request.POST)
        if form.is_valid():
            entered_otp = form.cleaned_data['otp']

            if otp_instance.verify_otp(entered_otp):
                # OTP is valid
                otp_instance.is_verified = True
                otp_instance.save(update_fields=['is_verified'])
                messages.success(request, 'OTP verified successfully. Please set your new password.')
                return redirect('accounts:reset_password')
            else:
                # Reload instance to get updated attempt count
                otp_instance.refresh_from_db()

                if otp_instance.is_max_attempts:
                    messages.error(request, 'Maximum verification attempts exceeded. Please request a new OTP.')
                    otp_instance.delete()
                    _clear_reset_session(request)
                    return redirect('accounts:forgot_password')
                elif otp_instance.is_expired:
                    messages.error(request, 'Your OTP has expired. Please request a new one.')
                    otp_instance.delete()
                    _clear_reset_session(request)
                    return redirect('accounts:forgot_password')
                else:
                    messages.error(
                        request,
                        f'Invalid OTP. You have {otp_instance.remaining_attempts} attempt(s) remaining.'
                    )
    else:
        form = OTPVerificationForm()

    # Get masked email for display
    try:
        user = User.objects.get(pk=user_id)
        email = user.email
        # Mask email: show first 2 chars + *** + domain
        at_idx = email.index('@')
        masked_email = email[:2] + '***' + email[at_idx:]
    except (User.DoesNotExist, ValueError):
        masked_email = '***'

    context = {
        'form': form,
        'remaining_attempts': otp_instance.remaining_attempts,
        'remaining_resends': otp_instance.remaining_resends,
        'time_remaining': otp_instance.time_remaining_seconds,
        'masked_email': masked_email,
    }
    return render(request, 'accounts/verify_otp.html', context)


def reset_password_view(request):
    """Step 3: User sets a new password after successful OTP verification."""
    if request.user.is_authenticated:
        return redirect('dashboard:dashboard')

    otp_id = request.session.get('reset_otp_id')
    user_id = request.session.get('reset_user_id')

    if not otp_id or not user_id:
        messages.error(request, 'Please start the password reset process first.')
        return redirect('accounts:forgot_password')

    try:
        otp_instance = PasswordResetOTP.objects.get(pk=otp_id, user_id=user_id, is_verified=True)
    except PasswordResetOTP.DoesNotExist:
        messages.error(request, 'Please verify your OTP first.')
        _clear_reset_session(request)
        return redirect('accounts:forgot_password')

    try:
        user = User.objects.get(pk=user_id)
    except User.DoesNotExist:
        messages.error(request, 'User not found. Please try again.')
        _clear_reset_session(request)
        return redirect('accounts:forgot_password')

    if request.method == 'POST':
        form = ResetPasswordForm(request.POST)
        if form.is_valid():
            new_password = form.cleaned_data['new_password1']

            # Update password using Django's built-in hashing
            user.set_password(new_password)
            user.save()

            # Delete the OTP record — it's been used
            otp_instance.delete()

            # Clear session data
            _clear_reset_session(request)

            messages.success(request, 'Your password has been reset successfully. Please sign in with your new password.')
            return redirect('accounts:login')
    else:
        form = ResetPasswordForm()

    return render(request, 'accounts/reset_password.html', {'form': form})


@require_POST
def resend_otp_view(request):
    """Resend OTP — limited to 3 resend requests per session."""
    if request.user.is_authenticated:
        return redirect('dashboard:dashboard')

    otp_id = request.session.get('reset_otp_id')
    user_id = request.session.get('reset_user_id')

    if not otp_id or not user_id:
        messages.error(request, 'Please start the password reset process first.')
        return redirect('accounts:forgot_password')

    try:
        otp_instance = PasswordResetOTP.objects.get(pk=otp_id, user_id=user_id, is_verified=False)
    except PasswordResetOTP.DoesNotExist:
        messages.error(request, 'Invalid session. Please try again.')
        _clear_reset_session(request)
        return redirect('accounts:forgot_password')

    # Check resend limit
    if otp_instance.is_max_resends:
        messages.error(request, 'Maximum resend limit reached. Please try the password reset process again.')
        otp_instance.delete()
        _clear_reset_session(request)
        return redirect('accounts:forgot_password')

    try:
        user = User.objects.get(pk=user_id)
    except User.DoesNotExist:
        messages.error(request, 'User not found.')
        _clear_reset_session(request)
        return redirect('accounts:forgot_password')

    # Carry over the resend count
    prev_resend_count = otp_instance.resend_count + 1

    # Create new OTP (deletes old one)
    new_otp_instance, plain_otp = PasswordResetOTP.create_for_user(user)
    new_otp_instance.resend_count = prev_resend_count
    new_otp_instance.save(update_fields=['resend_count'])

    # Update session
    request.session['reset_otp_id'] = new_otp_instance.pk

    # Send email
    try:
        _send_otp_email(user, plain_otp)
        messages.success(request, f'A new OTP has been sent. You have {new_otp_instance.remaining_resends} resend(s) remaining.')
    except Exception:
        messages.error(request, 'Unable to send email. Please try again later.')

    return redirect('accounts:verify_otp')


def _clear_reset_session(request):
    """Remove password reset data from the session."""
    for key in ['reset_user_id', 'reset_otp_id']:
        request.session.pop(key, None)
