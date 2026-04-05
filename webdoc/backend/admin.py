from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser, DocIntroduction, DocAbstract, Advisor

class CustomUserAdmin(UserAdmin):
    model = CustomUser
    list_display = ['email', 'username', 'full_name', 'is_active', 'is_staff']
    fieldsets = UserAdmin.fieldsets + (
        (None, {'fields': ('full_name',)}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        (None, {'fields': ('full_name',)}),
    )

admin.site.register(CustomUser, CustomUserAdmin)

@admin.register(DocIntroduction)
class DocIntroductionAdmin(admin.ModelAdmin):
    list_display = ['doc_id', 'user', 'name_pro_th', 'created_at']
    search_fields = ['name_pro_th', 'user__email']

@admin.register(DocAbstract)
class DocAbstractAdmin(admin.ModelAdmin):
    list_display = ['doc_id', 'user', 'total_pages', 'keyword_th']
    search_fields = ['user__email']

@admin.register(Advisor)
class AdvisorAdmin(admin.ModelAdmin):
    list_display = ['advisor_id', 'name_th', 'name_en', 'dept_th']
    search_fields = ['name_th', 'name_en', 'dept_th']
