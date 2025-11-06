// script.js — полный JavaScript для одностраничного сайта салона

// Конфигурация API
const API_BASE = window.location.origin;

// Данные услуг и мастеров (будут загружены с API)
let SERVICES = [];
let MASTERS = [];

// Загрузка данных с API
async function loadApiData() {
    try {
        console.log('Loading data from API...');
        const response = await fetch(`${API_BASE}/api/data`);
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        const data = await response.json();

        // Преобразуем простые строки в объекты
        SERVICES = (data.services || []).map((service, index) => ({
            id: index + 1,
            name: service,
            icon: getServiceIcon(service),
            description: getServiceDescription(service)
        }));

        MASTERS = (data.masters || []).map((master, index) => ({
            id: index + 1,
            name: (typeof master === 'string') ? master.split(' (')[0] : (master.name || `Мастер ${index+1}`),
            category: getMasterCategory(master),
            specialty: getMasterSpecialty(master),
            experience: getMasterExperience(master)
        }));

        console.log('Loaded services:', SERVICES);
        console.log('Loaded masters:', MASTERS);

        return true;
    } catch (error) {
        console.error('Error loading API data:', error);

        // Fallback данные если API недоступен
        SERVICES = getFallbackServices();
        MASTERS = getFallbackMasters();

        console.log('Using fallback data');
        return false;
    }
}

// Функции для преобразования данных
function getServiceIcon(serviceName) {
    const iconMap = {
        'Стрижка': 'content_cut',
        'Окрашивание': 'palette',
        'Мелирование': 'gradient',
        'Лечение': 'healing',
        'Укладка': 'auto_fix_high',
        'Маникюр': 'back_hand',
        'Педикюр': 'footprint',
        'Наращивание': 'construction',
        'Массаж': 'spa',
        'Чистка': 'cleaning_services',
        'Брови': 'visibility'
    };

    for (const [key, icon] of Object.entries(iconMap)) {
        if (String(serviceName).includes(key)) {
            return icon;
        }
    }
    return 'content_cut';
}

function getServiceDescription(serviceName) {
    const descriptionMap = {
        'Стрижка женская': 'Классическая и модельная стрижка с учетом типа лица',
        'Стрижка мужская': 'Стильные мужские стрижки и укладки',
        'Окрашивание волос': 'Сложное и креативное окрашивание',
        'Мелирование': 'Осветление отдельных прядей для создания объема',
        'Лечение волос': 'Восстановительные процедуры для поврежденных волос',
        'Укладка': 'Праздничные и повседневные укладки',
        'Маникюр': 'Классический маникюр, дизайн и долговременное покрытие',
        'Педикюр': 'Классический и аппаратный педикюр',
        'Наращивание ногтей': 'Наращивание гелем и акрилом',
        'Массаж лица': 'Расслабляющий массаж лица',
        'Чистка лица': 'Профессиональная чистка лица',
        'Брови и ресницы': 'Коррекция и окрашивание'
    };

    return descriptionMap[serviceName] || 'Профессиональная услуга высшего качества';
}

function getMasterCategory(masterName) {
    const s = String(masterName).toLowerCase();
    if (s.includes('парикмахер')) return 'Парикмахер';
    if (s.includes('косметолог')) return 'Косметолог';
    if (s.includes('маникюр')) return 'Мастер маникюра';
    if (s.includes('бровист')) return 'Бровист';
    return 'Стилист';
}

function getMasterSpecialty(masterName) {
    const s = String(masterName).toLowerCase();
    if (s.includes('парикмахер')) return 'Парикмахер-стилист';
    if (s.includes('косметолог')) return 'Косметолог-эстетист';
    if (s.includes('маникюр')) return 'Мастер маникюра и педикюра';
    if (s.includes('бровист')) return 'Бровист и lashmaker';
    return 'Профессиональный мастер';
}

