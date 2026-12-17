"""Test data, kept apart from test logic."""

ENGLISH_TODOS = {
    "single_word": "Groceries",
    "sentence": "Buy milk and bread",
    "punctuation": "Call Mom, then email Bob: re 'Q4 plan'!",
    "mixed_case": "Review PR for the iOS App",
}

NON_ENGLISH_TODOS = {
    "ukrainian": "Купити молоко, хліб і ґудзики — їжак",
    "russian": "Позвонить маме",
    "german_umlauts": "Größere Äpfel für Übermorgen",
    "french_accents": "Réserver le café à côté de l'hôtel",
    "polish": "Zażółć gęślą jaźń",
    "greek": "Αγορά γάλακτος",
    "chinese": "买牛奶和面包",
    "japanese": "牛乳を買う（カタカナ）",
    "korean": "우유 사기",
    "arabic_rtl": "شراء الحليب",
    "hebrew_rtl": "לקנות חלב",
    "hindi": "दूध ख़रीदें",
    "thai": "ซื้อนม",
    "emoji": "Buy 🥛 and 🍞 🎉",
    "emoji_zwj_sequence": "Family trip 👨‍👩‍👧‍👦",
}

TODOS_WITH_NUMBERS = {
    "digits_only": "1234567890",
    "leading_number": "3 apples",
    "number_in_middle": "Buy 12 eggs today",
    "decimal_and_currency": "Pay invoice #4521 of $1,299.99",
    "date_and_time": "Meeting on 2026-12-31 at 09:30",
    "negative_and_math": "-42 + 7 = -35",
    "phone_number": "Call +1 (555) 010-9999",
    "zero": "0",
    "large_number": "99999999999999999999",
    "non_latin_digits": "Arabic-Indic ٤٥٦ and fullwidth １２３",
}

MARKUP_LIKE_TODOS = {
    "html_tags": "<b>bold</b> <i>italic</i>",
    "script_tag": "<script>window.__xss = 1</script>",
    "img_onerror": '<img src=x onerror="window.__xss=1">',
}

COMPLETE_FLOW_TODOS = ["Write test plan", "Automate regression", "Review results"]
DELETE_FLOW_TODOS = ["Book flights", "Renew passport", "Pack luggage"]

FILTER_ACTIVE_TODOS = ["Active one", "Active two"]
FILTER_COMPLETED_TODOS = ["Done one", "Done two"]
FILTER_ALL_TODOS_IN_ORDER = [
    FILTER_ACTIVE_TODOS[0],
    FILTER_COMPLETED_TODOS[0],
    FILTER_ACTIVE_TODOS[1],
    FILTER_COMPLETED_TODOS[1],
]

BLANK_INPUTS = {"empty": "", "spaces": "   ", "tab": "\t"}
