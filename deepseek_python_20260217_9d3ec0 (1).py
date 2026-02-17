import telebot
from telebot import types
import random
import time
import json
import os
from threading import Timer
from datetime import datetime, timedelta
import string
import hashlib
import hmac
from collections import defaultdict

# Токен бота
TOKEN = '8019174987:AAFd_qG434htnd94mnCOZfd2ejD0hgTGUJk'
bot = telebot.TeleBot(TOKEN)

# Владелец и канал
OWNER_USERNAME = '@kyniks'
CHANNEL_USERNAME = '@werdoxz_wiinere'

# Файлы для хранения данных
DATA_FILE = 'bot_data.json'
USERNAME_CACHE_FILE = 'username_cache.json'
PROMO_FILE = 'promocodes.json'
MARKET_FILE = 'market_data.json'
BUSINESS_FILE = 'business_data.json'
CLAN_FILE = 'clan_data.json'
ACHIEVEMENTS_FILE = 'achievements.json'
STOCK_FILE = 'stock_data.json'
LOTTERY_FILE = 'lottery_data.json'
TOURNAMENT_FILE = 'tournament_data.json'
DUEL_FILE = 'duel_data.json'
LOGS_FILE = 'logs_data.json'

# Максимальная ставка
MAX_BET = 100000000  # 100 млн (100кк)
GAME_TIMEOUT = 300
ADMIN_PASSWORD = '18472843'

# Банковские параметры
BANK_INTEREST_RATE = 0.001
BANK_INTEREST_INTERVAL = 24 * 60 * 60

users = {}
username_cache = {}
game_timers = {}
crash_update_timers = {}
admin_users = set()
promocodes = {}
used_promocodes = {}

# ====================== НОВЫЕ СИСТЕМЫ ======================
# Достижения
achievements = {
    'first_game': {'name': '🎮 Первый шаг', 'desc': 'Сыграть первую игру', 'reward': 1000},
    'millionaire': {'name': '💰 Миллионер', 'desc': 'Накопить 1,000,000 кредитов', 'reward': 50000},
    'beaver_collector': {'name': '🦫 Коллекционер', 'desc': 'Собрать всех видов бобров', 'reward': 100000},
    'high_roller': {'name': '🎲 Хайроллер', 'desc': 'Сделать ставку 100,000', 'reward': 25000},
    'lucky_winner': {'name': '🍀 Счастливчик', 'desc': 'Выиграть 10 игр подряд', 'reward': 50000},
    'clan_leader': {'name': '👑 Лидер клана', 'desc': 'Создать клан 5 уровня', 'reward': 200000},
    'business_tycoon': {'name': '💼 Магнат', 'desc': 'Купить все виды бизнесов', 'reward': 150000},
    'tournament_winner': {'name': '🏆 Чемпион', 'desc': 'Победить в турнире', 'reward': 100000},
    'duel_master': {'name': '⚔️ Мастер дуэлей', 'desc': 'Выиграть 50 дуэлей', 'reward': 75000},
    'stock_guru': {'name': '📈 Гуру биржи', 'desc': 'Заработать 500,000 на акциях', 'reward': 100000},
    'daily_streak': {'name': '📅 Марафонец', 'desc': 'Получить ежедневный бонус 30 дней подряд', 'reward': 200000},
    'jackpot_winner': {'name': '🎰 Джекпот', 'desc': 'Сорвать джекпот', 'reward': 250000},
    'lottery_winner': {'name': '🎫 Лотерейный билет', 'desc': 'Выиграть в лотерее', 'reward': 50000},
    'referral_master': {'name': '🤝 Реферал', 'desc': 'Пригласить 10 друзей', 'reward': 100000},
    'game_master': {'name': '🎯 Мастер игр', 'desc': 'Сыграть во все игры', 'reward': 100000}
}

# Достижения пользователей
user_achievements = {}  # {user_id: {'achievement_id': timestamp}}

# Ежедневный бонус
daily_bonus = {}  # {user_id: {'last_claim': timestamp, 'streak': 0}}

# Джекпот
jackpot = {
    'total': 0,
    'last_winner': None,
    'last_win_time': None,
    'history': []
}

# Лотерея
lottery = {
    'tickets': {},  # {ticket_number: user_id}
    'next_draw': time.time() + 3600,  # Через час
    'price': 100,
    'history': []
}

# Биржа акций
STOCKS = {
    'tech': {'name': '💻 ТехноКорп', 'price': 100, 'volatility': 0.1},
    'oil': {'name': '🛢 НефтеГаз', 'price': 150, 'volatility': 0.15},
    'bank': {'name': '🏦 БанкКапитал', 'price': 200, 'volatility': 0.05},
    'game': {'name': '🎮 ГеймСтудио', 'price': 50, 'volatility': 0.2},
    'food': {'name': '🍔 ФудИндастри', 'price': 75, 'volatility': 0.08}
}

user_stocks = {}  # {user_id: {'tech': 0, 'oil': 0, ...}}

# Тотализатор
matches = []  # [{id, team1, team2, coefficient1, coefficient2, draw_coef, status, bets}]

# Дуэли
duels = {}  # {duel_id: {'player1': user_id, 'player2': user_id, 'bet': amount, 'game': game_type, 'status': 'waiting'}}

# Турниры
tournaments = []  # [{id, name, game, entry_fee, prize_pool, start_time, players, status}]

# Логи действий
logs = []  # [{user_id, action, time, details}]

# Рейтинг ELO
elo_ratings = {}  # {user_id: rating}

# 2FA
two_factor = {}  # {user_id: {'enabled': bool, 'code': str}}

# Подарки
gifts = []  # {from_user, to_user, type, amount, message, time}

# Дни рождения
birthdays = {}  # {user_id: registration_date}

# Партнёрская программа
referral_levels = {
    1: {'bonus': 0.05, 'needed': 0},
    2: {'bonus': 0.10, 'needed': 5},
    3: {'bonus': 0.15, 'needed': 15},
    4: {'bonus': 0.20, 'needed': 30},
    5: {'bonus': 0.25, 'needed': 50}
}

# Клановые войны
clan_wars = []  # [{clan1, clan2, start_time, bets, winner}]

# Настройки пользователей
user_settings = {}  # {user_id: {'notifications': True, 'quick_bet': 0, 'favorite_game': None}}

# ====================== СИСТЕМА КЛАНОВ ======================
clans = {}  # {clan_name: {'owner': user_id, 'members': [], 'level': 1, 'exp': 0, 'balance': 0, 'wins': 0, 'chat': []}}

CLAN_LEVELS = {
    1: {'exp_needed': 1000, 'max_members': 5, 'bonus': 1.05},
    2: {'exp_needed': 5000, 'max_members': 10, 'bonus': 1.10},
    3: {'exp_needed': 15000, 'max_members': 15, 'bonus': 1.15},
    4: {'exp_needed': 30000, 'max_members': 20, 'bonus': 1.20},
    5: {'exp_needed': 50000, 'max_members': 25, 'bonus': 1.30}
}

# ====================== СИСТЕМА БИЗНЕСОВ ======================
businesses = {}  # {user_id: {'businesses': [], 'last_collect': {}, 'levels': {}}}

BUSINESSES_DATA = {
    'lime': {
        'name': '🍋 Ларёк с лимонадом',
        'price': 5000,
        'income': 500,
        'cooldown': 3600,  # 1 час
        'max_level': 10,
        'upgrade_price': 3000,
        'image': '🏪'
    },
    'kiosk': {
        'name': '📰 Газетный киоск',
        'price': 15000,
        'income': 2000,
        'cooldown': 7200,  # 2 часа
        'max_level': 10,
        'upgrade_price': 8000,
        'image': '🏬'
    },
    'cafe': {
        'name': '☕ Кафе',
        'price': 50000,
        'income': 8000,
        'cooldown': 14400,  # 4 часа
        'max_level': 10,
        'upgrade_price': 25000,
        'image': '🏨'
    },
    'shop': {
        'name': '🛒 Магазин',
        'price': 150000,
        'income': 30000,
        'cooldown': 28800,  # 8 часов
        'max_level': 10,
        'upgrade_price': 75000,
        'image': '🏪'
    },
    'restaurant': {
        'name': '🍽️ Ресторан',
        'price': 500000,
        'income': 120000,
        'cooldown': 43200,  # 12 часов
        'max_level': 10,
        'upgrade_price': 250000,
        'image': '🍷'
    },
    'hotel': {
        'name': '🏨 Отель',
        'price': 1000000,
        'income': 300000,
        'cooldown': 86400,  # 24 часа
        'max_level': 10,
        'upgrade_price': 500000,
        'image': '🏰'
    }
}

# ====================== ДАННЫЕ МАРКЕТА ======================
BEAVERS_DATA = {
    'las': {
        'name': 'bober las',
        'price': 125000,
        'total': 100,
        'sold': 0,
        'rarity': 'Обычный',
        'description': 'Простой, но стильный бобёр. Любит собирать монетки.',
        'bonus': '+5% к доходу от рефералов'
    },
    'tuntun': {
        'name': 'bober tuntun',
        'price': 300000,
        'total': 75,
        'sold': 0,
        'rarity': 'Редкий',
        'description': 'Музыкальный бобёр. По ночам поёт серенады.',
        'bonus': '+10% к выигрышу в слотах'
    },
    'lotlot': {
        'name': 'boberlotlot',
        'price': 500000,
        'total': 50,
        'sold': 0,
        'rarity': 'Эпический',
        'description': 'Бобёр-путешественник. Побывал во всех казино мира.',
        'bonus': '+15% к шансу в русской рулетке'
    },
    'kredi': {
        'name': 'bober kredi',
        'price': 750000,
        'total': 35,
        'sold': 0,
        'rarity': 'Легендарный',
        'description': 'Банкир среди бобров. Умеет приумножать капитал.',
        'bonus': '+20% к банковским процентам'
    },
    'vanddos': {
        'name': 'bober vanddos',
        'price': 1000000,
        'total': 15,
        'sold': 0,
        'rarity': 'Мифический',
        'description': 'Древний бобёр-маг. Исполняет желания удачливых.',
        'bonus': '+25% к максимальной ставке и +30% к множителю краша'
    }
}

# Коэффициенты для игр
TOWER_MULTIPLIERS = {
    1: 1.3,
    2: 2.1,
    3: 3.7,
    4: 4.55,
    5: 5.4
}

BLACKJACK_MULTIPLIER = 1.87
SLOTS_SYMBOLS = ['🍒', '🍋', '🍊', '🍇', '7️⃣', 'BAR']
SLOTS_PAYOUTS = {
    ('BAR', 'BAR', 'BAR'): 10,
    ('7️⃣', '7️⃣', '7️⃣'): 7,
    ('🍇', '🍇', '🍇'): 5,
    ('🍊', '🍊', '🍊'): 3,
    ('🍋', '🍋', '🍋'): 2,
    ('🍒', '🍒', '🍒'): 1.5
}

# Данные для рулетки
ROULETTE_NUMBERS = list(range(0, 37))
RED_NUMBERS = [1, 3, 5, 7, 9, 12, 14, 16, 18, 19, 21, 23, 25, 27, 30, 32, 34, 36]
BLACK_NUMBERS = [2, 4, 6, 8, 10, 11, 13, 15, 17, 20, 22, 24, 26, 28, 29, 31, 33, 35]

ROULETTE_MULTIPLIERS = {
    'straight': 36,
    'red': 2,
    'black': 2,
    'color': 2,
    'even': 2,
    'odd': 2,
    '1-18': 2,
    '19-36': 2,
    'dozen': 3
}

# ====================== НОВЫЕ ИГРЫ ======================
# Мины - как в @gminesbot
MINES_FIELD_SIZE = 5
MINES_MULTIPLIERS = {
    1: {  # 1 мина
        1: 1.05, 2: 1.10, 3: 1.15, 4: 1.20, 5: 1.25,
        6: 1.30, 7: 1.35, 8: 1.40, 9: 1.45, 10: 1.50,
        11: 1.55, 12: 1.60, 13: 1.65, 14: 1.70, 15: 1.75,
        16: 1.80, 17: 1.85, 18: 1.90, 19: 1.95, 20: 2.00,
        21: 2.05, 22: 2.10, 23: 2.15, 24: 2.20
    },
    2: {  # 2 мины
        1: 1.10, 2: 1.20, 3: 1.30, 4: 1.40, 5: 1.50,
        6: 1.60, 7: 1.70, 8: 1.80, 9: 1.90, 10: 2.00,
        11: 2.10, 12: 2.20, 13: 2.30, 14: 2.40, 15: 2.50,
        16: 2.60, 17: 2.70, 18: 2.80, 19: 2.90, 20: 3.00,
        21: 3.10, 22: 3.20, 23: 3.30
    },
    3: {  # 3 мины
        1: 1.15, 2: 1.30, 3: 1.45, 4: 1.60, 5: 1.75,
        6: 1.90, 7: 2.05, 8: 2.20, 9: 2.35, 10: 2.50,
        11: 2.65, 12: 2.80, 13: 2.95, 14: 3.10, 15: 3.25,
        16: 3.40, 17: 3.55, 18: 3.70, 19: 3.85, 20: 4.00,
        21: 4.15, 22: 4.30
    },
    4: {  # 4 мины
        1: 1.20, 2: 1.40, 3: 1.60, 4: 1.80, 5: 2.00,
        6: 2.20, 7: 2.40, 8: 2.60, 9: 2.80, 10: 3.00,
        11: 3.20, 12: 3.40, 13: 3.60, 14: 3.80, 15: 4.00,
        16: 4.20, 17: 4.40, 18: 4.60, 19: 4.80, 20: 5.00,
        21: 5.20
    },
    5: {  # 5 мин
        1: 1.25, 2: 1.50, 3: 1.75, 4: 2.00, 5: 2.25,
        6: 2.50, 7: 2.75, 8: 3.00, 9: 3.25, 10: 3.50,
        11: 3.75, 12: 4.00, 13: 4.25, 14: 4.50, 15: 4.75,
        16: 5.00, 17: 5.25, 18: 5.50, 19: 5.75, 20: 6.00
    }
}

# Плинко - с правильными шансами
PLINKO_MULTIPLIERS = {
    'easy': [1.1, 1.3, 1.5, 1.3, 1.1],      # 75% выигрыша / 25% проигрыша
    'medium': [1.5, 2.0, 3.0, 2.0, 1.5],    # 50% выигрыша / 50% проигрыша
    'hard': [2.0, 3.0, 5.0, 3.0, 2.0]       # 20% выигрыша / 80% проигрыша
}

# Кено
KENO_NUMBERS = list(range(1, 41))
KENO_PAYOUTS = {
    1: 2.5,
    2: 5,
    3: 15,
    4: 50,
    5: 200
}

# Дартс
DARTS_MULTIPLIERS = {
    'easy': [1.2, 1.5, 2.0, 1.5, 1.2],
    'medium': [1.5, 2.0, 3.0, 2.0, 1.5],
    'hard': [2.0, 3.0, 5.0, 3.0, 2.0]
}

# Покер на костях
POKER_DICE_COMBINATIONS = {
    'high_card': 1,
    'pair': 2,
    'two_pairs': 3,
    'three_of_kind': 5,
    'straight': 8,
    'full_house': 12,
    'four_of_kind': 20,
    'five_of_kind': 50
}

# ====================== ФУНКЦИИ ЗАГРУЗКИ/СОХРАНЕНИЯ ======================
def load_data():
    global users, username_cache, promocodes, used_promocodes, clans, businesses
    global user_achievements, daily_bonus, jackpot, lottery, user_stocks, matches
    global duels, tournaments, logs, elo_ratings, two_factor, gifts, birthdays
    global user_settings
    
    # Загрузка пользователей
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            users = json.load(f)
            users = {str(k): v for k, v in users.items()}
            for uid in users:
                if 'banned' not in users[uid]:
                    users[uid]['banned'] = False
                if 'bank' not in users[uid]:
                    users[uid]['bank'] = {'balance': 0, 'last_interest': time.time(), 'history': []}
                if 'beavers' not in users[uid]:
                    users[uid]['beavers'] = {}
                if 'used_promos' not in users[uid]:
                    users[uid]['used_promos'] = []
                if 'clan' not in users[uid]:
                    users[uid]['clan'] = None
                if 'total_wins' not in users[uid]:
                    users[uid]['total_wins'] = 0
                if 'total_losses' not in users[uid]:
                    users[uid]['total_losses'] = 0
                if 'total_bets' not in users[uid]:
                    users[uid]['total_bets'] = 0
                if 'games_played' not in users[uid]:
                    users[uid]['games_played'] = 0
                if 'win_streak' not in users[uid]:
                    users[uid]['win_streak'] = 0
                if 'max_win_streak' not in users[uid]:
                    users[uid]['max_win_streak'] = 0
    
    # Загрузка кэша юзернеймов
    if os.path.exists(USERNAME_CACHE_FILE):
        with open(USERNAME_CACHE_FILE, 'r', encoding='utf-8') as f:
            username_cache = json.load(f)
    
    # Загрузка промокодов
    if os.path.exists(PROMO_FILE):
        with open(PROMO_FILE, 'r', encoding='utf-8') as f:
            promocodes = json.load(f)
    
    # Загрузка данных маркета
    if os.path.exists(MARKET_FILE):
        with open(MARKET_FILE, 'r', encoding='utf-8') as f:
            market_data = json.load(f)
            for beaver_id, data in market_data.get('beavers_sold', {}).items():
                if beaver_id in BEAVERS_DATA:
                    BEAVERS_DATA[beaver_id]['sold'] = data
    
    # Загрузка кланов
    if os.path.exists(CLAN_FILE):
        with open(CLAN_FILE, 'r', encoding='utf-8') as f:
            clans = json.load(f)
    
    # Загрузка бизнесов
    if os.path.exists(BUSINESS_FILE):
        with open(BUSINESS_FILE, 'r', encoding='utf-8') as f:
            businesses = json.load(f)
    
    # Загрузка достижений
    if os.path.exists(ACHIEVEMENTS_FILE):
        with open(ACHIEVEMENTS_FILE, 'r', encoding='utf-8') as f:
            user_achievements = json.load(f)
    
    # Загрузка ежедневного бонуса
    if os.path.exists('daily_bonus.json'):
        with open('daily_bonus.json', 'r', encoding='utf-8') as f:
            daily_bonus = json.load(f)
    
    # Загрузка джекпота
    if os.path.exists('jackpot.json'):
        with open('jackpot.json', 'r', encoding='utf-8') as f:
            global jackpot
            jackpot = json.load(f)
    
    # Загрузка лотереи
    if os.path.exists(LOTTERY_FILE):
        with open(LOTTERY_FILE, 'r', encoding='utf-8') as f:
            global lottery
            lottery = json.load(f)
    
    # Загрузка акций
    if os.path.exists(STOCK_FILE):
        with open(STOCK_FILE, 'r', encoding='utf-8') as f:
            global user_stocks
            user_stocks = json.load(f)
    
    # Загрузка турниров
    if os.path.exists(TOURNAMENT_FILE):
        with open(TOURNAMENT_FILE, 'r', encoding='utf-8') as f:
            global tournaments
            tournaments = json.load(f)
    
    # Загрузка дуэлей
    if os.path.exists(DUEL_FILE):
        with open(DUEL_FILE, 'r', encoding='utf-8') as f:
            global duels
            duels = json.load(f)
    
    # Загрузка логов
    if os.path.exists(LOGS_FILE):
        with open(LOGS_FILE, 'r', encoding='utf-8') as f:
            global logs
            logs = json.load(f)
    
    # Загрузка ELO
    if os.path.exists('elo.json'):
        with open('elo.json', 'r', encoding='utf-8') as f:
            global elo_ratings
            elo_ratings = json.load(f)
    
    # Загрузка 2FA
    if os.path.exists('2fa.json'):
        with open('2fa.json', 'r', encoding='utf-8') as f:
            global two_factor
            two_factor = json.load(f)
    
    # Загрузка подарков
    if os.path.exists('gifts.json'):
        with open('gifts.json', 'r', encoding='utf-8') as f:
            global gifts
            gifts = json.load(f)
    
    # Загрузка дней рождения
    if os.path.exists('birthdays.json'):
        with open('birthdays.json', 'r', encoding='utf-8') as f:
            global birthdays
            birthdays = json.load(f)
    
    # Загрузка настроек
    if os.path.exists('settings.json'):
        with open('settings.json', 'r', encoding='utf-8') as f:
            global user_settings
            user_settings = json.load(f)

def save_data():
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(users, f, ensure_ascii=False, indent=2)
    with open(USERNAME_CACHE_FILE, 'w', encoding='utf-8') as f:
        json.dump(username_cache, f, ensure_ascii=False, indent=2)
    with open(PROMO_FILE, 'w', encoding='utf-8') as f:
        json.dump(promocodes, f, ensure_ascii=False, indent=2)
    with open(CLAN_FILE, 'w', encoding='utf-8') as f:
        json.dump(clans, f, ensure_ascii=False, indent=2)
    with open(BUSINESS_FILE, 'w', encoding='utf-8') as f:
        json.dump(businesses, f, ensure_ascii=False, indent=2)
    with open(ACHIEVEMENTS_FILE, 'w', encoding='utf-8') as f:
        json.dump(user_achievements, f, ensure_ascii=False, indent=2)
    with open('daily_bonus.json', 'w', encoding='utf-8') as f:
        json.dump(daily_bonus, f, ensure_ascii=False, indent=2)
    with open('jackpot.json', 'w', encoding='utf-8') as f:
        json.dump(jackpot, f, ensure_ascii=False, indent=2)
    with open(LOTTERY_FILE, 'w', encoding='utf-8') as f:
        json.dump(lottery, f, ensure_ascii=False, indent=2)
    with open(STOCK_FILE, 'w', encoding='utf-8') as f:
        json.dump(user_stocks, f, ensure_ascii=False, indent=2)
    with open(TOURNAMENT_FILE, 'w', encoding='utf-8') as f:
        json.dump(tournaments, f, ensure_ascii=False, indent=2)
    with open(DUEL_FILE, 'w', encoding='utf-8') as f:
        json.dump(duels, f, ensure_ascii=False, indent=2)
    with open(LOGS_FILE, 'w', encoding='utf-8') as f:
        json.dump(logs, f, ensure_ascii=False, indent=2)
    with open('elo.json', 'w', encoding='utf-8') as f:
        json.dump(elo_ratings, f, ensure_ascii=False, indent=2)
    with open('2fa.json', 'w', encoding='utf-8') as f:
        json.dump(two_factor, f, ensure_ascii=False, indent=2)
    with open('gifts.json', 'w', encoding='utf-8') as f:
        json.dump(gifts, f, ensure_ascii=False, indent=2)
    with open('birthdays.json', 'w', encoding='utf-8') as f:
        json.dump(birthdays, f, ensure_ascii=False, indent=2)
    with open('settings.json', 'w', encoding='utf-8') as f:
        json.dump(user_settings, f, ensure_ascii=False, indent=2)
    
    market_data = {
        'beavers_sold': {bid: BEAVERS_DATA[bid]['sold'] for bid in BEAVERS_DATA}
    }
    with open(MARKET_FILE, 'w', encoding='utf-8') as f:
        json.dump(market_data, f, ensure_ascii=False, indent=2)

