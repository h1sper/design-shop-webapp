import logging
import sqlite3
import os
import json
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, WebAppInfo
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

class DatabaseManager:
    def __init__(self):
        self.db_name = 'shop.db'
        self.init_db()
    
    def init_db(self):
        """Инициализация базы данных"""
        try:
            conn = sqlite3.connect(self.db_name)
            cursor = conn.cursor()
            
            # Таблица категорий
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS categories (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    description TEXT
                )
            ''')
            
            # Таблица товаров
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS products (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    category_id INTEGER,
                    name TEXT NOT NULL,
                    description TEXT,
                    price REAL,
                    image_path TEXT,
                    file_path TEXT,
                    FOREIGN KEY (category_id) REFERENCES categories (id)
                )
            ''')
            
            # Добавляем тестовые данные если таблицы пустые
            cursor.execute("SELECT COUNT(*) FROM categories")
            if cursor.fetchone()[0] == 0:
                self._add_sample_data(cursor)
            
            conn.commit()
            logger.info("База данных инициализирована успешно")
            
        except sqlite3.Error as e:
            logger.error(f"Ошибка базы данных: {e}")
        finally:
            if conn:
                conn.close()
    
    def _add_sample_data(self, cursor):
        """Добавление тестовых данных"""
        categories = [
            ('🎨 Текст эффекты', 'Эффекты для текста в Photoshop'),
            ('🔤 Шрифты', 'Коллекция современных шрифтов'),
            ('📜 Текстуры', 'Фоновые текстуры высокого качества'),
            ('🖼️ Иконки', 'Наборы векторных иконок')
        ]
        cursor.executemany("INSERT INTO categories (name, description) VALUES (?, ?)", categories)
        
        products = [
            (1, 'Неоновый эффект', 'Стильный неоновый эффект для текста в PSD формате', 299.0, 'images/neon.jpg', 'files/neon.psd'),
            (1, 'Золотой текст', 'Эффект золотого текста с бликами', 399.0, 'images/gold.jpg', 'files/gold.psd'),
            (1, 'Хром эффект', 'Современный хромированный эффект', 349.0, 'images/chrome.jpg', 'files/chrome.psd'),
            (2, 'Modern Font Pack', 'Набор из 10 современных шрифтов', 499.0, 'images/fonts.jpg', 'files/fonts.zip'),
            (2, 'Vintage Fonts', 'Коллекция винтажных шрифтов', 449.0, 'images/vintage_fonts.jpg', 'files/vintage_fonts.zip'),
            (3, 'Мраморные текстуры', '10 высококачественных мраморных текстур', 199.0, 'images/marble.jpg', 'files/marble.zip'),
            (3, 'Деревянные текстуры', 'Набор текстур дерева', 249.0, 'images/wood.jpg', 'files/wood.zip'),
            (4, 'Business Icons', 'Иконки для бизнес проектов', 299.0, 'images/business_icons.jpg', 'files/business_icons.zip'),
        ]
        cursor.executemany(
            "INSERT INTO products (category_id, name, description, price, image_path, file_path) VALUES (?, ?, ?, ?, ?, ?)", 
            products
        )
        logger.info("Тестовые данные добавлены в базу")
    
    def get_categories(self):
        """Получить все категории"""
        try:
            conn = sqlite3.connect(self.db_name)
            cursor = conn.cursor()
            cursor.execute("SELECT id, name, description FROM categories")
            categories = cursor.fetchall()
            return categories
        except sqlite3.Error as e:
            logger.error(f"Ошибка при получении категорий: {e}")
            return []
        finally:
            if conn:
                conn.close()
    
    def get_category_products(self, category_id):
        """Получить товары категории"""
        try:
            conn = sqlite3.connect(self.db_name)
            cursor = conn.cursor()
            cursor.execute("SELECT name, description FROM categories WHERE id = ?", (category_id,))
            category_info = cursor.fetchone()
            
            cursor.execute("SELECT id, name, description, price FROM products WHERE category_id = ?", (category_id,))
            products = cursor.fetchall()
            
            return category_info, products
        except sqlite3.Error as e:
            logger.error(f"Ошибка при получении товаров категории: {e}")
            return None, []
        finally:
            if conn:
                conn.close()
    
    def get_product(self, product_id):
        """Получить информацию о товаре"""
        try:
            conn = sqlite3.connect(self.db_name)
            cursor = conn.cursor()
            cursor.execute("""
                SELECT p.name, p.description, p.price, p.image_path, p.file_path, c.name 
                FROM products p 
                JOIN categories c ON p.category_id = c.id 
                WHERE p.id = ?
            """, (product_id,))
            product = cursor.fetchone()
            return product
        except sqlite3.Error as e:
            logger.error(f"Ошибка при получении товара: {e}")
            return None
        finally:
            if conn:
                conn.close()
    
    def search_products(self, search_term):
        """Поиск товаров"""
        try:
            conn = sqlite3.connect(self.db_name)
            cursor = conn.cursor()
            cursor.execute("""
                SELECT id, name, description, price 
                FROM products 
                WHERE name LIKE ? OR description LIKE ?
            """, (f'%{search_term}%', f'%{search_term}%'))
            products = cursor.fetchall()
            return products
        except sqlite3.Error as e:
            logger.error(f"Ошибка при поиске товаров: {e}")
            return []
        finally:
            if conn:
                conn.close()