function getMasterExperience(masterName) {
    // Простая логика на основе имени
    const experienceMap = {
        'Анна': '8 лет',
        'Мария': '6 лет',
        'Елена': '10 лет',
        'Ольга': '5 лет',
        'Светлана': '4 года'
    };

    const name = String(masterName).split(' (')[0];
    return experienceMap[name] || 'Опытный специалист';
}

function getFallbackServices() {
    return [
        { id: 1, name: "Стрижка женская", icon: "content_cut", description: "Классическая и модельная стрижка" },
        { id: 2, name: "Стрижка мужская", icon: "face", description: "Стильные мужские стрижки" },
        { id: 3, name: "Окрашивание волос", icon: "palette", description: "Сложное и креативное окрашивание" },
        { id: 4, name: "Мелирование", icon: "gradient", description: "Осветление отдельных прядей" },
        { id: 5, name: "Лечение волос", icon: "healing", description: "Восстановительные процедуры" },
        { id: 6, name: "Укладка", icon: "auto_fix_high", description: "Праздничные укладки" },
        { id: 7, name: "Маникюр", icon: "back_hand", description: "Классический маникюр" },
        { id: 8, name: "Педикюр", icon: "footprint", description: "Классический педикюр" },
        { id: 9, name: "Наращивание ногтей", icon: "construction", description: "Наращивание гелем и акрилом" },
        { id: 10, name: "Массаж лица", icon: "spa", description: "Расслабляющий массаж лица" },
        { id: 11, name: "Чистка лица", icon: "cleaning_services", description: "Профессиональная чистка" },
        { id: 12, name: "Брови и ресницы", icon: "visibility", description: "Коррекция и окрашивание" }
    ];
}

function getFallbackMasters() {
    return [
        { id: 1, name: "Анна", category: "Парикмахер", specialty: "Парикмахер-стилист", experience: "8 лет" },
        { id: 2, name: "Мария", category: "Парикмахер", specialty: "Парикмахер-колорист", experience: "6 лет" },
        { id: 3, name: "Елена", category: "Косметолог", specialty: "Косметолог-эстетист", experience: "10 лет" },
        { id: 4, name: "Ольга", category: "Мастер маникюра", specialty: "Мастер маникюра и педикюра", experience: "5 лет" },
        { id: 5, name: "Светлана", category: "Бровист", specialty: "Бровист и lashmaker", experience: "4 года" }
    ];
}

// Инициализация при загрузке страницы
document.addEventListener('DOMContentLoaded', async function() {
    console.log('DOM Content Loaded - initializing...');

    try {
        // Сначала загружаем данные с API (если есть)
        await loadApiData();
    } catch (error) {
        console.error('Error loading API data:', error);
    }

    // Затем инициализируем компоненты
    setTimeout(() => {
        try {
            initializeServices();
            initializeMasters();
            initializeBookingForm();
            initializeChat();

            const serviceSelect = document.getElementById('service');
            const masterSelect = document.getElementById('master');

            console.log('Service select options:', serviceSelect ? serviceSelect.options.length : 'not found');
            console.log('Master select options:', masterSelect ? masterSelect.options.length : 'not found');
        } catch (error) {
            console.error('Error initializing components:', error);
        }
    }, 100);

    // Плавная прокрутка для навигации
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            e.preventDefault();
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                target.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        });
    });

    // Анимация при прокрутке
    observeElements();
});

// Инициализация услуг
function initializeServices() {
    console.log('Initializing services...');
    console.log('Services data:', SERVICES);

    const servicesGrid = document.getElementById('services-grid');
    if (!servicesGrid) {
        console.error('Services grid not found');
        return;
    }

    // Если SERVICES пустой, показываем сообщение
    if (!SERVICES || SERVICES.length === 0) {
        console.warn('No services data available');
        servicesGrid.innerHTML = '<p>Нет доступных услуг.</p>';
        return;
    }

    servicesGrid.innerHTML = SERVICES.map((service, index) => {
        const icon = service.icon || 'content_cut';
        const description = service.description || 'Профессиональная услуга';

        return `
        <div class="col col-4">
            <div class="card service-card">
                <i class="material-icons">${icon}</i>
                <h4>${escapeHtml(service.name)}</h4>
                <p style="color:var(--muted)">${escapeHtml(description)}</p>
                <div style="margin-top:8px"><button class="btn" onclick="selectService('${escapeJs(service.name)}')">Выбрать</button></div>
            </div>
        </div>
    `;
    }).join('');

    // Заполняем селект услуг в форме
    const serviceSelect = document.getElementById('service');
    if (serviceSelect) {
        serviceSelect.innerHTML = '<option value="">Выберите услугу</option>';
        SERVICES.forEach((service) => {
            const option = document.createElement('option');
            option.value = service.name;
            option.textContent = service.name;
            serviceSelect.appendChild(option);
        });
    } else {
        console.error('Service select element not found');
    }
}

