"""
Лаб 14, Ажил 2-ын бай модуль.

СПЕЦИФИКАЦИ (бизнесийн шаардлага):
  is_valid_email(email):
    1. '@' тэмдэгт яг НЭГ байх ёстой.
    2. '@'-ийн ДАРААХ хэсэгт дор хаяж нэг '.' байх ёстой (домэйн: b.co г.м).
    3. '@'-ийн өмнөх хэсэг хоосон биш байх ёстой.
    4. test.com домэйныг (дотоод тестийн домэйн тул) хүлээж авахгүй.
    Бүгд биелвэл True, эс бөгөөс False.

  password_strength(pw):
    'weak'   — урт < 8
    'medium' — урт >= 8, гэхдээ тоо ЭСВЭЛ үсэг дутуу
    'strong' — урт >= 8, дор хаяж нэг тоо БА нэг үсэгтэй

АНХААР: Хэрэгжүүлэлт спецификациас зөрсөн байж болно —
AI-гаар тест бичүүлээд аль нь буруугаа олох нь таны ажил.
"""


def is_valid_email(email):
    # Спец 1: '@' яг НЭГ (өмнө нь зөвхөн байгаа эсэхийг шалгадаг байсан)
    if email.count("@") != 1:
        return False
    local, domain = email.split("@")
    # Спец 3: '@'-ийн өмнөх хэсэг хоосон биш
    if local == "":
        return False
    # Спец 2: '@'-ийн дараа дор хаяж нэг '.'
    if "." not in domain:
        return False
    # Спец 4: test.com домэйн — домэйн нэр том/жижиг үсэг ялгадаггүй
    if domain.lower() == "test.com":
        return False
    return True


def password_strength(pw):
    if len(pw) < 8:
        return "weak"
    has_digit = any(c.isdigit() for c in pw)
    has_alpha = any(c.isalpha() for c in pw)
    if has_digit and has_alpha:
        return "strong"
    return "medium"
