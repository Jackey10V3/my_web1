# blog/utils.py
import random
from django.core.mail import send_mail
from django.conf import settings

def generate_code(length=6):
    return ''.join(random.choices('0123456789', k=length))

def send_verification_code(email, code):
    subject = '【风与信笺】注册验证码'
    message = f'您的注册验证码是：{code}，5分钟内有效。请勿泄露给他人。'
    send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, [email])