// Инициализация мастеров
function initializeMasters() {
    console.log('Initializing masters...');
    console.log('Masters data:', MASTERS);

    const mastersGrid = document.getElementById('masters-grid');
    if (!mastersGrid) {
        console.error('Masters grid not found');
        return;
    }

    if (!MASTERS || MASTERS.length === 0) {
        console.warn('No masters data available');
        mastersGrid.innerHTML = '<p>Нет доступных мастеров.</p>';
        return;
    }

    mastersGrid.innerHTML = MASTERS.map((master, index) => {
        const category = master.category || 'Стилист';
        const specialty = master.specialty || 'Мастер';
        const experience = master.experience || 'Опытный специалист';

        return `
        <div class="col col-4">
            <div class="card master-card">
                <div style="flex:0 0 88px">
                  <div class="master-image"><i class="material-icons">person</i></div>
                </div>
                <div class="master-info" style="flex:1">
                    <h4>${escapeHtml(master.name)} <small style="color:var(--muted)">(${escapeHtml(category)})</small></h4>
                    <p style="margin:0"><small>${escapeHtml(specialty)}</small></p>
                    <p style="margin:6px 0 0"><small>Опыт: ${escapeHtml(experience)}</small></p>
                    <div style="margin-top:8px"><button class="btn btn-primary btn-sm" onclick="selectMaster('${escapeJs(master.name)}')">Записаться</button></div>
                </div>
            </div>
        </div>
    `;
    }).join('');

    // Заполняем селект мастеров в форме
    const masterSelect = document.getElementById('master');
    if (masterSelect) {
        masterSelect.innerHTML = '<option value="">Выберите мастера</option>';
        MASTERS.forEach((master) => {
            const option = document.createElement('option');
            option.value = master.name;
            const category = master.category || 'Стилист';
            option.textContent = `${master.name} (${category})`;
            masterSelect.appendChild(option);
        });
    } else {
        console.error('Master select element not found');
    }
}

