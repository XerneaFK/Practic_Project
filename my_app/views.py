from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login, logout
from django.forms import modelform_factory
from django.db.models import Sum
from django.http import HttpResponse
from django.contrib import messages
from django import forms
from openpyxl import Workbook
from datetime import date, datetime
from .models import Sotrudnik, FactDobycha, Ekskavator, Samosval, Uchastok, Smena, PlanDobycha, ReisSamosvala, Dolgnost, \
    Brigada


def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('dashboard')
        else:
            return render(request, 'login.html', {'error': 'Неверный логин или пароль'})
    return render(request, 'login.html')


def logout_view(request):
    logout(request)
    return redirect('login')


@login_required
def dashboard(request):
    context = {
        'sotrudnik_count': Sotrudnik.objects.count(),
        'uchastok_count': Uchastok.objects.count(),
        'ekskavator_count': Ekskavator.objects.count(),
        'samosval_count': Samosval.objects.count(),
        'today_dobycha': FactDobycha.objects.filter(date=date.today()).aggregate(total=Sum('volume_tons'))[
                             'total'] or 0,
        'recent_dobycha': FactDobycha.objects.all().select_related('smena', 'uchastok', 'ekskavator').order_by('-date')[
            :10],
    }
    return render(request, 'dashboard.html', context)


# ==================== СОТРУДНИКИ (CRUD) ====================

@login_required
def sotrudnik_list(request):
    if not request.user.has_perm('my_app.view_sotrudnik'):
        messages.error(request, 'У вас нет прав на просмотр списка сотрудников.')
        return redirect('dashboard')

    sotrudniki = Sotrudnik.objects.all().select_related('dolgnost', 'uchastok', 'brigada')
    return render(request, 'sotrudnik_list.html', {'sotrudniki': sotrudniki})


@login_required
def sotrudnik_detail(request, pk):
    if not request.user.has_perm('my_app.view_sotrudnik'):
        messages.error(request, 'У вас нет прав на просмотр сотрудника.')
        return redirect('sotrudnik_list')

    sotrudnik = get_object_or_404(Sotrudnik, pk=pk)
    return render(request, 'sotrudnik_detail.html', {'sotrudnik': sotrudnik})


@login_required
def sotrudnik_create(request):
    if not request.user.has_perm('my_app.add_sotrudnik'):
        messages.error(request, 'У вас нет прав на добавление сотрудников.')
        return redirect('sotrudnik_list')

    class SotrudnikForm(forms.ModelForm):
        class Meta:
            model = Sotrudnik
            fields = ['full_name', 'birth_date', 'dolgnost', 'uchastok', 'brigada', 'hire_date', 'fire_date', 'snils',
                      'inn', 'phone', 'address']
            widgets = {
                'full_name': forms.TextInput(attrs={'placeholder': 'Иванов Иван Иванович', 'style': 'width:100%'}),
                'birth_date': forms.DateInput(attrs={'type': 'date', 'style': 'width:100%'}),
                'hire_date': forms.DateInput(attrs={'type': 'date', 'style': 'width:100%'}),
                'fire_date': forms.DateInput(attrs={'type': 'date', 'style': 'width:100%'}),
                'snils': forms.TextInput(attrs={'placeholder': '123-456-789 01', 'style': 'width:100%'}),
                'inn': forms.TextInput(attrs={'placeholder': '123456789012', 'style': 'width:100%'}),
                'phone': forms.TextInput(attrs={'placeholder': '+7 900 123-45-67', 'style': 'width:100%'}),
                'address': forms.Textarea(attrs={'rows': 2, 'style': 'width:100%'}),
            }

    if request.method == 'POST':
        form = SotrudnikForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Сотрудник успешно добавлен!')
            return redirect('sotrudnik_list')
        else:
            messages.error(request, 'Ошибка при добавлении сотрудника.')
    else:
        form = SotrudnikForm()

    return render(request, 'sotrudnik_form.html', {'form': form, 'title': 'Добавить сотрудника'})


