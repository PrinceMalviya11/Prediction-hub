import random
import string
from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from django.contrib.auth.hashers import make_password, check_password
from datetime import timedelta


class PasswordResetOTP(models.Model):
    """
    Stores OTP codes for password reset flow.
    OTP is stored as a hash for security — cannot be read from DB.
    """
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='password_reset_otps')
    otp_hash = models.CharField(max_length=256)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()
    attempts = models.IntegerField(default=0)
    resend_count = models.IntegerField(default=0)
    is_verified = models.BooleanField(default=False)

    class Meta:
        verbose_name = 'Password Reset OTP'
        verbose_name_plural = 'Password Reset OTPs'
        ordering = ['-created_at']

    def __str__(self):
        return f"OTP for {self.user.email} — {'Verified' if self.is_verified else 'Pending'}"

    def save(self, *args, **kwargs):
        if not self.expires_at:
            self.expires_at = timezone.now() + timedelta(minutes=5)
        super().save(*args, **kwargs)

    @property
    def is_expired(self):
        """Check if the OTP has expired (5-minute window)."""
        return timezone.now() > self.expires_at

    @property
    def is_max_attempts(self):
        """Check if the maximum verification attempts (3) have been reached."""
        return self.attempts >= 3

    @property
    def is_max_resends(self):
        """Check if the maximum resend requests (3) have been reached."""
        return self.resend_count >= 3

    @property
    def remaining_attempts(self):
        return max(0, 3 - self.attempts)

    @property
    def remaining_resends(self):
        return max(0, 3 - self.resend_count)

    @property
    def time_remaining_seconds(self):
        """Seconds remaining before OTP expires."""
        if self.is_expired:
            return 0
        delta = self.expires_at - timezone.now()
        return max(0, int(delta.total_seconds()))

    def verify_otp(self, plain_otp):
        """
        Verify an OTP code. Increments attempt counter regardless of result.
        Returns True if valid, False otherwise.
        """
        self.attempts += 1
        self.save(update_fields=['attempts'])

        if self.is_expired:
            return False
        if self.attempts > 3:
            return False

        return check_password(plain_otp, self.otp_hash)

    @staticmethod
    def generate_otp():
        """Generate a random 6-digit OTP code."""
        return ''.join(random.choices(string.digits, k=6))

    @staticmethod
    def create_for_user(user):
        """
        Create a new OTP for the user. Invalidates any previous OTPs.
        Returns (otp_instance, plain_otp_code).
        """
        # Invalidate all previous OTPs for this user
        PasswordResetOTP.objects.filter(user=user, is_verified=False).delete()

        plain_otp = PasswordResetOTP.generate_otp()
        otp_instance = PasswordResetOTP(
            user=user,
            otp_hash=make_password(plain_otp),
            expires_at=timezone.now() + timedelta(minutes=5),
        )
        otp_instance.save()
        return otp_instance, plain_otp