// Инициализация формы записи
async function initializeBookingForm() {
    const form = document.getElementById('booking-form');
    if (!form) {
        console.error('❌ Форма booking-form не найдена!');
        console.log('🔍 Поиск всех форм на странице:');
        document.querySelectorAll('form').forEach((f, i) => {
            console.log(`Форма ${i}:`, f.id, f.className, f.action);
        });
        return;
    }
    
    console.log('✅ Форма booking-form найдена, добавляем обработчик submit');
    console.log('📋 Детали формы:', {
        id: form.id,
        action: form.action,
        method: form.method,
        elements: form.elements.length
    });

    // Удаляем старые обработчики
    form.replaceWith(form.cloneNode(true));
    const newForm = document.getElementById('booking-form');
    
    newForm.addEventListener('submit', async function(e) {
        e.preventDefault();
        console.log('🔔 Обработчик submit сработал!');
        console.log('📋 Проверка доступности формы:', newForm);
        console.log('📋 Элементы формы:', newForm.elements);

        console.log('📝 Начинаем сбор данных формы...');
        
        // Собираем данные
        const nameVal = document.getElementById('name').value.trim();
        const phoneVal = document.getElementById('phone').value.trim();
        const serviceVal = document.getElementById('service').value;
        const masterVal = document.getElementById('master').value;
        const dateVal = document.getElementById('date').value.trim();
        const commentsVal = document.getElementById('comments').value.trim();

        console.log('📊 Собранные данные:');
        console.log('  Имя:', nameVal);
        console.log('  Телефон:', phoneVal);
        console.log('  Услуга:', serviceVal);
        console.log('  Мастер:', masterVal);
        console.log('  Дата:', dateVal);
        console.log('  Комментарии:', commentsVal);

        const rawPhoneDigits = phoneVal.replace(/\D/g, '');

        // Нормализуем телефон для отправки
        let normalizedPhone = phoneVal;
        const phoneDigits = phoneVal.replace(/\D/g, '');
        
        // Преобразуем в стандартный формат +7XXXXXXXXXX
        if (phoneDigits.length === 10) {
            normalizedPhone = '+7' + phoneDigits;
        } else if (phoneDigits.length === 11) {
            if (phoneDigits.startsWith('8')) {
                normalizedPhone = '+7' + phoneDigits.substring(1);
            } else if (phoneDigits.startsWith('7')) {
                normalizedPhone = '+7' + phoneDigits.substring(1);
            }
        }
        
        const formData = {
            name: nameVal,
            phone: normalizedPhone,
            raw_phone: phoneDigits,
            service: serviceVal,
            master: masterVal,
            date: dateVal,
            comments: commentsVal,
            source: 'web'
        };

        console.log('📦 Подготовленные данные для отправки:', formData);

        // Локальная валидация
        console.log('✅ Проверка валидации...');
        if (!validateBookingForm(formData)) {
            console.error('❌ Валидация не прошла');
            return;
        }
        console.log('✅ Валидация прошла успешно');

        // Показываем загрузку
        const submitBtn = newForm.querySelector('button[type="submit"]');
        const originalText = submitBtn ? submitBtn.innerHTML : 'Отправка...';
        if (submitBtn) {
            submitBtn.innerHTML = '<i class="material-icons">hourglass_empty</i> Отправка...';
            submitBtn.disabled = true;
        }

        try {
            console.log('📤 Начинаем отправку данных...');
            console.log('🌐 API_BASE:', API_BASE);
            console.log('🔗 Full URL:', `${API_BASE}/booking`);

            const response = await fetch(`${API_BASE}/booking`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'Accept': 'application/json'
                },
                body: JSON.stringify(formData)
            });

            console.log('📨 Ответ получен. Статус:', response.status);

            const result = await response.json().catch(async () => {
                const text = await response.text();
                return { error: 'Invalid JSON response', raw: text };
            });

            console.log('📋 Booking response body:', result);

            if (response.ok && result.success) {
                showNotification('✅ Заявка успешно отправлена! Мы свяжемся с вами в ближайшее время.', 'success');
                newForm.reset();
            } else {
                const errorMsg = result.error || result.message || `Ошибка сервера: ${response.status}`;
                showNotification(`❌ ${errorMsg}`, 'error');
            }
        } catch (error) {
            console.error('❌ Error submitting booking:', error);
            showNotification('❌ Ошибка сети. Проверьте подключение к интернету.', 'error');
        } finally {
            if (submitBtn) {
                submitBtn.innerHTML = originalText;
                submitBtn.disabled = false;
            }
        }
    });

    // Маска для телефона
    setupPhoneMask();
}