# ====================== ОСНОВНЫЕ ФУНКЦИИ ======================
def get_user(user_id):
    user_id = str(user_id)
    if user_id not in users:
        users[user_id] = {
            'balance': 1000,
            'game': None,
            'referrals': 0,
            'referrer': None,
            'banned': False,
            'bank': {'balance': 0, 'last_interest': time.time(), 'history': []},
            'beavers': {},
            'used_promos': [],
            'clan': None,
            'total_wins': 0,
            'total_losses': 0,
            'total_bets': 0,
            'games_played': 0,
            'win_streak': 0,
            'max_win_streak': 0
        }
        # День рождения пользователя
        birthdays[user_id] = time.time()
        save_data()
    return users[user_id]

def is_banned(user_id):
    user = get_user(user_id)
    return user.get('banned', False)

def is_admin(user_id):
    return str(user_id) in admin_users

def update_username_cache(user_id, username):
    if username:
        username_cache[username.lower()] = str(user_id)
        save_data()

def set_game_timer(user_id):
    user_id = str(user_id)
    if user_id in game_timers:
        game_timers[user_id].cancel()
    timer = Timer(GAME_TIMEOUT, game_timeout, [user_id])
    timer.daemon = True
    game_timers[user_id] = timer
    timer.start()

def game_timeout(user_id):
    try:
        user_id = str(user_id)
        if user_id in crash_update_timers:
            crash_update_timers[user_id].cancel()
            del crash_update_timers[user_id]
        if user_id in users and users[user_id]['game'] is not None:
            game = users[user_id]['game']
            chat_id = game.get('chat_id', int(user_id))
            if 'bet' in game:
                users[user_id]['balance'] += game['bet']
            users[user_id]['game'] = None
            save_data()
            bot.send_message(chat_id, 
                           "⏰ Время игры истекло. Ставка возвращена.",
                           reply_markup=main_menu_keyboard())
    except Exception as e:
        print(f"Ошибка при таймауте игры: {e}")

def clear_game(user_id):
    user_id = str(user_id)
    if user_id in game_timers:
        game_timers[user_id].cancel()
        del game_timers[user_id]
    if user_id in crash_update_timers:
        crash_update_timers[user_id].cancel()
        del crash_update_timers[user_id]
    if user_id in users:
        users[user_id]['game'] = None
    save_data()

def main_menu_keyboard():
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    markup.add(
        types.KeyboardButton('🏰 Башня'),
        types.KeyboardButton('💣 Мины'),
        types.KeyboardButton('📌 Плинко'),
        types.KeyboardButton('🎯 Кено'),
        types.KeyboardButton('🎯 Дартс'),
        types.KeyboardButton('🎰 Джекпот'),
        types.KeyboardButton('🎴 Покер на костях'),
        types.KeyboardButton('⚽ Тотализатор'),
        types.KeyboardButton('⚫️⚪️ Фишки'),
        types.KeyboardButton('🏀 Мячик'),
        types.KeyboardButton('🎲 X2/X3/X5'),
        types.KeyboardButton('🔫 Русская рулетка'),
        types.KeyboardButton('🃏 Очко (21)'),
        types.KeyboardButton('🚀 Краш'),
        types.KeyboardButton('🎰 Слоты'),
        types.KeyboardButton('🎲 Кости'),
        types.KeyboardButton('🎰 РУЛЕТКА'),
        types.KeyboardButton('💰 Баланс'),
        types.KeyboardButton('👥 Рефералы'),
        types.KeyboardButton('🏆 Топ'),
        types.KeyboardButton('🏦 Банк'),
        types.KeyboardButton('🦫 Маркет'),
        types.KeyboardButton('💼 Бизнес'),
        types.KeyboardButton('👥 Клан'),
        types.KeyboardButton('⚔️ Дуэли'),
        types.KeyboardButton('🎫 Лотерея'),
        types.KeyboardButton('📈 Биржа'),
        types.KeyboardButton('🏆 Достижения'),
        types.KeyboardButton('📱 Профиль'),
        types.KeyboardButton('🎨 Настройки'),
        types.KeyboardButton('💎 Бонус'),
        types.KeyboardButton('🎁 Подарки'),
        types.KeyboardButton('❓ Помощь')
    )
    return markup

# ====================== ФУНКЦИЯ ПАРСИНГА СТАВОК ======================
def parse_bet(bet_str):
    """Парсит ставку с поддержкой к и кк"""
    try:
        bet_str = bet_str.lower().strip()
        
        # Обработка кк (миллионы)
        if 'кк' in bet_str:
            bet_str = bet_str.replace('кк', '')
            if bet_str == '':
                bet_str = '1'
            return int(float(bet_str) * 1000000)
        
        # Обработка к (тысячи)
        elif 'к' in bet_str:
            bet_str = bet_str.replace('к', '')
            if bet_str == '':
                bet_str = '1'
            return int(float(bet_str) * 1000)
        
        # Обычное число
        else:
            return int(bet_str)
    except:
        return None

# ====================== НОВЫЕ ФУНКЦИИ ======================

# Достижения
def check_achievements(user_id):
    user = get_user(user_id)
    if user_id not in user_achievements:
        user_achievements[user_id] = {}
    
    # Первая игра
    if 'first_game' not in user_achievements[user_id] and user['games_played'] >= 1:
        unlock_achievement(user_id, 'first_game')
    
    # Миллионер
    if 'millionaire' not in user_achievements[user_id] and user['balance'] >= 1000000:
        unlock_achievement(user_id, 'millionaire')
    
    # Коллекционер бобров
    if 'beaver_collector' not in user_achievements[user_id]:
        beavers = user.get('beavers', {})
        if len(beavers) >= len(BEAVERS_DATA):
            unlock_achievement(user_id, 'beaver_collector')
    
    # Хайроллер
    if 'high_roller' not in user_achievements[user_id] and user['total_bets'] >= 100000:
        unlock_achievement(user_id, 'high_roller')
    
    # Счастливчик
    if 'lucky_winner' not in user_achievements[user_id] and user.get('max_win_streak', 0) >= 10:
        unlock_achievement(user_id, 'lucky_winner')
    
    # Лидер клана
    if 'clan_leader' not in user_achievements[user_id]:
        clan_name = user.get('clan')
        if clan_name and clan_name in clans and clans[clan_name]['owner'] == user_id:
            if clans[clan_name]['level'] >= 5:
                unlock_achievement(user_id, 'clan_leader')
    
    # Магнат
    if 'business_tycoon' not in user_achievements[user_id]:
        if user_id in businesses and len(businesses[user_id].get('businesses', [])) >= len(BUSINESSES_DATA):
            unlock_achievement(user_id, 'business_tycoon')
    
    # Реферал мастер
    if 'referral_master' not in user_achievements[user_id] and user['referrals'] >= 10:
        unlock_achievement(user_id, 'referral_master')
    
    # Мастер игр
    if 'game_master' not in user_achievements[user_id]:
        # Проверяем, играл ли во все игры
        games_played = set(user.get('games_played_list', []))
        all_games = {'tower', 'mines', 'plinko', 'keno', 'darts', 'jackpot', 'poker_dice', 
                     'color', 'ball', 'random_x', 'russian_roulette', 'blackjack', 
                     'crash', 'slots', 'dice', 'roulette'}
        if games_played.issuperset(all_games):
            unlock_achievement(user_id, 'game_master')

def unlock_achievement(user_id, achievement_id):
    if achievement_id not in achievements:
        return
    
    if user_id not in user_achievements:
        user_achievements[user_id] = {}
    
    if achievement_id in user_achievements[user_id]:
        return
    
    achievement = achievements[achievement_id]
    user_achievements[user_id][achievement_id] = time.time()
    
    # Начисляем награду
    user = get_user(user_id)
    user['balance'] += achievement['reward']
    
    # Логируем
    add_log(user_id, f"achievement_unlocked_{achievement_id}")
    
    save_data()
    
    # Уведомляем пользователя
    try:
        bot.send_message(int(user_id), 
                        f"🏆 **Достижение разблокировано!**\n\n"
                        f"{achievement['name']}\n"
                        f"{achievement['desc']}\n"
                        f"💰 Награда: +{achievement['reward']} кредитов",
                        parse_mode='Markdown')
    except:
        pass

# Ежедневный бонус
def claim_daily_bonus(user_id):
    user = get_user(user_id)
    now = time.time()
    
    if user_id not in daily_bonus:
        daily_bonus[user_id] = {'last_claim': 0, 'streak': 0}
    
    last = daily_bonus[user_id]['last_claim']
    streak = daily_bonus[user_id]['streak']
    
    # Проверяем, можно ли получить бонус
    if now - last < 86400:  # 24 часа
        return False, f"❌ Следующий бонус через {format_time(86400 - (now - last))}"
    
    # Обновляем streak
    if now - last < 172800:  # Меньше 48 часов - streak продолжается
        streak += 1
    else:
        streak = 1
    
    # Бонус зависит от streak
    bonus = 1000 * streak
    if streak >= 30:
        bonus = 50000
        # Достижение за 30 дней
        if 'daily_streak' not in user_achievements.get(user_id, {}):
            unlock_achievement(user_id, 'daily_streak')
    
    user['balance'] += bonus
    daily_bonus[user_id] = {'last_claim': now, 'streak': streak}
    
    save_data()
    
    return True, f"✅ Ежедневный бонус получен!\n🔥 Streak: {streak} дней\n💰 +{bonus} кредитов"

# Джекпот
def add_to_jackpot(amount):
    jackpot['total'] += amount
    save_data()

def check_jackpot_win(user_id, bet):
    # Шанс выиграть джекпот - 0.1% от ставки
    if random.random() < (bet / 1000000):
        win = jackpot['total']
        jackpot['total'] = 0
        jackpot['last_winner'] = user_id
        jackpot['last_win_time'] = time.time()
        jackpot['history'].append({
            'user_id': user_id,
            'amount': win,
            'time': time.time()
        })
        jackpot['history'] = jackpot['history'][-10:]  # Храним последние 10
        
        # Достижение
        if 'jackpot_winner' not in user_achievements.get(user_id, {}):
            unlock_achievement(user_id, 'jackpot_winner')
        
        save_data()
        return win
    return 0

# Лотерея
def buy_lottery_ticket(user_id, count=1):
    user = get_user(user_id)
    total_cost = lottery['price'] * count
    
    if user['balance'] < total_cost:
        return False, f"❌ Недостаточно средств. Нужно {total_cost} кредитов"
    
    user['balance'] -= total_cost
    
    # Покупаем билеты
    for _ in range(count):
        ticket_num = len(lottery['tickets']) + 1
        lottery['tickets'][str(ticket_num)] = user_id
    
    save_data()
    return True, f"✅ Куплено {count} билетов на сумму {total_cost} кредитов"

def run_lottery_draw():
    if not lottery['tickets']:
        return
    
    # Выбираем победителя
    winner_ticket = random.choice(list(lottery['tickets'].keys()))
    winner_id = lottery['tickets'][winner_ticket]
    
    # Приз - 80% от суммы всех билетов
    prize = len(lottery['tickets']) * lottery['price'] * 0.8
    
    user = get_user(winner_id)
    user['balance'] += prize
    
    # Достижение
    if 'lottery_winner' not in user_achievements.get(winner_id, {}):
        unlock_achievement(winner_id, 'lottery_winner')
    
    # Логируем
    lottery['history'].append({
        'winner': winner_id,
        'ticket': winner_ticket,
        'prize': prize,
        'time': time.time()
    })
    lottery['history'] = lottery['history'][-10:]
    
    # Очищаем билеты
    lottery['tickets'] = {}
    lottery['next_draw'] = time.time() + 3600  # Следующий розыгрыш через час
    
    save_data()
    
    # Уведомляем победителя
    try:
        bot.send_message(int(winner_id), 
                        f"🎫 **Лотерея!**\n\n"
                        f"Поздравляем! Ты выиграл в лотерее!\n"
                        f"🎟 Билет №{winner_ticket}\n"
                        f"💰 Приз: {prize} кредитов",
                        parse_mode='Markdown')
    except:
        pass

# Биржа акций
def update_stock_prices():
    for stock_id in STOCKS:
        stock = STOCKS[stock_id]
        change = random.uniform(-stock['volatility'], stock['volatility'])
        stock['price'] = max(1, int(stock['price'] * (1 + change)))
    save_data()

def buy_stock(user_id, stock_id, amount):
    if stock_id not in STOCKS:
        return False, "❌ Акция не найдена"
    
    user = get_user(user_id)
    stock = STOCKS[stock_id]
    total_cost = stock['price'] * amount
    
    if user['balance'] < total_cost:
        return False, f"❌ Недостаточно средств. Нужно {total_cost} кредитов"
    
    user['balance'] -= total_cost
    
    if user_id not in user_stocks:
        user_stocks[user_id] = {s: 0 for s in STOCKS}
    
    user_stocks[user_id][stock_id] = user_stocks[user_id].get(stock_id, 0) + amount
    
    save_data()
    return True, f"✅ Куплено {amount} акций {stock['name']} за {total_cost} кредитов"

def sell_stock(user_id, stock_id, amount):
    if stock_id not in STOCKS:
        return False, "❌ Акция не найдена"
    
    if user_id not in user_stocks or user_stocks[user_id].get(stock_id, 0) < amount:
        return False, "❌ Недостаточно акций"
    
    user = get_user(user_id)
    stock = STOCKS[stock_id]
    total_income = stock['price'] * amount
    
    user['balance'] += total_income
    user_stocks[user_id][stock_id] -= amount
    
    save_data()
    return True, f"✅ Продано {amount} акций {stock['name']} за {total_income} кредитов"

# Дуэли
def create_duel(user_id, target_username, bet, game):
    target_id = username_cache.get(target_username.lower())
    if not target_id:
        return False, "❌ Пользователь не найден"
    
    if target_id == user_id:
        return False, "❌ Нельзя вызвать на дуэль самого себя"
    
    user = get_user(user_id)
    if user['balance'] < bet:
        return False, f"❌ Недостаточно средств. Нужно {bet} кредитов"
    
    target = get_user(target_id)
    if target['balance'] < bet:
        return False, "❌ У противника недостаточно средств"
    
    # Создаём дуэль
    duel_id = str(int(time.time())) + str(random.randint(1000, 9999))
    duels[duel_id] = {
        'player1': user_id,
        'player2': target_id,
        'bet': bet,
        'game': game,
        'status': 'waiting',
        'created': time.time()
    }
    
    save_data()
    
    # Уведомляем противника
    try:
        bot.send_message(int(target_id), 
                        f"⚔️ **Дуэль!**\n\n"
                        f"@{message.from_user.username} вызывает тебя на дуэль!\n"
                        f"💰 Ставка: {bet} кредитов\n"
                        f"🎮 Игра: {game}\n\n"
                        f"Принять: /duel_accept {duel_id}\n"
                        f"Отклонить: /duel_decline {duel_id}",
                        parse_mode='Markdown')
    except:
        pass
    
    return True, f"✅ Дуэль создана! Ожидаем ответа от @{target_username}"

def accept_duel(user_id, duel_id):
    if duel_id not in duels:
        return False, "❌ Дуэль не найдена"
    
    duel = duels[duel_id]
    if duel['player2'] != user_id:
        return False, "❌ Это не твоя дуэль"
    
    if duel['status'] != 'waiting':
        return False, "❌ Дуэль уже завершена"
    
    # Проверяем балансы
    player1 = get_user(duel['player1'])
    player2 = get_user(user_id)
    
    if player1['balance'] < duel['bet'] or player2['balance'] < duel['bet']:
        return False, "❌ У одного из игроков недостаточно средств"
    
    # Забираем ставки
    player1['balance'] -= duel['bet']
    player2['balance'] -= duel['bet']
    
    duel['status'] = 'accepted'
    save_data()
    
    return True, f"✅ Дуэль принята! Начинаем игру {duel['game']} со ставкой {duel['bet']}"

def play_duel(duel_id, winner_id):
    if duel_id not in duels:
        return
    
    duel = duels[duel_id]
    loser_id = duel['player1'] if duel['player2'] == winner_id else duel['player2']
    
    winner = get_user(winner_id)
    loser = get_user(loser_id)
    
    # Начисляем выигрыш (2x ставки)
    win_amount = duel['bet'] * 2
    winner['balance'] += win_amount
    
    duel['status'] = 'finished'
    duel['winner'] = winner_id
    
    # Обновляем ELO
    update_elo(winner_id, loser_id, True)
    
    save_data()
    
    # Уведомляем игроков
    try:
        bot.send_message(int(winner_id), 
                        f"⚔️ **Дуэль!**\n\n"
                        f"Поздравляем! Ты победил в дуэли!\n"
                        f"💰 Выигрыш: {win_amount} кредитов",
                        parse_mode='Markdown')
    except:
        pass
    
    try:
        bot.send_message(int(loser_id), 
                        f"⚔️ **Дуэль!**\n\n"
                        f"К сожалению, ты проиграл дуэль.\n"
                        f"💰 Потеряно: {duel['bet']} кредитов",
                        parse_mode='Markdown')
    except:
        pass

# ELO рейтинг
def get_elo_rating(user_id):
    return elo_ratings.get(user_id, 1000)

def update_elo(winner_id, loser_id, is_winner):
    winner_elo = get_elo_rating(winner_id)
    loser_elo = get_elo_rating(loser_id)
    
    expected_winner = 1 / (1 + 10 ** ((loser_elo - winner_elo) / 400))
    expected_loser = 1 / (1 + 10 ** ((winner_elo - loser_elo) / 400))
    
    k_factor = 32
    
    if is_winner:
        winner_new = winner_elo + k_factor * (1 - expected_winner)
        loser_new = loser_elo + k_factor * (0 - expected_loser)
    else:
        winner_new = winner_elo + k_factor * (0 - expected_winner)
        loser_new = loser_elo + k_factor * (1 - expected_loser)
    
    elo_ratings[winner_id] = max(100, int(winner_new))
    elo_ratings[loser_id] = max(100, int(loser_new))
    
    save_data()

# Турниры
def create_tournament(name, game, entry_fee, max_players, start_time):
    tournament_id = str(len(tournaments) + 1)
    tournaments.append({
        'id': tournament_id,
        'name': name,
        'game': game,
        'entry_fee': entry_fee,
        'prize_pool': entry_fee,
        'max_players': max_players,
        'players': [],
        'start_time': start_time,
        'status': 'registering',
        'matches': []
    })
    save_data()
    return tournament_id

def join_tournament(user_id, tournament_id):
    tournament = None
    for t in tournaments:
        if t['id'] == tournament_id:
            tournament = t
            break
    
    if not tournament:
        return False, "❌ Турнир не найден"
    
    if tournament['status'] != 'registering':
        return False, "❌ Регистрация на турнир уже закрыта"
    
    if len(tournament['players']) >= tournament['max_players']:
        return False, "❌ Турнир уже заполнен"
    
    user = get_user(user_id)
    if user['balance'] < tournament['entry_fee']:
        return False, f"❌ Недостаточно средств. Нужно {tournament['entry_fee']} кредитов"
    
    user['balance'] -= tournament['entry_fee']
    tournament['prize_pool'] += tournament['entry_fee']
    tournament['players'].append(user_id)
    
    save_data()
    
    return True, f"✅ Ты зарегистрирован на турнир '{tournament['name']}'"

def start_tournament(tournament_id):
    tournament = None
    for t in tournaments:
        if t['id'] == tournament_id:
            tournament = t
            break
    
    if not tournament:
        return
    
    tournament['status'] = 'active'
    
    # Создаём сетку
    players = tournament['players']
    random.shuffle(players)
    
    matches = []
    for i in range(0, len(players), 2):
        if i + 1 < len(players):
            matches.append({
                'player1': players[i],
                'player2': players[i + 1],
                'winner': None
            })
    
    tournament['matches'] = matches
    
    save_data()

# 2FA
def enable_2fa(user_id):
    if user_id not in two_factor:
        two_factor[user_id] = {'enabled': False, 'code': None}
    
    if two_factor[user_id]['enabled']:
        return False, "❌ 2FA уже включена"
    
    # Генерируем код
    code = ''.join(random.choices(string.digits, k=6))
    two_factor[user_id]['code'] = code
    
    save_data()
    
    return True, f"🔐 Код для включения 2FA: {code}\nПодтверди: /2fa_confirm {code}"

def confirm_2fa(user_id, code):
    if user_id not in two_factor or two_factor[user_id].get('code') != code:
        return False, "❌ Неверный код"
    
    two_factor[user_id]['enabled'] = True
    two_factor[user_id]['code'] = None
    
    save_data()
    
    return True, "✅ 2FA успешно включена"

def check_2fa(user_id, operation):
    if user_id in two_factor and two_factor[user_id].get('enabled', False):
        # Здесь можно реализовать проверку
        pass

# Подарки
def send_gift(from_id, to_username, gift_type, amount, message=""):
    to_id = username_cache.get(to_username.lower())
    if not to_id:
        return False, "❌ Пользователь не найден"
    
    if to_id == from_id:
        return False, "❌ Нельзя отправить подарок себе"
    
    sender = get_user(from_id)
    
    if gift_type == 'credits':
        if sender['balance'] < amount:
            return False, f"❌ Недостаточно средств. Нужно {amount} кредитов"
        sender['balance'] -= amount
        
        receiver = get_user(to_id)
        receiver['balance'] += amount
    
    elif gift_type == 'beaver':
        if 'beavers' not in sender or sender['beavers'].get(amount, 0) < 1:
            return False, "❌ У тебя нет такого бобра"
        
        sender['beavers'][amount] = sender['beavers'].get(amount, 0) - 1
        if sender['beavers'][amount] <= 0:
            del sender['beavers'][amount]
        
        if to_id not in users:
            get_user(to_id)
        
        if 'beavers' not in users[to_id]:
            users[to_id]['beavers'] = {}
        
        users[to_id]['beavers'][amount] = users[to_id]['beavers'].get(amount, 0) + 1
    
    else:
        return False, "❌ Неверный тип подарка"
    
    # Сохраняем подарок
    gift = {
        'from': from_id,
        'to': to_id,
        'type': gift_type,
        'amount': amount,
        'message': message,
        'time': time.time()
    }
    gifts.append(gift)
    gifts[:] = gifts[-50:]  # Храним последние 50
    
    save_data()
    
    # Уведомляем получателя
    try:
        sender_name = f"@{username_cache.get(from_id, 'Unknown')}"
        if gift_type == 'credits':
            gift_text = f"💰 {amount} кредитов"
        else:
            beaver_name = BEAVERS_DATA.get(amount, {}).get('name', 'Бобёр')
            gift_text = f"🦫 {beaver_name}"
        
        bot.send_message(int(to_id), 
                        f"🎁 **Подарок!**\n\n"
                        f"{sender_name} отправил тебе подарок:\n"
                        f"{gift_text}\n\n"
                        f"Сообщение: {message}",
                        parse_mode='Markdown')
    except:
        pass
    
    return True, f"✅ Подарок отправлен @{to_username}"

