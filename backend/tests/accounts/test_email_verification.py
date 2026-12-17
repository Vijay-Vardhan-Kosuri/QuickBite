import pytest

from apps.authentication.models import VerificationToken
from apps.authentication.services import AuthService


@pytest.mark.django_db
def test_email_verification_marks_user_verified(make_user):
    user = make_user("verify@qb.local", "customer")
    user.is_email_verified = False
    user.save()
    tok = VerificationToken.create_for_user(user, VerificationToken.Purpose.EMAIL_VERIFY)
    updated = AuthService.verify_code(tok.code, VerificationToken.Purpose.EMAIL_VERIFY)
    assert updated.is_email_verified is True
