// Инициализация Telegram Web App
let tg = window.Telegram.WebApp;
tg.expand();

// Данные приложения
let cart = [];
let products = [];

// Инициализация
document.addEventListener('DOMContentLoaded', function() {
    initApp();
    loadCategories();
    setupNavigation();
});

function initApp() {
    // Показываем информацию о пользователе
    const user = tg.initDataUnsafe.user;
    if (user) {
        document.getElementById('userInfo').textContent = `Привет, ${user.first_name || 'пользователь'}!`;
        document.getElementById('userId').textContent = user.id;
        document.getElementById('userName').textContent = user.first_name || 'Не указано';
        document.getElementById('userUsername').textContent = user.username ? `@${user.username}` : 'Не указан';
    }
}

function setupNavigation() {
    const navButtons = document.querySelectorAll('.nav-btn');
    const tabContents = document.querySelectorAll('.tab-content');

    navButtons.forEach(button => {
        button.addEventListener('click', () => {
            const tabName = button.getAttribute('data-tab');
            
            // Убираем активный класс у всех кнопок и контента
            navButtons.forEach(btn => btn.classList.remove('active'));
            tabContents.forEach(content => content.classList.remove('active'));
            
            // Добавляем активный класс текущей кнопке и контенту
            button.classList.add('active');
            document.getElementById(tabName).classList.add('active');
        });
    });
}

// Загрузка категорий
async function loadCategories() {
    // В реальном приложении здесь будет запрос к вашему API
    const categories = [
        { id: 1, name: '🎨 Текст эффекты', description: 'Эффекты для текста в Photoshop' },
        { id: 2, name: '🔤 Шрифты', description: 'Коллекция современных шрифтов' },
        { id: 3, name: '📜 Текстуры', description: 'Фоновые текстуры высокого качества' },
        { id: 4, name: '🖼️ Иконки', description: 'Наборы векторных иконок' }
    ];

    const categoriesGrid = document.getElementById('categoriesList');
    categoriesGrid.innerHTML = categories.map(category => `
        <div class="category-card" onclick="loadCategoryProducts(${category.id})">
            <h3>${category.name}</h3>
            <p>${category.description}</p>
        </div>
    `).join('');
}

// Загрузка товаров категории
async function loadCategoryProducts(categoryId) {
    // В реальном приложении здесь будет запрос к вашему API
    const categoryProducts = {
        1: [
            { id: 1, name: 'Неоновый эффект', description: 'Стильный неоновый эффект для текста', price: 299 },
            { id: 2, name: 'Золотой текст', description: 'Эффект золотого текста с бликами', price: 399 },
            { id: 3, name: 'Хром эффект', description: 'Современный хромированный эффект', price: 349 }
        ],
        2: [
            { id: 4, name: 'Modern Font Pack', description: 'Набор из 10 современных шрифтов', price: 499 },
            { id: 5, name: 'Vintage Fonts', description: 'Коллекция винтажных шрифтов', price: 449 }
        ],
        3: [
            { id: 6, name: 'Мраморные текстуры', description: '10 высококачественных мраморных текстур', price: 199 },
            { id: 7, name: 'Деревянные текстуры', description: 'Набор текстур дерева', price: 249 }
        ],
        4: [
            { id: 8, name: 'Business Icons', description: 'Иконки для бизнес проектов', price: 299 }
        ]
    };

    const products = categoryProducts[categoryId] || [];
    showProducts(products, `Товары категории`);
}

// Показать товары
function showProducts(products, title) {
    const catalogTab = document.getElementById('catalog');
    catalogTab.innerHTML = `
        <h2>${title}</h2>
        <button class="nav-btn" onclick="loadCategories()" style="margin-bottom: 15px;">← Назад к категориям</button>
        <div class="products-grid" id="productsGrid"></div>
    `;

    const productsGrid = document.getElementById('productsGrid');
    productsGrid.innerHTML = products.map(product => `
        <div class="product-card" onclick="showProductModal(${product.id})">
            <h3>${product.name}</h3>
            <p>${product.description}</p>
            <div class="product-price">${product.price}₽</div>
        </div>
    `).join('');
}