# Клановый чат
def clan_chat_send(clan_name, user_id, message):
    if clan_name not in clans:
        return False
    
    clan = clans[clan_name]
    if user_id not in clan['members']:
        return False
    
    if 'chat' not in clan:
        clan['chat'] = []
    
    sender = get_user(user_id)
    sender_name = username_cache.get(user_id, f"ID{user_id}")
    
    clan['chat'].append({
        'user': user_id,
        'name': sender_name,
        'message': message,
        'time': time.time()
    })
    
    # Храним последние 100 сообщений
    clan['chat'] = clan['chat'][-100:]
    
    save_data()
    
    # Рассылаем всем участникам
    for member_id in clan['members']:
        if member_id != user_id:
            try:
                bot.send_message(int(member_id), 
                                f"💬 **Клан {clan_name}**\n\n"
                                f"{sender_name}: {message}",
                                parse_mode='Markdown')
            except:
                pass
    
    return True

# День рождения
def check_birthday(user_id):
    if user_id not in birthdays:
        return False
    
    reg_date = datetime.fromtimestamp(birthdays[user_id])
    now = datetime.now()
    
    # Проверяем, сегодня ли день регистрации
    if reg_date.month == now.month and reg_date.day == now.day:
        # Проверяем, не получал ли уже подарок в этом году
        last_gift = user_settings.get(user_id, {}).get('last_birthday_gift', 0)
        if last_gift < now.timestamp() - 31536000:  # Год назад
            user = get_user(user_id)
            gift = 50000
            user['balance'] += gift
            
            if user_id not in user_settings:
                user_settings[user_id] = {}
            user_settings[user_id]['last_birthday_gift'] = now.timestamp()
            
            save_data()
            
            return True, f"🎂 С днём рождения в боте! 🎉\n💰 Подарок: +{gift} кредитов"
    
    return False, None

# Логирование
def add_log(user_id, action, details=None):
    logs.append({
        'user_id': user_id,
        'action': action,
        'time': time.time(),
        'details': details
    })
    
    # Храним последние 1000 логов
    logs[:] = logs[-1000:]
    
    save_data()

# Настройки
def get_user_setting(user_id, key, default=None):
    if user_id not in user_settings:
        user_settings[user_id] = {}
    return user_settings[user_id].get(key, default)

def set_user_setting(user_id, key, value):
    if user_id not in user_settings:
        user_settings[user_id] = {}
    user_settings[user_id][key] = value
    save_data()

# Профиль
def show_profile(chat_id, user_id):
    user = get_user(user_id)
    
    # Основная информация
    text = f"📱 **Профиль игрока**\n\n"
    text += f"👤 ID: {user_id}\n"
    text += f"💰 Баланс: {user['balance']} кредитов\n"
    text += f"🏦 Банк: {user.get('bank', {}).get('balance', 0)} кредитов\n"
    text += f"🦫 Бобры: {sum(user.get('beavers', {}).values())} шт.\n\n"
    
    # Статистика игр
    text += "📊 **Статистика игр:**\n"
    text += f"🎮 Сыграно игр: {user.get('games_played', 0)}\n"
    text += f"✅ Побед: {user.get('total_wins', 0)}\n"
    text += f"❌ Поражений: {user.get('total_losses', 0)}\n"
    text += f"🔥 Текущий стрик: {user.get('win_streak', 0)}\n"
    text += f"🏆 Макс. стрик: {user.get('max_win_streak', 0)}\n\n"
    
    # ELO рейтинг
    text += f"⚔️ ELO рейтинг: {get_elo_rating(user_id)}\n\n"
    
    # Клан
    clan_name = user.get('clan')
    if clan_name and clan_name in clans:
        text += f"👥 Клан: {clan_name} (ур.{clans[clan_name]['level']})\n\n"
    
    # Достижения
    if user_id in user_achievements:
        count = len(user_achievements[user_id])
        text += f"🏆 Достижений: {count}/{len(achievements)}\n\n"
    
    # Рефералы
    text += f"👥 Рефералов: {user.get('referrals', 0)}\n"
    
    # День рождения
    if user_id in birthdays:
        reg_date = datetime.fromtimestamp(birthdays[user_id])
        text += f"🎂 В боте с: {reg_date.strftime('%d.%m.%Y')}"
    
    bot.send_message(chat_id, text, parse_mode='Markdown')

# ====================== СИСТЕМА КЛАНОВ ======================
def get_clan_bonus(user_id):
    user = get_user(user_id)
    clan_name = user.get('clan')
    if not clan_name or clan_name not in clans:
        return 1.0
    
    clan = clans[clan_name]
    level = clan.get('level', 1)
    return CLAN_LEVELS[level]['bonus']

def add_clan_exp(clan_name, exp):
    if clan_name in clans:
        clan = clans[clan_name]
        clan['exp'] += exp
        
        # Проверка на повышение уровня
        while clan['level'] < 5 and clan['exp'] >= CLAN_LEVELS[clan['level'] + 1]['exp_needed']:
            clan['level'] += 1

@bot.message_handler(commands=['clan'])
def clan_command(message):
    user_id = str(message.from_user.id)
    if is_banned(user_id):
        return
    
    args = message.text.split()
    user = get_user(user_id)
    
    if len(args) == 1:
        show_clan_menu(message.chat.id, user_id)
    elif args[1] == 'create' and len(args) >= 3:
        create_clan(message, user_id, ' '.join(args[2:]))
    elif args[1] == 'join' and len(args) == 3:
        join_clan(message, user_id, args[2])
    elif args[1] == 'leave':
        leave_clan(message, user_id)
    elif args[1] == 'info' and len(args) == 3:
        show_clan_info(message.chat.id, args[2])
    elif args[1] == 'chat' and len(args) >= 3:
        clan_chat_send(user.get('clan'), user_id, ' '.join(args[2:]))

def show_clan_menu(chat_id, user_id):
    user = get_user(user_id)
    clan_name = user.get('clan')
    
    text = "👥 **Клановая система**\n\n"
    
    if clan_name and clan_name in clans:
        clan = clans[clan_name]
        level_info = CLAN_LEVELS[clan['level']]
        text += f"Твой клан: **{clan_name}**\n"
        text += f"Уровень: {clan['level']} (макс. {level_info['max_members']} чел)\n"
        text += f"Опыт: {clan['exp']}/{level_info['exp_needed']}\n"
        text += f"Казна: {clan.get('balance', 0)}💰\n"
        text += f"Побед в войнах: {clan.get('wins', 0)}\n"
        text += f"Бонус клана: +{int((level_info['bonus']-1)*100)}% к выигрышам\n\n"
        text += "Участники:\n"
        
        for member_id in clan['members']:
            try:
                member = bot.get_chat(int(member_id))
                name = member.first_name
                if member.username:
                    name = f"@{member.username}"
                owner_tag = "👑" if member_id == clan['owner'] else ""
                text += f"{owner_tag} {name}\n"
            except:
                text += f"{owner_tag} ID {member_id}\n"
        
        markup = types.InlineKeyboardMarkup(row_width=2)
        markup.add(
            types.InlineKeyboardButton("📊 Статистика", callback_data="clan_stats"),
            types.InlineKeyboardButton("💰 Казна", callback_data="clan_treasury"),
            types.InlineKeyboardButton("💬 Чат", callback_data="clan_chat"),
            types.InlineKeyboardButton("🚪 Покинуть", callback_data="clan_leave")
        )
    else:
        text += "Ты не состоишь в клане.\n\n"
        text += "**Команды:**\n"
        text += "/clan create [название] - создать клан\n"
        text += "/clan join [название] - вступить в клан\n"
        text += "/clan info [название] - информация о клане\n"
        text += "/clan chat [сообщение] - написать в чат клана\n\n"
        
        if clans:
            text += "🏆 **Топ кланов:**\n"
            sorted_clans = sorted(clans.items(), key=lambda x: x[1]['exp'], reverse=True)[:5]
            for i, (name, data) in enumerate(sorted_clans, 1):
                text += f"{i}. {name} (ур.{data['level']}) - {data['exp']} опыта\n"
        
        markup = None
    
    bot.send_message(chat_id, text, reply_markup=markup, parse_mode='Markdown')

def create_clan(message, user_id, clan_name):
    user = get_user(user_id)
    
    if user.get('clan'):
        bot.send_message(message.chat.id, "❌ Ты уже состоишь в клане")
        return
    
    if clan_name in clans:
        bot.send_message(message.chat.id, "❌ Клан с таким названием уже существует")
        return
    
    if len(clan_name) > 20:
        bot.send_message(message.chat.id, "❌ Название клана не должно превышать 20 символов")
        return
    
    if user['balance'] < 50000:
        bot.send_message(message.chat.id, "❌ Для создания клана нужно 50,000 кредитов")
        return
    
    user['balance'] -= 50000
    clans[clan_name] = {
        'owner': user_id,
        'members': [user_id],
        'level': 1,
        'exp': 0,
        'balance': 0,
        'wins': 0,
        'chat': []
    }
    user['clan'] = clan_name
    
    save_data()
    bot.send_message(message.chat.id, f"✅ Клан **{clan_name}** успешно создан!", parse_mode='Markdown')

def join_clan(message, user_id, clan_name):
    user = get_user(user_id)
    
    if user.get('clan'):
        bot.send_message(message.chat.id, "❌ Ты уже состоишь в клане")
        return
    
    if clan_name not in clans:
        bot.send_message(message.chat.id, "❌ Клан не найден")
        return
    
    clan = clans[clan_name]
    max_members = CLAN_LEVELS[clan['level']]['max_members']
    
    if len(clan['members']) >= max_members:
        bot.send_message(message.chat.id, "❌ В клане нет мест")
        return
    
    clan['members'].append(user_id)
    user['clan'] = clan_name
    
    save_data()
    bot.send_message(message.chat.id, f"✅ Ты вступил в клан **{clan_name}**!", parse_mode='Markdown')
    
    try:
        owner_id = int(clan['owner'])
        bot.send_message(owner_id, f"👥 Новый участник в клане: @{message.from_user.username}")
    except:
        pass

def leave_clan(message, user_id):
    user = get_user(user_id)
    clan_name = user.get('clan')
    
    if not clan_name or clan_name not in clans:
        bot.send_message(message.chat.id, "❌ Ты не состоишь в клане")
        return
    
    clan = clans[clan_name]
    
    if clan['owner'] == user_id:
        if len(clan['members']) > 1:
            bot.send_message(message.chat.id, "❌ Передай права владельца перед уходом")
            return
        else:
            del clans[clan_name]
            bot.send_message(message.chat.id, f"Клан **{clan_name}** распущен", parse_mode='Markdown')
    else:
        clan['members'].remove(user_id)
        bot.send_message(message.chat.id, f"✅ Ты покинул клан **{clan_name}**", parse_mode='Markdown')
    
    user['clan'] = None
    save_data()

def show_clan_info(chat_id, clan_name):
    if not clan_name or clan_name not in clans:
        bot.send_message(chat_id, "❌ Клан не найден")
        return
    
    clan = clans[clan_name]
    level_info = CLAN_LEVELS[clan['level']]
    
    text = f"🏰 **Клан {clan_name}**\n\n"
    text += f"Владелец: "
    
    try:
        owner = bot.get_chat(int(clan['owner']))
        text += f"@{owner.username}" if owner.username else f"ID {clan['owner']}"
    except:
        text += f"ID {clan['owner']}"
    
    text += f"\nУровень: {clan['level']}\n"
    text += f"Опыт: {clan['exp']}/{level_info['exp_needed']}\n"
    text += f"Участников: {len(clan['members'])}/{level_info['max_members']}\n"
    text += f"Казна: {clan.get('balance', 0)}💰\n"
    text += f"Побед в войнах: {clan.get('wins', 0)}\n"
    text += f"Бонус: +{int((level_info['bonus']-1)*100)}% к выигрышам\n\n"
    
    text += "**Участники:**\n"
    for member_id in clan['members']:
        try:
            member = bot.get_chat(int(member_id))
            name = f"@{member.username}" if member.username else member.first_name
            text += f"• {name}\n"
        except:
            text += f"• ID {member_id}\n"
    
    bot.send_message(chat_id, text, parse_mode='Markdown')

# ====================== СИСТЕМА БИЗНЕСОВ ======================
def get_user_businesses(user_id):
    if user_id not in businesses:
        businesses[user_id] = {
            'businesses': [], 
            'last_collect': {},
            'levels': {}
        }
    return businesses[user_id]

@bot.message_handler(commands=['business'])
def business_command(message):
    user_id = str(message.from_user.id)
    if is_banned(user_id):
        return
    
    args = message.text.split()
    
    if len(args) == 1:
        show_business_menu(message.chat.id, user_id)
    elif args[1] == 'buy' and len(args) == 3:
        buy_business(message, user_id, args[2])
    elif args[1] == 'upgrade' and len(args) == 3:
        upgrade_business(message, user_id, args[2])
    elif args[1] == 'collect':
        collect_business(message, user_id)

def show_business_menu(chat_id, user_id):
    user = get_user(user_id)
    user_biz = get_user_businesses(user_id)
    
    text = "💼 **Система бизнесов**\n\n"
    text += f"💰 Твой баланс: {user['balance']} кредитов\n\n"
    
    if user_biz['businesses']:
        text += "**Твои бизнесы:**\n"
        now = time.time()
        
        for biz_id in user_biz['businesses']:
            if biz_id in BUSINESSES_DATA:
                biz_data = BUSINESSES_DATA[biz_id]
                last_collect = user_biz['last_collect'].get(biz_id, 0)
                time_left = max(0, last_collect + biz_data['cooldown'] - now)
                level = user_biz['levels'].get(biz_id, 1)
                income = biz_data['income'] * level
                
                if time_left > 0:
                    status = f"⏳ {format_time(time_left)}"
                else:
                    status = "✅ Готов к сбору"
                
                text += f"{biz_data['image']} **{biz_data['name']}** ур.{level}\n"
                text += f"└ Доход: {income}💰 | {status}\n"
        
        text += "\n**Команды:**\n"
        text += "/business collect - собрать доход\n"
        text += "/business upgrade [id] - улучшить бизнес\n"
    else:
        text += "У тебя нет бизнесов. Купи свой первый бизнес:\n\n"
        
        for biz_id, data in BUSINESSES_DATA.items():
            text += f"{data['image']} **{data['name']}**\n"
            text += f"└ Цена: {data['price']}💰 | Доход: {data['income']}💰\n"
            text += f"└ Время: {format_time(data['cooldown'])}\n\n"
        
        text += "Купить: /business buy [id]\n"
        text += "ID: lime, kiosk, cafe, shop, restaurant, hotel"
    
    bot.send_message(chat_id, text, parse_mode='Markdown')

def buy_business(message, user_id, biz_id):
    if biz_id not in BUSINESSES_DATA:
        bot.send_message(message.chat.id, "❌ Бизнес не найден")
        return
    
    user = get_user(user_id)
    user_biz = get_user_businesses(user_id)
    
    if biz_id in user_biz['businesses']:
        bot.send_message(message.chat.id, "❌ У тебя уже есть этот бизнес")
        return
    
    biz_data = BUSINESSES_DATA[biz_id]
    
    if user['balance'] < biz_data['price']:
        bot.send_message(message.chat.id, f"❌ Недостаточно средств. Нужно {biz_data['price']}💰")
        return
    
    user['balance'] -= biz_data['price']
    user_biz['businesses'].append(biz_id)
    user_biz['last_collect'][biz_id] = time.time()
    user_biz['levels'][biz_id] = 1
    
    save_data()
    
    bot.send_message(message.chat.id, 
                    f"✅ Ты купил {biz_data['image']} **{biz_data['name']}**!\n"
                    f"Доход можно собирать раз в {format_time(biz_data['cooldown'])}",
                    parse_mode='Markdown')

def upgrade_business(message, user_id, biz_id):
    user = get_user(user_id)
    user_biz = get_user_businesses(user_id)
    
    if biz_id not in user_biz['businesses']:
        bot.send_message(message.chat.id, "❌ У тебя нет этого бизнеса")
        return
    
    biz_data = BUSINESSES_DATA[biz_id]
    current_level = user_biz['levels'].get(biz_id, 1)
    
    if current_level >= biz_data['max_level']:
        bot.send_message(message.chat.id, "❌ Бизнес уже максимального уровня")
        return
    
    upgrade_cost = biz_data['upgrade_price'] * current_level
    
    if user['balance'] < upgrade_cost:
        bot.send_message(message.chat.id, f"❌ Недостаточно средств. Нужно {upgrade_cost}💰")
        return
    
    user['balance'] -= upgrade_cost
    user_biz['levels'][biz_id] = current_level + 1
    
    save_data()
    
    bot.send_message(message.chat.id, 
                    f"✅ Бизнес улучшен до {current_level + 1} уровня!\n"
                    f"Новый доход: {biz_data['income'] * (current_level + 1)}💰")