@login_required
def sotrudnik_update(request, pk):
    if not request.user.has_perm('my_app.change_sotrudnik'):
        messages.error(request, 'У вас нет прав на редактирование сотрудников.')
        return redirect('sotrudnik_list')

    sotrudnik = get_object_or_404(Sotrudnik, pk=pk)

    class SotrudnikForm(forms.ModelForm):
        class Meta:
            model = Sotrudnik
            fields = ['full_name', 'birth_date', 'dolgnost', 'uchastok', 'brigada', 'hire_date', 'fire_date', 'snils',
                      'inn', 'phone', 'address']
            widgets = {
                'full_name': forms.TextInput(attrs={'style': 'width:100%'}),
                'birth_date': forms.DateInput(attrs={'type': 'date', 'style': 'width:100%'}),
                'hire_date': forms.DateInput(attrs={'type': 'date', 'style': 'width:100%'}),
                'fire_date': forms.DateInput(attrs={'type': 'date', 'style': 'width:100%'}),
                'snils': forms.TextInput(attrs={'style': 'width:100%'}),
                'inn': forms.TextInput(attrs={'style': 'width:100%'}),
                'phone': forms.TextInput(attrs={'style': 'width:100%'}),
                'address': forms.Textarea(attrs={'rows': 2, 'style': 'width:100%'}),
            }

    if request.method == 'POST':
        form = SotrudnikForm(request.POST, instance=sotrudnik)
        if form.is_valid():
            form.save()
            messages.success(request, 'Сотрудник успешно обновлён!')
            return redirect('sotrudnik_list')
        else:
            messages.error(request, 'Ошибка при обновлении сотрудника.')
    else:
        form = SotrudnikForm(instance=sotrudnik)

    return render(request, 'sotrudnik_form.html', {'form': form, 'title': 'Редактировать сотрудника'})


@login_required
def sotrudnik_delete(request, pk):
    if not request.user.has_perm('my_app.delete_sotrudnik'):
        messages.error(request, 'У вас нет прав на удаление сотрудников.')
        return redirect('sotrudnik_list')

    sotrudnik = get_object_or_404(Sotrudnik, pk=pk)
    if request.method == 'POST':
        sotrudnik.delete()
        messages.success(request, 'Сотрудник успешно удалён!')
        return redirect('sotrudnik_list')
    return render(request, 'sotrudnik_confirm_delete.html', {'sotrudnik': sotrudnik})


# ==================== ФАКТ ДОБЫЧИ (CRUD) ====================

@login_required
def fact_dobycha_list(request):
    if not request.user.has_perm('my_app.view_factdobycha'):
        messages.error(request, 'У вас нет прав на просмотр фактов добычи.')
        return redirect('dashboard')

    fact_list = FactDobycha.objects.all().select_related('smena', 'uchastok', 'ekskavator', 'sotrudnik').order_by(
        '-date', '-smena')
    return render(request, 'fact_dobycha_list.html', {'fact_list': fact_list})


@login_required
def fact_dobycha_create(request):
    if not request.user.has_perm('my_app.add_factdobycha'):
        messages.error(request, 'У вас нет прав на добавление записей о добыче.')
        return redirect('fact_dobycha_list')

    class FactDobychaForm(forms.ModelForm):
        class Meta:
            model = FactDobycha
            fields = ['date', 'smena', 'uchastok', 'ekskavator', 'sotrudnik', 'volume_tons', 'work_start', 'work_end',
                      'downtime_hours', 'downtime_reason', 'status']
            widgets = {
                'date': forms.DateInput(attrs={'type': 'date', 'style': 'width:100%'}),
                'work_start': forms.TimeInput(attrs={'type': 'time', 'style': 'width:100%'}),
                'work_end': forms.TimeInput(attrs={'type': 'time', 'style': 'width:100%'}),
                'downtime_reason': forms.Textarea(attrs={'rows': 2, 'style': 'width:100%'}),
            }

    if request.method == 'POST':
        form = FactDobychaForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Запись о добыче успешно добавлена!')
            return redirect('fact_dobycha_list')
        else:
            messages.error(request, 'Ошибка при добавлении записи.')
    else:
        form = FactDobychaForm()

    return render(request, 'fact_dobycha_form.html', {'form': form, 'title': 'Добавить факт добычи'})


