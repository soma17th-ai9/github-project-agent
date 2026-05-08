"""Secret Scanner 단위 테스트."""
import pytest
from src.tools.secret_scanner import redact_secrets


class TestRedactAPIKey:
    def test_api_key_pattern_redacted(self):
        text = 'api_key = "abcdefghijklmnopqrstuvwxyz12345"'
        result = redact_secrets(text)
        assert "abcdefghijklmnopqrstuvwxyz12345" not in result
        assert "REDACTED" in result

    def test_secret_pattern_redacted(self):
        text = 'secret: "mysupersecretvalue123456789012"'
        result = redact_secrets(text)
        assert "mysupersecretvalue123456789012" not in result

    def test_token_pattern_redacted(self):
        # 패턴: [A-Za-z0-9_\-]{16,} — 공백·특수문자 미포함 값에 작동
        text = 'token = "abcdefghijklmnopqrstuvwxyz1234"'
        result = redact_secrets(text)
        assert "abcdefghijklmnopqrstuvwxyz1234" not in result

    def test_password_pattern_redacted(self):
        # 패턴: [A-Za-z0-9_\-]{16,} — @ 등 특수문자 없는 비밀번호에 작동
        text = 'password = "MyPassword_SuperSecretLong1234"'
        result = redact_secrets(text)
        assert "MyPassword_SuperSecretLong1234" not in result

    def test_scanner_known_limitation_special_chars(self):
        # 알려진 한계: @·공백 포함 값은 현재 패턴으로 감지되지 않음
        # 이 테스트는 한계를 문서화하기 위한 것
        text = 'token = "Bearer MyTokenWith Spaces"'
        result = redact_secrets(text)
        # 공백 포함 값은 감지 안 됨 — 한계 문서화
        assert result == text  # 변경 없음 (알려진 한계)


class TestRedactKnownKeyFormats:
    def test_sk_prefix_key_redacted(self):
        text = "key = sk-" + "A" * 32
        result = redact_secrets(text)
        assert "sk-" + "A" * 32 not in result
        assert "REDACTED" in result

    def test_github_pat_redacted(self):
        text = "github_token = ghp_" + "B" * 30
        result = redact_secrets(text)
        assert "ghp_" + "B" * 30 not in result
        assert "REDACTED" in result

    def test_aws_access_key_redacted(self):
        text = "aws_key = AKIA" + "C" * 16
        result = redact_secrets(text)
        assert "AKIA" + "C" * 16 not in result
        assert "REDACTED" in result

    def test_google_api_key_redacted(self):
        text = "key = AIza" + "D" * 30
        result = redact_secrets(text)
        assert "AIza" + "D" * 30 not in result
        assert "REDACTED" in result

    def test_private_key_redacted(self):
        text = (
            "-----BEGIN RSA KEY-----\n"
            "MIIEowIBAAKCAQEA1234567890abcdef\n"
            "-----END RSA KEY-----"
        )
        result = redact_secrets(text)
        assert "MIIEowIBAAKCAQEA1234567890abcdef" not in result
        assert "REDACTED" in result


class TestNormalContentPassthrough:
    def test_empty_string_returns_empty(self):
        assert redact_secrets("") == ""

    def test_normal_text_unchanged(self):
        text = "이것은 일반 텍스트입니다. 비밀이 없습니다."
        assert redact_secrets(text) == text

    def test_short_values_not_redacted(self):
        # 16자 미만의 값은 패턴에 매칭 안 됨
        text = 'api_key = "short"'
        result = redact_secrets(text)
        assert result == text

    def test_code_snippet_without_secrets_unchanged(self):
        text = "def my_function(api_key):\n    return api_key.upper()"
        assert redact_secrets(text) == text

    def test_none_like_empty_returns_as_is(self):
        # 빈 문자열은 그대로 반환
        assert redact_secrets("") == ""

    def test_multiline_normal_text_unchanged(self):
        text = "# README\n\n이 프로젝트는 FastAPI로 구성되었습니다.\n## 설치\npip install -r requirements.txt"
        assert redact_secrets(text) == text