def collect_business(message, user_id):
    user = get_user(user_id)
    user_biz = get_user_businesses(user_id)
    
    if not user_biz['businesses']:
        bot.send_message(message.chat.id, "❌ У тебя нет бизнесов")
        return
    
    now = time.time()
    total_income = 0
    collected = []
    
    clan_bonus = get_clan_bonus(user_id)
    
    for biz_id in user_biz['businesses']:
        if biz_id in BUSINESSES_DATA:
            biz_data = BUSINESSES_DATA[biz_id]
            last_collect = user_biz['last_collect'].get(biz_id, 0)
            
            if now - last_collect >= biz_data['cooldown']:
                level = user_biz['levels'].get(biz_id, 1)
                income = biz_data['income'] * level
                income = int(income * clan_bonus)
                
                total_income += income
                user_biz['last_collect'][biz_id] = now
                collected.append(f"{biz_data['image']} +{income}💰")
    
    if total_income > 0:
        user['balance'] += total_income
        save_data()
        
        # Добавляем опыт клану
        clan_name = user.get('clan')
        if clan_name and clan_name in clans:
            add_clan_exp(clan_name, total_income // 100)
        
        bonus_text = f" (+{int((clan_bonus-1)*100)}% бонус клана)" if clan_bonus > 1 else ""
        
        bot.send_message(message.chat.id, 
                        f"✅ Собрано:\n" + "\n".join(collected) + 
                        f"\n\n💰 Всего: +{total_income} кредитов{bonus_text}")
    else:
        bot.send_message(message.chat.id, "❌ Нет готовых к сбору бизнесов")

# ====================== НОВЫЕ ИГРЫ ======================

# Дартс
def start_darts_game(message, bet):
    user_id = str(message.from_user.id)
    user = get_user(user_id)
    
    if bet > user['balance']:
        bot.send_message(message.chat.id, f"❌ Недостаточно средств. Твой баланс: {user['balance']}.")
        return
    if bet > MAX_BET:
        bot.send_message(message.chat.id, f"❌ Максимальная ставка: {MAX_BET}")
        return
    
    user['balance'] -= bet
    user['game'] = {
        'type': 'darts',
        'bet': bet,
        'chat_id': message.chat.id,
        'stage': 'choosing_darts_difficulty'
    }
    save_data()
    set_game_timer(user_id)
    
    markup = types.InlineKeyboardMarkup(row_width=3)
    markup.add(
        types.InlineKeyboardButton("🟢 Easy", callback_data="darts_easy"),
        types.InlineKeyboardButton("🟡 Medium", callback_data="darts_medium"),
        types.InlineKeyboardButton("🔴 Hard", callback_data="darts_hard")
    )
    
    bot.send_message(message.chat.id, 
                    f"💰 Ставка: {bet} кредитов\n"
                    f"🎯 Выбери уровень сложности:", 
                    reply_markup=markup)

def play_darts(difficulty):
    multipliers = DARTS_MULTIPLIERS[difficulty]
    
    # Шансы попадания в разные сектора
    if difficulty == 'easy':
        weights = [30, 30, 20, 15, 5]  # Чаще в центр
    elif difficulty == 'medium':
        weights = [20, 25, 25, 20, 10]
    else:
        weights = [10, 15, 20, 25, 30]  # Чаще в край
    
    position = random.choices(range(5), weights=weights)[0]
    return multipliers[position]

# Джекпот
def start_jackpot_game(message, bet):
    user_id = str(message.from_user.id)
    user = get_user(user_id)
    
    if bet > user['balance']:
        bot.send_message(message.chat.id, f"❌ Недостаточно средств. Твой баланс: {user['balance']}.")
        return
    if bet > MAX_BET:
        bot.send_message(message.chat.id, f"❌ Максимальная ставка: {MAX_BET}")
        return
    
    user['balance'] -= bet
    
    # 1% от ставки идёт в джекпот
    jackpot_contribution = bet // 100
    add_to_jackpot(jackpot_contribution)
    
    # Проверяем, не выиграл ли джекпот
    jackpot_win = check_jackpot_win(user_id, bet)
    
    if jackpot_win > 0:
        user['balance'] += jackpot_win
        result_text = f"🎰 **ДЖЕКПОТ!** 🎰\n\n"
        result_text += f"Ты выиграл главный приз!\n"
        result_text += f"💰 {jackpot_win} кредитов!\n\n"
    else:
        result_text = ""
    
    # Обычная игра
    if random.random() < 0.4:  # 40% шанс выигрыша
        win = bet * 2
        user['balance'] += win
        result_text += f"🎉 Ты выиграл {win} кредитов (x2)!"
    else:
        result_text += f"❌ Ты проиграл {bet} кредитов."
    
    result_text += f"\n\n💰 Текущий джекпот: {jackpot['total']} кредитов"
    
    bot.send_message(message.chat.id, result_text, parse_mode='Markdown')
    clear_game(user_id)

# Покер на костях
def start_poker_dice_game(message, bet):
    user_id = str(message.from_user.id)
    user = get_user(user_id)
    
    if bet > user['balance']:
        bot.send_message(message.chat.id, f"❌ Недостаточно средств. Твой баланс: {user['balance']}.")
        return
    if bet > MAX_BET:
        bot.send_message(message.chat.id, f"❌ Максимальная ставка: {MAX_BET}")
        return
    
    user['balance'] -= bet
    user['game'] = {
        'type': 'poker_dice',
        'bet': bet,
        'chat_id': message.chat.id,
        'stage': 'playing'
    }
    save_data()
    set_game_timer(user_id)
    
    # Бросаем кости
    dice = [random.randint(1, 6) for _ in range(5)]
    dice.sort()
    
    # Определяем комбинацию
    combination = get_poker_dice_combination(dice)
    multiplier = POKER_DICE_COMBINATIONS[combination]
    
    win = int(bet * multiplier)
    user['balance'] += win
    
    result_text = f"🎴 **Покер на костях**\n\n"
    result_text += f"🎲 Твои кости: {' '.join(map(str, dice))}\n"
    result_text += f"📊 Комбинация: {get_combination_name(combination)}\n"
    result_text += f"📈 Множитель: x{multiplier}\n\n"
    
    if win > bet:
        result_text += f"💰 Ты выиграл {win} кредитов!"
    elif win == bet:
        result_text += f"💰 Ставка возвращена."
    else:
        result_text += f"❌ Ты проиграл {bet} кредитов."
    
    result_text += f"\n💰 Новый баланс: {user['balance']}"
    
    bot.send_message(message.chat.id, result_text, parse_mode='Markdown')
    clear_game(user_id)

def get_poker_dice_combination(dice):
    counts = {}
    for d in dice:
        counts[d] = counts.get(d, 0) + 1
    
    values = sorted(counts.values(), reverse=True)
    
    if 5 in values:
        return 'five_of_kind'
    elif 4 in values:
        return 'four_of_kind'
    elif 3 in values and 2 in values:
        return 'full_house'
    elif 3 in values:
        return 'three_of_kind'
    elif values.count(2) == 2:
        return 'two_pairs'
    elif 2 in values:
        return 'pair'
    elif len(set(dice)) == 5 and max(dice) - min(dice) == 4:
        return 'straight'
    else:
        return 'high_card'

def get_combination_name(comb):
    names = {
        'high_card': 'Старшая карта',
        'pair': 'Пара',
        'two_pairs': 'Две пары',
        'three_of_kind': 'Тройка',
        'straight': 'Стрит',
        'full_house': 'Фулл-хаус',
        'four_of_kind': 'Каре',
        'five_of_kind': 'Покер'
    }
    return names.get(comb, comb)

# Тотализатор
def start_betting_match(message, bet, match_id, outcome):
    user_id = str(message.from_user.id)
    user = get_user(user_id)
    
    # Ищем матч
    match = None
    for m in matches:
        if m['id'] == match_id:
            match = m
            break
    
    if not match or match['status'] != 'open':
        bot.send_message(message.chat.id, "❌ Матч не найден или ставки закрыты")
        return
    
    # Проверяем коэффициент
    if outcome == '1':
        coef = match['coef1']
    elif outcome == 'X':
        coef = match['coefX']
    elif outcome == '2':
        coef = match['coef2']
    else:
        bot.send_message(message.chat.id, "❌ Неверный исход")
        return
    
    if bet > user['balance']:
        bot.send_message(message.chat.id, f"❌ Недостаточно средств. Твой баланс: {user['balance']}.")
        return
    
    user['balance'] -= bet
    
    # Сохраняем ставку
    if 'bets' not in match:
        match['bets'] = []
    
    match['bets'].append({
        'user_id': user_id,
        'bet': bet,
        'outcome': outcome,
        'coef': coef
    })
    
    save_data()
    
    bot.send_message(message.chat.id, 
                    f"✅ Ставка принята!\n"
                    f"⚽ Матч: {match['team1']} vs {match['team2']}\n"
                    f"🎯 Исход: {outcome}\n"
                    f"📈 Коэффициент: x{coef}\n"
                    f"💰 Ставка: {bet} кредитов\n"
                    f"💎 Потенциальный выигрыш: {int(bet * coef)}")

# Мины
def start_mines_game(message, bet):
    user_id = str(message.from_user.id)
    user = get_user(user_id)
    
    if bet > user['balance']:
        bot.send_message(message.chat.id, f"❌ Недостаточно средств. Твой баланс: {user['balance']}.")
        return
    if bet > MAX_BET:
        bot.send_message(message.chat.id, f"❌ Максимальная ставка: {MAX_BET}")
        return
    
    user['balance'] -= bet
    user['game'] = {
        'type': 'mines',
        'bet': bet,
        'chat_id': message.chat.id,
        'stage': 'choosing_mines_count'
    }
    save_data()
    set_game_timer(user_id)
    
    markup = types.InlineKeyboardMarkup(row_width=5)
    markup.add(
        types.InlineKeyboardButton("1 💣", callback_data="mines_count_1"),
        types.InlineKeyboardButton("2 💣", callback_data="mines_count_2"),
        types.InlineKeyboardButton("3 💣", callback_data="mines_count_3"),
        types.InlineKeyboardButton("4 💣", callback_data="mines_count_4"),
        types.InlineKeyboardButton("5 💣", callback_data="mines_count_5")
    )
    
    bot.send_message(message.chat.id, 
                    f"💰 Ставка: {bet} кредитов\n"
                    f"💣 Выбери количество мин (1-5):", 
                    reply_markup=markup)

def show_mines_field(chat_id, game):
    opened = game.get('opened', [])
    mines = game.get('mines', [])
    mines_count = len(mines)
    
    markup = types.InlineKeyboardMarkup(row_width=5)
    buttons = []
    
    for i in range(1, 26):
        if i in opened:
            if i in mines:
                emoji = '💣'
            else:
                emoji = '✅'
        else:
            emoji = '📦'
        
        buttons.append(types.InlineKeyboardButton(emoji, callback_data=f"mines_cell_{i}"))
    
    # Расставляем кнопки в сетку 5x5
    for i in range(0, 25, 5):
        markup.add(*buttons[i:i+5])
    
    opened_count = len(opened)
    safe_count = 25 - mines_count
    
    if opened_count > 0:
        if opened_count in MINES_MULTIPLIERS[mines_count]:
            current_mult = MINES_MULTIPLIERS[mines_count][opened_count]
        else:
            # Если открыто больше чем в словаре, берем максимальный
            max_opened = max(MINES_MULTIPLIERS[mines_count].keys())
            current_mult = MINES_MULTIPLIERS[mines_count][max_opened]
    else:
        current_mult = 1.0
    
    current_win = int(game['bet'] * current_mult)
    
    markup.add(types.InlineKeyboardButton(f"💰 Забрать {current_win}💰", callback_data="mines_take"))
    
    bot.send_message(chat_id, 
                    f"💣 Мины!\n"
                    f"Мин: {mines_count}\n"
                    f"Открыто: {opened_count}/{safe_count}\n"
                    f"Текущий множитель: x{current_mult:.2f}\n"
                    f"Потенциальный выигрыш: {current_win}💰",
                    reply_markup=markup)

# Плинко
def start_plinko_game(message, bet):
    user_id = str(message.from_user.id)
    user = get_user(user_id)
    
    if bet > user['balance']:
        bot.send_message(message.chat.id, f"❌ Недостаточно средств. Твой баланс: {user['balance']}.")
        return
    if bet > MAX_BET:
        bot.send_message(message.chat.id, f"❌ Максимальная ставка: {MAX_BET}")
        return
    
    user['balance'] -= bet
    user['game'] = {
        'type': 'plinko',
        'bet': bet,
        'chat_id': message.chat.id,
        'stage': 'choosing_plinko_risk'
    }
    save_data()
    set_game_timer(user_id)
    
    markup = types.InlineKeyboardMarkup(row_width=3)
    markup.add(
        types.InlineKeyboardButton("🟢 Easy (25% проигрыша)", callback_data="plinko_easy"),
        types.InlineKeyboardButton("🟡 Medium (50% проигрыша)", callback_data="plinko_medium"),
        types.InlineKeyboardButton("🔴 Hard (80% проигрыша)", callback_data="plinko_hard")
    )
    
    bot.send_message(message.chat.id, 
                    f"💰 Ставка: {bet} кредитов\n"
                    f"📌 Выбери уровень риска:", 
                    reply_markup=markup)

def play_plinko(risk_level):
    multipliers = PLINKO_MULTIPLIERS[risk_level]
    
    # Определяем шансы на выигрыш
    if risk_level == 'easy':
        weights = [25, 25, 25, 15, 10]  # Первые 3 позиции = 75%
    elif risk_level == 'medium':
        weights = [20, 20, 20, 20, 20]  # Первые 2.5 позиции в среднем = 50%
    else:  # hard
        weights = [10, 15, 20, 25, 30]  # Первая позиция ~20%
    
    position = random.choices(range(5), weights=weights)[0]
    return multipliers[position]

# Кено
def start_keno_game(message, bet):
    user_id = str(message.from_user.id)
    user = get_user(user_id)
    
    if bet > user['balance']:
        bot.send_message(message.chat.id, f"❌ Недостаточно средств. Твой баланс: {user['balance']}.")
        return
    if bet > MAX_BET:
        bot.send_message(message.chat.id, f"❌ Максимальная ставка: {MAX_BET}")
        return
    
    user['balance'] -= bet
    user['game'] = {
        'type': 'keno',
        'bet': bet,
        'chat_id': message.chat.id,
        'stage': 'choosing_keno_numbers',
        'chosen_numbers': []
    }
    save_data()
    set_game_timer(user_id)
    
    show_keno_selection(message.chat.id, user['game'])

def show_keno_selection(chat_id, game):
    markup = types.InlineKeyboardMarkup(row_width=5)
    chosen = game.get('chosen_numbers', [])
    
    buttons = []
    for num in KENO_NUMBERS:
        if num in chosen:
            buttons.append(types.InlineKeyboardButton(f"✅{num}", callback_data=f"keno_unselect_{num}"))
        else:
            buttons.append(types.InlineKeyboardButton(str(num), callback_data=f"keno_select_{num}"))
    
    for i in range(0, 40, 5):
        markup.add(*buttons[i:i+5])
    
    markup.add(types.InlineKeyboardButton(f"🎯 Играть ({len(chosen)}/5 чисел)", callback_data="keno_play"))
    
    bot.send_message(chat_id, 
                    f"🎯 Кено!\n"
                    f"Выбери до 5 чисел (1-40):\n"
                    f"Выбрано: {len(chosen)}/5", 
                    reply_markup=markup)

def play_keno(chosen_numbers):
    drawn = random.sample(KENO_NUMBERS, 20)
    matches = len(set(chosen_numbers) & set(drawn))
    
    if matches in KENO_PAYOUTS:
        multiplier = KENO_PAYOUTS[matches]
    else:
        multiplier = 0
    
    return matches, drawn, multiplier

# ====================== БАНКОВСКАЯ СИСТЕМА ======================
def apply_bank_interest(user_id):
    user = get_user(user_id)
    bank = user.get('bank', {'balance': 0, 'last_interest': time.time(), 'history': []})
    now = time.time()
    
    if now - bank['last_interest'] >= BANK_INTEREST_INTERVAL and bank['balance'] > 0:
        bonuses = get_beaver_bonuses(user_id)
        bank_bonus = 1 + bonuses['bank_interest_bonus'] / 100
        
        interest = int(bank['balance'] * BANK_INTEREST_RATE * bank_bonus)
        if interest > 0:
            bank['balance'] += interest
            timestamp = time.strftime("%d.%m %H:%M")
            bank['history'].insert(0, f"💹 Проценты +{interest} (с бонусом {int((bank_bonus-1)*100)}%) — {timestamp}")
            bank['history'] = bank['history'][:10]
        bank['last_interest'] = now
        user['bank'] = bank
        save_data()

def show_bank_menu(chat_id, user_id):
    user = get_user(user_id)
    bank = user.get('bank', {'balance': 0})
    
    bonuses = get_beaver_bonuses(user_id)
    bank_bonus = bonuses['bank_interest_bonus']
    
    text = (f"🏦 **Банк**\n\n"
            f"💰 Основной баланс: {user['balance']} кредитов\n"
            f"🏦 На депозите: {bank['balance']} кредитов\n"
            f"📈 Процентная ставка: {BANK_INTEREST_RATE*100}% в 24ч")
    
    if bank_bonus > 0:
        text += f" (+{bank_bonus}% от бобров)\n"
    else:
        text += "\n"
    
    text += f"\nВыбери действие:"
    
    markup = types.InlineKeyboardMarkup(row_width=2)
    markup.add(
        types.InlineKeyboardButton("💰 Баланс", callback_data="bank_balance"),
        types.InlineKeyboardButton("📥 Положить", callback_data="bank_deposit"),
        types.InlineKeyboardButton("📤 Снять", callback_data="bank_withdraw"),
        types.InlineKeyboardButton("📜 История", callback_data="bank_history"),
        types.InlineKeyboardButton("🚪 Выход", callback_data="bank_exit")
    )
    bot.send_message(chat_id, text, reply_markup=markup, parse_mode='Markdown')

def add_bank_history(user_id, operation):
    user = get_user(user_id)
    bank = user.get('bank', {'balance': 0, 'history': []})
    timestamp = time.strftime("%d.%m %H:%M")
    bank['history'].insert(0, f"{operation} — {timestamp}")
    bank['history'] = bank['history'][:10]
    user['bank'] = bank
    save_data()

# ====================== МАРКЕТ БОБРОВ ======================
def show_market_menu(chat_id, user_id):
    user = get_user(user_id)
    
    text = "🦫 **Магазин коллекционных бобров**\n\n"
    text += "Каждый бобёр даёт уникальные бонусы:\n\n"
    
    for beaver_id, data in BEAVERS_DATA.items():
        available = data['total'] - data['sold']
        emoji = "✅" if available > 0 else "❌"
        text += f"{emoji} **{data['name']}**\n"
        text += f"└ Цена: {data['price']} кредитов\n"
        text += f"└ Редкость: {data['rarity']}\n"
        text += f"└ Бонус: {data['bonus']}\n"
        text += f"└ Осталось: {available} шт.\n\n"
    
    text += f"\n💰 Твой баланс: {user['balance']} кредитов\n"
    text += f"🦫 Твои бобры: {sum(user.get('beavers', {}).values())} шт.\n\n"
    text += "Выбери бобра для покупки:"
    
    markup = types.InlineKeyboardMarkup(row_width=2)
    for beaver_id, data in BEAVERS_DATA.items():
        available = data['total'] - data['sold']
        if available > 0:
            btn_text = f"{data['name']} - {data['price']}💰"
            markup.add(types.InlineKeyboardButton(btn_text, callback_data=f"market_buy_{beaver_id}"))
    
    markup.add(types.InlineKeyboardButton("📊 Моя коллекция", callback_data="market_collection"))
    markup.add(types.InlineKeyboardButton("🚪 Выход", callback_data="market_exit"))
    
    bot.send_message(chat_id, text, reply_markup=markup, parse_mode='Markdown')

def show_collection(chat_id, user_id):
    user = get_user(user_id)
    beavers = user.get('beavers', {})
    
    if not beavers:
        bot.send_message(chat_id, "🦫 У тебя пока нет бобров. Купи их в маркете!")
        return
    
    text = "📊 **Твоя коллекция бобров:**\n\n"
    
    for beaver_id, count in beavers.items():
        if count > 0 and beaver_id in BEAVERS_DATA:
            data = BEAVERS_DATA[beaver_id]
            text += f"🦫 **{data['name']}** — {count} шт.\n"
            text += f"└ Редкость: {data['rarity']}\n"
            text += f"└ Бонус: {data['bonus']}\n\n"
    
    bonuses = get_beaver_bonuses(user_id)
    text += "**Твои бонусы:**\n"
    if bonuses['referral_bonus'] > 0:
        text += f"└ Рефералы: +{bonuses['referral_bonus']}%\n"
    if bonuses['slots_bonus'] > 0:
        text += f"└ Слоты: +{bonuses['slots_bonus']}%\n"
    if bonuses['roulette_bonus'] > 0:
        text += f"└ Русская рулетка: +{bonuses['roulette_bonus']}%\n"
    if bonuses['bank_interest_bonus'] > 0:
        text += f"└ Банк: +{bonuses['bank_interest_bonus']}%\n"
    if bonuses['max_bet_bonus'] > 0:
        text += f"└ Макс. ставка: +{bonuses['max_bet_bonus']}%\n"
    if bonuses['crash_mult_bonus'] > 0:
        text += f"└ Краш: +{bonuses['crash_mult_bonus']}%\n"
    
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("◀️ Назад в маркет", callback_data="market_back"))
    
    bot.send_message(chat_id, text, reply_markup=markup, parse_mode='Markdown')

def buy_beaver(user_id, beaver_id):
    user = get_user(user_id)
    
    if beaver_id not in BEAVERS_DATA:
        return False, "❌ Такого бобра не существует."
    
    beaver = BEAVERS_DATA[beaver_id]
    available = beaver['total'] - beaver['sold']
    
    if available <= 0:
        return False, f"❌ {beaver['name']} закончились!"
    
    if user['balance'] < beaver['price']:
        return False, f"❌ Недостаточно средств. Нужно: {beaver['price']} кредитов."
    
    user['balance'] -= beaver['price']
    beaver['sold'] += 1
    
    if 'beavers' not in user:
        user['beavers'] = {}
    user['beavers'][beaver_id] = user['beavers'].get(beaver_id, 0) + 1
    
    save_data()
    
    return True, f"✅ Ты купил {beaver['name']} за {beaver['price']} кредитов!"

# ====================== ФУНКЦИИ ДЛЯ СТАРЫХ ИГР ======================
def get_card():
    values = list(range(2, 10)) + [10]*4 + [11]
    return random.choice(values)

def calc_hand(hand):
    return sum(hand)

def hand_to_str(hand):
    cards = []
    for card in hand:
        if card == 11:
            cards.append('Т')
        elif card == 10:
            cards.append('10')
        else:
            cards.append(str(card))
    return ' + '.join(cards)

def get_beaver_bonuses(user_id):
    user = get_user(user_id)
    beavers = user.get('beavers', {})
    bonuses = {
        'referral_bonus': 0,
        'slots_bonus': 0,
        'roulette_bonus': 0,
        'bank_interest_bonus': 0,
        'max_bet_bonus': 0,
        'crash_mult_bonus': 0
    }
    for beaver_id, count in beavers.items():
        if count > 0 and beaver_id in BEAVERS_DATA:
            if beaver_id == 'las':
                bonuses['referral_bonus'] += 5 * count
            elif beaver_id == 'tuntun':
                bonuses['slots_bonus'] += 10 * count
            elif beaver_id == 'lotlot':
                bonuses['roulette_bonus'] += 15 * count
            elif beaver_id == 'kredi':
                bonuses['bank_interest_bonus'] += 20 * count
            elif beaver_id == 'vanddos':
                bonuses['max_bet_bonus'] += 25 * count
                bonuses['crash_mult_bonus'] += 30 * count
    return bonuses

def show_ref_info(user_id, chat_id):
    bot_info = bot.get_me()
    ref_link = f"https://t.me/{bot_info.username}?start={user_id}"
    
    bonuses = get_beaver_bonuses(user_id)
    referral_bonus = bonuses['referral_bonus']
    
    text = f"👥 Твоя реферальная ссылка:\n{ref_link}\n\n"
    text += f"📊 Приглашено друзей: {users[user_id]['referrals']}\n"
    text += f"🎁 За каждого друга ты получаешь 3000 кредитов"
    
    if referral_bonus > 0:
        text += f" + {referral_bonus}% бонус от бобров"
    
    bot.send_message(chat_id, text)

def show_top(chat_id):
    sorted_users = sorted(
        [(str(k), v) for k, v in users.items()], 
        key=lambda x: x[1]['balance'], 
        reverse=True
    )[:10]
    if not sorted_users:
        bot.send_message(chat_id, "Пока нет пользователей в топе.")
        return
    text = "🏆 ТОП 10 ПО БАЛАНСУ:\n\n"
    for i, (uid, data) in enumerate(sorted_users, 1):
        try:
            user = bot.get_chat(int(uid))
            name = user.first_name
            if user.username:
                name = f"@{user.username}"
                update_username_cache(int(uid), user.username)
        except:
            name = f"ID {uid}"
        beavers_count = sum(data.get('beavers', {}).values())
        text += f"{i}. 👤 {name} — 💰 {data['balance']} кредитов (🦫 {beavers_count})\n"
    bot.send_message(chat_id, text)

