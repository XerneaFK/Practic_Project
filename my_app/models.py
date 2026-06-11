from django.db import models
from django.contrib.auth.models import User
from django.urls import reverse


class UserProfile(models.Model):
    ROLE_CHOICES = [
        ('admin', 'Администратор'),
        ('dispetcher', 'Диспетчер'),
        ('master', 'Горный мастер'),
        ('nachalnik', 'Начальник участка'),
        ('buhgalter', 'Бухгалтер'),
        ('ekskavatorchik', 'Экскаваторщик'),
        ('voditel', 'Водитель'),
    ]
    user = models.OneToOneField(User, on_delete=models.CASCADE, verbose_name='Пользователь')
    sotrudnik = models.ForeignKey('Sotrudnik', on_delete=models.SET_NULL, null=True, blank=True,
                                  verbose_name='Сотрудник')
    role = models.CharField(max_length=50, choices=ROLE_CHOICES, default='ekskavatorchik', verbose_name='Роль')

    class Meta:
        verbose_name = 'Профиль пользователя'
        verbose_name_plural = 'Профили пользователей'

    def __str__(self):
        return f'{self.user.username} - {self.get_role_display()}'

class Uchastok(models.Model):
    STATUS_CHOICES = [
        ('активный', 'Активный'),
        ('на реконструкции', 'На реконструкции'),
        ('законсервирован', 'Законсервирован'),
    ]
    name = models.CharField(max_length=100, verbose_name='Название')
    location = models.CharField(max_length=200, blank=True, verbose_name='Местоположение')
    area_hectares = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, verbose_name='Площадь (га)')
    start_date = models.DateField(null=True, blank=True, verbose_name='Дата ввода')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='активный', verbose_name='Статус')

    class Meta:
        verbose_name = 'Участок'
        verbose_name_plural = 'Участки'

    def __str__(self):
        return self.name


class Brigada(models.Model):
    name = models.CharField(max_length=100, verbose_name='Название')
    uchastok = models.ForeignKey(Uchastok, on_delete=models.CASCADE, verbose_name='Участок')
    brigadir = models.CharField(max_length=100, blank=True, verbose_name='Бригадир')
    persons_count = models.IntegerField(default=0, verbose_name='Количество человек')
    work_schedule = models.CharField(max_length=50, blank=True, verbose_name='График работы')

    class Meta:
        verbose_name = 'Бригада'
        verbose_name_plural = 'Бригады'

    def __str__(self):
        return self.name


class Dolgnost(models.Model):
    CATEGORY_CHOICES = [
        ('рабочая', 'Рабочая'),
        ('ИТР', 'Инженерно-техническая'),
        ('административная', 'Административная'),
    ]
    name = models.CharField(max_length=100, verbose_name='Наименование')
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES, default='рабочая', verbose_name='Категория')
    salary = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, verbose_name='Оклад')
    duties = models.TextField(blank=True, verbose_name='Обязанности')

    class Meta:
        verbose_name = 'Должность'
        verbose_name_plural = 'Должности'

    def __str__(self):
        return self.name


class Sotrudnik(models.Model):
    full_name = models.CharField(max_length=255, verbose_name='ФИО')
    birth_date = models.DateField(null=True, blank=True, verbose_name='Дата рождения')
    dolgnost = models.ForeignKey(Dolgnost, on_delete=models.SET_NULL, null=True, blank=True, verbose_name='Должность')
    uchastok = models.ForeignKey(Uchastok, on_delete=models.SET_NULL, null=True, blank=True, verbose_name='Участок')
    brigada = models.ForeignKey(Brigada, on_delete=models.SET_NULL, null=True, blank=True, verbose_name='Бригада')
    hire_date = models.DateField(verbose_name='Дата приёма')
    fire_date = models.DateField(null=True, blank=True, verbose_name='Дата увольнения')
    snils = models.CharField(max_length=14, unique=True, null=True, blank=True, verbose_name='СНИЛС')
    inn = models.CharField(max_length=12, unique=True, null=True, blank=True, verbose_name='ИНН')
    phone = models.CharField(max_length=20, blank=True, verbose_name='Телефон')
    address = models.TextField(blank=True, verbose_name='Адрес')

    class Meta:
        verbose_name = 'Сотрудник'
        verbose_name_plural = 'Сотрудники'

    def __str__(self):
        return self.full_name

    def get_absolute_url(self):
        return reverse('sotrudnik_detail', args=[str(self.id)])


class Ekskavator(models.Model):
    STATUS_CHOICES = [
        ('исправен', 'Исправен'),
        ('в ремонте', 'В ремонте'),
        ('списан', 'Списан'),
    ]
    model = models.CharField(max_length=100, verbose_name='Модель')
    inv_number = models.CharField(max_length=50, unique=True, verbose_name='Инвентарный номер')
    year_of_issue = models.IntegerField(null=True, blank=True, verbose_name='Год выпуска')
    commission_date = models.DateField(null=True, blank=True, verbose_name='Дата ввода')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='исправен', verbose_name='Состояние')
    productivity_tons_per_hour = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, verbose_name='Производительность (т/ч)')
    fuel_consumption_lph = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True, verbose_name='Расход топлива (л/ч)')
    uchastok = models.ForeignKey(Uchastok, on_delete=models.SET_NULL, null=True, blank=True, verbose_name='Участок')

    class Meta:
        verbose_name = 'Экскаватор'
        verbose_name_plural = 'Экскаваторы'

    def __str__(self):
        return f'{self.model} - {self.inv_number}'