class DesignShopBot:
    def __init__(self, token):
        self.token = token
        self.db = DatabaseManager()
        self.create_folders()
        self.application = Application.builder().token(token).build()
        self.setup_handlers()
    
    def create_folders(self):
        """Создание необходимых папок"""
        try:
            os.makedirs('images', exist_ok=True)
            os.makedirs('files', exist_ok=True)
            os.makedirs('webapp', exist_ok=True)
            os.makedirs('webapp/static', exist_ok=True)
            os.makedirs('webapp/static/css', exist_ok=True)
            os.makedirs('webapp/static/js', exist_ok=True)
            logger.info("Папки созданы успешно")
        except OSError as e:
            logger.error(f"Ошибка при создании папок: {e}")
    
    def setup_handlers(self):
        """Настройка обработчиков"""
        # Обработчики команд
        self.application.add_handler(CommandHandler("start", self.start))
        self.application.add_handler(CommandHandler("app", self.web_app))
        
        # Обработчики callback-запросов
        self.application.add_handler(CallbackQueryHandler(self.show_catalog, pattern="^catalog$"))
        self.application.add_handler(CallbackQueryHandler(self.show_category, pattern="^category_"))
        self.application.add_handler(CallbackQueryHandler(self.show_product, pattern="^product_"))
        self.application.add_handler(CallbackQueryHandler(self.add_to_cart, pattern="^add_to_cart_"))
        self.application.add_handler(CallbackQueryHandler(self.search_products_menu, pattern="^search$"))
        self.application.add_handler(CallbackQueryHandler(self.about, pattern="^about$"))
        self.application.add_handler(CallbackQueryHandler(self.show_cart, pattern="^cart$"))
        self.application.add_handler(CallbackQueryHandler(self.back_to_main, pattern="^main_menu$"))
        self.application.add_handler(CallbackQueryHandler(self.back_to_catalog, pattern="^back_catalog$"))
        self.application.add_handler(CallbackQueryHandler(self.open_web_app, pattern="^webapp$"))
        
        # Обработчик для всех остальных callback (должен быть последним!)
        self.application.add_handler(CallbackQueryHandler(self.unknown_button, pattern=".*"))
        
        # Обработчик текстовых сообщений (для поиска)
        self.application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_search))
    
    async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Команда /start - главное меню"""
        try:
            # Кнопка для Web App
            web_app_button = InlineKeyboardButton(
                "📱 Открыть приложение", 
                web_app=WebAppInfo(url="https://your-domain.com/webapp/index.html")  # Замените на ваш URL
            )
            
            keyboard = [
                [web_app_button],
                [InlineKeyboardButton("🛍️ Каталог", callback_data="catalog")],
                [InlineKeyboardButton("🔍 Поиск", callback_data="search")],
                [InlineKeyboardButton("🛒 Корзина", callback_data="cart")],
                [InlineKeyboardButton("ℹ️ О нас", callback_data="about")]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            if update.message:
                await update.message.reply_text(
                    "🎨 Добро пожаловать в магазин для дизайнеров!\n\n"
                    "📱 *Новое!* Теперь доступно веб-приложение с удобным интерфейсом!\n\n"
                    "Выберите действие:",
                    reply_markup=reply_markup,
                    parse_mode='Markdown'
                )
            else:
                await update.callback_query.edit_message_text(
                    "🎨 Добро пожаловать в магазин для дизайнеров!\n\n"
                    "📱 *Новое!* Теперь доступно веб-приложение с удобным интерфейсом!\n\n"
                    "Выберите действие:",
                    reply_markup=reply_markup,
                    parse_mode='Markdown'
                )
        except Exception as e:
            logger.error(f"Ошибка в команде start: {e}")
            await self.send_error_message(update, "❌ Произошла ошибка. Попробуйте позже.")
    
    async def web_app(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Команда для открытия Web App"""
        try:
            keyboard = [[
                InlineKeyboardButton(
                    "📱 Открыть приложение магазина",
                    web_app=WebAppInfo(url="https://your-domain.com/webapp/index.html")  # Замените на ваш URL
                )
            ]]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await update.message.reply_text(
                "📱 *Веб-приложение магазина*\n\n"
                "Нажмите кнопку ниже чтобы открыть приложение:",
                reply_markup=reply_markup,
                parse_mode='Markdown'
            )
        except Exception as e:
            logger.error(f"Ошибка в команде app: {e}")
            await update.message.reply_text("❌ Ошибка при открытии приложения")
    
    async def open_web_app(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Открытие Web App через callback"""
        try:
            query = update.callback_query
            await query.answer()
            
            keyboard = [[
                InlineKeyboardButton(
                    "📱 Открыть приложение магазина",
                    web_app=WebAppInfo(url="https://your-domain.com/webapp/index.html")  # Замените на ваш URL
                )
            ]]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await query.edit_message_text(
                "📱 *Веб-приложение магазина*\n\n"
                "Нажмите кнопку ниже чтобы открыть приложение:",
                reply_markup=reply_markup,
                parse_mode='Markdown'
            )
        except Exception as e:
            logger.error(f"Ошибка при открытии Web App: {e}")
            await self.send_error_message(update, "❌ Ошибка при открытии приложения")

    # ... остальные методы остаются такими же как в предыдущем коде ...
    # (show_catalog, show_category, show_product, add_to_cart, show_cart, 
    # search_products_menu, handle_search, about, back_to_main, back_to_catalog,
    # unknown_button, send_error_message)

    def run(self):
        """Запуск бота"""
        try:
            logger.info("Бот запускается...")
            print("✅ Бот запущен! Остановите программу сочетанием клавиш Ctrl+C")
            self.application.run_polling()
        except Exception as e:
            logger.error(f"Ошибка при запуске бота: {e}")

def main():
    """Основная функция"""
    BOT_TOKEN = "7756325524:AAEI3RQJeakTO9Z2u8YqL3GjnZ7J5-PuEvU"
    
    try:
        bot = DesignShopBot(BOT_TOKEN)
        bot.run()
    except Exception as e:
        print(f"❌ Ошибка: {e}")
        print("Проверьте:\n1. Правильность токена\n2. Подключение к интернету")

if __name__ == '__main__':
    main()