def start_game_by_command(user_id, chat_id, game_type, bet, **kwargs):
    user = get_user(user_id)
    bonuses = get_beaver_bonuses(user_id)
    effective_max_bet = MAX_BET * (1 + bonuses['max_bet_bonus'] / 100)
    
    if bet <= 0:
        bot.send_message(chat_id, "❌ Ставка должна быть положительной.")
        return False
    if bet > user['balance']:
        bot.send_message(chat_id, f"❌ Недостаточно средств. Твой баланс: {user['balance']}.")
        return False
    if bet > effective_max_bet:
        bot.send_message(chat_id, f"❌ Максимальная ставка с твоими бобрами: {int(effective_max_bet)}")
        return False

    user['balance'] -= bet
    user['game'] = {
        'type': game_type,
        'bet': bet,
        'chat_id': chat_id,
        'stage': 'playing'
    }
    save_data()
    set_game_timer(user_id)

    if game_type == 'tower':
        mines = kwargs.get('mines')
        if mines is None:
            mines = 1
        cells = list(range(1, 6))
        random.shuffle(cells)
        mine_positions = set(cells[:mines])
        safe_positions = set(cells[mines:])
        user['game']['mines'] = list(mine_positions)
        user['game']['safe'] = list(safe_positions)
        user['game']['opened'] = []
        user['game']['steps'] = 0
        user['game']['stage'] = 'playing_tower'
        save_data()
        show_tower_field(chat_id, user['game'])
        return True
    
    elif game_type == 'color':
        color = kwargs.get('color')
        result = random.choice(['black', 'white'])
        if color == result:
            win = bet * 2
            user['balance'] += win
            result_text = f"🎉 Выпало {'⚫️ чёрное' if result == 'black' else '⚪️ белое'}! Ты угадал!\n💰 Ты выиграл {win} кредитов!"
        else:
            result_text = f"❌ Выпало {'⚫️ чёрное' if result == 'black' else '⚪️ белое'}. Ты проиграл {bet} кредитов."
        bot.send_message(chat_id, f"{result_text}\n💰 Новый баланс: {user['balance']}")
        clear_game(user_id)
        return True
    
    elif game_type == 'ball':
        if random.random() < 0.5:
            win = int(bet * 2.2)
            user['balance'] += win
            result_text = f"🏀 Мяч попал! Ты выиграл {win} кредитов (x2.2)!"
        else:
            result_text = f"❌ Мяч не попал. Ты проиграл {bet} кредитов."
        bot.send_message(chat_id, f"{result_text}\n💰 Новый баланс: {user['balance']}")
        clear_game(user_id)
        return True
    
    elif game_type == 'random_x':
        mult = kwargs.get('mult', 2)
        chances = {2:50, 3:30, 5:20}
        chance = chances.get(mult, 50)
        if random.randint(1, 100) <= chance:
            win = bet * mult
            user['balance'] += win
            result_text = f"🎉 Удача! x{mult} сработало!\n💰 Ты выиграл {win} кредитов!"
        else:
            result_text = f"❌ Не повезло. Ты проиграл {bet} кредитов."
        bot.send_message(chat_id, f"{result_text}\n💰 Новый баланс: {user['balance']}")
        clear_game(user_id)
        return True
    
    elif game_type == 'russian_roulette':
        survival_chance = 5/6
        if random.random() < survival_chance:
            win = int(bet * 2.135)
            user['balance'] += win
            result_text = f"😌 Щелчок... Ты выжил!\n💰 Ты выиграл {win} кредитов (x2.135)!"
        else:
            result_text = f"💥 Бах! Тебе не повезло...\nТы проиграл {bet} кредитов."
        bot.send_message(chat_id, f"{result_text}\n💰 Новый баланс: {user['balance']}")
        clear_game(user_id)
        return True
    
    elif game_type == 'blackjack':
        player_hand = [get_card(), get_card()]
        dealer_hand = [get_card(), get_card()]
        user['game']['player_hand'] = player_hand
        user['game']['dealer_hand'] = dealer_hand
        user['game']['stage'] = 'playing_21'
        save_data()
        
        player_sum = calc_hand(player_hand)
        dealer_visible = dealer_hand[0]
        markup = types.InlineKeyboardMarkup(row_width=2)
        markup.add(
            types.InlineKeyboardButton("🎴 Ещё", callback_data="21_hit"),
            types.InlineKeyboardButton("🛑 Хватит", callback_data="21_stand")
        )
        msg = (f"🃏 **Очко (21)**\n\n"
               f"💰 Ставка: {bet} кредитов\n"
               f"👤 Твои карты: {hand_to_str(player_hand)} = **{player_sum}**\n"
               f"🤵 Карта дилера: {dealer_visible}\n\n"
               f"Выбери действие:")
        bot.send_message(chat_id, msg, reply_markup=markup, parse_mode='Markdown')
        return True
    
    elif game_type == 'crash':
        crash_point = min(10000, int(1 / random.random()))
        if crash_point < 1:
            crash_point = 1
        user['game']['crash_point'] = crash_point
        user['game']['current_mult'] = 1.0
        markup = types.InlineKeyboardMarkup()
        markup.add(types.InlineKeyboardButton("🚀 Забрать", callback_data="crash_take"))
        msg = bot.send_message(chat_id,
            f"🚀 Краш игра!\n\n💰 Ставка: {bet}\n📈 Текущий множитель: 1.00x\n\nЗабери выигрыш до взрыва!",
            reply_markup=markup)
        user['game']['message_id'] = msg.message_id
        user['game']['stage'] = 'playing_crash'
        save_data()
        timer = Timer(0.3, update_crash, [user_id])
        timer.daemon = True
        crash_update_timers[user_id] = timer
        timer.start()
        return True
    
    elif game_type == 'slots':
        result_text, win = slots_spin(user_id, game_type, bet)
        bot.send_message(chat_id, result_text)
        clear_game(user_id)
        return True
    
    elif game_type == 'dice':
        dice_type = kwargs.get('dice_type')
        dice_choice = kwargs.get('dice_choice')
        total = random.randint(2, 12)
        win = 0
        
        if dice_type == 'number':
            if total == dice_choice:
                win = bet * 6
                result_text = f"🎲 Выпало {total}! Ты угадал число! x6"
            else:
                result_text = f"🎲 Выпало {total}. Ты не угадал."
        elif dice_type == 'even_odd':
            if dice_choice == 'even' and total % 2 == 0:
                win = bet * 2
                result_text = f"🎲 Выпало {total} (чётное)! Ты выиграл! x2"
            elif dice_choice == 'odd' and total % 2 == 1:
                win = bet * 2
                result_text = f"🎲 Выпало {total} (нечётное)! Ты выиграл! x2"
            else:
                result_text = f"🎲 Выпало {total}. Ты проиграл."
        elif dice_type == 'range':
            if dice_choice == 'over7' and total > 7:
                win = bet * 2
                result_text = f"🎲 Выпало {total} (больше 7)! Ты выиграл! x2"
            elif dice_choice == 'under7' and total < 7:
                win = bet * 2
                result_text = f"🎲 Выпало {total} (меньше 7)! Ты выиграл! x2"
            else:
                result_text = f"🎲 Выпало {total}. Ты проиграл."
        
        if win > 0:
            user['balance'] += win
        
        bot.send_message(chat_id, f"{result_text}\n💰 Новый баланс: {user['balance']}")
        clear_game(user_id)
        return True
    
    elif game_type == 'roulette':
        user['game']['stage'] = 'choosing_roulette_bet'
        save_data()
        markup = get_roulette_bet_keyboard()
        bot.send_message(chat_id, 
                        f"🎰 **Рулетка**\n\n"
                        f"💰 Ставка: {bet} кредитов\n"
                        f"🎯 Выбери тип ставки:",
                        reply_markup=markup,
                        parse_mode='Markdown')
        return True

def show_tower_field(chat_id, game):
    markup = types.InlineKeyboardMarkup(row_width=5)
    buttons = []
    for cell in range(1, 6):
        if cell not in game['opened']:
            buttons.append(types.InlineKeyboardButton(f"📦 {cell}", callback_data=f"tower_cell_{cell}"))
    if buttons:
        markup.add(*buttons)
    bot.send_message(chat_id, "📦 Выбери ячейку, чтобы открыть (всего 5 ячеек):", reply_markup=markup)

def update_crash(user_id):
    user_id = str(user_id)
    user = users.get(user_id)
    if not user or user.get('game') is None or user['game'].get('type') != 'crash':
        if user_id in crash_update_timers:
            del crash_update_timers[user_id]
        return
    
    game = user['game']
    chat_id = game.get('chat_id', int(user_id))
    current = game['current_mult']
    crash_point = game['crash_point']
    message_id = game['message_id']
    bet = game['bet']
    
    bonuses = get_beaver_bonuses(user_id)
    crash_bonus = bonuses['crash_mult_bonus'] / 100

    if current >= crash_point:
        try:
            bot.edit_message_text(
                f"💥 Ракета взорвалась на множителе {current:.2f}x! Ты проиграл {bet} кредитов.\n💰 Баланс: {user['balance']}",
                chat_id,
                message_id
            )
        except:
            pass
        if user_id in crash_update_timers:
            crash_update_timers[user_id].cancel()
            del crash_update_timers[user_id]
        if user_id in game_timers:
            game_timers[user_id].cancel()
            del game_timers[user_id]
        user['game'] = None
        save_data()
        return

    new_mult = current * 1.02
    new_mult = round(new_mult, 2)
    game['current_mult'] = new_mult
    save_data()

    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("🚀 Забрать", callback_data="crash_take"))
    try:
        bot.edit_message_text(
            f"🚀 Краш игра!\n\n💰 Ставка: {bet}\n📈 Текущий множитель: {new_mult:.2f}x\n"
            f"✨ Бонус бобров: +{int(crash_bonus*100)}% к финальному выигрышу\n\n"
            f"Забери выигрыш до взрыва!",
            chat_id,
            message_id,
            reply_markup=markup
        )
    except:
        if user_id in crash_update_timers:
            crash_update_timers[user_id].cancel()
            del crash_update_timers[user_id]
        if user_id in game_timers:
            game_timers[user_id].cancel()
            del game_timers[user_id]
        user['balance'] += bet
        user['game'] = None
        save_data()
        return

    set_game_timer(user_id)
    timer = Timer(0.3, update_crash, [user_id])
    timer.daemon = True
    crash_update_timers[user_id] = timer
    timer.start()

def slots_spin(user_id, game_type, bet):
    user = get_user(user_id)
    bonuses = get_beaver_bonuses(user_id)
    slots_bonus = bonuses['slots_bonus'] / 100
    symbols = [random.choice(SLOTS_SYMBOLS) for _ in range(3)]
    combo = tuple(symbols)
    
    if combo in SLOTS_PAYOUTS:
        mult = SLOTS_PAYOUTS[combo]
        win = int(bet * mult * (1 + slots_bonus))
        user['balance'] += win
        result_text = f"🎰 {symbols[0]} | {symbols[1]} | {symbols[2]} 🎰\n\n"
        result_text += f"🎉 Выигрышная комбинация! x{mult}\n"
        result_text += f"✨ Бонус бобров: +{int(slots_bonus*100)}%\n"
        result_text += f"💰 Выигрыш: {win} кредитов."
    elif symbols[0] == symbols[1] or symbols[1] == symbols[2] or symbols[0] == symbols[2]:
        win = bet
        user['balance'] += win
        result_text = f"🎰 {symbols[0]} | {symbols[1]} | {symbols[2]} 🎰\n\n"
        result_text += f"🤝 Два одинаковых! Ставка возвращена.\n💰 Возврат: {bet} кредитов."
    else:
        win = 0
        result_text = f"🎰 {symbols[0]} | {symbols[1]} | {symbols[2]} 🎰\n\n"
        result_text += f"❌ Неудачная комбинация. Ты проиграл {bet} кредитов."
    
    save_data()
    return result_text, win

def get_color_emoji(color):
    if color == 'red':
        return '🔴'
    elif color == 'black':
        return '⚫️'
    else:
        return '🟢'

def get_roulette_bet_keyboard():
    markup = types.InlineKeyboardMarkup(row_width=2)
    markup.add(
        types.InlineKeyboardButton("🔢 Число (x36)", callback_data="roulette_type_straight"),
        types.InlineKeyboardButton("🔴 Красное (x2)", callback_data="roulette_type_red"),
        types.InlineKeyboardButton("⚫️ Чёрное (x2)", callback_data="roulette_type_black"),
        types.InlineKeyboardButton("🟢 0 (x36)", callback_data="roulette_type_zero"),
        types.InlineKeyboardButton("🔲 Чётное (x2)", callback_data="roulette_type_even"),
        types.InlineKeyboardButton("🔳 Нечётное (x2)", callback_data="roulette_type_odd"),
        types.InlineKeyboardButton("1-18 (x2)", callback_data="roulette_type_1-18"),
        types.InlineKeyboardButton("19-36 (x2)", callback_data="roulette_type_19-36"),
        types.InlineKeyboardButton("1-12 (x3)", callback_data="roulette_type_1st"),
        types.InlineKeyboardButton("13-24 (x3)", callback_data="roulette_type_2nd"),
        types.InlineKeyboardButton("25-36 (x3)", callback_data="roulette_type_3rd")
    )
    return markup

def roulette_spin():
    number = random.choice(ROULETTE_NUMBERS)
    color = 'green' if number == 0 else ('red' if number in RED_NUMBERS else 'black')
    return number, color

def roulette_result(bet, bet_type, bet_value, number, color):
    win = 0
    multiplier = 0
    
    if bet_type == 'straight':
        if number == bet_value:
            multiplier = ROULETTE_MULTIPLIERS['straight']
            win = bet * multiplier
    elif bet_type == 'color':
        if color == bet_value:
            multiplier = ROULETTE_MULTIPLIERS['color']
            win = bet * multiplier
    elif bet_type == 'even_odd':
        if number != 0:
            if bet_value == 'even' and number % 2 == 0:
                multiplier = ROULETTE_MULTIPLIERS['even']
                win = bet * multiplier
            elif bet_value == 'odd' and number % 2 == 1:
                multiplier = ROULETTE_MULTIPLIERS['odd']
                win = bet * multiplier
    elif bet_type == 'range':
        if number != 0:
            if bet_value == '1-18' and 1 <= number <= 18:
                multiplier = ROULETTE_MULTIPLIERS['1-18']
                win = bet * multiplier
            elif bet_value == '19-36' and 19 <= number <= 36:
                multiplier = ROULETTE_MULTIPLIERS['19-36']
                win = bet * multiplier
    elif bet_type == 'dozen':
        if number != 0:
            if bet_value == '1st' and 1 <= number <= 12:
                multiplier = ROULETTE_MULTIPLIERS['dozen']
                win = bet * multiplier
            elif bet_value == '2nd' and 13 <= number <= 24:
                multiplier = ROULETTE_MULTIPLIERS['dozen']
                win = bet * multiplier
            elif bet_value == '3rd' and 25 <= number <= 36:
                multiplier = ROULETTE_MULTIPLIERS['dozen']
                win = bet * multiplier
    
    return win, multiplier

def process_bet_input(message, user_id, bet):
    """Обработка ввода ставки"""
    user = get_user(user_id)
    game_type = user['game']['type']
    
    if game_type in ['tower', 'color', 'ball', 'random_x', 'russian_roulette', 'blackjack', 'crash', 'slots', 'dice', 'roulette']:
        start_game_by_command(user_id, message.chat.id, game_type, bet)
    elif game_type == 'mines':
        start_mines_game(message, bet)
    elif game_type == 'plinko':
        start_plinko_game(message, bet)
    elif game_type == 'keno':
        start_keno_game(message, bet)
    elif game_type == 'darts':
        start_darts_game(message, bet)
    elif game_type == 'jackpot':
        start_jackpot_game(message, bet)
    elif game_type == 'poker_dice':
        start_poker_dice_game(message, bet)

def format_time(seconds):
    if seconds < 60:
        return f"{int(seconds)} сек"
    elif seconds < 3600:
        return f"{int(seconds/60)} мин"
    elif seconds < 86400:
        return f"{int(seconds/3600)} ч"
    else:
        return f"{int(seconds/86400)} д"

def get_help_text():
    return (
        "🕹 **Доступные игры:**\n\n"
        "🏰 **Башня:** 5 ячеек, выбираешь количество мин (1-3) и открываешь ячейки. "
        "За каждую безопасную ячейку множитель растёт. Можно остановиться и забрать выигрыш.\n\n"
        "💣 **Мины:** поле 5x5, выбираешь количество мин (1-5) и открываешь клетки. "
        "Чем больше мин и чем больше клеток открыто, тем выше множитель. Как в @gminesbot!\n\n"
        "📌 **Плинко:** шарик падает по доске с препятствиями. "
        "Выбери уровень риска:\n"
        "   • Easy - 75% выигрыша / 25% проигрыша\n"
        "   • Medium - 50% выигрыша / 50% проигрыша\n"
        "   • Hard - 20% выигрыша / 80% проигрыша\n\n"
        "🎯 **Кено:** выбери до 5 чисел, выпадает 20 случайных. "
        "Угаданные числа дают множитель до x200!\n\n"
        "🎯 **Дартс:** бросай дротики в мишень. Разные уровни сложности дают разные множители.\n\n"
        "🎰 **Джекпот:** общий накопительный приз. 1% от каждой ставки идёт в джекпот.\n\n"
        "🎴 **Покер на костях:** комбинации как в покере, но на кубиках.\n\n"
        "⚽ **Тотализатор:** ставки на реальные матчи (добавляются администратором).\n\n"
        "⚫️⚪️ **Фишки:** угадай цвет. Шанс 50%, коэффициент x2.\n\n"
        "🏀 **Мячик:** кинь мяч. Попадание — x2.2, промах — проигрыш.\n\n"
        "🎲 **X2/X3/X5:** выбери множитель и испытай удачу!\n"
        "   • x2 — шанс 50%\n"
        "   • x3 — шанс 30%\n"
        "   • x5 — шанс 20%\n\n"
        "🔫 **Русская рулетка:** рискни! Шанс выжить 5/6, множитель x2.135\n\n"
        "🃏 **Очко (21):** игра против бота. Кто ближе к 21, не перебирая. Выигрыш x1.87.\n\n"
        "🚀 **Краш:** ракета взлетает, множитель растёт. Успей забрать выигрыш до взрыва! Макс. x10000.\n"
        "   • Поддержка ставок: 100к = 100 000, 5кк = 5 000 000\n\n"
        "🎰 **Слоты:** классический однорукий бандит. Комбинации дают множители до x10.\n\n"
        "🎲 **Кости:** выбери тип ставки (число, чёт/нечет, больше/меньше 7) и испытай удачу.\n\n"
        "🎰 **РУЛЕТКА:** европейская рулетка. Ставки на числа, цвета, дюжины и т.д. Коэффициенты до x36!\n\n"
        "💼 **Бизнес:** покупай и улучшай бизнесы для пассивного дохода.\n\n"
        "👥 **Клан:** создай или вступи в клан для получения бонусов.\n\n"
        "⚔️ **Дуэли:** бросай вызов друзьям и сражайся за ставки.\n\n"
        "🎫 **Лотерея:** покупай билеты, каждый час розыгрыш.\n\n"
        "📈 **Биржа:** покупай и продавай акции виртуальных компаний.\n\n"
        "💰 **Баланс** — проверить счёт\n"
        "👥 **Рефералы** — получить ссылку для приглашения друзей\n"
        "🏆 **Топ** — лучшие игроки\n"
        "🏦 **Банк** — управление депозитом и проценты\n"
        "🦫 **Маркет** — магазин коллекционных бобров с бонусами\n"
        "🏆 **Достижения** — список достижений\n"
        "📱 **Профиль** — твоя статистика\n"
        "💎 **Бонус** — ежедневный бонус\n"
        "🎁 **Подарки** — отправляй подарки друзьям\n\n"
        "💸 **Перевод валюты:** /give @username сумма\n"
        "🚫 **Отмена игры:** /cancel\n"
        "🎟 **Активировать промокод:** /promo код\n\n"
        "⚡️ **Быстрые команды:**\n"
        "• башня 1000 — начать игру в башню\n"
        "• мины 1000 — начать игру в мины\n"
        "• б — проверить баланс\n"
        "• краш 100к — краш со ставкой 100 000\n"
        "• краш 5кк — краш со ставкой 5 000 000\n\n"
        f"👑 Владелец: {OWNER_USERNAME}\n📢 Канал: {CHANNEL_USERNAME}"
    )

# ====================== ОБРАБОТКА КОМАНД ======================
@bot.message_handler(commands=['start'])
def start_command(message):
    user_id = str(message.from_user.id)
    
    if is_banned(user_id):
        bot.send_message(message.chat.id, "⛔ Вы забанены и не можете использовать бота.")
        return
    
    args = message.text.split()
    
    if message.from_user.username:
        update_username_cache(message.from_user.id, message.from_user.username)
    
    if len(args) > 1 and args[1].isdigit():
        referrer_id = args[1]
        if referrer_id != user_id:
            user = get_user(user_id)
            if user['referrer'] is None:
                user['referrer'] = referrer_id
                if referrer_id in users:
                    # Партнёрская программа - бонус зависит от уровня
                    referrer = get_user(referrer_id)
                    referral_count = referrer.get('referrals', 0)
                    
                    level = 1
                    for lvl, data in referral_levels.items():
                        if referral_count >= data['needed']:
                            level = lvl
                    
                    bonus_percent = referral_levels[level]['bonus']
                    referral_bonus = 3000 * (1 + bonus_percent)
                    referral_bonus = int(referral_bonus)
                    
                    users[referrer_id]['balance'] += referral_bonus
                    users[referrer_id]['referrals'] += 1
                    
                    try:
                        bot.send_message(int(referrer_id), 
                                       f"🎉 По твоей реферальной ссылке зарегистрировался новый пользователь!\n"
                                       f"👥 Твой уровень: {level}\n"
                                       f"💰 Бонус: +{referral_bonus} кредитов (+{int(bonus_percent*100)}% за уровень)! 🎁")
                    except:
                        pass
                save_data()
    
    get_user(user_id)
    beavers_count = sum(users[user_id].get('beavers', {}).values())
    
    # Проверяем день рождения
    birthday_msg = check_birthday(user_id)
    if birthday_msg[0]:
        bot.send_message(message.chat.id, birthday_msg[1])
    
    bot.send_message(
        message.chat.id,
        f"👋 Добро пожаловать в игрового бота!\n\n"
        f"👑 Владелец: {OWNER_USERNAME}\n"
        f"📢 Канал: {CHANNEL_USERNAME}\n\n"
        f"💰 Твой текущий баланс: {users[user_id]['balance']} кредитов.\n"
        f"🦫 Коллекция бобров: {beavers_count} шт.\n"
        f"🎮 Выбери игру в меню ниже.",
        reply_markup=main_menu_keyboard()
    )

@bot.message_handler(commands=['profile'])
def profile_command(message):
    user_id = str(message.from_user.id)
    if is_banned(user_id):
        bot.send_message(message.chat.id, "⛔ Вы забанены.")
        return
    show_profile(message.chat.id, user_id)

@bot.message_handler(commands=['daily'])
def daily_command(message):
    user_id = str(message.from_user.id)
    if is_banned(user_id):
        bot.send_message(message.chat.id, "⛔ Вы забанены.")
        return
    
    success, msg = claim_daily_bonus(user_id)
    bot.send_message(message.chat.id, msg)

@bot.message_handler(commands=['achievements'])
def achievements_command(message):
    user_id = str(message.from_user.id)
    if is_banned(user_id):
        bot.send_message(message.chat.id, "⛔ Вы забанены.")
        return
    
    text = "🏆 **Достижения**\n\n"
    
    for ach_id, ach in achievements.items():
        unlocked = user_id in user_achievements and ach_id in user_achievements[user_id]
        status = "✅" if unlocked else "❌"
        text += f"{status} **{ach['name']}**\n"
        text += f"└ {ach['desc']}\n"
        text += f"└ Награда: {ach['reward']}💰\n\n"
    
    bot.send_message(message.chat.id, text, parse_mode='Markdown')

@bot.message_handler(commands=['lottery'])
def lottery_command(message):
    user_id = str(message.from_user.id)
    if is_banned(user_id):
        bot.send_message(message.chat.id, "⛔ Вы забанены.")
        return
    
    args = message.text.split()
    
    if len(args) == 1:
        text = f"🎫 **Лотерея**\n\n"
        text += f"💰 Цена билета: {lottery['price']} кредитов\n"
        text += f"🎟 Билетов продано: {len(lottery['tickets'])}\n"
        text += f"⏰ Следующий розыгрыш: {format_time(lottery['next_draw'] - time.time())}\n\n"
        
        if lottery['history']:
            last = lottery['history'][-1]
            text += f"Последний победитель:\n"
            text += f"💰 Приз: {last['prize']} кредитов\n"
        
        text += f"\nКупить билеты: /lottery buy [количество]"
        
        bot.send_message(message.chat.id, text, parse_mode='Markdown')
    
    elif args[1] == 'buy' and len(args) >= 3:
        try:
            count = int(args[2])
            success, msg = buy_lottery_ticket(user_id, count)
            bot.send_message(message.chat.id, msg)
        except:
            bot.send_message(message.chat.id, "❌ Неверное количество")