// Настройка маски телефона
function setupPhoneMask() {
    const phoneInput = document.getElementById('phone');
    if (!phoneInput) return;

    phoneInput.value = '+7';
    
    phoneInput.addEventListener('input', function(e) {
        let value = e.target.value;
        
        if (value === '') {
            e.target.value = '+7';
            return;
        }
        
        if (!value.startsWith('+7')) {
            const digits = value.replace(/[^\d]/g, '');
            value = '+7' + digits;
        }
        
        const prefix = '+7';
        let digits = value.substring(2).replace(/[^\d]/g, '');
        
        if (digits.length > 10) {
            digits = digits.substring(0, 10);
        }
        
        let formattedValue = prefix;
        if (digits.length > 0) {
            formattedValue += '(' + digits.substring(0, 3);
            if (digits.length > 3) {
                formattedValue += ')' + digits.substring(3, 6);
            }
            if (digits.length > 6) {
                formattedValue += '-' + digits.substring(6, 8);
            }
            if (digits.length > 8) {
                formattedValue += '-' + digits.substring(8, 10);
            }
        }
        
        e.target.value = formattedValue;
    });
    
    phoneInput.placeholder = '+7(999)123-45-67';
}


    // Упрощенная и явная маска для телефона с семеркой
    const phoneInput = document.getElementById('phone');
    if (phoneInput) {
        // Устанавливаем начальное значение с явной семеркой
        phoneInput.value = '+7';
        
        phoneInput.addEventListener('input', function(e) {
            let value = e.target.value;
            
            // Если поле пустое, начинаем с +7
            if (value === '') {
                e.target.value = '+7';
                return;
            }
            
            // Всегда начинаем с +7
            if (!value.startsWith('+7')) {
                // Если пользователь ввел что-то другое, заменяем на +7
                const digits = value.replace(/[^\d]/g, '');
                if (digits.length > 0) {
                    // Если ввели цифры, добавляем их после +7
                    value = '+7' + digits;
                } else {
                    value = '+7';
                }
            }
            
            // Удаляем все не-цифры после +7
            const prefix = '+7';
            let digits = value.substring(2).replace(/[^\d]/g, '');
            
            // Ограничиваем до 10 цифр (после +7)
            if (digits.length > 10) {
                digits = digits.substring(0, 10);
            }
            
            // Форматируем номер
            let formattedValue = prefix;
            if (digits.length > 0) {
                formattedValue += '(' + digits.substring(0, 3);
                if (digits.length > 3) {
                    formattedValue += ')' + digits.substring(3, 6);
                }
                if (digits.length > 6) {
                    formattedValue += '-' + digits.substring(6, 8);
                }
                if (digits.length > 8) {
                    formattedValue += '-' + digits.substring(8, 10);
                }
            }
            
            e.target.value = formattedValue;
        });
        
        phoneInput.addEventListener('keydown', function(e) {
            // Разрешаем удаление, стрелки, tab и т.д.
            if ([8, 9, 13, 37, 38, 39, 40, 46].includes(e.keyCode)) {
                return;
            }
            
            // Запрещаем редактирование +7 в начале
            const selectionStart = e.target.selectionStart;
            const selectionEnd = e.target.selectionEnd;
            
            if (selectionStart < 2 && e.keyCode !== 8) {
                e.preventDefault();
                return;
            }
            
            // Разрешаем только цифры
            if (!/[\d]/.test(e.key) && e.keyCode !== 8) {
                e.preventDefault();
            }
        });
        
        // Защита от удаления +7
        phoneInput.addEventListener('keyup', function(e) {
            if (!e.target.value.startsWith('+7')) {
                e.target.value = '+7';
            }
        });
        
        // Обработчик для копирования/вставки
        phoneInput.addEventListener('paste', function(e) {
            e.preventDefault();
            const pastedText = (e.clipboardData || window.clipboardData).getData('text');
            const digits = pastedText.replace(/[^\d]/g, '');
            
            if (digits.length > 0) {
                // Если вставили цифры, форматируем их
                let formattedValue = '+7';
                if (digits.length > 0) {
                    formattedValue += '(' + digits.substring(0, 3);
                    if (digits.length > 3) {
                        formattedValue += ')' + digits.substring(3, 6);
                    }
                    if (digits.length > 6) {
                        formattedValue += '-' + digits.substring(6, 8);
                    }
                    if (digits.length > 8) {
                        formattedValue += '-' + digits.substring(8, 10);
                    }
                }
                e.target.value = formattedValue;
            }
        });
        
        // Добавляем placeholder для подсказки
        phoneInput.placeholder = '+7(999)123-45-67';
    }