@login_required
def fact_dobycha_update(request, pk):
    if not request.user.has_perm('my_app.change_factdobycha'):
        messages.error(request, 'У вас нет прав на редактирование записей о добыче.')
        return redirect('fact_dobycha_list')

    fact = get_object_or_404(FactDobycha, pk=pk)

    class FactDobychaForm(forms.ModelForm):
        class Meta:
            model = FactDobycha
            fields = ['date', 'smena', 'uchastok', 'ekskavator', 'sotrudnik', 'volume_tons', 'work_start', 'work_end',
                      'downtime_hours', 'downtime_reason', 'status']
            widgets = {
                'date': forms.DateInput(attrs={'type': 'date', 'style': 'width:100%'}),
                'work_start': forms.TimeInput(attrs={'type': 'time', 'style': 'width:100%'}),
                'work_end': forms.TimeInput(attrs={'type': 'time', 'style': 'width:100%'}),
                'downtime_reason': forms.Textarea(attrs={'rows': 2, 'style': 'width:100%'}),
            }

    if request.method == 'POST':
        form = FactDobychaForm(request.POST, instance=fact)
        if form.is_valid():
            form.save()
            messages.success(request, 'Запись о добыче успешно обновлена!')
            return redirect('fact_dobycha_list')
        else:
            messages.error(request, 'Ошибка при обновлении записи.')
    else:
        form = FactDobychaForm(instance=fact)

    return render(request, 'fact_dobycha_form.html', {'form': form, 'title': 'Редактировать факт добычи'})


@login_required
def fact_dobycha_delete(request, pk):
    if not request.user.has_perm('my_app.delete_factdobycha'):
        messages.error(request, 'У вас нет прав на удаление записей о добыче.')
        return redirect('fact_dobycha_list')

    fact = get_object_or_404(FactDobycha, pk=pk)
    if request.method == 'POST':
        fact.delete()
        messages.success(request, 'Запись о добыче успешно удалена!')
        return redirect('fact_dobycha_list')
    return render(request, 'fact_dobycha_confirm_delete.html', {'fact': fact})


# ==================== ЭКСКАВАТОРЫ (CRUD) ====================

@login_required
def ekskavator_list(request):
    if not request.user.has_perm('my_app.view_ekskavator'):
        messages.error(request, 'У вас нет прав на просмотр экскаваторов.')
        return redirect('dashboard')

    ekskavatory = Ekskavator.objects.all().select_related('uchastok')
    return render(request, 'ekskavator_list.html', {'ekskavatory': ekskavatory})


@login_required
def ekskavator_create(request):
    if not request.user.has_perm('my_app.add_ekskavator'):
        messages.error(request, 'У вас нет прав на добавление экскаваторов.')
        return redirect('ekskavator_list')

    class EkskavatorForm(forms.ModelForm):
        class Meta:
            model = Ekskavator
            fields = ['model', 'inv_number', 'year_of_issue', 'commission_date', 'status', 'productivity_tons_per_hour',
                      'fuel_consumption_lph', 'uchastok']
            widgets = {
                'model': forms.TextInput(attrs={'placeholder': 'ЭКГ-5А', 'style': 'width:100%'}),
                'inv_number': forms.TextInput(attrs={'placeholder': 'Э-001', 'style': 'width:100%'}),
                'year_of_issue': forms.NumberInput(attrs={'placeholder': '2015', 'style': 'width:100%'}),
                'commission_date': forms.DateInput(attrs={'type': 'date', 'style': 'width:100%'}),
            }

    if request.method == 'POST':
        form = EkskavatorForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Экскаватор успешно добавлен!')
            return redirect('ekskavator_list')
        else:
            messages.error(request, 'Ошибка при добавлении экскаватора.')
    else:
        form = EkskavatorForm()

    return render(request, 'ekskavator_form.html', {'form': form, 'title': 'Добавить экскаватор'})