class Samosval(models.Model):
    STATUS_CHOICES = [
        ('исправен', 'Исправен'),
        ('в ремонте', 'В ремонте'),
        ('списан', 'Списан'),
    ]
    model = models.CharField(max_length=100, verbose_name='Модель')
    license_plate = models.CharField(max_length=20, unique=True, verbose_name='Госномер')
    inv_number = models.CharField(max_length=50, unique=True, verbose_name='Инвентарный номер')
    load_capacity_tons = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='Грузоподъёмность (т)')
    year_of_issue = models.IntegerField(null=True, blank=True, verbose_name='Год выпуска')
    commission_date = models.DateField(null=True, blank=True, verbose_name='Дата ввода')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='исправен', verbose_name='Состояние')
    fuel_consumption_lp100km = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True, verbose_name='Расход топлива (л/100км)')
    uchastok = models.ForeignKey(Uchastok, on_delete=models.SET_NULL, null=True, blank=True, verbose_name='Участок')

    class Meta:
        verbose_name = 'Самосвал'
        verbose_name_plural = 'Самосвалы'

    def __str__(self):
        return f'{self.model} - {self.license_plate}'


class Smena(models.Model):
    number = models.IntegerField(verbose_name='Номер смены')
    start_time = models.TimeField(verbose_name='Время начала')
    end_time = models.TimeField(verbose_name='Время окончания')
    duration_hours = models.IntegerField(verbose_name='Продолжительность (ч)')

    class Meta:
        verbose_name = 'Смена'
        verbose_name_plural = 'Смены'

    def __str__(self):
        return f'{self.number} смена ({self.start_time} - {self.end_time})'


class PlanDobycha(models.Model):
    uchastok = models.ForeignKey(Uchastok, on_delete=models.CASCADE, verbose_name='Участок')
    year_month = models.DateField(verbose_name='Период (месяц)')
    plan_volume_tons = models.DecimalField(max_digits=12, decimal_places=2, verbose_name='Плановый объём (т)')
    plan_cost_per_ton = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, verbose_name='Плановая себестоимость (т)')
    approved_date = models.DateField(null=True, blank=True, verbose_name='Дата утверждения')

    class Meta:
        verbose_name = 'План добычи'
        verbose_name_plural = 'Планы добычи'
        unique_together = ['uchastok', 'year_month']

    def __str__(self):
        return f'{self.uchastok} - {self.year_month.strftime("%B %Y")}'


class FactDobycha(models.Model):
    STATUS_CHOICES = [
        ('черновик', 'Черновик'),
        ('на проверке', 'На проверке'),
        ('верифицировано', 'Верифицировано'),
        ('отклонено', 'Отклонено'),
    ]
    date = models.DateField(verbose_name='Дата')
    smena = models.ForeignKey(Smena, on_delete=models.CASCADE, verbose_name='Смена')
    uchastok = models.ForeignKey(Uchastok, on_delete=models.CASCADE, verbose_name='Участок')
    ekskavator = models.ForeignKey(Ekskavator, on_delete=models.CASCADE, verbose_name='Экскаватор')
    sotrudnik = models.ForeignKey(Sotrudnik, on_delete=models.CASCADE, verbose_name='Экскаваторщик')
    volume_tons = models.DecimalField(max_digits=12, decimal_places=2, verbose_name='Объём (т)')
    work_start = models.TimeField(null=True, blank=True, verbose_name='Начало работы')
    work_end = models.TimeField(null=True, blank=True, verbose_name='Окончание работы')
    downtime_hours = models.DecimalField(max_digits=5, decimal_places=2, default=0, verbose_name='Простои (ч)')
    downtime_reason = models.TextField(blank=True, verbose_name='Причина простоя')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='черновик', verbose_name='Статус')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата создания')

    class Meta:
        verbose_name = 'Факт добычи'
        verbose_name_plural = 'Факты добычи'

    def __str__(self):
        return f'{self.date} - {self.uchastok} - {self.volume_tons} т'


class ReisSamosvala(models.Model):
    samosval = models.ForeignKey(Samosval, on_delete=models.CASCADE, verbose_name='Самосвал')
    sotrudnik = models.ForeignKey(Sotrudnik, on_delete=models.CASCADE, verbose_name='Водитель')
    date = models.DateField(verbose_name='Дата')
    smena = models.ForeignKey(Smena, on_delete=models.CASCADE, verbose_name='Смена')
    load_point = models.CharField(max_length=200, verbose_name='Пункт погрузки')
    unload_point = models.CharField(max_length=200, verbose_name='Пункт разгрузки')
    volume_tons = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='Объём (т)')
    distance_km = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='Расстояние (км)')
    fuel_consumed = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, verbose_name='Расход топлива (л)')
    travel_time_minutes = models.IntegerField(null=True, blank=True, verbose_name='Время в пути (мин)')

    class Meta:
        verbose_name = 'Рейс самосвала'
        verbose_name_plural = 'Рейсы самосвалов'

    def __str__(self):
        return f'{self.samosval} - {self.date} - {self.volume_tons} т'


class Report(models.Model):
    TYPE_CHOICES = [
        ('сменный', 'Сменный отчёт'),
        ('суточный', 'Суточный отчёт'),
        ('месячный', 'Месячный отчёт'),
        ('стоимостной', 'Стоимостной отчёт'),
    ]
    report_type = models.CharField(max_length=50, choices=TYPE_CHOICES, verbose_name='Тип отчёта')
    date_from = models.DateField(verbose_name='Дата начала')
    date_to = models.DateField(verbose_name='Дата окончания')
    created_by = models.ForeignKey(Sotrudnik, on_delete=models.SET_NULL, null=True, blank=True, verbose_name='Кем создан')
    file_path = models.CharField(max_length=500, blank=True, verbose_name='Путь к файлу')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата создания')

    class Meta:
        verbose_name = 'Отчёт'
        verbose_name_plural = 'Отчёты'

    def __str__(self):
        return f'{self.get_report_type_display()} ({self.date_from} - {self.date_to})'