@bot.message_handler(commands=['stock'])
def stock_command(message):
    user_id = str(message.from_user.id)
    if is_banned(user_id):
        bot.send_message(message.chat.id, "⛔ Вы забанены.")
        return
    
    args = message.text.split()
    
    if len(args) == 1:
        text = "📈 **Биржа акций**\n\n"
        
        for stock_id, stock in STOCKS.items():
            text += f"{stock['name']}\n"
            text += f"└ Цена: {stock['price']}💰\n"
            text += f"└ Волатильность: {stock['volatility']*100}%\n\n"
        
        if user_id in user_stocks:
            text += "**Твой портфель:**\n"
            for stock_id, amount in user_stocks[user_id].items():
                if amount > 0:
                    text += f"{STOCKS[stock_id]['name']}: {amount} шт.\n"
        
        text += f"\nКоманды:\n"
        text += f"/stock buy [ID] [количество] - купить\n"
        text += f"/stock sell [ID] [количество] - продать"
        
        bot.send_message(message.chat.id, text, parse_mode='Markdown')
    
    elif args[1] == 'buy' and len(args) == 4:
        success, msg = buy_stock(user_id, args[2], int(args[3]))
        bot.send_message(message.chat.id, msg)
    
    elif args[1] == 'sell' and len(args) == 4:
        success, msg = sell_stock(user_id, args[2], int(args[3]))
        bot.send_message(message.chat.id, msg)

@bot.message_handler(commands=['duel'])
def duel_command(message):
    user_id = str(message.from_user.id)
    if is_banned(user_id):
        bot.send_message(message.chat.id, "⛔ Вы забанены.")
        return
    
    args = message.text.split()
    
    if len(args) < 4:
        bot.send_message(message.chat.id, "❌ Использование: /duel @username ставка игра")
        return
    
    target = args[1]
    try:
        bet = parse_bet(args[2])
        game = args[3]
        
        success, msg = create_duel(user_id, target, bet, game)
        bot.send_message(message.chat.id, msg)
    except:
        bot.send_message(message.chat.id, "❌ Неверный формат")

@bot.message_handler(commands=['duel_accept'])
def duel_accept_command(message):
    user_id = str(message.from_user.id)
    if is_banned(user_id):
        bot.send_message(message.chat.id, "⛔ Вы забанены.")
        return
    
    args = message.text.split()
    
    if len(args) != 2:
        bot.send_message(message.chat.id, "❌ Использование: /duel_accept ID")
        return
    
    success, msg = accept_duel(user_id, args[1])
    bot.send_message(message.chat.id, msg)

@bot.message_handler(commands=['2fa'])
def twofa_command(message):
    user_id = str(message.from_user.id)
    if is_banned(user_id):
        bot.send_message(message.chat.id, "⛔ Вы забанены.")
        return
    
    args = message.text.split()
    
    if len(args) == 1:
        success, msg = enable_2fa(user_id)
        bot.send_message(message.chat.id, msg)
    
    elif args[1] == 'confirm' and len(args) == 3:
        success, msg = confirm_2fa(user_id, args[2])
        bot.send_message(message.chat.id, msg)

@bot.message_handler(commands=['gift'])
def gift_command(message):
    user_id = str(message.from_user.id)
    if is_banned(user_id):
        bot.send_message(message.chat.id, "⛔ Вы забанены.")
        return
    
    args = message.text.split()
    
    if len(args) < 4:
        bot.send_message(message.chat.id, 
                        "❌ Использование:\n"
                        "/gift credits @username сумма [сообщение]\n"
                        "/gift beaver @username beaver_id [сообщение]")
        return
    
    gift_type = args[1]
    target = args[2]
    
    if gift_type == 'credits':
        amount = parse_bet(args[3])
        msg = ' '.join(args[4:]) if len(args) > 4 else ""
        success, result = send_gift(user_id, target, 'credits', amount, msg)
        bot.send_message(message.chat.id, result)
    
    elif gift_type == 'beaver':
        beaver_id = args[3]
        msg = ' '.join(args[4:]) if len(args) > 4 else ""
        success, result = send_gift(user_id, target, 'beaver', beaver_id, msg)
        bot.send_message(message.chat.id, result)

@bot.message_handler(commands=['settings'])
def settings_command(message):
    user_id = str(message.from_user.id)
    if is_banned(user_id):
        bot.send_message(message.chat.id, "⛔ Вы забанены.")
        return
    
    args = message.text.split()
    
    if len(args) == 1:
        text = "🎨 **Настройки**\n\n"
        text += f"Уведомления: {'✅' if get_user_setting(user_id, 'notifications', True) else '❌'}\n"
        text += f"Быстрая ставка: {get_user_setting(user_id, 'quick_bet', 0)} кредитов\n"
        text += f"Любимая игра: {get_user_setting(user_id, 'favorite_game', 'Не выбрана')}\n\n"
        text += "Команды:\n"
        text += "/settings notifications - переключить уведомления\n"
        text += "/settings quickbet [сумма] - установить быструю ставку\n"
        text += "/settings favorite [игра] - выбрать любимую игру"
        
        bot.send_message(message.chat.id, text, parse_mode='Markdown')
    
    elif args[1] == 'notifications':
        current = get_user_setting(user_id, 'notifications', True)
        set_user_setting(user_id, 'notifications', not current)
        bot.send_message(message.chat.id, f"✅ Уведомления: {'включены' if not current else 'выключены'}")
    
    elif args[1] == 'quickbet' and len(args) == 3:
        amount = parse_bet(args[2])
        if amount and amount > 0:
            set_user_setting(user_id, 'quick_bet', amount)
            bot.send_message(message.chat.id, f"✅ Быстрая ставка установлена: {amount} кредитов")
        else:
            bot.send_message(message.chat.id, "❌ Неверная сумма")

@bot.message_handler(commands=['help'])
def help_command(message):
    user_id = str(message.from_user.id)
    if is_banned(user_id):
        bot.send_message(message.chat.id, "⛔ Вы забанены.")
        return
    bot.send_message(message.chat.id, get_help_text(), parse_mode='Markdown')

@bot.message_handler(commands=['cancel'])
def cancel_game(message):
    user_id = str(message.from_user.id)
    if is_banned(user_id):
        bot.send_message(message.chat.id, "⛔ Вы забанены.")
        return
    user = get_user(user_id)
    if user_id in crash_update_timers:
        crash_update_timers[user_id].cancel()
        del crash_update_timers[user_id]
    if user_id in game_timers:
        game_timers[user_id].cancel()
        del game_timers[user_id]
    if user['game'] is not None:
        if user['game'].get('stage') == 'waiting_bet' and 'bet' in user['game']:
            user['balance'] += user['game']['bet']
        user['game'] = None
        save_data()
        bot.send_message(message.chat.id, 
                        "🛑 Текущая игра отменена. Ставка возвращена (если была).", 
                        reply_markup=main_menu_keyboard())
    else:
        bot.send_message(message.chat.id, "У тебя нет активной игры.")

@bot.message_handler(commands=['give'])
def give_command(message):
    user_id = str(message.from_user.id)
    if is_banned(user_id):
        bot.send_message(message.chat.id, "⛔ Вы забанены.")
        return
    try:
        parts = message.text.split()
        if len(parts) != 3:
            bot.send_message(message.chat.id, "❌ Использование: /give @username сумма")
            return
        target_username = parts[1].replace('@', '').lower()
        amount = parse_bet(parts[2])
        if amount is None or amount <= 0:
            bot.send_message(message.chat.id, "❌ Сумма должна быть положительной (можно использовать к и кк).")
            return
        bonuses = get_beaver_bonuses(user_id)
        effective_max_bet = MAX_BET * (1 + bonuses['max_bet_bonus'] / 100)
        if amount > effective_max_bet:
            bot.send_message(message.chat.id, f"❌ Максимальная сумма перевода с твоими бобрами: {int(effective_max_bet)}")
            return
        target_user = username_cache.get(target_username)
        if not target_user:
            bot.send_message(message.chat.id, "❌ Пользователь не найден или не начинал диалог с ботом.")
            return
        if target_user == user_id:
            bot.send_message(message.chat.id, "❌ Нельзя перевести средства самому себе.")
            return
        user = get_user(user_id)
        if user['balance'] < amount:
            bot.send_message(message.chat.id, f"❌ Недостаточно средств. Твой баланс: {user['balance']}")
            return
        user['balance'] -= amount
        users[target_user]['balance'] += amount
        save_data()
        sender_name = f"@{message.from_user.username}" if message.from_user.username else f"ID {message.from_user.id}"
        bot.send_message(message.chat.id, f"✅ Ты перевёл {amount} кредитов пользователю @{target_username} 💸")
        try:
            bot.send_message(int(target_user), 
                           f"💰 Тебе перевели {amount} кредитов от {sender_name}\n"
                           f"💰 Текущий баланс: {users[target_user]['balance']}")
        except:
            pass
    except Exception as e:
        bot.send_message(message.chat.id, f"❌ Ошибка: {e}")

@bot.message_handler(commands=['promo'])
def promo_command(message):
    user_id = str(message.from_user.id)
    user = get_user(user_id)
    
    if is_banned(user_id):
        bot.send_message(message.chat.id, "⛔ Вы забанены и не можете использовать промокоды.")
        return
    
    try:
        parts = message.text.split()
        if len(parts) != 2:
            bot.send_message(message.chat.id, "❌ Использование: /promo код")
            return
        
        code = parts[1].upper()
        if code not in promocodes:
            bot.send_message(message.chat.id, "❌ Промокод не найден.")
            return
        
        if code in user.get('used_promos', []):
            bot.send_message(message.chat.id, "❌ Вы уже активировали этот промокод ранее.")
            return
        
        promo = promocodes[code]
        if promo['uses_left'] <= 0:
            bot.send_message(message.chat.id, "❌ Промокод уже использован.")
            del promocodes[code]
            save_data()
            return
        
        user['balance'] += promo['amount']
        promo['uses_left'] -= 1
        
        if 'used_promos' not in user:
            user['used_promos'] = []
        user['used_promos'].append(code)
        
        if promo['uses_left'] == 0:
            del promocodes[code]
        
        save_data()
        
        bot.send_message(message.chat.id, 
                        f"🎁✅ Промокод активирован! Вы получили {promo['amount']} кредитов.\n"
                        f"💰 Новый баланс: {user['balance']}")
    except Exception as e:
        bot.send_message(message.chat.id, f"❌ Ошибка: {e}")

# Админские команды
@bot.message_handler(commands=['admin'])
def admin_login(message):
    user_id = str(message.from_user.id)
    args = message.text.split()
    if len(args) != 2:
        bot.send_message(message.chat.id, "❌ Использование: /admin пароль")
        return
    if args[1] == ADMIN_PASSWORD:
        admin_users.add(user_id)
        bot.send_message(message.chat.id, 
                        "🔑✅ Вы вошли в режим администратора!\n\n"
                        "📋 Доступные команды:\n"
                        "➕ /addbalance @username сумма — начислить валюту\n"
                        "🚫 /ban @username — забанить игрока\n"
                        "✅ /unban @username — разбанить\n"
                        "🎟 /createpromo сумма [лимит] — создать промокод\n"
                        "📊 /adminstats — статистика бота\n"
                        "⚽ /addmatch команда1 команда2 коэф1 коэфX коэф2 — добавить матч\n"
                        "🎯 /setmatchresult ID исход — установить результат матча\n"
                        "📈 /updatestocks — обновить цены акций\n"
                        "🏆 /createtournament название игра взнос макс_игроков время — создать турнир\n"
                        "🚪 /admin_exit — выйти из админ-режима")
    else:
        bot.send_message(message.chat.id, "🔑❌ Неверный пароль!")

@bot.message_handler(commands=['admin_exit'])
def admin_exit(message):
    user_id = str(message.from_user.id)
    if user_id in admin_users:
        admin_users.remove(user_id)
        bot.send_message(message.chat.id, "👋 Вы вышли из режима администратора.")
    else:
        bot.send_message(message.chat.id, "❌ Вы не в режиме администратора.")

@bot.message_handler(commands=['addbalance'])
def add_balance(message):
    user_id = str(message.from_user.id)
    if not is_admin(user_id):
        bot.send_message(message.chat.id, "❌ У вас нет прав администратора.")
        return
    try:
        parts = message.text.split()
        if len(parts) != 3:
            bot.send_message(message.chat.id, "❌ Использование: /addbalance @username сумма")
            return
        target_username = parts[1].replace('@', '').lower()
        amount = parse_bet(parts[2])
        if amount is None or amount <= 0:
            bot.send_message(message.chat.id, "❌ Сумма должна быть положительной (можно использовать к и кк).")
            return
        target_user = username_cache.get(target_username)
        if not target_user:
            bot.send_message(message.chat.id, "❌ Пользователь не найден.")
            return
        users[target_user]['balance'] += amount
        save_data()
        bot.send_message(message.chat.id, f"➕✅ Пользователю @{target_username} начислено {amount} кредитов.")
        try:
            bot.send_message(int(target_user), f"💰 Вам начислено {amount} кредитов администратором.")
        except:
            pass
    except Exception as e:
        bot.send_message(message.chat.id, f"❌ Ошибка: {e}")

@bot.message_handler(commands=['ban'])
def ban_user(message):
    user_id = str(message.from_user.id)
    if not is_admin(user_id):
        bot.send_message(message.chat.id, "❌ У вас нет прав администратора.")
        return
    try:
        parts = message.text.split()
        if len(parts) != 2:
            bot.send_message(message.chat.id, "❌ Использование: /ban @username")
            return
        target_username = parts[1].replace('@', '').lower()
        target_user = username_cache.get(target_username)
        if not target_user:
            bot.send_message(message.chat.id, "❌ Пользователь не найден.")
            return
        if target_user == user_id:
            bot.send_message(message.chat.id, "❌ Нельзя забанить самого себя.")
            return
        users[target_user]['banned'] = True
        save_data()
        bot.send_message(message.chat.id, f"🔨✅ Пользователь @{target_username} забанен.")
        try:
            bot.send_message(int(target_user), "⛔ Вы были забанены администратором.")
        except:
            pass
    except Exception as e:
        bot.send_message(message.chat.id, f"❌ Ошибка: {e}")

@bot.message_handler(commands=['unban'])
def unban_user(message):
    user_id = str(message.from_user.id)
    if not is_admin(user_id):
        bot.send_message(message.chat.id, "❌ У вас нет прав администратора.")
        return
    try:
        parts = message.text.split()
        if len(parts) != 2:
            bot.send_message(message.chat.id, "❌ Использование: /unban @username")
            return
        target_username = parts[1].replace('@', '').lower()
        target_user = username_cache.get(target_username)
        if not target_user:
            bot.send_message(message.chat.id, "❌ Пользователь не найден.")
            return
        users[target_user]['banned'] = False
        save_data()
        bot.send_message(message.chat.id, f"✅ Пользователь @{target_username} разбанен.")
        try:
            bot.send_message(int(target_user), "✅ Вы были разбанены администратором.")
        except:
            pass
    except Exception as e:
        bot.send_message(message.chat.id, f"❌ Ошибка: {e}")

@bot.message_handler(commands=['createpromo'])
def create_promo(message):
    user_id = str(message.from_user.id)
    if not is_admin(user_id):
        bot.send_message(message.chat.id, "❌ У вас нет прав администратора.")
        return
    try:
        parts = message.text.split()
        if len(parts) < 2 or len(parts) > 3:
            bot.send_message(message.chat.id, "❌ Использование: /createpromo сумма [лимит использований]")
            return
        amount = parse_bet(parts[1])
        if amount is None or amount <= 0:
            bot.send_message(message.chat.id, "❌ Сумма должна быть положительной (можно использовать к и кк).")
            return
        limit = int(parts[2]) if len(parts) == 3 else 1
        if limit <= 0:
            bot.send_message(message.chat.id, "❌ Лимит должен быть положительным.")
            return
        import string
        code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))
        while code in promocodes:
            code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))
        promocodes[code] = {
            'amount': amount,
            'uses_left': limit,
            'created_by': user_id
        }
        save_data()
        bot.send_message(message.chat.id, 
                        f"🎟✅ Промокод создан!\n"
                        f"🔑 Код: `{code}`\n"
                        f"💰 Сумма: {amount} кредитов\n"
                        f"📦 Лимит использований: {limit}",
                        parse_mode='Markdown')
    except ValueError:
        bot.send_message(message.chat.id, "❌ Сумма и лимит должны быть числами.")
    except Exception as e:
        bot.send_message(message.chat.id, f"❌ Ошибка: {e}")

@bot.message_handler(commands=['addmatch'])
def add_match(message):
    user_id = str(message.from_user.id)
    if not is_admin(user_id):
        bot.send_message(message.chat.id, "❌ У вас нет прав администратора.")
        return
    try:
        parts = message.text.split()
        if len(parts) != 6:
            bot.send_message(message.chat.id, "❌ Использование: /addmatch команда1 команда2 коэф1 коэфX коэф2")
            return
        
        match_id = str(len(matches) + 1)
        matches.append({
            'id': match_id,
            'team1': parts[1],
            'team2': parts[2],
            'coef1': float(parts[3]),
            'coefX': float(parts[4]),
            'coef2': float(parts[5]),
            'status': 'open',
            'bets': []
        })
        
        save_data()
        
        bot.send_message(message.chat.id, 
                        f"✅ Матч добавлен!\n"
                        f"ID: {match_id}\n"
                        f"{parts[1]} vs {parts[2]}\n"
                        f"Коэф: {parts[3]} / {parts[4]} / {parts[5]}")
    except Exception as e:
        bot.send_message(message.chat.id, f"❌ Ошибка: {e}")

@bot.message_handler(commands=['setmatchresult'])
def set_match_result(message):
    user_id = str(message.from_user.id)
    if not is_admin(user_id):
        bot.send_message(message.chat.id, "❌ У вас нет прав администратора.")
        return
    try:
        parts = message.text.split()
        if len(parts) != 3:
            bot.send_message(message.chat.id, "❌ Использование: /setmatchresult ID исход")
            return
        
        match_id = parts[1]
        result = parts[2]
        
        match = None
        for m in matches:
            if m['id'] == match_id:
                match = m
                break
        
        if not match:
            bot.send_message(message.chat.id, "❌ Матч не найден")
            return
        
        if match['status'] != 'open':
            bot.send_message(message.chat.id, "❌ Результат уже установлен")
            return
        
        match['status'] = 'finished'
        match['result'] = result
        
        # Выплачиваем выигрыши
        for bet in match.get('bets', []):
            if bet['outcome'] == result:
                win = int(bet['bet'] * bet['coef'])
                users[bet['user_id']]['balance'] += win
                
                try:
                    bot.send_message(int(bet['user_id']), 
                                   f"⚽ Тотализатор!\n"
                                   f"Матч: {match['team1']} vs {match['team2']}\n"
                                   f"Результат: {result}\n"
                                   f"💰 Выигрыш: {win} кредитов")
                except:
                    pass
        
        save_data()
        
        bot.send_message(message.chat.id, f"✅ Результат матча {match_id} установлен: {result}")
    except Exception as e:
        bot.send_message(message.chat.id, f"❌ Ошибка: {e}")

@bot.message_handler(commands=['updatestocks'])
def update_stocks(message):
    user_id = str(message.from_user.id)
    if not is_admin(user_id):
        bot.send_message(message.chat.id, "❌ У вас нет прав администратора.")
        return
    
    update_stock_prices()
    bot.send_message(message.chat.id, "✅ Цены акций обновлены!")

@bot.message_handler(commands=['createtournament'])
def create_tournament(message):
    user_id = str(message.from_user.id)
    if not is_admin(user_id):
        bot.send_message(message.chat.id, "❌ У вас нет прав администратора.")
        return
    
    try:
        parts = message.text.split()
        if len(parts) != 6:
            bot.send_message(message.chat.id, "❌ Использование: /createtournament название игра взнос макс_игроков время")
            return
        
        name = parts[1]
        game = parts[2]
        entry_fee = int(parts[3])
        max_players = int(parts[4])
        start_time = time.time() + int(parts[5]) * 3600
        
        tournament_id = create_tournament(name, game, entry_fee, max_players, start_time)
        
        bot.send_message(message.chat.id, 
                        f"✅ Турнир создан!\n"
                        f"ID: {tournament_id}\n"
                        f"Название: {name}\n"
                        f"Игра: {game}\n"
                        f"Взнос: {entry_fee}\n"
                        f"Макс. игроков: {max_players}\n"
                        f"Начало: {datetime.fromtimestamp(start_time).strftime('%d.%m %H:%M')}")
    except Exception as e:
        bot.send_message(message.chat.id, f"❌ Ошибка: {e}")

@bot.message_handler(commands=['adminstats'])
def admin_stats(message):
    user_id = str(message.from_user.id)
    if not is_admin(user_id):
        bot.send_message(message.chat.id, "❌ У вас нет прав администратора.")
        return
    
    total_users = len(users)
    total_balance = sum(u['balance'] for u in users.values())
    total_bank = sum(u.get('bank', {}).get('balance', 0) for u in users.values())
    active_games = sum(1 for u in users.values() if u['game'] is not None)
    banned_count = sum(1 for u in users.values() if u.get('banned', False))
    total_promos = len(promocodes)
    
    total_beavers_sold = sum(b['sold'] for b in BEAVERS_DATA.values())
    total_beavers_revenue = sum(b['sold'] * b['price'] for b in BEAVERS_DATA.values())
    
    # Дополнительная статистика
    total_achievements = sum(len(ua) for ua in user_achievements.values())
    total_lottery_tickets = len(lottery['tickets'])
    jackpot_amount = jackpot['total']
    total_matches = len(matches)
    total_duels = len(duels)
    total_tournaments = len(tournaments)
    
    stats = (
        f"📊 **Статистика бота**\n\n"
        f"👥 Всего пользователей: {total_users}\n"
        f"💰 Общий баланс: {total_balance} кредитов\n"
        f"🏦 Общий банк: {total_bank} кредитов\n"
        f"🎮 Активных игр: {active_games}\n"
        f"⛔ Забанено: {banned_count}\n"
        f"🎟 Активных промокодов: {total_promos}\n\n"
        f"🏆 Достижений получено: {total_achievements}\n"
        f"🎫 Билетов лотереи: {total_lottery_tickets}\n"
        f"💰 Текущий джекпот: {jackpot_amount}\n"
        f"⚽ Матчей тотализатора: {total_matches}\n"
        f"⚔️ Дуэлей: {total_duels}\n"
        f"🏆 Турниров: {total_tournaments}\n\n"
        f"🦫 **Маркет бобров**\n"
        f"📦 Продано бобров: {total_beavers_sold}\n"
        f"💵 Выручка: {total_beavers_revenue} кредитов"
    )
    bot.send_message(message.chat.id, stats, parse_mode='Markdown')