@login_required
def ekskavator_update(request, pk):
    if not request.user.has_perm('my_app.change_ekskavator'):
        messages.error(request, 'У вас нет прав на редактирование экскаваторов.')
        return redirect('ekskavator_list')

    ekskavator = get_object_or_404(Ekskavator, pk=pk)

    class EkskavatorForm(forms.ModelForm):
        class Meta:
            model = Ekskavator
            fields = ['model', 'inv_number', 'year_of_issue', 'commission_date', 'status', 'productivity_tons_per_hour',
                      'fuel_consumption_lph', 'uchastok']
            widgets = {
                'commission_date': forms.DateInput(attrs={'type': 'date', 'style': 'width:100%'}),
            }

    if request.method == 'POST':
        form = EkskavatorForm(request.POST, instance=ekskavator)
        if form.is_valid():
            form.save()
            messages.success(request, 'Экскаватор успешно обновлён!')
            return redirect('ekskavator_list')
        else:
            messages.error(request, 'Ошибка при обновлении экскаватора.')
    else:
        form = EkskavatorForm(instance=ekskavator)

    return render(request, 'ekskavator_form.html', {'form': form, 'title': 'Редактировать экскаватор'})


@login_required
def ekskavator_delete(request, pk):
    if not request.user.has_perm('my_app.delete_ekskavator'):
        messages.error(request, 'У вас нет прав на удаление экскаваторов.')
        return redirect('ekskavator_list')

    ekskavator = get_object_or_404(Ekskavator, pk=pk)
    if request.method == 'POST':
        ekskavator.delete()
        messages.success(request, 'Экскаватор успешно удалён!')
        return redirect('ekskavator_list')
    return render(request, 'ekskavator_confirm_delete.html', {'ekskavator': ekskavator})


# ==================== САМОСВАЛЫ ====================

@login_required
def samosval_list(request):
    if not request.user.has_perm('my_app.view_samosval'):
        messages.error(request, 'У вас нет прав на просмотр самосвалов.')
        return redirect('dashboard')

    samosvaly = Samosval.objects.all().select_related('uchastok')
    return render(request, 'samosval_list.html', {'samosvaly': samosvaly})


@login_required
def samosval_create(request):
    if not request.user.has_perm('my_app.add_samosval'):
        messages.error(request, 'У вас нет прав на добавление самосвалов.')
        return redirect('samosval_list')

    class SamosvalForm(forms.ModelForm):
        class Meta:
            model = Samosval
            fields = ['model', 'license_plate', 'inv_number', 'load_capacity_tons', 'year_of_issue', 'commission_date',
                      'status', 'fuel_consumption_lp100km', 'uchastok']
            widgets = {
                'model': forms.TextInput(attrs={'placeholder': 'БелАЗ-75131', 'style': 'width:100%'}),
                'license_plate': forms.TextInput(attrs={'placeholder': 'Х123ХХ 19', 'style': 'width:100%'}),
                'inv_number': forms.TextInput(attrs={'placeholder': 'С-001', 'style': 'width:100%'}),
                'load_capacity_tons': forms.NumberInput(
                    attrs={'placeholder': '130.00', 'step': '0.01', 'style': 'width:100%'}),
                'commission_date': forms.DateInput(attrs={'type': 'date', 'style': 'width:100%'}),
            }

    if request.method == 'POST':
        form = SamosvalForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Самосвал успешно добавлен!')
            return redirect('samosval_list')
        else:
            messages.error(request, 'Ошибка при добавлении самосвала.')
    else:
        form = SamosvalForm()

    return render(request, 'samosval_form.html', {'form': form, 'title': 'Добавить самосвал'})


@login_required
def samosval_update(request, pk):
    if not request.user.has_perm('my_app.change_samosval'):
        messages.error(request, 'У вас нет прав на редактирование самосвалов.')
        return redirect('samosval_list')

    samosval = get_object_or_404(Samosval, pk=pk)

    class SamosvalForm(forms.ModelForm):
        class Meta:
            model = Samosval
            fields = ['model', 'license_plate', 'inv_number', 'load_capacity_tons', 'year_of_issue', 'commission_date',
                      'status', 'fuel_consumption_lp100km', 'uchastok']
            widgets = {
                'commission_date': forms.DateInput(attrs={'type': 'date', 'style': 'width:100%'}),
            }

    if request.method == 'POST':
        form = SamosvalForm(request.POST, instance=samosval)
        if form.is_valid():
            form.save()
            messages.success(request, 'Самосвал успешно обновлён!')
            return redirect('samosval_list')
        else:
            messages.error(request, 'Ошибка при обновлении самосвала.')
    else:
        form = SamosvalForm(instance=samosval)

    return render(request, 'samosval_form.html', {'form': form, 'title': 'Редактировать самосвал'})


