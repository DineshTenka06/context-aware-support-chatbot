"""Tests for IntentClassifier – covers all 11 intents."""

import pytest
from chatbot.intent_classifier import Intent, IntentClassifier


@pytest.fixture
def clf():
    return IntentClassifier()


# ── Greeting ────────────────────────────────────────────────────────────────

def test_greeting_hello(clf):
    assert clf.classify("Hello") == Intent.GREETING


def test_greeting_hi(clf):
    assert clf.classify("Hi there!") == Intent.GREETING


def test_greeting_hey(clf):
    assert clf.classify("hey, can you help me?") == Intent.GREETING


def test_greeting_good_morning(clf):
    assert clf.classify("Good morning") == Intent.GREETING


# ── Closing ─────────────────────────────────────────────────────────────────

def test_closing_bye(clf):
    assert clf.classify("Bye") == Intent.CLOSING


def test_closing_goodbye(clf):
    assert clf.classify("Goodbye, thanks!") == Intent.CLOSING


def test_closing_that_is_all(clf):
    assert clf.classify("That's all for now") == Intent.CLOSING


# ── Gratitude ────────────────────────────────────────────────────────────────

def test_gratitude_thank_you(clf):
    assert clf.classify("Thank you so much!") == Intent.GRATITUDE


def test_gratitude_thanks(clf):
    assert clf.classify("thanks") == Intent.GRATITUDE


def test_gratitude_appreciate(clf):
    assert clf.classify("I really appreciate your help") == Intent.GRATITUDE


# ── Confirmation ─────────────────────────────────────────────────────────────

def test_confirmation_yes(clf):
    assert clf.classify("Yes, that's correct") == Intent.CONFIRMATION


def test_confirmation_yep(clf):
    assert clf.classify("yep") == Intent.CONFIRMATION


def test_confirmation_okay(clf):
    assert clf.classify("okay, sounds good") == Intent.CONFIRMATION


# ── Password Reset ────────────────────────────────────────────────────────────

def test_password_reset_forgot(clf):
    assert clf.classify("I forgot my password") == Intent.PASSWORD_RESET


def test_password_reset_cant_login(clf):
    assert clf.classify("I can't log in to my account") == Intent.PASSWORD_RESET


def test_password_reset_reset(clf):
    assert clf.classify("How do I reset my password?") == Intent.PASSWORD_RESET


# ── Track Order ───────────────────────────────────────────────────────────────

def test_track_order_where_is(clf):
    assert clf.classify("Where is my order?") == Intent.TRACK_ORDER


def test_track_order_tracking(clf):
    assert clf.classify("I'd like tracking information") == Intent.TRACK_ORDER


def test_track_order_status(clf):
    assert clf.classify("What is the order status?") == Intent.TRACK_ORDER


# ── Refund ────────────────────────────────────────────────────────────────────

def test_refund_want_refund(clf):
    assert clf.classify("I want a refund") == Intent.REFUND


def test_refund_money_back(clf):
    assert clf.classify("I need my money back") == Intent.REFUND


def test_refund_cancelled_order(clf):
    assert clf.classify("I cancelled my order and want reimbursement") == Intent.REFUND


# ── Billing ────────────────────────────────────────────────────────────────────

def test_billing_invoice(clf):
    assert clf.classify("I have a question about my invoice") == Intent.BILLING


def test_billing_overcharged(clf):
    assert clf.classify("I was overcharged on my last bill") == Intent.BILLING


def test_billing_transaction(clf):
    assert clf.classify("There's an unknown transaction on my account") == Intent.BILLING


# ── Complaint ──────────────────────────────────────────────────────────────────

def test_complaint_unhappy(clf):
    assert clf.classify("I'm very unhappy with this service") == Intent.COMPLAINT


def test_complaint_terrible(clf):
    assert clf.classify("The service was terrible") == Intent.COMPLAINT


def test_complaint_dissatisfied(clf):
    assert clf.classify("I am completely dissatisfied") == Intent.COMPLAINT


# ── Report Issue ───────────────────────────────────────────────────────────────

def test_report_issue_not_working(clf):
    assert clf.classify("The app is not working") == Intent.REPORT_ISSUE


def test_report_issue_error(clf):
    assert clf.classify("I keep getting an error message") == Intent.REPORT_ISSUE


def test_report_issue_broken(clf):
    assert clf.classify("Everything is broken") == Intent.REPORT_ISSUE


# ── General Inquiry ────────────────────────────────────────────────────────────

def test_general_inquiry_how(clf):
    assert clf.classify("How do I update my profile?") == Intent.GENERAL_INQUIRY


def test_general_inquiry_what(clf):
    assert clf.classify("What are your business hours?") == Intent.GENERAL_INQUIRY


# ── Confidence scores ─────────────────────────────────────────────────────────

def test_confidence_known_intent(clf):
    intent, confidence = clf.classify_with_confidence("Hello")
    assert intent == Intent.GREETING
    assert confidence == 1.0


def test_confidence_fallback(clf):
    intent, confidence = clf.classify_with_confidence("fjdsklfjdslkfjds")
    assert intent == Intent.GENERAL_INQUIRY
    assert confidence == 0.5


# ── Case insensitivity ────────────────────────────────────────────────────────

def test_case_insensitive(clf):
    assert clf.classify("HELLO") == Intent.GREETING
    assert clf.classify("BYE") == Intent.CLOSING
    assert clf.classify("THANK YOU") == Intent.GRATITUDE