# ====================== ОБРАБОТКА СООБЩЕНИЙ ======================
@bot.message_handler(func=lambda message: True)
def handle_all_messages(message):
    user_id = str(message.from_user.id)
    
    if is_banned(user_id):
        return
    
    user = get_user(user_id)
    text = message.text.strip()
    
    if message.from_user.username:
        update_username_cache(message.from_user.id, message.from_user.username)
    
    # Обновляем статистику игр
    user['games_played'] = user.get('games_played', 0) + 1
    
    # Проверяем достижения
    check_achievements(user_id)
    
    if user.get('game'):
        if user['game'].get('stage') == 'waiting_bet':
            try:
                bet = parse_bet(text)
                if bet is None:
                    bot.send_message(message.chat.id, "❌ Введите число (можно использовать к и кк, например: 100к, 5кк)")
                    return
                process_bet_input(message, user_id, bet)
            except ValueError:
                bot.send_message(message.chat.id, "❌ Введите число")
        elif user['game'].get('type') == 'bank' and user['game'].get('stage') in ['deposit', 'withdraw']:
            try:
                amount = parse_bet(text)
                if amount is None:
                    bot.send_message(message.chat.id, "❌ Введите число (можно использовать к и кк)")
                    return
                action = user['game']['stage']
                if action == 'deposit':
                    if amount > user['balance']:
                        bot.send_message(message.chat.id, f"❌ Недостаточно средств. Твой баланс: {user['balance']}.")
                        return
                    user['balance'] -= amount
                    user['bank']['balance'] += amount
                    add_bank_history(user_id, f"📥 Пополнение +{amount}")
                    bot.send_message(message.chat.id, f"✅ Ты положил {amount} кредитов на депозит.")
                elif action == 'withdraw':
                    bank_bal = user['bank']['balance']
                    if amount > bank_bal:
                        bot.send_message(message.chat.id, f"❌ Недостаточно средств на депозите. Доступно: {bank_bal}.")
                        return
                    user['bank']['balance'] -= amount
                    user['balance'] += amount
                    add_bank_history(user_id, f"📤 Снятие -{amount}")
                    bot.send_message(message.chat.id, f"✅ Ты снял {amount} кредитов с депозита.")
                
                save_data()
                apply_bank_interest(user_id)
                show_bank_menu(message.chat.id, user_id)
                user['game'] = None
                save_data()
            except ValueError:
                bot.send_message(message.chat.id, "❌ Введите число.")
        return
    
    lower_text = text.lower()
    
    if text.startswith('/'):
        # Команды уже обработаны через message_handler
        return
    
    menu_buttons = [
        '🏰 Башня', '💣 Мины', '📌 Плинко', '🎯 Кено', '🎯 Дартс', '🎰 Джекпот',
        '🎴 Покер на костях', '⚽ Тотализатор', '⚫️⚪️ Фишки', '🏀 Мячик',
        '🎲 X2/X3/X5', '🔫 Русская рулетка', '🃏 Очко (21)', '🚀 Краш',
        '🎰 Слоты', '🎲 Кости', '🎰 РУЛЕТКА', '💰 Баланс',
        '👥 Рефералы', '🏆 Топ', '🏦 Банк', '🦫 Маркет',
        '💼 Бизнес', '👥 Клан', '⚔️ Дуэли', '🎫 Лотерея',
        '📈 Биржа', '🏆 Достижения', '📱 Профиль', '🎨 Настройки',
        '💎 Бонус', '🎁 Подарки', '❓ Помощь'
    ]
    
    if text in menu_buttons:
        process_menu_button(message, text)
        return
    
    if lower_text in ['б', 'б/баланс', 'б баланс', '/balance']:
        show_balance(message.chat.id, user_id)
    elif lower_text in ['реф', 'рефералы']:
        show_ref_info(user_id, message.chat.id)
    elif lower_text == 'топ':
        show_top(message.chat.id)
    elif lower_text in ['помощь', 'help']:
        bot.send_message(message.chat.id, get_help_text(), parse_mode='Markdown')
    elif lower_text.startswith('башня '):
        try:
            bet = parse_bet(text.split()[1])
            if bet is None:
                bot.send_message(message.chat.id, "❌ Неверный формат ставки. Используй число, 100к или 5кк")
                return
            user['game'] = {'type': 'tower', 'stage': 'waiting_bet'}
            save_data()
            set_game_timer(user_id)
            start_game_by_command(user_id, message.chat.id, 'tower', bet)
        except:
            bot.send_message(message.chat.id, "❌ Пример: башня 1000 или башня 100к")
    elif lower_text.startswith('мины '):
        try:
            bet = parse_bet(text.split()[1])
            if bet is None:
                bot.send_message(message.chat.id, "❌ Неверный формат ставки. Используй число, 100к или 5кк")
                return
            start_mines_game(message, bet)
        except:
            bot.send_message(message.chat.id, "❌ Пример: мины 1000 или мины 100к")
    elif lower_text.startswith('плинко '):
        try:
            bet = parse_bet(text.split()[1])
            if bet is None:
                bot.send_message(message.chat.id, "❌ Неверный формат ставки. Используй число, 100к или 5кк")
                return
            start_plinko_game(message, bet)
        except:
            bot.send_message(message.chat.id, "❌ Пример: плинко 1000 или плинко 100к")
    elif lower_text.startswith('кено '):
        try:
            bet = parse_bet(text.split()[1])
            if bet is None:
                bot.send_message(message.chat.id, "❌ Неверный формат ставки. Используй число, 100к или 5кк")
                return
            start_keno_game(message, bet)
        except:
            bot.send_message(message.chat.id, "❌ Пример: кено 1000 или кено 100к")
    elif lower_text.startswith('дартс '):
        try:
            bet = parse_bet(text.split()[1])
            if bet is None:
                bot.send_message(message.chat.id, "❌ Неверный формат ставки. Используй число, 100к или 5кк")
                return
            start_darts_game(message, bet)
        except:
            bot.send_message(message.chat.id, "❌ Пример: дартс 1000 или дартс 100к")
    elif lower_text.startswith('джекпот '):
        try:
            bet = parse_bet(text.split()[1])
            if bet is None:
                bot.send_message(message.chat.id, "❌ Неверный формат ставки. Используй число, 100к или 5кк")
                return
            start_jackpot_game(message, bet)
        except:
            bot.send_message(message.chat.id, "❌ Пример: джекпот 1000 или джекпот 100к")
    elif lower_text.startswith('покер на костях '):
        try:
            bet = parse_bet(text.split()[1])
            if bet is None:
                bot.send_message(message.chat.id, "❌ Неверный формат ставки. Используй число, 100к или 5кк")
                return
            start_poker_dice_game(message, bet)
        except:
            bot.send_message(message.chat.id, "❌ Пример: покер на костях 1000 или покер на костях 100к")
    elif lower_text.startswith('краш '):
        try:
            bet = parse_bet(text.split()[1])
            if bet is None:
                bot.send_message(message.chat.id, "❌ Неверный формат ставки. Используй число, 100к или 5кк")
                return
            user['game'] = {'type': 'crash', 'stage': 'waiting_bet'}
            save_data()
            set_game_timer(user_id)
            start_game_by_command(user_id, message.chat.id, 'crash', bet)
        except:
            bot.send_message(message.chat.id, "❌ Пример: краш 1000, краш 100к, краш 5кк")

def process_menu_button(message, button_text):
    user_id = str(message.from_user.id)
    user = get_user(user_id)
    
    if user['balance'] <= 0 and button_text not in ['💰 Баланс', '👥 Рефералы', '🏆 Топ', '❓ Помощь', '💎 Бонус', '🏆 Достижения', '📱 Профиль']:
        bot.send_message(message.chat.id, "❌ У тебя нет средств для игры. Пополни баланс или пригласи друзей.")
        return
    
    game_mapping = {
        '🏰 Башня': 'tower',
        '💣 Мины': 'mines',
        '📌 Плинко': 'plinko',
        '🎯 Кено': 'keno',
        '🎯 Дартс': 'darts',
        '🎰 Джекпот': 'jackpot',
        '🎴 Покер на костях': 'poker_dice',
        '⚫️⚪️ Фишки': 'color',
        '🏀 Мячик': 'ball',
        '🎲 X2/X3/X5': 'random_x',
        '🔫 Русская рулетка': 'russian_roulette',
        '🃏 Очко (21)': 'blackjack',
        '🚀 Краш': 'crash',
        '🎰 Слоты': 'slots',
        '🎲 Кости': 'dice',
        '🎰 РУЛЕТКА': 'roulette'
    }
    
    if button_text in game_mapping:
        user['game'] = {'type': game_mapping[button_text], 'stage': 'waiting_bet'}
        save_data()
        set_game_timer(user_id)
        
        # Используем быструю ставку, если она установлена
        quick_bet = get_user_setting(user_id, 'quick_bet', 0)
        if quick_bet > 0 and quick_bet <= user['balance']:
            # Сразу начинаем игру с быстрой ставкой
            clear_game(user_id)
            start_game_by_command(user_id, message.chat.id, game_mapping[button_text], quick_bet)
        else:
            bot.send_message(message.chat.id, 
                            "💰 Введите сумму ставки (можно использовать к и кк, например: 100к, 5кк):\n"
                            "🚫 Для отмены введите /cancel")
    elif button_text == '💰 Баланс':
        show_balance(message.chat.id, user_id)
    elif button_text == '👥 Рефералы':
        show_ref_info(user_id, message.chat.id)
    elif button_text == '🏆 Топ':
        show_top(message.chat.id)
    elif button_text == '🏦 Банк':
        apply_bank_interest(user_id)
        show_bank_menu(message.chat.id, user_id)
    elif button_text == '🦫 Маркет':
        show_market_menu(message.chat.id, user_id)
    elif button_text == '💼 Бизнес':
        show_business_menu(message.chat.id, user_id)
    elif button_text == '👥 Клан':
        show_clan_menu(message.chat.id, user_id)
    elif button_text == '⚽ Тотализатор':
        show_matches(message.chat.id)
    elif button_text == '⚔️ Дуэли':
        bot.send_message(message.chat.id, 
                        "⚔️ **Дуэли**\n\n"
                        "Создать дуэль: /duel @username ставка игра\n"
                        "Игры: tower, mines, plinko, keno, darts, crash, blackjack, roulette",
                        parse_mode='Markdown')
    elif button_text == '🎫 Лотерея':
        lottery_command(message)
    elif button_text == '📈 Биржа':
        stock_command(message)
    elif button_text == '🏆 Достижения':
        achievements_command(message)
    elif button_text == '📱 Профиль':
        show_profile(message.chat.id, user_id)
    elif button_text == '💎 Бонус':
        success, msg = claim_daily_bonus(user_id)
        bot.send_message(message.chat.id, msg)
    elif button_text == '🎨 Настройки':
        settings_command(message)
    elif button_text == '🎁 Подарки':
        bot.send_message(message.chat.id, 
                        "🎁 **Подарки**\n\n"
                        "Отправить кредиты: /gift credits @username сумма [сообщение]\n"
                        "Отправить бобра: /gift beaver @username beaver_id [сообщение]\n\n"
                        "ID бобров: las, tuntun, lotlot, kredi, vanddos",
                        parse_mode='Markdown')
    elif button_text == '❓ Помощь':
        bot.send_message(message.chat.id, get_help_text(), parse_mode='Markdown')

def show_matches(chat_id):
    if not matches:
        bot.send_message(chat_id, "⚽ Нет активных матчей")
        return
    
    text = "⚽ **Тотализатор**\n\n"
    
    for match in matches:
        if match['status'] == 'open':
            text += f"ID: {match['id']}\n"
            text += f"{match['team1']} vs {match['team2']}\n"
            text += f"Коэф: {match['coef1']} / {match['coefX']} / {match['coef2']}\n"
            text += f"Ставок: {len(match.get('bets', []))}\n\n"
    
    text += "Сделать ставку: /bet ID исход сумма\n"
    text += "Исходы: 1 (победа 1), X (ничья), 2 (победа 2)"
    
    bot.send_message(chat_id, text, parse_mode='Markdown')

def show_balance(chat_id, user_id):
    user = get_user(user_id)
    bank = user.get('bank', {'balance': 0})
    beavers_count = sum(user.get('beavers', {}).values())
    clan_bonus = get_clan_bonus(user_id)
    
    text = f"💰 Твой баланс: {user['balance']} кредитов.\n"
    text += f"🏦 Банк: {bank['balance']} кредитов.\n"
    text += f"🦫 Бобров в коллекции: {beavers_count}\n"
    
    if clan_bonus > 1:
        text += f"👥 Бонус клана: +{int((clan_bonus-1)*100)}% к выигрышам"
    
    # Проверяем день рождения
    birthday_check = check_birthday(user_id)
    if birthday_check[0]:
        text += f"\n\n🎂 {birthday_check[1]}"
    
    bot.send_message(chat_id, text)