@login_required
def samosval_delete(request, pk):
    if not request.user.has_perm('my_app.delete_samosval'):
        messages.error(request, 'У вас нет прав на удаление самосвалов.')
        return redirect('samosval_list')

    samosval = get_object_or_404(Samosval, pk=pk)
    if request.method == 'POST':
        samosval.delete()
        messages.success(request, 'Самосвал успешно удалён!')
        return redirect('samosval_list')
    return render(request, 'samosval_confirm_delete.html', {'samosval': samosval})


# ==================== РЕЙСЫ ====================

@login_required
def reis_list(request):
    if not request.user.has_perm('my_app.view_reissamosvala'):
        messages.error(request, 'У вас нет прав на просмотр рейсов.')
        return redirect('dashboard')

    reisy = ReisSamosvala.objects.all().select_related('samosval', 'sotrudnik', 'smena').order_by('-date')
    return render(request, 'reis_list.html', {'reisy': reisy})


@login_required
def reis_create(request):
    # Проверка прав
    if not request.user.has_perm('my_app.add_reissamosvala'):
        messages.error(request, 'У вас нет прав на добавление рейсов.')
        return redirect('reis_list')

    # Если пользователь не админ и не диспетчер и не мастер — привязываем его как водителя
    if request.user.userprofile.role not in ['admin', 'dispetcher', 'master']:
        # Подставляем текущего сотрудника
        from .models import UserProfile
        profile = UserProfile.objects.get(user=request.user)
        initial_data = {'sotrudnik': profile.sotrudnik} if profile.sotrudnik else {}
    else:
        initial_data = {}

    class ReisForm(forms.ModelForm):
        class Meta:
            model = ReisSamosvala
            fields = ['samosval', 'sotrudnik', 'date', 'smena', 'load_point', 'unload_point', 'volume_tons',
                      'distance_km', 'fuel_consumed', 'travel_time_minutes']
            widgets = {
                'date': forms.DateInput(attrs={'type': 'date', 'style': 'width:100%'}),
                'load_point': forms.TextInput(attrs={'placeholder': 'Забой №1', 'style': 'width:100%'}),
                'unload_point': forms.TextInput(attrs={'placeholder': 'Склад №1', 'style': 'width:100%'}),
                'volume_tons': forms.NumberInput(
                    attrs={'placeholder': '130.00', 'step': '0.01', 'style': 'width:100%'}),
                'distance_km': forms.NumberInput(attrs={'placeholder': '5.5', 'step': '0.1', 'style': 'width:100%'}),
            }

    if request.method == 'POST':
        form = ReisForm(request.POST)
        if form.is_valid():
            reis = form.save(commit=False)
            # Если не админ и не диспетчер — привязываем текущего сотрудника
            if request.user.userprofile.role not in ['admin', 'dispetcher', 'master']:
                profile = UserProfile.objects.get(user=request.user)
                reis.sotrudnik = profile.sotrudnik
            reis.save()
            messages.success(request, 'Рейс успешно добавлен!')
            return redirect('reis_list')
        else:
            messages.error(request, 'Ошибка при добавлении рейса.')
    else:
        form = ReisForm(initial=initial_data)

    return render(request, 'reis_form.html', {'form': form, 'title': 'Добавить рейс'})


@login_required
def reis_update(request, pk):
    if not request.user.has_perm('my_app.change_reissamosvala'):
        messages.error(request, 'У вас нет прав на редактирование рейсов.')
        return redirect('reis_list')

    reis = get_object_or_404(ReisSamosvala, pk=pk)

    class ReisForm(forms.ModelForm):
        class Meta:
            model = ReisSamosvala
            fields = ['samosval', 'sotrudnik', 'date', 'smena', 'load_point', 'unload_point', 'volume_tons',
                      'distance_km', 'fuel_consumed', 'travel_time_minutes']
            widgets = {
                'date': forms.DateInput(attrs={'type': 'date', 'style': 'width:100%'}),
            }

    if request.method == 'POST':
        form = ReisForm(request.POST, instance=reis)
        if form.is_valid():
            form.save()
            messages.success(request, 'Рейс успешно обновлён!')
            return redirect('reis_list')
        else:
            messages.error(request, 'Ошибка при обновлении рейса.')
    else:
        form = ReisForm(instance=reis)

    return render(request, 'reis_form.html', {'form': form, 'title': 'Редактировать рейс'})


