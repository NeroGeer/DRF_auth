from django.core.exceptions import PermissionDenied
from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.urls import reverse, reverse_lazy
from django.views import View
from django.views.generic import TemplateView, CreateView, UpdateView, ListView, DetailView


from .models import Profile
from .forms import AvatarForm, RegistrationForm, ProfileUpdateForm, EmailLoginForm
from .mixins import LoginRequired401Mixin


class AboutView(LoginRequiredMixin, TemplateView):
    template_name = 'myauth/about-me.html'


class RegisterView(CreateView):
    form_class = RegistrationForm
    template_name = 'myauth/register.html'
    success_url = reverse_lazy('myauth:about-me')

    def form_valid(self, form):
        user = form.save()

        user = authenticate(
            username=user.username,
            password=form.cleaned_data["password1"]
        )

        login(self.request, user)
        return redirect(self.success_url)


class EditAvatarView(LoginRequiredMixin, UpdateView):
    model = Profile
    form_class = AvatarForm
    template_name = "myauth/edit-avatar.html"

    def get_object(self,  queryset=None):
        return self.request.user.profile

    def dispatch(self, request, *args, **kwargs):
        profile = self.get_object()

        if not (request.user == profile.user or request.user.is_staff):
            raise PermissionDenied("У вас нет прав для редактирования этого профиля")

        return super().dispatch(request, *args, **kwargs)

    def get_success_url(self):
        return reverse_lazy('myauth:about-me')


class ProfileUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Profile
    form_class = ProfileUpdateForm
    template_name = 'myauth/edit-profile.html'
    success_url = reverse_lazy('myauth:about-me')

    def get_object(self, queryset=None):
        pk = self.kwargs.get('pk')
        if pk and self.request.user.is_staff:
            return Profile.objects.get(pk=pk)
        return self.request.user.profile

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs

    def test_func(self):
        profile = self.get_object()
        return self.request.user.is_staff or self.request.user == profile.user

    def get_success_url(self):
        profile = self.get_object()
        return reverse_lazy('myauth:profile_detail', kwargs={'pk': profile.pk})


class UserDeactivateView(LoginRequiredMixin, View):
    template_name = "myauth/user-deactivate.html"

    def get(self, request, *args, **kwargs):
        return render(request, self.template_name)

    def post(self, request, *args, **kwargs):
        user = request.user
        user.is_active = False
        user.save()

        logout(request)
        messages.success(request, "Account delete")
        return redirect(reverse('myauth:login'))


class MyLoginView(View):
    template_name = 'myauth/login.html'

    def get(self, request):
        form = EmailLoginForm()
        return render(request, self.template_name, {'form': form})

    def post(self, request):
        form = EmailLoginForm(request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('myauth:about-me')
        return render(request, self.template_name, {'form': form})


class MyLogoutView(LoginRequiredMixin, View):
    def post(self, request, *args, **kwargs):
        logout(request)
        return redirect("myauth:login")


class UsersListView(LoginRequired401Mixin, LoginRequiredMixin, ListView):
    model = Profile
    template_name = "myauth/profile_list.html"
    context_object_name = "profiles"


class UserDetailView(LoginRequired401Mixin, DetailView):
    model = Profile
    template_name = "myauth/profile_detail.html"
    context_object_name = "profile"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        profile = self.get_object()

        # Флаг редактирования: админ или сам пользователь
        context['can_edit'] = self.request.user.is_staff or self.request.user == profile.user
        return context


class TestForbiddenView(LoginRequiredMixin, UserPassesTestMixin, View):
    template_name = "myauth/test_forbidden.html"

    def test_func(self):
        user = self.request.user
        return user.has_perm('myauth.can_view_sensitive') or user.is_staff

    def handle_no_permission(self):
        return render(self.request, "myauth/403.html", status=403)

    def get(self, request, *args, **kwargs):
        return render(request, self.template_name)