# ====================== ОБРАБОТКА КНОПОК ======================
@bot.callback_query_handler(func=lambda call: True)
def callback_handler(call):
    user_id = str(call.from_user.id)
    
    if is_banned(user_id):
        bot.answer_callback_query(call.id, "⛔ Вы забанены!")
        return
    
    user = get_user(user_id)
    data = call.data
    
    # Мины
    if data.startswith('mines_count_'):
        mines = int(data.split('_')[2])
        game = user.get('game')
        if game and game['type'] == 'mines' and game['stage'] == 'choosing_mines_count':
            cells = list(range(1, 26))
            random.shuffle(cells)
            mine_positions = set(cells[:mines])
            game['mines'] = list(mine_positions)
            game['opened'] = []
            game['stage'] = 'playing_mines'
            save_data()
            show_mines_field(call.message.chat.id, game)
            bot.delete_message(call.message.chat.id, call.message.message_id)
        bot.answer_callback_query(call.id)
    
    elif data.startswith('mines_cell_'):
        cell = int(data.split('_')[2])
        game = user.get('game')
        if game and game['type'] == 'mines' and game['stage'] == 'playing_mines':
            if cell in game['opened']:
                bot.answer_callback_query(call.id, "❌ Ячейка уже открыта")
                return
            
            if cell in game['mines']:
                bot.edit_message_text(
                    f"💥 Ты наступил на мину! Ты проиграл {game['bet']} кредитов.\n💰 Баланс: {user['balance']}",
                    call.message.chat.id,
                    call.message.message_id
                )
                clear_game(user_id)
                bot.answer_callback_query(call.id, "💥 Ты проиграл!")
            else:
                game['opened'].append(cell)
                save_data()
                
                mines_count = len(game['mines'])
                opened_count = len(game['opened'])
                safe_count = 25 - mines_count
                
                if opened_count == safe_count:
                    # Открыты все безопасные клетки
                    current_mult = MINES_MULTIPLIERS[mines_count][safe_count]
                    win = int(game['bet'] * current_mult)
                    user['balance'] += win
                    
                    # Обновляем статистику
                    user['total_wins'] = user.get('total_wins', 0) + 1
                    user['win_streak'] = user.get('win_streak', 0) + 1
                    user['max_win_streak'] = max(user.get('max_win_streak', 0), user['win_streak'])
                    
                    save_data()
                    bot.edit_message_text(
                        f"🎉 Ты открыл все безопасные ячейки!\n"
                        f"Множитель: x{current_mult:.2f}\n"
                        f"💰 Ты выиграл {win} кредитов!\n"
                        f"💰 Новый баланс: {user['balance']}",
                        call.message.chat.id,
                        call.message.message_id
                    )
                    clear_game(user_id)
                    bot.answer_callback_query(call.id, "🎉 Ты выиграл!")
                else:
                    show_mines_field(call.message.chat.id, game)
                    bot.delete_message(call.message.chat.id, call.message.message_id)
                    bot.answer_callback_query(call.id, "✅ Ячейка безопасна!")
    
    elif data == 'mines_take':
        game = user.get('game')
        if game and game['type'] == 'mines' and game['stage'] == 'playing_mines':
            mines_count = len(game['mines'])
            opened_count = len(game['opened'])
            
            if opened_count == 0:
                bot.answer_callback_query(call.id, "❌ Ты ещё не открыл ни одной ячейки!")
                return
            
            if opened_count in MINES_MULTIPLIERS[mines_count]:
                current_mult = MINES_MULTIPLIERS[mines_count][opened_count]
            else:
                max_opened = max(MINES_MULTIPLIERS[mines_count].keys())
                current_mult = MINES_MULTIPLIERS[mines_count][max_opened]
            
            win = int(game['bet'] * current_mult)
            user['balance'] += win
            
            # Обновляем статистику
            user['total_wins'] = user.get('total_wins', 0) + 1
            user['win_streak'] = user.get('win_streak', 0) + 1
            user['max_win_streak'] = max(user.get('max_win_streak', 0), user['win_streak'])
            
            save_data()
            bot.edit_message_text(
                f"✅ Ты забрал выигрыш!\n"
                f"Множитель: x{current_mult:.2f}\n"
                f"💰 Ты выиграл {win} кредитов!\n"
                f"💰 Новый баланс: {user['balance']}",
                call.message.chat.id,
                call.message.message_id
            )
            clear_game(user_id)
            bot.answer_callback_query(call.id, f"🎉 Ты выиграл {win}!")
    
    # Плинко
    elif data.startswith('plinko_'):
        risk = data.split('_')[1]
        game = user.get('game')
        if game and game['type'] == 'plinko' and game['stage'] == 'choosing_plinko_risk':
            multiplier = play_plinko(risk)
            win = int(game['bet'] * multiplier)
            user['balance'] += win
            
            # Обновляем статистику
            if win > game['bet']:
                user['total_wins'] = user.get('total_wins', 0) + 1
                user['win_streak'] = user.get('win_streak', 0) + 1
            else:
                user['total_losses'] = user.get('total_losses', 0) + 1
                user['win_streak'] = 0
            user['max_win_streak'] = max(user.get('max_win_streak', 0), user['win_streak'])
            
            save_data()
            
            # Определяем текст результата
            if risk == 'easy':
                risk_text = "🟢 Easy"
            elif risk == 'medium':
                risk_text = "🟡 Medium"
            else:
                risk_text = "🔴 Hard"
            
            bot.edit_message_text(
                f"📌 Плинко!\n"
                f"Риск: {risk_text}\n"
                f"Множитель: x{multiplier}\n\n"
                f"💰 Ты {'выиграл' if win > game['bet'] else 'проиграл'} {win if win > game['bet'] else game['bet']} кредитов!\n"
                f"💰 Новый баланс: {user['balance']}",
                call.message.chat.id,
                call.message.message_id
            )
            clear_game(user_id)
            bot.answer_callback_query(call.id, f"🎉 Ты {'выиграл' if win > game['bet'] else 'проиграл'}!")
    
    # Кено
    elif data.startswith('keno_select_'):
        num = int(data.split('_')[2])
        game = user.get('game')
        if game and game['type'] == 'keno' and game['stage'] == 'choosing_keno_numbers':
            chosen = game.get('chosen_numbers', [])
            if len(chosen) < 5 and num not in chosen:
                chosen.append(num)
                game['chosen_numbers'] = chosen
                save_data()
                show_keno_selection(call.message.chat.id, game)
                bot.delete_message(call.message.chat.id, call.message.message_id)
        bot.answer_callback_query(call.id)
    
    elif data.startswith('keno_unselect_'):
        num = int(data.split('_')[2])
        game = user.get('game')
        if game and game['type'] == 'keno' and game['stage'] == 'choosing_keno_numbers':
            chosen = game.get('chosen_numbers', [])
            if num in chosen:
                chosen.remove(num)
                game['chosen_numbers'] = chosen
                save_data()
                show_keno_selection(call.message.chat.id, game)
                bot.delete_message(call.message.chat.id, call.message.message_id)
        bot.answer_callback_query(call.id)
    
    elif data == 'keno_play':
        game = user.get('game')
        if game and game['type'] == 'keno' and game['stage'] == 'choosing_keno_numbers':
            chosen = game.get('chosen_numbers', [])
            if not chosen:
                bot.answer_callback_query(call.id, "❌ Выбери хотя бы одно число")
                return
            
            matches, drawn, multiplier = play_keno(chosen)
            win = int(game['bet'] * multiplier)
            
            if win > 0:
                user['balance'] += win
                # Обновляем статистику
                user['total_wins'] = user.get('total_wins', 0) + 1
                user['win_streak'] = user.get('win_streak', 0) + 1
            else:
                user['total_losses'] = user.get('total_losses', 0) + 1
                user['win_streak'] = 0
            
            user['max_win_streak'] = max(user.get('max_win_streak', 0), user['win_streak'])
            save_data()
            
            result_text = (f"🎯 Кено!\n\n"
                          f"Твои числа: {', '.join(map(str, sorted(chosen)))}\n"
                          f"Выпало: {', '.join(map(str, sorted(drawn[:10])))}\n"
                          f"Совпадений: {matches}\n"
                          f"Множитель: x{multiplier}\n\n")
            
            if win > 0:
                result_text += f"💰 Ты выиграл {win} кредитов!"
            else:
                result_text += f"❌ Ты проиграл {game['bet']} кредитов."
            
            result_text += f"\n💰 Новый баланс: {user['balance']}"
            
            bot.edit_message_text(result_text, call.message.chat.id, call.message.message_id)
            clear_game(user_id)
            bot.answer_callback_query(call.id)
    
    # Дартс
    elif data.startswith('darts_'):
        difficulty = data.split('_')[1]
        game = user.get('game')
        if game and game['type'] == 'darts' and game['stage'] == 'choosing_darts_difficulty':
            multiplier = play_darts(difficulty)
            win = int(game['bet'] * multiplier)
            user['balance'] += win
            
            # Обновляем статистику
            if win > game['bet']:
                user['total_wins'] = user.get('total_wins', 0) + 1
                user['win_streak'] = user.get('win_streak', 0) + 1
            else:
                user['total_losses'] = user.get('total_losses', 0) + 1
                user['win_streak'] = 0
            user['max_win_streak'] = max(user.get('max_win_streak', 0), user['win_streak'])
            
            save_data()
            
            if difficulty == 'easy':
                diff_text = "🟢 Easy"
            elif difficulty == 'medium':
                diff_text = "🟡 Medium"
            else:
                diff_text = "🔴 Hard"
            
            bot.edit_message_text(
                f"🎯 Дартс!\n"
                f"Сложность: {diff_text}\n"
                f"Множитель: x{multiplier}\n\n"
                f"💰 Ты {'выиграл' if win > game['bet'] else 'проиграл'} {win if win > game['bet'] else game['bet']} кредитов!\n"
                f"💰 Новый баланс: {user['balance']}",
                call.message.chat.id,
                call.message.message_id
            )
            clear_game(user_id)
            bot.answer_callback_query(call.id, f"🎉 Ты {'выиграл' if win > game['bet'] else 'проиграл'}!")
    
    # Башня
    elif data.startswith('tower_cell_'):
        cell = int(data.split('_')[2])
        game = user.get('game')
        if game and game['type'] == 'tower' and game['stage'] == 'playing_tower':
            if cell in game['opened']:
                bot.answer_callback_query(call.id, "📦 Ячейка уже открыта")
                return
            if cell in game['mines']:
                bot.edit_message_text(
                    f"💥 Ты открыл мину! Ты проиграл {game['bet']} кредитов.\n💰 Баланс: {user['balance']}",
                    call.message.chat.id,
                    call.message.message_id
                )
                clear_game(user_id)
                bot.answer_callback_query(call.id, "💥 Ты проиграл!")
            else:
                game['opened'].append(cell)
                game['steps'] += 1
                current_mult = TOWER_MULTIPLIERS[game['steps']]
                current_win = int(game['bet'] * current_mult)

                if len(game['opened']) == len(game['safe']):
                    user['balance'] += current_win
                    
                    # Обновляем статистику
                    user['total_wins'] = user.get('total_wins', 0) + 1
                    user['win_streak'] = user.get('win_streak', 0) + 1
                    user['max_win_streak'] = max(user.get('max_win_streak', 0), user['win_streak'])
                    
                    save_data()
                    bot.edit_message_text(
                        f"🎉 Ты открыл все безопасные ячейки!\n💰 Твой выигрыш: {current_win} кредитов (x{current_mult})\n💰 Новый баланс: {user['balance']}",
                        call.message.chat.id,
                        call.message.message_id
                    )
                    clear_game(user_id)
                    bot.answer_callback_query(call.id, "🎉 Ты выиграл!")
                else:
                    markup = types.InlineKeyboardMarkup(row_width=2)
                    markup.add(
                        types.InlineKeyboardButton("✅ Забрать", callback_data="tower_take"),
                        types.InlineKeyboardButton("🔄 Продолжить", callback_data="tower_continue")
                    )
                    bot.edit_message_text(
                        f"✅ Ячейка {cell} безопасна!\n📦 Ты открыл {game['steps']} из 5 ячеек.\n"
                        f"📈 Текущий множитель: x{current_mult}\n"
                        f"💰 Если остановишься, получишь {current_win} кредитов.",
                        call.message.chat.id,
                        call.message.message_id,
                        reply_markup=markup
                    )
                    save_data()
                    bot.answer_callback_query(call.id)
    
    elif data == 'tower_take':
        game = user.get('game')
        if game and game['type'] == 'tower' and game['stage'] == 'playing_tower':
            steps = game['steps']
            if steps == 0:
                bot.answer_callback_query(call.id, "📦 Ты ещё не открыл ни одной ячейки.")
                return
            current_mult = TOWER_MULTIPLIERS[steps]
            win = int(game['bet'] * current_mult)
            user['balance'] += win
            
            # Обновляем статистику
            user['total_wins'] = user.get('total_wins', 0) + 1
            user['win_streak'] = user.get('win_streak', 0) + 1
            user['max_win_streak'] = max(user.get('max_win_streak', 0), user['win_streak'])
            
            save_data()
            bot.edit_message_text(
                f"✅ Ты забрал выигрыш: {win} кредитов (x{current_mult})\n💰 Новый баланс: {user['balance']}",
                call.message.chat.id,
                call.message.message_id
            )
            clear_game(user_id)
            bot.answer_callback_query(call.id)
    
    elif data == 'tower_continue':
        game = user.get('game')
        if game and game['type'] == 'tower' and game['stage'] == 'playing_tower':
            bot.delete_message(call.message.chat.id, call.message.message_id)
            show_tower_field(call.message.chat.id, game)
            bot.answer_callback_query(call.id)
    
    # Краш
    elif data == 'crash_take':
        game = user.get('game')
        if game and game['type'] == 'crash' and game.get('stage') == 'playing_crash':
            bet = game['bet']
            current_mult = game['current_mult']
            
            bonuses = get_beaver_bonuses(user_id)
            crash_bonus = 1 + bonuses['crash_mult_bonus'] / 100
            
            win = int(bet * current_mult * crash_bonus)
            user['balance'] += win
            
            # Обновляем статистику
            user['total_wins'] = user.get('total_wins', 0) + 1
            user['win_streak'] = user.get('win_streak', 0) + 1
            user['max_win_streak'] = max(user.get('max_win_streak', 0), user['win_streak'])
            
            if user_id in crash_update_timers:
                crash_update_timers[user_id].cancel()
                del crash_update_timers[user_id]
            if user_id in game_timers:
                game_timers[user_id].cancel()
                del game_timers[user_id]
            try:
                bot.edit_message_text(
                    f"🚀 Ты забрал выигрыш на множителе {current_mult:.2f}x!\n"
                    f"✨ Бонус бобров: +{int((crash_bonus-1)*100)}%\n"
                    f"💰 Ты выиграл {win} кредитов!\n"
                    f"💰 Новый баланс: {user['balance']}",
                    call.message.chat.id,
                    call.message.message_id
                )
            except:
                bot.send_message(call.message.chat.id, f"✅ Ты выиграл {win} кредитов! Новый баланс: {user['balance']}")
            user['game'] = None
            save_data()
            bot.answer_callback_query(call.id, f"🎉 Ты выиграл {win}!")
    
    # 21 (Очко)
    elif data in ['21_hit', '21_stand']:
        game = user.get('game')
        if game and game['type'] == 'blackjack' and game['stage'] == 'playing_21':
            bet = game['bet']
            player_hand = game['player_hand']
            dealer_hand = game['dealer_hand']
            
            if data == '21_hit':
                new_card = get_card()
                player_hand.append(new_card)
                player_sum = calc_hand(player_hand)
                dealer_visible = dealer_hand[0]
                
                if player_sum > 21:
                    clear_game(user_id)
                    bot.edit_message_text(
                        f"❌ Перебор! Ты набрал {player_sum}. Ты проиграл {bet} кредитов.\n💰 Баланс: {user['balance']}",
                        call.message.chat.id,
                        call.message.message_id
                    )
                    bot.answer_callback_query(call.id, "💥 Перебор!")
                    return
                else:
                    game['player_hand'] = player_hand
                    save_data()
                    markup = types.InlineKeyboardMarkup(row_width=2)
                    markup.add(
                        types.InlineKeyboardButton("🎴 Ещё", callback_data="21_hit"),
                        types.InlineKeyboardButton("🛑 Хватит", callback_data="21_stand")
                    )
                    msg = (f"🃏 **Очко (21)**\n\n"
                           f"💰 Ставка: {bet} кредитов\n"
                           f"👤 Твои карты: {hand_to_str(player_hand)} = **{player_sum}**\n"
                           f"🤵 Карта дилера: {dealer_visible}\n\n"
                           f"Выбери действие:")
                    bot.edit_message_text(msg, call.message.chat.id, call.message.message_id,
                                         reply_markup=markup, parse_mode='Markdown')
                    bot.answer_callback_query(call.id)
                    return
            
            elif data == '21_stand':
                dealer_sum = calc_hand(dealer_hand)
                while dealer_sum < 17:
                    dealer_hand.append(get_card())
                    dealer_sum = calc_hand(dealer_hand)
                
                player_sum = calc_hand(player_hand)
                
                if dealer_sum > 21:
                    win = int(bet * BLACKJACK_MULTIPLIER)
                    user['balance'] += win
                    result_text = (f"🎉 Дилер перебрал! Ты выиграл {win} кредитов (x{BLACKJACK_MULTIPLIER})!\n"
                                   f"💰 Новый баланс: {user['balance']}")
                    # Обновляем статистику
                    user['total_wins'] = user.get('total_wins', 0) + 1
                    user['win_streak'] = user.get('win_streak', 0) + 1
                elif player_sum > dealer_sum:
                    win = int(bet * BLACKJACK_MULTIPLIER)
                    user['balance'] += win
                    result_text = (f"🎉 Ты набрал больше дилера! Ты выиграл {win} кредитов (x{BLACKJACK_MULTIPLIER})!\n"
                                   f"💰 Новый баланс: {user['balance']}")
                    # Обновляем статистику
                    user['total_wins'] = user.get('total_wins', 0) + 1
                    user['win_streak'] = user.get('win_streak', 0) + 1
                elif player_sum < dealer_sum:
                    result_text = f"❌ Дилер набрал больше. Ты проиграл {bet} кредитов.\n💰 Баланс: {user['balance']}"
                    user['total_losses'] = user.get('total_losses', 0) + 1
                    user['win_streak'] = 0
                else:
                    user['balance'] += bet
                    result_text = f"🤝 Ничья! Ставка возвращена.\n💰 Баланс: {user['balance']}"
                
                user['max_win_streak'] = max(user.get('max_win_streak', 0), user['win_streak'])
                save_data()
                dealer_cards_str = hand_to_str(dealer_hand)
                msg = (f"🃏 **Очко (21)**\n\n"
                       f"👤 Твои карты: {hand_to_str(player_hand)} = **{player_sum}**\n"
                       f"🤵 Карты дилера: {dealer_cards_str} = **{dealer_sum}**\n\n"
                       f"{result_text}")
                bot.edit_message_text(msg, call.message.chat.id, call.message.message_id, parse_mode='Markdown')
                
                clear_game(user_id)
                bot.answer_callback_query(call.id)
    
    # Рулетка
    elif data.startswith('roulette_type_'):
        game = user.get('game')
        if game and game['type'] == 'roulette' and game.get('stage') == 'choosing_roulette_bet':
            bet = game['bet']
            bet_type = data.replace('roulette_type_', '')
            
            if bet_type in ['red', 'black', 'zero']:
                number, color = roulette_spin()
                
                if bet_type == 'red':
                    win, mult = roulette_result(bet, 'color', 'red', number, color)
                elif bet_type == 'black':
                    win, mult = roulette_result(bet, 'color', 'black', number, color)
                else:
                    win, mult = roulette_result(bet, 'straight', 0, number, color)
                
                if win > 0:
                    user['balance'] += win
                    # Обновляем статистику
                    user['total_wins'] = user.get('total_wins', 0) + 1
                    user['win_streak'] = user.get('win_streak', 0) + 1
                    result_text = f"🎉 Выпало {number} {get_color_emoji(color)}! Ты выиграл {win} кредитов"
                    if mult > 0:
                        result_text += f" (x{mult})"
                else:
                    result_text = f"❌ Выпало {number} {get_color_emoji(color)}. Ты проиграл {bet} кредитов."
                    user['total_losses'] = user.get('total_losses', 0) + 1
                    user['win_streak'] = 0
                
                user['max_win_streak'] = max(user.get('max_win_streak', 0), user['win_streak'])
                save_data()
                
                result_text += f"\n💰 Новый баланс: {user['balance']}"
                
                bot.edit_message_text(result_text, call.message.chat.id, call.message.message_id)
                clear_game(user_id)
                bot.answer_callback_query(call.id)
            
            elif bet_type in ['even', 'odd']:
                number, color = roulette_spin()
                win, mult = roulette_result(bet, 'even_odd', bet_type, number, color)
                
                if win > 0:
                    user['balance'] += win
                    # Обновляем статистику
                    user['total_wins'] = user.get('total_wins', 0) + 1
                    user['win_streak'] = user.get('win_streak', 0) + 1
                    result_text = f"🎉 Выпало {number} {get_color_emoji(color)}! Ты выиграл {win} кредитов (x{mult})"
                else:
                    result_text = f"❌ Выпало {number} {get_color_emoji(color)}. Ты проиграл {bet} кредитов."
                    user['total_losses'] = user.get('total_losses', 0) + 1
                    user['win_streak'] = 0
                
                user['max_win_streak'] = max(user.get('max_win_streak', 0), user['win_streak'])
                save_data()
                
                result_text += f"\n💰 Новый баланс: {user['balance']}"
                bot.edit_message_text(result_text, call.message.chat.id, call.message.message_id)
                clear_game(user_id)
                bot.answer_callback_query(call.id)
            
            elif bet_type in ['1-18', '19-36']:
                number, color = roulette_spin()
                win, mult = roulette_result(bet, 'range', bet_type, number, color)
                
                if win > 0:
                    user['balance'] += win
                    # Обновляем статистику
                    user['total_wins'] = user.get('total_wins', 0) + 1
                    user['win_streak'] = user.get('win_streak', 0) + 1
                    result_text = f"🎉 Выпало {number} {get_color_emoji(color)}! Ты выиграл {win} кредитов (x{mult})"
                else:
                    result_text = f"❌ Выпало {number} {get_color_emoji(color)}. Ты проиграл {bet} кредитов."
                    user['total_losses'] = user.get('total_losses', 0) + 1
                    user['win_streak'] = 0
                
                user['max_win_streak'] = max(user.get('max_win_streak', 0), user['win_streak'])
                save_data()
                
                result_text += f"\n💰 Новый баланс: {user['balance']}"
                bot.edit_message_text(result_text, call.message.chat.id, call.message.message_id)
                clear_game(user_id)
                bot.answer_callback_query(call.id)
            
            elif bet_type in ['1st', '2nd', '3rd']:
                number, color = roulette_spin()
                win, mult = roulette_result(bet, 'dozen', bet_type, number, color)
                
                if win > 0:
                    user['balance'] += win
                    # Обновляем статистику
                    user['total_wins'] = user.get('total_wins', 0) + 1
                    user['win_streak'] = user.get('win_streak', 0) + 1
                    result_text = f"🎉 Выпало {number} {get_color_emoji(color)}! Ты выиграл {win} кредитов (x{mult})"
                else:
                    result_text = f"❌ Выпало {number} {get_color_emoji(color)}. Ты проиграл {bet} кредитов."
                    user['total_losses'] = user.get('total_losses', 0) + 1
                    user['win_streak'] = 0
                
                user['max_win_streak'] = max(user.get('max_win_streak', 0), user['win_streak'])
                save_data()
                
                result_text += f"\n💰 Новый баланс: {user['balance']}"
                bot.edit_message_text(result_text, call.message.chat.id, call.message.message_id)
                clear_game(user_id)
                bot.answer_callback_query(call.id)
            
            elif bet_type == 'straight':
                markup = types.InlineKeyboardMarkup(row_width=6)
                buttons = []
                for num in range(0, 37):
                    buttons.append(types.InlineKeyboardButton(str(num), callback_data=f"roulette_number_{num}"))
                rows = [buttons[i:i+6] for i in range(0, len(buttons), 6)]
                for row in rows:
                    markup.add(*row)
                bot.edit_message_text("🎰 Выбери число от 0 до 36:", call.message.chat.id, call.message.message_id, reply_markup=markup)
                user['game']['stage'] = 'choosing_roulette_number'
                save_data()
                bot.answer_callback_query(call.id)
    
    elif data.startswith('roulette_number_'):
        game = user.get('game')
        if game and game['type'] == 'roulette' and game.get('stage') == 'choosing_roulette_number':
            bet = game['bet']
            chosen_number = int(data.replace('roulette_number_', ''))
            number, color = roulette_spin()
            win, mult = roulette_result(bet, 'straight', chosen_number, number, color)
            
            if win > 0:
                user['balance'] += win
                # Обновляем статистику
                user['total_wins'] = user.get('total_wins', 0) + 1
                user['win_streak'] = user.get('win_streak', 0) + 1
                result_text = f"🎉 Выпало {number} {get_color_emoji(color)}! Ты угадал число {chosen_number}!\n💰 Ты выиграл {win} кредитов (x{mult})"
            else:
                result_text = f"❌ Выпало {number} {get_color_emoji(color)}. Ты не угадал число {chosen_number}.\n💰 Ты проиграл {bet} кредитов."
                user['total_losses'] = user.get('total_losses', 0) + 1
                user['win_streak'] = 0
            
            user['max_win_streak'] = max(user.get('max_win_streak', 0), user['win_streak'])
            save_data()
            
            result_text += f"\n💰 Новый баланс: {user['balance']}"
            bot.edit_message_text(result_text, call.message.chat.id, call.message.message_id)
            clear_game(user_id)
            bot.answer_callback_query(call.id)
    
    # Кланы
    elif data == 'clan_stats':
        clan_name = user.get('clan')
        if clan_name and clan_name in clans:
            show_clan_info(call.message.chat.id, clan_name)
        bot.answer_callback_query(call.id)
    
    elif data == 'clan_leave':
        leave_clan(call.message, user_id)
        bot.answer_callback_query(call.id)
    
    elif data == 'clan_refresh':
        show_clan_menu(call.message.chat.id, user_id)
        bot.delete_message(call.message.chat.id, call.message.message_id)
        bot.answer_callback_query(call.id)
    
    elif data == 'clan_treasury':
        bot.answer_callback_query(call.id, "🚧 Казна клана в разработке")
    
    elif data == 'clan_chat':
        bot.send_message(call.message.chat.id, 
                        "💬 Клановый чат:\n"
                        "Отправить сообщение: /clan chat [текст]")
        bot.answer_callback_query(call.id)
    
    # Банк
    elif data.startswith('bank_'):
        bank_handlers(call, user_id, user)
    
    # Маркет
    elif data.startswith('market_'):
        market_handlers(call, user_id, user)

def bank_handlers(call, user_id, user):
    data = call.data
    bank = user.get('bank', {'balance': 0, 'history': []})
    
    if data == 'bank_balance':
        text = (f"🏦 **Твой банк**\n\n"
                f"💰 Основной баланс: {user['balance']} кредитов\n"
                f"🏦 На депозите: {bank['balance']} кредитов")
        bot.edit_message_text(text, call.message.chat.id, call.message.message_id, parse_mode='Markdown')
        markup = types.InlineKeyboardMarkup()
        markup.add(types.InlineKeyboardButton("◀️ Назад", callback_data="bank_back"))
        bot.edit_message_reply_markup(call.message.chat.id, call.message.message_id, reply_markup=markup)
        bot.answer_callback_query(call.id)
    
    elif data == 'bank_deposit':
        user['game'] = {'type': 'bank', 'stage': 'deposit'}
        save_data()
        bot.edit_message_text("📥 Введите сумму для пополнения (можно использовать к и кк, например: 100к, 5кк):", 
                             call.message.chat.id, call.message.message_id)
        bot.answer_callback_query(call.id)
    
    elif data == 'bank_withdraw':
        user['game'] = {'type': 'bank', 'stage': 'withdraw'}
        save_data()
        bot.edit_message_text("📤 Введите сумму для снятия (можно использовать к и кк, например: 100к, 5кк):", 
                             call.message.chat.id, call.message.message_id)
        bot.answer_callback_query(call.id)
    
    elif data == 'bank_history':
        history = bank.get('history', [])
        if not history:
            text = "📜 История операций пуста."
        else:
            text = "📜 **Последние операции:**\n\n" + "\n".join(history)
        bot.edit_message_text(text, call.message.chat.id, call.message.message_id, parse_mode='Markdown')
        markup = types.InlineKeyboardMarkup()
        markup.add(types.InlineKeyboardButton("◀️ Назад", callback_data="bank_back"))
        bot.edit_message_reply_markup(call.message.chat.id, call.message.message_id, reply_markup=markup)
        bot.answer_callback_query(call.id)
    
    elif data == 'bank_exit':
        bot.delete_message(call.message.chat.id, call.message.message_id)
        if user.get('game') and user['game'].get('type') == 'bank':
            user['game'] = None
            save_data()
        bot.answer_callback_query(call.id)
    
    elif data == 'bank_back':
        show_bank_menu(call.message.chat.id, user_id)
        bot.delete_message(call.message.chat.id, call.message.message_id)
        bot.answer_callback_query(call.id)

def market_handlers(call, user_id, user):
    data = call.data
    
    if data == 'market_collection':
        show_collection(call.message.chat.id, user_id)
        bot.answer_callback_query(call.id)
    
    elif data == 'market_back':
        show_market_menu(call.message.chat.id, user_id)
        bot.delete_message(call.message.chat.id, call.message.message_id)
        bot.answer_callback_query(call.id)
    
    elif data == 'market_exit':
        bot.delete_message(call.message.chat.id, call.message.message_id)
        bot.answer_callback_query(call.id)
    
    elif data.startswith('market_buy_'):
        beaver_id = data.replace('market_buy_', '')
        success, message_text = buy_beaver(user_id, beaver_id)
        bot.answer_callback_query(call.id, message_text)
        
        if success:
            bot.delete_message(call.message.chat.id, call.message.message_id)
            show_market_menu(call.message.chat.id, user_id)

# ====================== ЗАПУСК ======================
if __name__ == '__main__':
    load_data()
    
    # Запускаем фоновые задачи
    def background_tasks():
        while True:
            time.sleep(60)
            
            # Обновляем цены акций каждый час
            if int(time.time()) % 3600 < 60:
                update_stock_prices()
            
            # Проводим лотерею
            if time.time() >= lottery.get('next_draw', 0):
                run_lottery_draw()
            
            # Проверяем турниры
            for tournament in tournaments:
                if tournament['status'] == 'registering' and time.time() >= tournament['start_time']:
                    start_tournament(tournament['id'])
            
            # Сохраняем данные
            save_data()
    
    import threading
    bg_thread = threading.Thread(target=background_tasks, daemon=True)
    bg_thread.start()
    
    print("🚀 Бот запущен с новыми функциями:")
    print("✅ Мины как в @gminesbot - поле 5x5, динамические множители")
    print("✅ Плинко с правильными шансами: Easy 75/25, Medium 50/50, Hard 20/80")
    print("✅ Краш с поддержкой ставок: 100к = 100 000, 5кк = 5 000 000")
    print("✅ Убрана система доната")
    print("✅ Добавлены новые игры: Дартс, Джекпот, Покер на костях")
    print("✅ Добавлены новые системы: Биржа, Лотерея, Дуэли, Турниры")
    print("✅ Добавлены: Достижения, Ежедневный бонус, Профиль, Настройки")
    print("✅ Добавлены: Подарки, 2FA, Клановый чат")
    print("✅ Добавлены: Тотализатор, ELO рейтинг, Партнёрская программа")
    print(f"👥 Загружено пользователей: {len(users)}")
    print(f"👥 Загружено кланов: {len(clans)}")
    print(f"💼 Загружено бизнесов: {len(businesses)}")
    bot.infinity_polling()