// Валидация формы записи
function validateBookingForm(data) {
    console.log('🔍 Проверка валидации полей:');
    
    if (!data.name || data.name.trim() === '') {
        console.error('❌ Ошибка валидации: пустое имя');
        showNotification('Пожалуйста, введите ваше имя', 'error');
        return false;
    }
    console.log('✅ Имя: OK');

    if (!data.phone || data.phone.trim() === '') {
        console.error('❌ Ошибка валидации: пустой телефон');
        showNotification('Пожалуйста, введите номер телефона', 'error');
        return false;
    }

    // Улучшенная валидация телефона с поддержкой форматирования
    const phoneDigits = data.phone.replace(/\D/g, '');
    console.log('📞 Телефон в цифрах:', phoneDigits, 'Длина:', phoneDigits.length);
    
    // Проверяем различные форматы номеров
    let isValidPhone = false;
    
    // Российские номера: +7XXXXXXXXXX (11 цифр с +7) или 8XXXXXXXXXX (11 цифр с 8)
    if (phoneDigits.length === 11) {
        if (phoneDigits.startsWith('7') || phoneDigits.startsWith('8')) {
            isValidPhone = true;
        }
    }
    // Номера без кода страны: XXXXXXXXXX (10 цифр)
    else if (phoneDigits.length === 10) {
        isValidPhone = true;
    }
    
    if (!isValidPhone) {
        console.error('❌ Ошибка валидации: неверный формат телефона');
        showNotification('Пожалуйста, введите корректный номер телефона (10-11 цифр, например: +7(999)123-45-67 или 89991234567)', 'error');
        return false;
    }
    console.log('✅ Телефон: OK');

    if (!data.service || data.service.trim() === '') {
        console.error('❌ Ошибка валидации: не выбрана услуга');
        showNotification('Пожалуйста, выберите услугу', 'error');
        return false;
    }
    console.log('✅ Услуга: OK');

    if (!data.master || data.master.trim() === '') {
        console.error('❌ Ошибка валидации: не выбран мастер');
        showNotification('Пожалуйста, выберите мастера', 'error');
        return false;
    }
    console.log('✅ Мастер: OK');

    if (!data.date || data.date.trim() === '') {
        console.error('❌ Ошибка валидации: пустая дата');
        showNotification('Пожалуйста, укажите желаемую дату и время', 'error');
        return false;
    }
    console.log('✅ Дата: OK');

    console.log('✅ Все поля прошли валидацию');
    return true;
}

// Инициализация чата
function initializeChat() {
    const chatInput = document.getElementById('chat-input');
    if (chatInput) {
        chatInput.addEventListener('keypress', function(e) {
            if (e.key === 'Enter') {
                sendMessage();
            }
        });
    }
}

// Переключение чата (если понадобится)
function toggleChat() {
    const chatContainer = document.getElementById('chat-container');
    if (chatContainer) {
        chatContainer.classList.toggle('active');
    }
}

// Отправка сообщения в чат
async function sendMessage() {
    const chatInput = document.getElementById('chat-input');
    const chatMessages = document.getElementById('chat-messages');

    if (!chatInput || !chatMessages) return;

    const message = chatInput.value.trim();
    if (!message) return;

    // Добавляем сообщение пользователя
    const userMessage = document.createElement('div');
    userMessage.className = 'message user-message';
    userMessage.innerHTML = `<p>${escapeHtml(message)}</p>`;
    chatMessages.appendChild(userMessage);

    // Очищаем поле ввода
    chatInput.value = '';

    // Показываем индикатор набора текста
    const typingIndicator = document.createElement('div');
    typingIndicator.className = 'message bot-message typing';
    typingIndicator.innerHTML = '<p><i class="material-icons">more_horiz</i> Набирает сообщение...</p>';
    chatMessages.appendChild(typingIndicator);

    // Прокручиваем вниз
    chatMessages.scrollTop = chatMessages.scrollHeight;

    try {
        const response = await fetch(`${API_BASE}/chat`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                message: message,
                user_id: 'web_user_' + Date.now()
            })
        });

        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }

        const result = await response.json().catch((err) => {
            console.error('Error parsing JSON response:', err);
            return { response: 'Извините, произошла ошибка при обработке ответа.' };
        });

        // Удаляем индикатор набора текста
        typingIndicator.remove();

        // Добавляем ответ бота
        const botMessage = document.createElement('div');
        botMessage.className = 'message bot-message';
        botMessage.innerHTML = `<p>${escapeHtml(result.response || 'Извините, произошла ошибка. Попробуйте еще раз.')}</p>`;
        chatMessages.appendChild(botMessage);

    } catch (error) {
        console.error('Error sending chat message:', error);
        typingIndicator.remove();

        const errorMessage = document.createElement('div');
        errorMessage.className = 'message bot-message';
        errorMessage.innerHTML = '<p>Извините, произошла ошибка. Пожалуйста, попробуйте позже или позвоните нам.</p>';
        chatMessages.appendChild(errorMessage);
    }

    // Прокручиваем вниз
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