@login_required
def reis_delete(request, pk):
    if not request.user.has_perm('my_app.delete_reissamosvala'):
        messages.error(request, 'У вас нет прав на удаление рейсов.')
        return redirect('reis_list')

    reis = get_object_or_404(ReisSamosvala, pk=pk)
    if request.method == 'POST':
        reis.delete()
        messages.success(request, 'Рейс успешно удалён!')
        return redirect('reis_list')
    return render(request, 'reis_confirm_delete.html', {'reis': reis})


# ==================== ПЛАН ДОБЫЧИ ====================

@login_required
def plan_dobycha_list(request):
    if not request.user.has_perm('my_app.view_plandobycha'):
        messages.error(request, 'У вас нет прав на просмотр планов добычи.')
        return redirect('dashboard')

    plans = PlanDobycha.objects.all().select_related('uchastok')
    return render(request, 'plan_dobycha_list.html', {'plans': plans})


@login_required
def plan_dobycha_create(request):
    if not request.user.has_perm('my_app.add_plandobycha'):
        messages.error(request, 'У вас нет прав на добавление планов добычи.')
        return redirect('plan_dobycha_list')

    class PlanDobychaForm(forms.ModelForm):
        class Meta:
            model = PlanDobycha
            fields = ['uchastok', 'year_month', 'plan_volume_tons', 'plan_cost_per_ton', 'approved_date']
            widgets = {
                'year_month': forms.DateInput(attrs={'type': 'date', 'style': 'width:100%'}),
                'plan_volume_tons': forms.NumberInput(
                    attrs={'placeholder': '150000.00', 'step': '0.01', 'style': 'width:100%'}),
                'plan_cost_per_ton': forms.NumberInput(
                    attrs={'placeholder': '2500.00', 'step': '0.01', 'style': 'width:100%'}),
                'approved_date': forms.DateInput(attrs={'type': 'date', 'style': 'width:100%'}),
            }

    if request.method == 'POST':
        form = PlanDobychaForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'План добычи успешно добавлен!')
            return redirect('plan_dobycha_list')
        else:
            messages.error(request, 'Ошибка при добавлении плана.')
    else:
        form = PlanDobychaForm()

    return render(request, 'plan_dobycha_form.html', {'form': form, 'title': 'Добавить план добычи'})


# ==================== ЭКСПОРТ EXCEL ====================

@login_required
def export_report_excel(request):
    if not request.user.has_perm('my_app.view_factdobycha'):
        messages.error(request, 'У вас нет прав на экспорт отчётов.')
        return redirect('dashboard')

    from_date = request.GET.get('from_date')
    to_date = request.GET.get('to_date')

    if from_date and to_date:
        dobycha = FactDobycha.objects.filter(date__gte=from_date, date__lte=to_date).select_related('uchastok', 'smena')
        title = f'Отчёт с {from_date} по {to_date}'
    else:
        dobycha = FactDobycha.objects.all().select_related('uchastok', 'smena')
        title = 'Полный отчёт по добыче'

    wb = Workbook()
    ws = wb.active
    ws.title = 'Добыча угля'

    ws['A1'] = title
    ws['A3'] = 'Дата'
    ws['B3'] = 'Смена'
    ws['C3'] = 'Участок'
    ws['D3'] = 'Экскаватор'
    ws['E3'] = 'Объём (т)'
    ws['F3'] = 'Статус'

    row = 4
    for item in dobycha:
        ws[f'A{row}'] = item.date
        ws[f'B{row}'] = str(item.smena)
        ws[f'C{row}'] = item.uchastok.name
        ws[f'D{row}'] = str(item.ekskavator)
        ws[f'E{row}'] = float(item.volume_tons)
        ws[f'F{row}'] = item.status
        row += 1

    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = f'attachment; filename="report_{datetime.now().strftime("%Y%m%d")}.xlsx"'
    wb.save(response)
    return response