// Поиск товаров
async function searchProducts() {
    const query = document.getElementById('searchInput').value.trim();
    if (!query) return;

    // В реальном приложении здесь будет запрос к вашему API
    const allProducts = [
        { id: 1, name: 'Неоновый эффект', description: 'Стильный неоновый эффект для текста', price: 299 },
        { id: 2, name: 'Золотой текст', description: 'Эффект золотого текста с бликами', price: 399 },
        { id: 4, name: 'Modern Font Pack', description: 'Набор из 10 современных шрифтов', price: 499 }
    ];

    const results = allProducts.filter(product => 
        product.name.toLowerCase().includes(query.toLowerCase()) ||
        product.description.toLowerCase().includes(query.toLowerCase())
    );

    const resultsContainer = document.getElementById('searchResults');
    if (results.length > 0) {
        resultsContainer.innerHTML = results.map(product => `
            <div class="product-card" onclick="showProductModal(${product.id})">
                <h3>${product.name}</h3>
                <p>${product.description}</p>
                <div class="product-price">${product.price}₽</div>
            </div>
        `).join('');
    } else {
        resultsContainer.innerHTML = '<p>Товары не найдены</p>';
    }
}

// Модальное окно товара
function showProductModal(productId) {
    // В реальном приложении здесь будет запрос к вашему API
    const product = {
        id: productId,
        name: 'Неоновый эффект',
        description: 'Стильный неоновый эффект для текста в PSD формате. Идеально подходит для создания современных дизайнов.',
        price: 299,
        category: 'Текст эффекты'
    };

    const modalContent = document.getElementById('modalContent');
    modalContent.innerHTML = `
        <h2>${product.name}</h2>
        <p><strong>Категория:</strong> ${product.category}</p>
        <p>${product.description}</p>
        <div class="product-price" style="font-size: 1.5em; margin: 15px 0;">${product.price}₽</div>
        <button class="add-to-cart-btn" onclick="addToCart(${product.id})">🛒 Добавить в корзину</button>
    `;

    document.getElementById('productModal').style.display = 'block';
}

function closeModal() {
    document.getElementById('productModal').style.display = 'none';
}

// Работа с корзиной
function addToCart(productId) {
    const product = {
        id: productId,
        name: 'Неоновый эффект',
        price: 299,
        quantity: 1
    };

    const existingItem = cart.find(item => item.id === productId);
    if (existingItem) {
        existingItem.quantity += 1;
    } else {
        cart.push(product);
    }

    updateCart();
    closeModal();
    tg.showPopup({
        title: 'Успешно!',
        message: 'Товар добавлен в корзину'
    });
}

function updateCart() {
    const cartItems = document.getElementById('cartItems');
    const totalPrice = document.getElementById('totalPrice');

    if (cart.length === 0) {
        cartItems.innerHTML = '<p>Корзина пуста</p>';
        totalPrice.textContent = '0';
        return;
    }

    cartItems.innerHTML = cart.map(item => `
        <div class="cart-item">
            <div>
                <h4>${item.name}</h4>
                <p>${item.price}₽ × ${item.quantity}</p>
            </div>
            <div>
                <button onclick="removeFromCart(${item.id})">❌</button>
            </div>
        </div>
    `).join('');

    const total = cart.reduce((sum, item) => sum + (item.price * item.quantity), 0);
    totalPrice.textContent = total;
}

function removeFromCart(productId) {
    cart = cart.filter(item => item.id !== productId);
    updateCart();
}

function checkout() {
    if (cart.length === 0) {
        tg.showPopup({
            title: 'Корзина пуста',
            message: 'Добавьте товары в корзину перед оформлением заказа'
        });
        return;
    }

    const total = cart.reduce((sum, item) => sum + (item.price * item.quantity), 0);
    
    tg.showPopup({
        title: 'Оформление заказа',
        message: `Общая сумма: ${total}₽\n\nДля завершения заказа свяжитесь с @admin`
    });
}

function contactSupport() {
    tg.openTelegramLink('https://t.me/admin');
}

// Закрытие модального окна при клике вне его
window.onclick = function(event) {
    const modal = document.getElementById('productModal');
    if (event.target === modal) {
        closeModal();
    }
}