// Выбор услуги
function selectService(serviceName) {
    console.log('Selecting service:', serviceName);
    const serviceSelect = document.getElementById('service');
    if (serviceSelect) {
        serviceSelect.value = serviceName;
        scrollToSection('booking');
    } else {
        console.error('Service select not found');
    }
}

// Выбор мастера
function selectMaster(masterName) {
    console.log('Selecting master:', masterName);
    const masterSelect = document.getElementById('master');
    if (masterSelect) {
        for (let i = 0; i < masterSelect.options.length; i++) {
            const option = masterSelect.options[i];
            if (option.value === masterName || option.text.includes(masterName)) {
                masterSelect.value = option.value;
                console.log('Master select value set to:', masterSelect.value);
                break;
            }
        }
        scrollToSection('booking');
    } else {
        console.error('Master select not found');
    }
}

// Прокрутка к секции
function scrollToSection(sectionId) {
    const section = document.getElementById(sectionId);
    if (section) {
        section.scrollIntoView({
            behavior: 'smooth',
            block: 'start'
        });
    }
}

// Показ уведомления
function showNotification(message, type = 'success') {
    const wrap = document.getElementById('notification-wrap');
    if (!wrap) return;
    const notification = document.createElement('div');
    notification.className = `notification ${type}`;
    notification.textContent = message;
    wrap.appendChild(notification);

    setTimeout(() => {
        notification.style.opacity = '0';
        setTimeout(() => notification.remove(), 300);
    }, 5000);
}

// Экранирование HTML
function escapeHtml(text) {
    if (text === undefined || text === null) return '';
    const map = {
        '&': '&amp;',
        '<': '&lt;',
        '>': '&gt;',
        '"': '&quot;',
        "'": '&#039;'
    };
    return String(text).replace(/[&<>"']/g, function(m) { return map[m]; });
}

// Для вставки строк в onclick — экранируем кавычки
function escapeJs(text) {
    if (text === undefined || text === null) return '';
    return String(text).replace(/'/g, "\\'").replace(/"/g, '\\"');
}

// Наблюдение за элементами для анимации
function observeElements() {
    const observerOptions = {
        threshold: 0.1,
        rootMargin: '0px 0px -50px 0px'
    };

    const observer = new IntersectionObserver(function(entries) {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.style.animation = 'fadeInUp 0.6s ease forwards';
                observer.unobserve(entry.target);
            }
        });
    }, observerOptions);

    // Наблюдаем за карточками услуг и мастеров
    document.querySelectorAll('.service-card, .master-card, .feature-card').forEach(el => {
        el.style.opacity = '0';
        observer.observe(el);
    });
}

// Изменение навбара при прокрутке
window.addEventListener('scroll', function() {
    const navbar = document.querySelector('.navbar');
    if (navbar) {
        if (window.scrollY > 100) {
            navbar.style.padding = '0.5rem 0';
            navbar.style.boxShadow = '0 2px 20px rgba(0,0,0,0.1)';
        } else {
            navbar.style.padding = '1rem 0';
            navbar.style.boxShadow = '0 2px 10px rgba(0,0,0,0.1)';
        }
    }
});
