from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import authenticate
from .models import CustomUser
from django.core.exceptions import ValidationError
from email_validator import validate_email, EmailNotValidError

class RegisterForm(UserCreationForm):
    email = forms.EmailField(
        required=True,
        label='อีเมล',
        widget=forms.EmailInput(attrs={
            'class': 'form-input',
            'placeholder': 'กรอกอีเมลของคุณ',
            'autocomplete': 'email'
        })
    )
    full_name = forms.CharField(
        max_length=150,
        label='ชื่อ-นามสกุล',
        widget=forms.TextInput(attrs={
            'class': 'form-input',
            'placeholder': 'กรอกชื่อ-นามสกุล',
            'autocomplete': 'name'
        })
    )

    class Meta:
        model = CustomUser
        fields = ['username', 'full_name', 'email', 'password1', 'password2']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['username'].label = 'ชื่อผู้ใช้'
        self.fields['username'].widget.attrs.update({
            'class': 'form-input',
            'placeholder': 'กรอกชื่อผู้ใช้',
            'autocomplete': 'username'
        })

        self.fields['password1'].label = 'รหัสผ่าน'
        self.fields['password1'].widget.attrs.update({
            'class': 'form-input',
            'placeholder': 'กรอกรหัสผ่าน',
            'autocomplete': 'new-password'
        })

        self.fields['password2'].label = 'ยืนยันรหัสผ่าน'
        self.fields['password2'].widget.attrs.update({
            'class': 'form-input',
            'placeholder': 'ยืนยันรหัสผ่าน',
            'autocomplete': 'new-password'
        })

    def clean_email(self):
        email = self.cleaned_data.get('email')
        
        # 1. เช็คว่ามีอยู่จริงไหมผ่าน email-validator (เช็ค Syntax & MX Records Domain)
        try:
            # check_deliverability=True จะส่ง DNS query ไปเช็ค MX record
            valid = validate_email(email, check_deliverability=True)
            email = valid.normalized
        except EmailNotValidError as e:
            # จะเกิด error หากรูปแบบอีเมลผิด หรือโดเมนไม่มีเมล์จริงรองรับ
            raise forms.ValidationError(f"อีเมลนี้ไม่สามารถใช้งานได้: {str(e)}")

        # 2. เช็คซ้ำในระบบ
        user_qs = CustomUser.objects.filter(email=email)
        if user_qs.exists():
            # หากมีผู้ใช้ที่ยังไม่เคยยืนยันอีเมล (is_active=False และยังไม่เคย Login) 
            # ให้สามารถสมัครทับ (ลงทะเบียนใหม่และรอรับเมลใหม่) ได้
            inactive_unverified = user_qs.filter(is_active=False, last_login__isnull=True)
            if inactive_unverified.exists():
                inactive_unverified.delete()
            else:
                raise forms.ValidationError("อีเมลนี้ถูกใช้งานแล้ว")
        return email

    def clean_username(self):
        # ไม่เช็กซ้ำแล้ว ปล่อยให้ username ซ้ำกันได้
        return self.cleaned_data.get('username')

   
    



class LoginForm(forms.Form):
    email = forms.EmailField(
        label='อีเมล',
        widget=forms.EmailInput(attrs={
            'class': 'form-input',
            'placeholder': 'กรอกอีเมลของคุณ',
            'autocomplete': 'email'
        })
    )
    password = forms.CharField(
        label='รหัสผ่าน',
        widget=forms.PasswordInput(attrs={
            'class': 'form-input',
            'placeholder': 'กรอกรหัสผ่าน',
            'autocomplete': 'current-password'
        })
    )

    def clean(self):
        email = self.cleaned_data.get('email')
        password = self.cleaned_data.get('password')
        if email and password:
            from .models import CustomUser
            user_qs = CustomUser.objects.filter(email=email)
            if user_qs.exists() and not user_qs.first().is_active:
                raise forms.ValidationError("กรุณายืนยันอีเมลของคุณก่อนเข้าสู่ระบบ")
            
            self.user = authenticate(email=email, password=password)
            if self.user is None:
                raise forms.ValidationError("อีเมลหรือรหัสผ่านไม่ถูกต้อง")
        return self.cleaned_data

    def get_user(self):
        return self.user
