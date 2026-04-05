from django.urls import path
from . import views
from man_views import *
from django.contrib.auth import views as auth_views
from .views import CustomPasswordResetView
urlpatterns = [
    path('project-setup/', views.project_setup_view, name='project_setup'),
    path('manage-doc-index/', views.manage_doc_index_view, name='manage_doc_index'),
    path('index/', views.index, name='index'),
    path('register/', views.register_view, name='register'),
    path('verify-email/<uidb64>/<token>/', views.verify_email_view, name='verify_email'),
    path('login/', views.login_view, name='login'),   
    path('about/', views.about, name='about'),
    path('logout/', views.logout_view, name='logout'),
    # path('sp_project_form/', views.sp_project_form_view, name='sp_project_form'),
    # path('sp_project_form_2/', views.sp_project_form_view, name='sp_project_form_2'),
    path('abstract_ack/', views.abstract_ack_view, name='abstract_ack_view'),
    path('chapter_1/', views.chapter_1_view, name='chapter_1'),
    path('chapter_2/', views.chapter_2_view, name='chapter_2'),
    path('chapter_3/', views.chapter_3_view, name='chapter_3'),
    path('chapter_4/', views.chapter_4_view, name='chapter_4'),
    path('chapter_5/', views.chapter_5_view, name='chapter_5'),
    path('refer/', views.refer_view, name='refer'),
    path('', views.home_view, name='home'),
    # ใบรับรองปริญญานิพนธ์
    path('certificate/', views.certificate_view, name='certificate'),
    path('legal/terms/', views.terms_view, name='terms'),
    path('legal/privacy/', views.privacy_view, name='privacy'),
    path('researcher/', views.researcher_view, name='researcher'),
    # สารบัญ
    path('contents/', views.contents_view, name='contents'),
    # Path สำหรับระบบลืมรหัสผ่าน
    path('password_reset/', CustomPasswordResetView.as_view(), name='password_reset'),
    path('password_reset/done/', auth_views.PasswordResetDoneView.as_view(template_name='password_reset_done.html'), name='password_reset_done'),
    path('reset/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(template_name='password_reset_confirm.html'), name='password_reset_confirm'),
    path('reset/done/', auth_views.PasswordResetCompleteView.as_view(template_name='password_reset_complete.html'), name='password_reset_complete'),
    path('profile/', views.profile_management_view, name='profile'),
    path('profile/delete-data/', views.delete_user_data_view, name='delete_user_data'),
    
    
    
    
]

