from django.urls import path
from .views import *

urlpatterns = [

    path("register/", register_page, name="register_page"),

    path("login/", login_page, name="login_page"),

    path("logout/", logout_page, name="logout_page"),

    path("update-profile/", update_profile, name="update_profile"),

]
