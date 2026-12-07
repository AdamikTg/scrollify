"""Build structured multi-section, multi-lesson Duolingo-inspired curriculum for Scrollify.

Generates:
  - content/ru_en/curriculum.json  (Russian UI -> Learning English: 5 Sections, 16 Topics, 80+ Lessons)
  - content/en_ru/curriculum.json  (English UI -> Learning Russian: 3 Sections, 6 Topics, 30 Lessons)

Every topic teaches BEFORE testing:
  Lesson 1: Vocabulary Introduction (word_teach batch + gentle check)
  Lesson 2: Grammar Rule Explanation (grammar_teach visual blocks + guided application)
  Lesson 3: Diverse Word & Sentence Practice (varied formats, never two identical back-to-back)
  Lesson 4: Context, Listening, Dialogue & Error Correction Practice
  Lesson 5: Knowledge Checkpoint (no hints, pass >= 70% unlocks next topic)
  Lesson 6 (on core topics): Adaptive Review of Weak Words & SRS Items
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent


def _word(
    key: str,
    word: str,
    translation: str,
    ipa: str,
    example: str,
    example_ru: str,
    image: str | None = None,
) -> dict[str, Any]:
    return {
        "key": key,
        "word": word,
        "translation": translation,
        "ipa": ipa,
        "example": example,
        "example_ru": example_ru,
        "image": image,
    }


def _grammar(
    rule_id: str,
    title: str,
    subtitle: str,
    summary: str,
    table: list[dict[str, str]],
    examples: list[dict[str, str]],
    contrast_tip: str,
) -> dict[str, Any]:
    return {
        "id": rule_id,
        "title": title,
        "subtitle": subtitle,
        "summary": summary,
        "table": table,
        "examples": examples,
        "contrast_tip": contrast_tip,
    }


def build_ru_en_curriculum() -> dict[str, Any]:
    sections: list[dict[str, Any]] = [
        {
            "id": "sec_1_basics",
            "order": 1,
            "cefr": "A1",
            "title": "Раздел 1. Основы английского",
            "subtitle": "Первые слова, знакомство, местоимения и глагол To Be",
            "accent": "#557DB5",
            "topics": [
                {
                    "id": "greetings",
                    "order": 1,
                    "icon_key": "daily_life",
                    "image": "/assets/cards/friends_cafe.png",
                    "title": "Приветствия и вежливость",
                    "title_target": "Greetings & Politeness",
                    "description": "Поздоровайся, представься и поблагодари собеседника в любой ситуации.",
                    "words": [
                        _word("hello", "hello", "привет / здравствуйте", "/həˈləʊ/", "Hello! Nice to meet you.", "Привет! Приятно познакомиться.", "/assets/cards/friends_cafe.png"),
                        _word("good_morning", "good morning", "доброе утро", "/ɡʊd ˈmɔːnɪŋ/", "Good morning! How are you today?", "Доброе утро! Как ты сегодня?", "/assets/cards/alarm_clock.png"),
                        _word("please", "please", "пожалуйста (просьба)", "/pliːz/", "One coffee, please.", "Один кофе, пожалуйста.", "/assets/cards/apple_coffee.png"),
                        _word("thank_you", "thank you", "спасибо", "/ˈθæŋk juː/", "Thank you for your help!", "Спасибо за помощь!", "/assets/cards/friends_cafe.png"),
                        _word("excuse_me", "excuse me", "извините (обращение)", "/ɪkˈskjuːz miː/", "Excuse me, where is the metro?", "Извините, где находится метро?"),
                        _word("goodbye", "goodbye", "до свидания", "/ɡʊdˈbaɪ/", "Goodbye! See you tomorrow.", "До свидания! Увидимся завтра."),
                    ],
                    "grammar_rules": [
                        _grammar(
                            "rule_greetings_register",
                            "Вежливые формулы в английском",
                            "Неформальное и вежливое общение",
                            "В английском вежливость встроена в короткие фразы: «please» добавляют в конец просьбы, а «excuse me» говорят, когда обращаются к незнакомцу.",
                            [
                                {"left": "Hi / Hello", "right": "Привет / Здравствуйте"},
                                {"left": "Please", "right": "Пожалуйста (в просьбе)"},
                                {"left": "Excuse me", "right": "Извините (привлечь внимание)"},
                                {"left": "Sorry", "right": "Простите (если ошибся)"},
                            ],
                            [
                                {"en": "Excuse me, is this seat free?", "ru": "Извините, это место свободно?", "highlight": "Excuse me"},
                                {"en": "A cup of tea, please.", "ru": "Чашку чая, пожалуйста.", "highlight": "please"},
                                {"en": "Sorry, I am late!", "ru": "Простите, я опоздал!", "highlight": "Sorry"},
                            ],
                            "Не путай «Excuse me» и «Sorry»: «Excuse me» используют ДО вопроса или просьбы, а «Sorry» — когда извиняются за ошибку.",
                        )
                    ],
                    "dialogue": {
                        "contact": "Emma",
                        "avatar": "/assets/avatars/avatar_1.png",
                        "status": "в сети",
                        "messages": [
                            {"from": "them", "text": "Good morning! Welcome to our coffee shop.", "ru": "Доброе утро! Добро пожаловать в нашу кофейню."},
                            {"from": "them", "text": "What would you like to order?", "ru": "Что бы вы хотели заказать?"},
                        ],
                        "options": [
                            "Hello! One coffee, please.",
                            "Goodbye! Yesterday was Monday.",
                            "Sorry, my chair is wooden.",
                        ],
                        "correct": "Hello! One coffee, please.",
                        "explanation_correct": "Отлично! Приветствие «Hello!» и вежливое «please» в конце заказа звучат естественно.",
                        "explanation_wrong": "Для вежливого заказа начни с приветствия и добавь «please»: «Hello! One coffee, please.»",
                    },
                    "error_task": {
                        "sentence": "Sorry, where is the nearest bus stop?",
                        "wrong_part": "Sorry",
                        "correct_sentence": "Excuse me, where is the nearest bus stop?",
                        "options": [
                            "Excuse me, where is the nearest bus stop?",
                            "Goodbye, where is the nearest bus stop?",
                            "Thank you, where is the nearest bus stop?",
                        ],
                        "explanation": "Чтобы вежливо обратиться к прохожему с вопросом, говорят «Excuse me», а не «Sorry».",
                    },
                },
                {
                    "id": "pronouns_to_be",
                    "order": 2,
                    "icon_key": "grammar",
                    "image": "/assets/cards/glasses_book.png",
                    "title": "Местоимения и глагол To Be",
                    "title_target": "Pronouns & To Be",
                    "description": "Научись говорить о себе и других: I am, you are, he/she is.",
                    "words": [
                        _word("i_pron", "I", "я", "/aɪ/", "I am a student.", "Я студент.", "/assets/cards/glasses_book.png"),
                        _word("you_pron", "you", "ты / вы", "/juː/", "You are very kind.", "Ты очень добрый."),
                        _word("he_pron", "he", "он", "/hiː/", "He is my friend.", "Он мой друг."),
                        _word("she_pron", "she", "она", "/ʃiː/", "She is a doctor.", "Она врач."),
                        _word("we_pron", "we", "мы", "/wiː/", "We are ready to start.", "Мы готовы начать."),
                        _word("they_pron", "they", "они", "/ðeɪ/", "They are from London.", "Они из Лондона."),
                    ],
                    "grammar_rules": [
                        _grammar(
                            "rule_to_be_present",
                            "Глагол To Be (am / is / are)",
                            "Связка, которую нельзя пропускать",
                            "В русском мы говорим «Я студент», а в английском обязательно нужен глагол-связка «to be». Его форма зависит от подлежащего.",
                            [
                                {"left": "I", "right": "am (I'm)"},
                                {"left": "He / She / It", "right": "is (He's / She's)"},
                                {"left": "You / We / They", "right": "are (You're / We're)"},
                            ],
                            [
                                {"en": "I am happy today.", "ru": "Я счастлив сегодня.", "highlight": "am"},
                                {"en": "She is a great teacher.", "ru": "Она отличный преподаватель.", "highlight": "is"},
                                {"en": "We are at home now.", "ru": "Мы сейчас дома.", "highlight": "are"},
                            ],
                            "С «he / she / it» всегда используется «is», а с «you / we / they» — «are». Никогда не говори «She are» или «I is».",
                        )
                    ],
                    "dialogue": {
                        "contact": "Liam",
                        "avatar": "/assets/avatars/avatar_2.png",
                        "status": "в сети",
                        "messages": [
                            {"from": "them", "text": "Hi! Are you new in our English group?", "ru": "Привет! Ты новенький в нашей группе английского?"},
                        ],
                        "options": [
                            "Yes, I am! Nice to meet you.",
                            "Yes, I is! Nice to meet you.",
                            "Yes, I are! Nice to meet you.",
                        ],
                        "correct": "Yes, I am! Nice to meet you.",
                        "explanation_correct": "Верно! С местоимением «I» всегда используется форма «am».",
                        "explanation_wrong": "Запомни связку: с «I» всегда ставим «am» → «Yes, I am!».",
                    },
                    "error_task": {
                        "sentence": "She are my best friend from school.",
                        "wrong_part": "are",
                        "correct_sentence": "She is my best friend from school.",
                        "options": [
                            "She is my best friend from school.",
                            "She am my best friend from school.",
                            "She be my best friend from school.",
                        ],
                        "explanation": "Для единственного числа третьего лица (he / she / it) нужна форма «is».",
                    },
                },
                {
                    "id": "basic_words",
                    "order": 3,
                    "icon_key": "objects",
                    "image": "/assets/cards/backpack.png",
                    "title": "Простые слова и артикли",
                    "title_target": "Basic Words & Articles",
                    "description": "Вещи, которые окружают тебя каждый день, и простое правило a / an / the.",
                    "words": [
                        _word("book", "book", "книга", "/bʊk/", "This is an interesting book.", "Это интересная книга.", "/assets/cards/glasses_book.png"),
                        _word("backpack", "backpack", "рюкзак", "/ˈbækpæk/", "My keys are in the backpack.", "Мои ключи в рюкзаке.", "/assets/cards/backpack.png"),
                        _word("umbrella", "umbrella", "зонт", "/ʌmˈbrelə/", "Take an umbrella, it is raining.", "Возьми зонт, идёт дождь.", "/assets/cards/umbrella_rain.png"),
                        _word("apple", "apple", "яблоко", "/ˈæpl/", "I eat an apple every morning.", "Я ем яблоко каждое утро.", "/assets/cards/apple_coffee.png"),
                        _word("bottle", "bottle", "бутылка", "/ˈbɒtl/", "Here is a glass bottle of water.", "Вот стеклянная бутылка воды.", "/assets/cards/glass_bottle.png"),
                        _word("chair", "chair", "стул", "/tʃeə/", "The wooden chair is near the window.", "Деревянный стул стоит у окна.", "/assets/cards/wooden_chair.png"),
                    ],
                    "grammar_rules": [
                        _grammar(
                            "rule_articles_a_an_the",
                            "Артикли a / an / the",
                            "Как выбрать правильный артикль перед существительным",
                            "Перед исчисляемым предметом в единственном числе в английском ставят артикль: «a» перед согласным звуком, «an» перед гласным звуком, а «the» — когда предмет уже конкретный и знакомый.",
                            [
                                {"left": "a + согласный звук", "right": "a book, a chair, a bottle"},
                                {"left": "an + гласный звук", "right": "an apple, an umbrella"},
                                {"left": "the (конкретный)", "right": "the book on the table"},
                            ],
                            [
                                {"en": "I have a backpack and an umbrella.", "ru": "У меня есть рюкзак и зонт.", "highlight": "an umbrella"},
                                {"en": "Please give me the book on the desk.", "ru": "Пожалуйста, дай мне книгу со стола.", "highlight": "the book"},
                            ],
                            "Выбирай «an» по ЗВУКУ, а не просто букве: an apple (/æ/), an umbrella (/ʌ/).",
                        )
                    ],
                    "dialogue": {
                        "contact": "Sofia",
                        "avatar": "/assets/avatars/avatar_3.png",
                        "status": "в сети",
                        "messages": [
                            {"from": "them", "text": "It looks rainy outside! Did you pack everything?", "ru": "На улице похоже на дождь! Ты всё сложил?"},
                        ],
                        "options": [
                            "Yes, I have an umbrella in my backpack.",
                            "Yes, I have a umbrella in my backpack.",
                            "Yes, an chair is in my backpack.",
                        ],
                        "correct": "Yes, I have an umbrella in my backpack.",
                        "explanation_correct": "Точно! Слово «umbrella» начинается с гласного звука /ʌ/, поэтому нужен артикль «an».",
                        "explanation_wrong": "Перед гласным звуком в «umbrella» ставится «an»: «an umbrella».",
                    },
                    "error_task": {
                        "sentence": "She eats a apple during her break.",
                        "wrong_part": "a apple",
                        "correct_sentence": "She eats an apple during her break.",
                        "options": [
                            "She eats an apple during her break.",
                            "She eats are apple during her break.",
                            "She eats am apple during her break.",
                        ],
                        "explanation": "Слово «apple» начинается с гласного звука /æ/, поэтому перед ним ставим «an».",
                    },
                },
            ],
        },
        {
            "id": "sec_2_people",
            "order": 2,
            "cefr": "A1–A2",
            "title": "Раздел 2. Люди и семья",
            "subtitle": "Семья, друзья, внешность, характер и притяжательные местоимения",
            "accent": "#2E9B6B",
            "topics": [
                {
                    "id": "family",
                    "order": 4,
                    "icon_key": "family",
                    "image": "/assets/cards/happy_family.png",
                    "title": "Семья",
                    "title_target": "Family",
                    "description": "Выучи слова о близких, притяжательные местоимения (my, his, her) и расскажи о своей семье.",
                    "has_adaptive_review": True,
                    "words": [
                        _word("mother", "mother", "мама", "/ˈmʌðə/", "This is my mother.", "Это моя мама.", "/assets/cards/happy_family.png"),
                        _word("father", "father", "папа", "/ˈfɑːðə/", "This is his father.", "Это его папа.", "/assets/cards/happy_family.png"),
                        _word("sister", "sister", "сестра", "/ˈsɪstə/", "My sister lives in Madrid.", "Моя сестра живёт в Мадриде."),
                        _word("brother", "brother", "брат", "/ˈbrʌðə/", "Her brother plays football.", "Её брат играет в футбол."),
                        _word("parents", "parents", "родители", "/ˈpeərənts/", "Our parents love travelling.", "Наши родители любят путешествовать.", "/assets/cards/happy_family.png"),
                        _word("sibling", "sibling", "брат или сестра", "/ˈsɪblɪŋ/", "Do you have any siblings?", "У тебя есть братья или сёстры?"),
                    ],
                    "grammar_rules": [
                        _grammar(
                            "rule_possessives",
                            "Притяжательные местоимения",
                            "My / Your / His / Her / Our / Their",
                            "Чтобы сказать, кому принадлежит предмет или чей это родственник, используй притяжательное местоимение перед существительным. Оно не меняется по роду или числу существительного!",
                            [
                                {"left": "My", "right": "мой / моя / мои"},
                                {"left": "Your", "right": "твой / ваш"},
                                {"left": "His", "right": "его"},
                                {"left": "Her", "right": "её"},
                                {"left": "Our / Their", "right": "наш / их"},
                            ],
                            [
                                {"en": "This is my mother.", "ru": "Это моя мама.", "highlight": "my"},
                                {"en": "This is his father.", "ru": "Это его отец.", "highlight": "his"},
                                {"en": "Her sister is very friendly.", "ru": "Её сестра очень дружелюбная.", "highlight": "Her"},
                            ],
                            "В отличие от русского, «my» одинаково для «my brother», «my sister» и «my parents». Не путай «his» (его) и «her» (её)!",
                        )
                    ],
                    "dialogue": {
                        "contact": "Maya",
                        "avatar": "/assets/avatars/avatar_4.png",
                        "status": "в сети",
                        "messages": [
                            {"from": "them", "text": "Are you free this Sunday? We could go to the park!", "ru": "Ты свободен в это воскресенье? Могли бы сходить в парк!"},
                        ],
                        "options": [
                            "Sorry, my parents and sister are visiting me on Sunday!",
                            "Yes, her brother is a green umbrella.",
                            "No, I am an apple on Sunday.",
                        ],
                        "correct": "Sorry, my parents and sister are visiting me on Sunday!",
                        "explanation_correct": "Отличный ответ! Ты естественно использовал слова «parents», «sister» и притяжательное «my».",
                        "explanation_wrong": "По смыслу подходит вежливый ответ про визит семьи: «Sorry, my parents and sister are visiting me on Sunday!»",
                    },
                    "error_task": {
                        "sentence": "This is Anna, and his brother works at a cafe.",
                        "wrong_part": "his",
                        "correct_sentence": "This is Anna, and her brother works at a cafe.",
                        "options": [
                            "This is Anna, and her brother works at a cafe.",
                            "This is Anna, and my brother works at a cafe.",
                            "This is Anna, and she brother works at a cafe.",
                        ],
                        "explanation": "Речь идёт о брате Анны (девушки), поэтому нужно «her brother» (её брат), а не «his» или «she».",
                    },
                },
                {
                    "id": "friends",
                    "order": 5,
                    "icon_key": "friends",
                    "image": "/assets/cards/friends_cafe.png",
                    "title": "Друзья и встречи",
                    "title_target": "Friends & Hangouts",
                    "description": "Договаривайся о встречах, общайся с друзьями и строй простые вопросы с Do / Does.",
                    "words": [
                        _word("friend", "friend", "друг / подруга", "/frend/", "Alex is my close friend.", "Алекс — мой близкий друг.", "/assets/cards/friends_cafe.png"),
                        _word("meet", "meet", "встречаться", "/miːt/", "Let's meet at the cafe at six.", "Давай встретимся в кафе в шесть."),
                        _word("together", "together", "вместе", "/təˈɡeðə/", "We often walk in the park together.", "Мы часто гуляем в парке вместе.", "/assets/cards/dog_park.png"),
                        _word("trust", "trust", "доверять", "/trʌst/", "I trust my best friend completely.", "Я полностью доверяю лучшему другу."),
                        _word("support", "support", "поддерживать", "/səˈpɔːt/", "Real friends always support each other.", "Настоящие друзья всегда поддерживают друг друга."),
                        _word("invite", "invite", "приглашать", "/ɪnˈvaɪt/", "Let's invite Tom to dinner.", "Давай пригласим Тома на ужин."),
                    ],
                    "grammar_rules": [
                        _grammar(
                            "rule_lets_and_do_questions",
                            "Предложения с Let's и вопросы с Do",
                            "Как позвать друга и задать вопрос",
                            "Чтобы предложить сделать что-то вместе, используй «Let's + глагол». А для вопроса в настоящем времени поставь «Do» перед «you / we / they».",
                            [
                                {"left": "Let's + глагол", "right": "Давай ... (Let's meet!)"},
                                {"left": "Do you + глагол?", "right": "Ты ...? (Do you want coffee?)"},
                                {"left": "Does he/she + глагол?", "right": "Он/она ...? (Does she live here?)"},
                            ],
                            [
                                {"en": "Let's meet after work!", "ru": "Давай встретимся после работы!", "highlight": "Let's meet"},
                                {"en": "Do you want to walk together?", "ru": "Ты хочешь погулять вместе?", "highlight": "Do you"},
                            ],
                            "После «Let's» и «Do / Does» глагол всегда стоит в начальной форме — без окончания -s и без частицы to!",
                        )
                    ],
                    "dialogue": {
                        "contact": "Max",
                        "avatar": "/assets/avatars/avatar_5.png",
                        "status": "в сети",
                        "messages": [
                            {"from": "them", "text": "Hey! I'm free tonight. Any plans?", "ru": "Привет! Я свободен сегодня вечером. Есть планы?"},
                        ],
                        "options": [
                            "Let's meet at the cafe together at seven!",
                            "Let's to meeting at the cafe yesterday!",
                            "Do he am a friend?",
                        ],
                        "correct": "Let's meet at the cafe together at seven!",
                        "explanation_correct": "Супер! «Let's meet» — идеальная живая конструкция, чтобы предложить встречу.",
                        "explanation_wrong": "После «Let's» ставится чистый глагол без «to»: «Let's meet at the cafe together at seven!»",
                    },
                    "error_task": {
                        "sentence": "Does you want to invite Sarah to the park?",
                        "wrong_part": "Does",
                        "correct_sentence": "Do you want to invite Sarah to the park?",
                        "options": [
                            "Do you want to invite Sarah to the park?",
                            "Are you want to invite Sarah to the park?",
                            "Is you want to invite Sarah to the park?",
                        ],
                        "explanation": "С местоимением «you» в вопросах Present Simple используется «Do», а не «Does».",
                    },
                },
                {
                    "id": "appearance",
                    "order": 6,
                    "icon_key": "appearance",
                    "image": "/assets/cards/jacket_coat.png",
                    "title": "Внешность и характер",
                    "title_target": "Appearance & Personality",
                    "description": "Описывай внешность, одежду и черты характера с конструкциями have got и прилагательными.",
                    "words": [
                        _word("tall", "tall", "высокий", "/tɔːl/", "My brother is very tall.", "Мой брат очень высокий."),
                        _word("friendly", "friendly", "дружелюбный", "/ˈfrendli/", "She has a friendly smile.", "У неё дружелюбная улыбка.", "/assets/cards/friends_cafe.png"),
                        _word("curly", "curly", "кудрявый", "/ˈkɜːli/", "He has curly brown hair.", "У него кудрявые каштановые волосы."),
                        _word("jacket", "jacket", "куртка", "/ˈdʒækɪt/", "He is wearing a warm jacket.", "На нём тёплая куртка.", "/assets/cards/jacket_coat.png"),
                        _word("sweater", "sweater", "свитер", "/ˈswetə/", "This wool sweater is very soft.", "Этот шерстяной свитер очень мягкий.", "/assets/cards/sweater_wool.png"),
                        _word("honest", "honest", "честный", "/ˈɒnɪst/", "I like honest people.", "Мне нравятся честные люди."),
                    ],
                    "grammar_rules": [
                        _grammar(
                            "rule_have_has_adjectives",
                            "Have / Has и порядок прилагательных",
                            "Как описывать внешность и характер",
                            "Для роста и характера используем «is» (She is tall and friendly), а для волос и глаз — «have / has» (She has curly hair). Прилагательное всегда стоит ПЕРЕД существительным.",
                            [
                                {"left": "I / You / We / They", "right": "have (brown eyes)"},
                                {"left": "He / She / It", "right": "has (curly hair)"},
                                {"left": "Прилаг. + сущ.", "right": "a warm jacket, friendly smile"},
                            ],
                            [
                                {"en": "She has curly hair and kind eyes.", "ru": "У неё кудрявые волосы и добрые глаза.", "highlight": "has"},
                                {"en": "He is tall and honest.", "ru": "Он высокий и честный.", "highlight": "is tall"},
                            ],
                            "Не переводи дословно «у него есть» через «at him is»: по-английски всегда «He has...».",
                        )
                    ],
                    "dialogue": {
                        "contact": "Kate",
                        "avatar": "/assets/avatars/avatar_6.png",
                        "status": "в сети",
                        "messages": [
                            {"from": "them", "text": "I'm at the station, how will I recognize your brother?", "ru": "Я на вокзале, как мне узнать твоего брата?"},
                        ],
                        "options": [
                            "He is tall and has curly hair and a blue jacket.",
                            "He have tall and is curly hair.",
                            "She am a wooden sweater.",
                        ],
                        "correct": "He is tall and has curly hair and a blue jacket.",
                        "explanation_correct": "Идеально! «He is tall» для роста и «has curly hair» для внешности.",
                        "explanation_wrong": "С «he» используем «is» перед прилагательным и «has» перед волосами/вещами.",
                    },
                    "error_task": {
                        "sentence": "My sister have curly hair and a warm sweater.",
                        "wrong_part": "have",
                        "correct_sentence": "My sister has curly hair and a warm sweater.",
                        "options": [
                            "My sister has curly hair and a warm sweater.",
                            "My sister are curly hair and a warm sweater.",
                            "My sister am curly hair and a warm sweater.",
                        ],
                        "explanation": "«My sister» — это «she» (3-е лицо ед. ч.), поэтому нужен глагол «has», а не «have».",
                    },
                },
            ],
        },
        {
            "id": "sec_3_daily",
            "order": 3,
            "cefr": "A2",
            "title": "Раздел 3. Повседневная жизнь",
            "subtitle": "Распорядок дня, дом, еда, покупки и уверенный Present Simple",
            "accent": "#D48A29",
            "topics": [
                {
                    "id": "daily_routine",
                    "order": 7,
                    "icon_key": "daily_life",
                    "image": "/assets/cards/alarm_clock.png",
                    "title": "Распорядок дня и время",
                    "title_target": "Daily Routine",
                    "description": "Рассказывай о привычках, утренних делах и времени в Present Simple.",
                    "has_adaptive_review": True,
                    "words": [
                        _word("wake_up", "wake up", "просыпаться", "/weɪk ʌp/", "I wake up at seven o'clock.", "Я просыпаюсь в семь часов.", "/assets/cards/alarm_clock.png"),
                        _word("breakfast", "breakfast", "завтрак", "/ˈbrekfəst/", "She makes breakfast every morning.", "Она готовит завтрак каждое утро.", "/assets/cards/apple_coffee.png"),
                        _word("commute", "commute", "ездить на работу", "/kəˈmjuːt/", "He commutes to work by bicycle.", "Он ездит на работу на велосипеде.", "/assets/cards/bicycle.png"),
                        _word("schedule", "schedule", "расписание", "/ˈʃedjuːl/", "My daily schedule is quite busy.", "Моё расписание на день довольно плотное."),
                        _word("relax", "relax", "отдыхать / расслабляться", "/rɪˈlæks/", "We relax in the evening with a book.", "Вечером мы отдыхаем с книгой.", "/assets/cards/glasses_book.png"),
                        _word("oversleep", "oversleep", "проспать", "/ˌəʊvəˈsliːp/", "Don't forget your alarm or you'll oversleep.", "Не забудь будильник, иначе проспишь.", "/assets/cards/alarm_clock.png"),
                    ],
                    "grammar_rules": [
                        _grammar(
                            "rule_present_simple_s",
                            "Present Simple: окончание -s",
                            "Привычки и регулярные действия",
                            "Для регулярных действий используй Present Simple. С «he / she / it» к глаголу обязательно добавляется окончание «-s» или «-es».",
                            [
                                {"left": "I / You / We / They", "right": "wake up, work, relax"},
                                {"left": "He / She / It", "right": "wakes up, works, relaxes"},
                                {"left": "Отрицание", "right": "don't / doesn't + глагол"},
                            ],
                            [
                                {"en": "I wake up at seven every day.", "ru": "Я просыпаюсь в семь каждый день.", "highlight": "wake up"},
                                {"en": "She wakes up at eight on Sundays.", "ru": "Она просыпается в восемь по воскресеньям.", "highlight": "wakes up"},
                                {"en": "He doesn't drink coffee at night.", "ru": "Он не пьёт кофе на ночь.", "highlight": "doesn't drink"},
                            ],
                            "Если уже есть «doesn't», окончание -s у основного глагола исчезает: «He doesn't wake up» (не «wakes»!).",
                        )
                    ],
                    "dialogue": {
                        "contact": "Daniel",
                        "avatar": "/assets/avatars/avatar_7.png",
                        "status": "в сети",
                        "messages": [
                            {"from": "them", "text": "What time do you usually start your morning?", "ru": "Во сколько обычно начинается твоё утро?"},
                        ],
                        "options": [
                            "I wake up at seven and have breakfast.",
                            "I wakes up at seven and having breakfast.",
                            "He don't wakes up at seven.",
                        ],
                        "correct": "I wake up at seven and have breakfast.",
                        "explanation_correct": "Верно! С «I» глагол в Present Simple стоит без окончания -s.",
                        "explanation_wrong": "С местоимением «I» окончание -s не нужно: «I wake up at seven and have breakfast.»",
                    },
                    "error_task": {
                        "sentence": "He wake up early and commutes by bike.",
                        "wrong_part": "wake",
                        "correct_sentence": "He wakes up early and commutes by bike.",
                        "options": [
                            "He wakes up early and commutes by bike.",
                            "He waking up early and commutes by bike.",
                            "He is wake up early and commutes by bike.",
                        ],
                        "explanation": "После «He» в Present Simple к глаголу добавляется -s: «He wakes up».",
                    },
                },
                {
                    "id": "home_objects",
                    "order": 8,
                    "icon_key": "materials",
                    "image": "/assets/cards/wooden_chair.png",
                    "title": "Дом и интерьер",
                    "title_target": "Home & Rooms",
                    "description": "Описывай комнаты и расположение вещей с помощью There is / There are.",
                    "words": [
                        _word("kitchen", "kitchen", "кухня", "/ˈkɪtʃɪn/", "There is a big table in the kitchen.", "На кухне стоит большой стол."),
                        _word("window", "window", "окно", "/ˈwɪndəʊ/", "Open the window for fresh air.", "Открой окно для свежего воздуха."),
                        _word("wooden", "wooden", "деревянный", "/ˈwʊdn/", "There is a wooden chair in the corner.", "В углу стоит деревянный стул.", "/assets/cards/wooden_chair.png"),
                        _word("shelf", "shelf", "полка", "/ʃelf/", "There are ten books on the shelf.", "На полке десять книг.", "/assets/cards/glasses_book.png"),
                        _word("cozy", "cozy", "уютный", "/ˈkəʊzi/", "Our living room feels very cozy.", "Наша гостиная очень уютная."),
                        _word("mirror", "mirror", "зеркало", "/ˈmɪrə/", "There is a round mirror in the hall.", "В прихожей есть круглое зеркало."),
                    ],
                    "grammar_rules": [
                        _grammar(
                            "rule_there_is_are",
                            "Конструкция There is / There are",
                            "Как сказать, что где-то что-то находится",
                            "Когда мы описываем комнату и говорим, что в ней есть, английское предложение начинается с «There is» (один предмет) или «There are» (несколько предметов).",
                            [
                                {"left": "There is + ед. число", "right": "There is a chair in the room."},
                                {"left": "There are + мн. число", "right": "There are two windows here."},
                                {"left": "Вопрос", "right": "Is there...? / Are there...?"},
                            ],
                            [
                                {"en": "There is a wooden chair near the desk.", "ru": "Возле стола есть деревянный стул.", "highlight": "There is"},
                                {"en": "There are many books on the shelf.", "ru": "На полке много книг.", "highlight": "There are"},
                            ],
                            "Выбор «is» или «are» зависит от ПЕРВОГО предмета после конструкции: «There is a lamp and two chairs».",
                        )
                    ],
                    "dialogue": {
                        "contact": "Olga",
                        "avatar": "/assets/avatars/avatar_1.png",
                        "status": "в сети",
                        "messages": [
                            {"from": "them", "text": "How is your new apartment? Is the living room bright?", "ru": "Как твоя новая квартира? Гостиная светлая?"},
                        ],
                        "options": [
                            "Yes! There are two big windows and a cozy kitchen.",
                            "Yes! There is two big windows and a cozy kitchen.",
                            "Yes! There am two big windows.",
                        ],
                        "correct": "Yes! There are two big windows and a cozy kitchen.",
                        "explanation_correct": "Отлично! Для множественного числа «two big windows» нужна конструкция «There are».",
                        "explanation_wrong": "«Two big windows» — множественное число, поэтому говорим «There are», а не «There is».",
                    },
                    "error_task": {
                        "sentence": "There is five books on the wooden shelf.",
                        "wrong_part": "There is",
                        "correct_sentence": "There are five books on the wooden shelf.",
                        "options": [
                            "There are five books on the wooden shelf.",
                            "There am five books on the wooden shelf.",
                            "There be five books on the wooden shelf.",
                        ],
                        "explanation": "Перед множественным числом «five books» используется «There are».",
                    },
                },
                {
                    "id": "food_drinks",
                    "order": 9,
                    "icon_key": "food",
                    "image": "/assets/cards/pizza_pasta.png",
                    "title": "Еда и напитки",
                    "title_target": "Food & Drinks",
                    "description": "Говори о продуктах и вкусах, различая исчисляемые и неисчисляемые (some / any).",
                    "words": [
                        _word("coffee", "coffee", "кофе", "/ˈkɒfi/", "I need some hot coffee.", "Мне нужно немного горячего кофе.", "/assets/cards/apple_coffee.png"),
                        _word("pasta", "pasta", "паста / макароны", "/ˈpæstə/", "We cooked fresh pasta for dinner.", "Мы приготовили свежую пасту на ужин.", "/assets/cards/pizza_pasta.png"),
                        _word("fresh", "fresh", "свежий", "/freʃ/", "This bread is warm and fresh.", "Этот хлеб тёплый и свежий."),
                        _word("tasty", "tasty", "вкусный", "/ˈteɪsti/", "The pizza is really tasty!", "Пицца очень вкусная!", "/assets/cards/pizza_pasta.png"),
                        _word("water", "water", "вода", "/ˈwɔːtə/", "Do you have any cold water?", "У тебя есть холодная вода?", "/assets/cards/glass_bottle.png"),
                        _word("hungry", "hungry", "голодный", "/ˈhʌŋɡri/", "I am hungry after the walk.", "Я голоден после прогулки."),
                    ],
                    "grammar_rules": [
                        _grammar(
                            "rule_some_any",
                            "Some и Any с продуктами",
                            "Утверждения, вопросы и отрицания",
                            "С неисчисляемыми продуктами (water, coffee, pasta) и множественным числом используй «some» в утверждениях и вежливых просьбах, а «any» — в обычных вопросах и отрицаниях.",
                            [
                                {"left": "some (утверждение)", "right": "I have some fresh apples."},
                                {"left": "any (отрицание)", "right": "There isn't any water left."},
                                {"left": "any (вопрос)", "right": "Do we have any coffee?"},
                            ],
                            [
                                {"en": "We have some tasty pasta in the kitchen.", "ru": "У нас на кухне есть вкусная паста.", "highlight": "some"},
                                {"en": "There isn't any milk in the fridge.", "ru": "В холодильнике совсем нет молока.", "highlight": "any"},
                            ],
                            "Исключение для вежливых предложений: «Would you like some coffee?» — здесь ставим «some», потому что предлагаем угощение.",
                        )
                    ],
                    "dialogue": {
                        "contact": "Lucas",
                        "avatar": "/assets/avatars/avatar_2.png",
                        "status": "в сети",
                        "messages": [
                            {"from": "them", "text": "I'm at the store! Do we need anything for dinner?", "ru": "Я в магазине! Нам нужно что-то купить к ужину?"},
                        ],
                        "options": [
                            "Yes, we don't have any pasta or fresh tomatoes.",
                            "Yes, we doesn't have some pasta.",
                            "No, I am a tasty bottle.",
                        ],
                        "correct": "Yes, we don't have any pasta or fresh tomatoes.",
                        "explanation_correct": "Отлично! В отрицании «we don't have» правильно использовано «any».",
                        "explanation_wrong": "В отрицательных предложениях с продуктами используется «any»: «we don't have any pasta».",
                    },
                    "error_task": {
                        "sentence": "We don't have some cold water in the bottle.",
                        "wrong_part": "some",
                        "correct_sentence": "We don't have any cold water in the bottle.",
                        "options": [
                            "We don't have any cold water in the bottle.",
                            "We don't have a cold water in the bottle.",
                            "We don't have many cold water in the bottle.",
                        ],
                        "explanation": "В отрицании «don't have» вместо «some» ставится «any».",
                    },
                },
                {
                    "id": "shopping_cafe",
                    "order": 10,
                    "icon_key": "cafe",
                    "image": "/assets/cards/apple_coffee.png",
                    "title": "Покупки и кафе",
                    "title_target": "Shopping & Cafes",
                    "description": "Делай заказ, спрашивай цену (How much / How many) и оплачивай покупки.",
                    "words": [
                        _word("menu", "menu", "меню", "/ˈmenjuː/", "Could I see the menu, please?", "Можно посмотреть меню, пожалуйста?", "/assets/cards/pizza_pasta.png"),
                        _word("bill", "bill", "счёт", "/bɪl/", "Can we have the bill, please?", "Можно нам счёт, пожалуйста?"),
                        _word("price", "price", "цена", "/praɪs/", "What is the price of this sweater?", "Какая цена у этого свитера?", "/assets/cards/sweater_wool.png"),
                        _word("discount", "discount", "скидка", "/ˈdɪskaʊnt/", "Is there a student discount?", "Есть ли скидка для студентов?"),
                        _word("receipt", "receipt", "чек", "/rɪˈsiːt/", "Keep your receipt just in case.", "Сохрани чек на всякий случай."),
                        _word("order", "order", "заказывать / заказ", "/ˈɔːdə/", "We are ready to order now.", "Мы готовы сделать заказ.", "/assets/cards/friends_cafe.png"),
                    ],
                    "grammar_rules": [
                        _grammar(
                            "rule_would_like_how_much",
                            "Would like и How much / How many",
                            "Вежливый заказ и вопросы о цене",
                            "Вместо резкого «I want» в кафе и магазинах говорят «I would like» (I'd like). Для цены и неисчисляемых спрашивают «How much», для штучных предметов — «How many».",
                            [
                                {"left": "I'd like + сущ./to...", "right": "Я бы хотел(а)..."},
                                {"left": "How much is it?", "right": "Сколько это стоит?"},
                                {"left": "How many + мн. ч.", "right": "Сколько штук? (How many cups?)"},
                            ],
                            [
                                {"en": "I'd like to order pasta and water.", "ru": "Я бы хотел заказать пасту и воду.", "highlight": "I'd like"},
                                {"en": "How much is this jacket?", "ru": "Сколько стоит эта куртка?", "highlight": "How much"},
                            ],
                            "Помни: «How much» всегда используется для денег и цены, даже если сумма большая!",
                        )
                    ],
                    "dialogue": {
                        "contact": "Barista",
                        "avatar": "/assets/avatars/avatar_3.png",
                        "status": "в сети",
                        "messages": [
                            {"from": "them", "text": "Hi! Are you ready to order?", "ru": "Привет! Вы готовы сделать заказ?"},
                        ],
                        "options": [
                            "Yes, I'd like one coffee, and how much is that pastry?",
                            "Yes, I'd like one coffee, and how many is that pastry?",
                            "Yes, give bill me discount now.",
                        ],
                        "correct": "Yes, I'd like one coffee, and how much is that pastry?",
                        "explanation_correct": "Прекрасно! Вежливое «I'd like» + правильный вопрос о цене «how much».",
                        "explanation_wrong": "Для вопроса о цене всегда используется «how much», а не «how many».",
                    },
                    "error_task": {
                        "sentence": "How many does this wool sweater cost?",
                        "wrong_part": "How many",
                        "correct_sentence": "How much does this wool sweater cost?",
                        "options": [
                            "How much does this wool sweater cost?",
                            "How often does this wool sweater cost?",
                            "How old does this wool sweater cost?",
                        ],
                        "explanation": "Стоимость всегда спрашивают через «How much», а не «How many».",
                    },
                },
            ],
        },
        {
            "id": "sec_4_travel",
            "order": 4,
            "cefr": "A2–B1",
            "title": "Раздел 4. Город и путешествия",
            "subtitle": "Ориентирование в городе, поездки, Past Simple и отели",
            "accent": "#7C5CBF",
            "topics": [
                {
                    "id": "city_transport",
                    "order": 11,
                    "icon_key": "transport",
                    "image": "/assets/cards/bicycle.png",
                    "title": "Город и транспорт",
                    "title_target": "City & Transport",
                    "description": "Спрашивай дорогу, выбирай транспорт и используй предлоги in / on / at / by.",
                    "words": [
                        _word("station", "station", "станция / вокзал", "/ˈsteɪʃn/", "The train leaves from the central station.", "Поезд отправляется с центрального вокзала.", "/assets/cards/suitcase_train.png"),
                        _word("bicycle", "bicycle", "велосипед", "/ˈbaɪsɪkl/", "Going by bicycle is faster in traffic.", "Ехать на велосипеде быстрее в пробках.", "/assets/cards/bicycle.png"),
                        _word("ticket", "ticket", "билет", "/ˈtɪkɪt/", "Where can I buy a bus ticket?", "Где я могу купить билет на автобус?"),
                        _word("turn_left", "turn left", "повернуть налево", "/tɜːn left/", "Turn left at the traffic lights.", "Поверни налево на светофоре."),
                        _word("platform", "platform", "платформа", "/ˈplætfɔːm/", "Our train is on platform five.", "Наш поезд на пятой платформе."),
                        _word("straight", "straight", "прямо", "/streɪt/", "Go straight for two blocks.", "Иди прямо два квартала."),
                    ],
                    "grammar_rules": [
                        _grammar(
                            "rule_transport_prepositions",
                            "Предлоги транспорта и маршрута",
                            "By train vs On foot",
                            "Чтобы сказать, на каком транспорте вы едете, ставь «by» БЕЗ артикля (by bus, by train, by bicycle). Единственное исключение — пешком: «on foot».",
                            [
                                {"left": "by + транспорт", "right": "by train, by bus, by bicycle"},
                                {"left": "on foot", "right": "пешком"},
                                {"left": "at / on (место)", "right": "at the station, on platform 3"},
                            ],
                            [
                                {"en": "We went to the airport by train.", "ru": "Мы поехали в аэропорт на поезде.", "highlight": "by train"},
                                {"en": "The museum is close, let's go on foot.", "ru": "Музей близко, пойдём пешком.", "highlight": "on foot"},
                            ],
                            "Не ставь артикль после «by»: правильно «by bus», а не «by the bus».",
                        )
                    ],
                    "dialogue": {
                        "contact": "Guide",
                        "avatar": "/assets/avatars/avatar_4.png",
                        "status": "в сети",
                        "messages": [
                            {"from": "them", "text": "Do you know how to get to the train station from here?", "ru": "Знаешь, как добраться отсюда до вокзала?"},
                        ],
                        "options": [
                            "Go straight, turn left, or take bus 5 — it's ten minutes on foot.",
                            "Go straight by foot and turn ticket.",
                            "The platform is eating a bicycle.",
                        ],
                        "correct": "Go straight, turn left, or take bus 5 — it's ten minutes on foot.",
                        "explanation_correct": "Чёткое и грамотное объяснение маршрута с верным «on foot»!",
                        "explanation_wrong": "Пешком — всегда «on foot», а указания маршрута начинаются с «Go straight / Turn left».",
                    },
                    "error_task": {
                        "sentence": "She goes to the university by foot every day.",
                        "wrong_part": "by foot",
                        "correct_sentence": "She goes to the university on foot every day.",
                        "options": [
                            "She goes to the university on foot every day.",
                            "She goes to the university in foot every day.",
                            "She goes to the university at foot every day.",
                        ],
                        "explanation": "Выражение «пешком» — устойчивое исключение: всегда «on foot».",
                    },
                },
                {
                    "id": "travel_airport",
                    "order": 12,
                    "icon_key": "travel",
                    "image": "/assets/cards/passport_plane.png",
                    "title": "Путешествия и аэропорт",
                    "title_target": "Travel & Airport",
                    "description": "Рассказывай о прошлых поездках в Past Simple и чувствуй себя уверенно в аэропорту.",
                    "has_adaptive_review": True,
                    "words": [
                        _word("passport", "passport", "паспорт", "/ˈpɑːspɔːt/", "Don't forget your passport at home.", "Не забудь паспорт дома.", "/assets/cards/passport_plane.png"),
                        _word("flight", "flight", "рейс / полёт", "/flaɪt/", "Our flight arrived on time.", "Наш рейс прибыл вовремя.", "/assets/cards/passport_plane.png"),
                        _word("luggage", "luggage", "багаж", "/ˈlʌɡɪdʒ/", "I packed light luggage for the trip.", "Я собрал лёгкий багаж в поездку.", "/assets/cards/suitcase_train.png"),
                        _word("boarding", "boarding pass", "посадочный талон", "/ˈbɔːdɪŋ pɑːs/", "Please show your boarding pass at the gate.", "Покажите посадочный талон у выхода."),
                        _word("delayed", "delayed", "задержанный", "/dɪˈleɪd/", "The flight was delayed by one hour.", "Рейс задержали на один час."),
                        _word("arrive", "arrive", "прибывать", "/əˈraɪv/", "We arrived in Rome last night.", "Мы прилетели в Рим вчера вечером."),
                    ],
                    "grammar_rules": [
                        _grammar(
                            "rule_past_simple",
                            "Past Simple (Прошедшее время)",
                            "Завершённые события в прошлом",
                            "Для завершённых событий в прошлом (yesterday, last week) к правильным глаголам добавляется «-ed» (arrived, packed), а для вопросов и отрицаний используется «did / didn't» + начальная форма.",
                            [
                                {"left": "Правильные (+ed)", "right": "arrive → arrived, pack → packed"},
                                {"left": "Неправильные", "right": "go → went, fly → flew, take → took"},
                                {"left": "Вопрос / Отрицание", "right": "Did you fly? / I didn't forget."},
                            ],
                            [
                                {"en": "We arrived in Rome yesterday.", "ru": "Мы прибыли в Рим вчера.", "highlight": "arrived"},
                                {"en": "Did you check your luggage?", "ru": "Ты сдал багаж?", "highlight": "Did you check"},
                            ],
                            "После «did» или «didn't» глагол возвращается в первую форму: «Did you arrive?» (не «arrived»!).",
                        )
                    ],
                    "dialogue": {
                        "contact": "Anna",
                        "avatar": "/assets/avatars/avatar_5.png",
                        "status": "в сети",
                        "messages": [
                            {"from": "them", "text": "How was your flight to Lisbon yesterday?", "ru": "Как прошёл твой вчерашний полёт в Лиссабон?"},
                        ],
                        "options": [
                            "It was smooth! We arrived on time and got our luggage quickly.",
                            "It were smooth! We did arrived on time.",
                            "Yes, tomorrow I flew yesterday.",
                        ],
                        "correct": "It was smooth! We arrived on time and got our luggage quickly.",
                        "explanation_correct": "Отлично! Прошедшее время «was», «arrived», «got» использовано без единой ошибки.",
                        "explanation_wrong": "С «it» в прошлом ставится «was», а после «did» никогда не добавляют «-ed».",
                    },
                    "error_task": {
                        "sentence": "Did you arrived at the airport before noon?",
                        "wrong_part": "arrived",
                        "correct_sentence": "Did you arrive at the airport before noon?",
                        "options": [
                            "Did you arrive at the airport before noon?",
                            "Did you arriving at the airport before noon?",
                            "Was you arrive at the airport before noon?",
                        ],
                        "explanation": "Вспомогательный глагол «Did» уже показывает прошедшее время — основной глагол остаётся в начальной форме «arrive».",
                    },
                },
                {
                    "id": "hotel_stays",
                    "order": 13,
                    "icon_key": "hotel",
                    "image": "/assets/cards/suitcase_train.png",
                    "title": "Отели и заселение",
                    "title_target": "Hotels & Stays",
                    "description": "Бронируй номер, уточняй детали и формулируй вежливые просьбы с Could / Would.",
                    "words": [
                        _word("reservation", "reservation", "бронь / бронирование", "/ˌrezəˈveɪʃn/", "I have a reservation under my name.", "У меня есть бронь на моё имя."),
                        _word("check_in", "check in", "заселяться", "/tʃek ɪn/", "We can check in after two o'clock.", "Мы можем заселиться после двух часов."),
                        _word("key_card", "key card", "ключ-карта", "/kiː kɑːd/", "Here is your room key card.", "Вот ваша ключ-карта от номера."),
                        _word("towel", "towel", "полотенце", "/ˈtaʊəl/", "Could we get an extra towel?", "Могли бы мы получить дополнительное полотенце?"),
                        _word("included", "included", "включено", "/ɪnˈkluːdɪd/", "Is breakfast included in the price?", "Завтрак включён в стоимость?"),
                        _word("quiet", "quiet", "тихий", "/ˈkwaɪət/", "We would prefer a quiet room.", "Мы бы предпочли тихий номер."),
                    ],
                    "grammar_rules": [
                        _grammar(
                            "rule_polite_could_would",
                            "Вежливые просьбы: Could / Would",
                            "Как общаться на ресепшене и в сервисе",
                            "«Could you...?» (Не могли бы вы...?) и «Could I have...?» (Можно мне...?) звучат намного мягче и вежливее, чем прямое «Give me».",
                            [
                                {"left": "Could you + глагол?", "right": "Не могли бы вы...?"},
                                {"left": "Could I have + сущ.?", "right": "Можно мне...?"},
                                {"left": "Would it be possible...?", "right": "Возможно ли...?"},
                            ],
                            [
                                {"en": "Could you check my reservation, please?", "ru": "Не могли бы вы проверить мою бронь?", "highlight": "Could you"},
                                {"en": "Could I have a quiet room?", "ru": "Можно мне тихий номер?", "highlight": "Could I have"},
                            ],
                            "После модальных глаголов «could / would» частица «to» НЕ ставится: «Could you help», не «Could you to help».",
                        )
                    ],
                    "dialogue": {
                        "contact": "Reception",
                        "avatar": "/assets/avatars/avatar_6.png",
                        "status": "в сети",
                        "messages": [
                            {"from": "them", "text": "Welcome to Harbor Hotel! How may I assist you?", "ru": "Добро пожаловать в отель Harbor! Чем я могу помочь?"},
                        ],
                        "options": [
                            "Hello! I have a reservation. Could I check in now?",
                            "Hello! Could I to checking in yesterday?",
                            "Give me key card towel quiet.",
                        ],
                        "correct": "Hello! I have a reservation. Could I check in now?",
                        "explanation_correct": "Очень естественно и вежливо! «Could I check in now?» — идеальная фраза для ресепшена.",
                        "explanation_wrong": "После «Could I» ставится начальная форма глагола без «to»: «Could I check in now?».",
                    },
                    "error_task": {
                        "sentence": "Could you to bring an extra towel to room 402?",
                        "wrong_part": "to bring",
                        "correct_sentence": "Could you bring an extra towel to room 402?",
                        "options": [
                            "Could you bring an extra towel to room 402?",
                            "Could you bringing an extra towel to room 402?",
                            "Could you brought an extra towel to room 402?",
                        ],
                        "explanation": "После «Could» частица «to» не используется — только чистый глагол «bring».",
                    },
                },
            ],
        },
        {
            "id": "sec_5_fluency",
            "order": 5,
            "cefr": "B1–B2",
            "title": "Раздел 5. Свободная речь и грамматика",
            "subtitle": "Present Perfect, модальные глаголы, планы и уверенные диалоги",
            "accent": "#C85A6A",
            "topics": [
                {
                    "id": "tenses_mastery",
                    "order": 14,
                    "icon_key": "clock_grammar",
                    "image": "/assets/cards/glasses_book.png",
                    "title": "Опыт и результат (Present Perfect)",
                    "title_target": "Present Perfect vs Past",
                    "description": "Пойми разницу между опытом/результатом сейчас (have done) и фактом в прошлом (did).",
                    "words": [
                        _word("already", "already", "уже", "/ɔːlˈredi/", "I have already finished the lesson.", "Я уже закончил урок."),
                        _word("yet", "yet", "ещё / пока (в вопросах и отрицаниях)", "/jet/", "Have you visited Paris yet?", "Ты уже побывал в Париже?"),
                        _word("ever", "ever", "когда-либо", "/ˈevə/", "Have you ever tried sushi?", "Ты когда-нибудь пробовал суши?"),
                        _word("experience", "experience", "опыт", "/ɪkˈspɪəriəns/", "It was an unforgettable experience.", "Это был незабываемый опыт."),
                        _word("improve", "improve", "улучшать", "/ɪmˈpruːv/", "My English has improved a lot.", "Мой английский сильно улучшился."),
                        _word("recently", "recently", "недавно", "/ˈriːsntli/", "We have recently started a new course.", "Мы недавно начали новый курс."),
                    ],
                    "grammar_rules": [
                        _grammar(
                            "rule_present_perfect",
                            "Present Perfect: have / has + V3",
                            "Когда важен результат СЕЙЧАС, а не дата",
                            "Используй Present Perfect (have/has + 3-я форма глагола), когда говоришь о жизненном опыте или результате к настоящему моменту — без точного времени в прошлом.",
                            [
                                {"left": "Опыт (ever / never)", "right": "Have you ever visited London?"},
                                {"left": "Результат (already / yet)", "right": "I have already finished."},
                                {"left": "Точное время → Past", "right": "I visited London in 2023."},
                            ],
                            [
                                {"en": "I have already finished my homework.", "ru": "Я уже закончил домашнюю работу.", "highlight": "have already finished"},
                                {"en": "She finished it yesterday evening.", "ru": "Она закончила её вчера вечером.", "highlight": "finished"},
                            ],
                            "Увидел точное прошлое время (yesterday, last year, in 2022)? Тогда выбирай Past Simple, а не Present Perfect!",
                        )
                    ],
                    "dialogue": {
                        "contact": "Chris",
                        "avatar": "/assets/avatars/avatar_7.png",
                        "status": "в сети",
                        "messages": [
                            {"from": "them", "text": "Have you tried the new Italian restaurant yet?", "ru": "Ты уже пробовал новый итальянский ресторан?"},
                        ],
                        "options": [
                            "Yes, I have already been there twice — the pasta is amazing!",
                            "Yes, I have went there yesterday morning.",
                            "No, I already yet didn't go.",
                        ],
                        "correct": "Yes, I have already been there twice — the pasta is amazing!",
                        "explanation_correct": "Блестяще! «Have already been» точно передаёт опыт без привязки к закрытой дате.",
                        "explanation_wrong": "С «yesterday» не используют Present Perfect, а после «have» нужна 3-я форма (been, не went).",
                    },
                    "error_task": {
                        "sentence": "I have visited Berlin last summer with my friends.",
                        "wrong_part": "have visited",
                        "correct_sentence": "I visited Berlin last summer with my friends.",
                        "options": [
                            "I visited Berlin last summer with my friends.",
                            "I has visited Berlin last summer with my friends.",
                            "I am visited Berlin last summer with my friends.",
                        ],
                        "explanation": "Есть маркер завершённого времени «last summer», поэтому нужен Past Simple: «I visited».",
                    },
                },
                {
                    "id": "modals_advice",
                    "order": 15,
                    "icon_key": "sparkles",
                    "image": "/assets/cards/umbrella_rain.png",
                    "title": "Советы и правила (Modals)",
                    "title_target": "Modals & Advice",
                    "description": "Давай советы (should), говори об обязанностях (have to / must) и возможностях (might).",
                    "words": [
                        _word("advice", "advice", "совет", "/ədˈvaɪs/", "That is very practical advice.", "Это очень практичный совет."),
                        _word("should", "should", "следует / стоит", "/ʃʊd/", "You should get enough sleep.", "Тебе стоит высыпаться."),
                        _word("must", "must", "должен / обязан", "/mʌst/", "Passengers must fasten seatbelts.", "Пассажиры обязаны пристегнуть ремни."),
                        _word("might", "might", "возможно / может быть", "/maɪt/", "It might rain later today.", "Позже сегодня может пойти дождь.", "/assets/cards/umbrella_rain.png"),
                        _word("decision", "decision", "решение", "/dɪˈsɪʒn/", "Take time to make a good decision.", "Не торопись, чтобы принять верное решение."),
                        _word("prepare", "prepare", "подготовиться", "/prɪˈpeə/", "You should prepare for the interview.", "Тебе стоит подготовиться к собеседованию."),
                    ],
                    "grammar_rules": [
                        _grammar(
                            "rule_modals_nuance",
                            "Оттенки модальных глаголов",
                            "Should vs Must vs Might",
                            "Модальные глаголы передают отношение говорящего к действию: совет, строгое правило или вероятность. После них глагол идёт без «to» (кроме «have to»).",
                            [
                                {"left": "should", "right": "дружеский совет (стоит)"},
                                {"left": "must / have to", "right": "необходимость / правило"},
                                {"left": "might", "right": "вероятность (возможно)"},
                            ],
                            [
                                {"en": "You should take an umbrella — it might rain.", "ru": "Тебе стоит взять зонт — может пойти дождь.", "highlight": "should"},
                                {"en": "You must show your passport at border control.", "ru": "Вы обязаны показать паспорт на границе.", "highlight": "must"},
                            ],
                            "Обрати внимание на отрицание: «mustn't» = строго запрещено, а «don't have to» = необязательно!",
                        )
                    ],
                    "dialogue": {
                        "contact": "Elena",
                        "avatar": "/assets/avatars/avatar_1.png",
                        "status": "в сети",
                        "messages": [
                            {"from": "them", "text": "I have an important English presentation tomorrow and I'm nervous.", "ru": "У меня завтра важная презентация на английском, и я волнуюсь."},
                        ],
                        "options": [
                            "You should practice it aloud once and get some rest tonight.",
                            "You mustn't to practice and mighting sleep.",
                            "You shoulds practiced it yesterday.",
                        ],
                        "correct": "You should practice it aloud once and get some rest tonight.",
                        "explanation_correct": "Отличный совет! «You should practice» звучит поддерживающе и грамматически безупречно.",
                        "explanation_wrong": "После «should» нет окончания -s и нет частицы «to»: «You should practice».",
                    },
                    "error_task": {
                        "sentence": "She should to prepare her slides before the meeting.",
                        "wrong_part": "to prepare",
                        "correct_sentence": "She should prepare her slides before the meeting.",
                        "options": [
                            "She should prepare her slides before the meeting.",
                            "She should prepares her slides before the meeting.",
                            "She should preparing her slides before the meeting.",
                        ],
                        "explanation": "После модального глагола «should» частица «to» никогда не ставится.",
                    },
                },
                {
                    "id": "work_plans",
                    "order": 16,
                    "icon_key": "personality",
                    "image": "/assets/cards/dog_park.png",
                    "title": "Планы, цели и условия",
                    "title_target": "Plans & Conditionals",
                    "description": "Обсуждай будущее (going to / will) и строй реальные условные предложения (First Conditional).",
                    "has_adaptive_review": True,
                    "words": [
                        _word("goal", "goal", "цель", "/ɡəʊl/", "My main goal is to speak fluently.", "Моя главная цель — говорить свободно."),
                        _word("achieve", "achieve", "достигать", "/əˈtʃiːv/", "If you practice daily, you will achieve it.", "Если заниматься каждый день, ты этого достигнешь."),
                        _word("project", "project", "проект", "/ˈprɒdʒekt/", "We are going to launch the project next month.", "Мы собираемся запустить проект в следующем месяце."),
                        _word("opportunity", "opportunity", "возможность", "/ˌɒpəˈtjuːnəti/", "This trip is a great opportunity.", "Эта поездка — отличная возможность."),
                        _word("confident", "confident", "уверенный", "/ˈkɒnfɪdənt/", "Practice makes you more confident.", "Практика делает тебя увереннее."),
                        _word("fluently", "fluently", "бегло / свободно", "/ˈfluːəntli/", "Soon you will speak English fluently.", "Скоро ты будешь говорить по-английски свободно."),
                    ],
                    "grammar_rules": [
                        _grammar(
                            "rule_first_conditional",
                            "First Conditional (Реальные условия)",
                            "If + Present Simple, will + глагол",
                            "Чтобы говорить о реальных условиях в будущем («Если сделаешь X, случится Y»), в части после «if» используется Present Simple, а в главной части — «will».",
                            [
                                {"left": "Условие (If...)", "right": "Present Simple (БЕЗ will!)"},
                                {"left": "Результат", "right": "will + глагол"},
                                {"left": "Планы заранее", "right": "am/is/are going to + глагол"},
                            ],
                            [
                                {"en": "If you practice every day, you will speak fluently.", "ru": "Если ты будешь практиковаться каждый день, ты заговоришь свободно.", "highlight": "If you practice"},
                                {"en": "We are going to finish this project on Friday.", "ru": "Мы собираемся завершить этот проект в пятницу.", "highlight": "are going to"},
                            ],
                            "Главная ловушка: после «if» НЕ ставь «will»! Правильно «If it rains, we will stay», а не «If it will rain».",
                        )
                    ],
                    "dialogue": {
                        "contact": "Mentor",
                        "avatar": "/assets/avatars/avatar_2.png",
                        "status": "в сети",
                        "messages": [
                            {"from": "them", "text": "What is your plan for English this month?", "ru": "Какой у тебя план по английскому на этот месяц?"},
                        ],
                        "options": [
                            "I am going to complete one lesson daily — if I stay consistent, I will feel confident!",
                            "If I will stay consistent, I am going fluent.",
                            "I going to achieved my goal yesterday.",
                        ],
                        "correct": "I am going to complete one lesson daily — if I stay consistent, I will feel confident!",
                        "explanation_correct": "Мастерский уровень! Верно использованы и «am going to», и First Conditional («if I stay..., I will...»).",
                        "explanation_wrong": "После «if» используем Present Simple («if I stay»), а для намерений — «am going to + глагол».",
                    },
                    "error_task": {
                        "sentence": "If you will practice daily, you will achieve your goal.",
                        "wrong_part": "will practice",
                        "correct_sentence": "If you practice daily, you will achieve your goal.",
                        "options": [
                            "If you practice daily, you will achieve your goal.",
                            "If you practiced daily, you will achieve your goal.",
                            "If you practicing daily, you will achieve your goal.",
                        ],
                        "explanation": "В условной части после «If» в First Conditional ставится Present Simple без «will»: «If you practice».",
                    },
                },
            ],
        },
    ]

    # Auto-generate structured sequential lessons for every topic from its authentic words & grammar!
    all_words_pool: list[dict[str, Any]] = []
    for sec in sections:
        for topic in sec["topics"]:
            all_words_pool.extend(topic["words"])

    for sec in sections:
        for topic in sec["topics"]:
            topic["section_id"] = sec["id"]
            topic["lessons"] = _build_topic_lessons_ru_en(topic, all_words_pool)

    return {
        "direction": "ru_en",
        "title": "Английский язык",
        "sections": sections,
    }


def _distractors(target_val: str, pool: list[str], count: int = 3) -> list[str]:
    out: list[str] = []
    for item in pool:
        if item != target_val and item not in out:
            out.append(item)
        if len(out) == count:
            break
    return out


def _tokens_for_sentence(sentence: str) -> list[str]:
    clean = sentence.strip().rstrip(".!?")
    return [tok for tok in clean.split(" ") if tok]


def _build_topic_lessons_ru_en(topic: dict[str, Any], global_words: list[dict[str, Any]]) -> list[dict[str, Any]]:
    tid = topic["id"]
    words = topic["words"]
    rule = topic["grammar_rules"][0]
    dlg = topic["dialogue"]
    err = topic["error_task"]

    en_pool = [w["word"] for w in words] + [w["word"] for w in global_words]
    ru_pool = [w["translation"] for w in words] + [w["translation"] for w in global_words]

    # Deterministic rotation helper for option positions so correct option isn't always first
    def place_options(correct: str, wrongs: list[str], seed: int) -> list[str]:
        opts = list(wrongs[:3])
        idx = seed % (len(opts) + 1)
        opts.insert(idx, correct)
        return opts

    # Build global illustrated word pool for 2x2 Duolingo-style picture cards!
    illustrated_pool = [w for w in global_words if w.get("image")]
    word_hints_map: dict[str, str] = {}
    for w in global_words:
        for part in w["word"].lower().split():
            word_hints_map.setdefault(part.strip(".,!?"), w["translation"])
    for k_common, v_common in (
        ("this", "это / этот"),
        ("is", "есть (глагол-связка)"),
        ("are", "есть (мн. ч.)"),
        ("am", "есть (для I)"),
        ("a", "неопр. артикль"),
        ("an", "неопр. артикль"),
        ("the", "определённый артикль"),
        ("my", "мой / моя / мои"),
        ("your", "твой / ваш"),
        ("his", "его"),
        ("her", "её"),
        ("our", "наш"),
        ("in", "в"),
        ("on", "на / в"),
        ("at", "в / у"),
        ("to", "к / в"),
        ("we", "мы"),
        ("i", "я"),
        ("you", "ты / вы"),
        ("he", "он"),
        ("she", "она"),
        ("they", "они"),
    ):
        word_hints_map.setdefault(k_common, v_common)

    def hints_for_sentence(sent: str) -> dict[str, str]:
        out_h: dict[str, str] = {}
        for raw_t in sent.split():
            clean_t = raw_t.strip(".,!?;:«»\"'").lower()
            if clean_t in word_hints_map:
                out_h[clean_t] = word_hints_map[clean_t]
        return out_h

    # Build 2x2 illustrated choice options (Stage 4 Primary Practice — matches Duolingo frame_03!)
    img_word = next((w for w in words if w.get("image")), words[0])
    img_distractors: list[dict[str, str]] = []
    seen_imgs = {img_word.get("image") or topic["image"]}
    for cand in illustrated_pool:
        c_img = cand.get("image")
        if cand["word"] != img_word["word"] and c_img and c_img not in seen_imgs:
            seen_imgs.add(c_img)
            img_distractors.append({"label": cand["translation"], "value": cand["translation"], "image": c_img})
        if len(img_distractors) == 3:
            break
    img_correct_card = {
        "label": img_word["translation"],
        "value": img_word["translation"],
        "image": img_word.get("image") or topic["image"],
    }
    img_cards_2x2 = list(img_distractors[:3])
    img_cards_2x2.insert(1 % (len(img_cards_2x2) + 1), img_correct_card)

    def make_word_discover_step(w: dict[str, Any], step_id: str, shift: int) -> dict[str, Any]:
        return {
            "id": step_id,
            "stage": 1,
            "type": "word_discover",
            "is_new_word": True,
            "prompt": "Новое слово — выбери его значение",
            "target_word": w["word"],
            "ipa": w["ipa"],
            "example": w["example"],
            "example_ru": w["example_ru"],
            "image": w.get("image") or "",
            "tts_text": w["word"],
            "tts_lang": "en",
            "word_hints": {w["word"].lower(): w["translation"]},
            "nudge_hint": f"Посмотри в живой фразе: «{w['example']}»",
            "clue_hint": f"Перевод примера: «{w['example_ru']}» — догадайся, какое это слово!",
            "options": place_options(w["translation"], _distractors(w["translation"], ru_pool), shift),
            "expected": w["translation"],
            "word_keys": [w["key"]],
            "explanation_correct": f"Отлично! «{w['word']}» ({w['ipa']}) — «{w['translation']}».",
            "explanation_wrong": f"«{w['word']}» ({w['ipa']}) переводится как «{w['translation']}». Пример: {w['example']}",
        }

    # LESSON 1: Постепенное интерактивное знакомство (по 1 новому слову + 4 кнопки -> картинки 2x2 -> пары!)
    l1_steps: list[dict[str, Any]] = [
        make_word_discover_step(words[0], f"{tid}_l1_w0", 1),
        make_word_discover_step(words[1], f"{tid}_l1_w1", 2),
        {
            "id": f"{tid}_l1_ex_img",
            "stage": 4,
            "type": "image_choice",
            "is_new_word": True,
            "prompt": "Выберите верную картинку",
            "target_word": img_word["word"],
            "ipa": img_word["ipa"],
            "example": img_word["example"],
            "example_ru": img_word["example_ru"],
            "tts_text": img_word["word"],
            "tts_lang": "en",
            "word_hints": {img_word["word"].lower(): img_word["translation"]},
            "nudge_hint": f"Послушай и посмотри на пример: «{img_word['example']}»",
            "clue_hint": f"По смыслу фразы: «{img_word['example_ru']}»",
            "image_options": img_cards_2x2,
            "expected": img_word["translation"],
            "word_keys": [img_word["key"]],
            "explanation_correct": f"Верно! «{img_word['word']}» переводится как «{img_word['translation']}».",
            "explanation_wrong": f"Запомни: «{img_word['word']}» ({img_word['ipa']}) — это «{img_word['translation']}».",
        },
        make_word_discover_step(words[2], f"{tid}_l1_w2", 0),
        make_word_discover_step(words[3], f"{tid}_l1_w3", 3),
        {
            "id": f"{tid}_l1_ex_3",
            "stage": 4,
            "type": "match_pairs",
            "prompt": "Соедини изученные слова с переводами",
            "pairs": [{"left": w["word"], "right": w["translation"], "key": w["key"]} for w in words[:4]],
            "word_keys": [w["key"] for w in words[:4]],
            "explanation_correct": "Все пары собраны верно — отличное закрепление!",
            "explanation_wrong": "Слова, вызвавшие затруднение, автоматически запланированы на повторение.",
        },
    ]

    # LESSON 2: Интерактивная песочница грамматики (вместо таблицы!) -> Интерактивный диалог -> Практика правила
    ex0 = rule["examples"][0]
    ex1 = rule["examples"][min(1, len(rule["examples"]) - 1)]
    hl0 = ex0["highlight"]
    blank_sent = ex0["en"].replace(hl0, "_____", 1) if hl0 in ex0["en"] else f"_____ {ex0['en']}"
    rule_distractors = [row["left"].split(" ")[0] for row in rule["table"] if row["left"].split(" ")[0].lower() != hl0.lower()]
    for fb in ("is", "are", "my", "his", "an", "any", "did", "will"):
        if fb.lower() != hl0.lower() and fb not in rule_distractors:
            rule_distractors.append(fb)

    sandbox_chips = []
    for idx_r, row in enumerate(rule.get("table", [])):
        ex_pair = rule["examples"][idx_r % max(1, len(rule.get("examples", [])))]
        sandbox_chips.append(
            {
                "chip_label": row["left"],
                "meaning": row["right"],
                "example_en": ex_pair["en"],
                "example_ru": ex_pair["ru"],
                "highlight": ex_pair.get("highlight", ""),
                "tts_text": ex_pair["en"],
            }
        )

    l2_steps: list[dict[str, Any]] = [
        {
            "id": f"{tid}_l2_grammar",
            "stage": 2,
            "type": "grammar_intro",
            "rule": rule,
            "sandbox_chips": sandbox_chips,
            "mini_check": {
                "prompt": "Попробуй сразу применить:",
                "sentence": blank_sent,
                "translation": ex0["ru"],
                "options": place_options(hl0, rule_distractors[:1], 1),
                "expected": hl0,
                "tip": rule["contrast_tip"],
            },
            "rule_ids": [rule["id"]],
        },
        {
            "id": f"{tid}_l2_context_demo",
            "stage": 3,
            "type": "context_demo",
            "title": "Попробуй в живом диалоге",
            "subtitle": "Нажми на естественный ответ в этой ситуации, чтобы сразу увидеть, как работает правило.",
            "image": topic.get("image") or "/assets/cards/friends_cafe.png",
            "interactive_pick": {
                "speaker_name": dlg["contact"],
                "avatar": dlg["avatar"],
                "speaker_a": dlg["messages"][0]["text"],
                "speaker_a_ru": dlg["messages"][0]["ru"],
                "options": place_options(dlg["correct"], [o for o in dlg["options"] if o != dlg["correct"]][:1], 0),
                "correct": dlg["correct"],
                "why": dlg["explanation_correct"],
            },
            "situations": [
                {
                    "badge": "Живой пример",
                    "en": ex0["en"],
                    "ru": ex0["ru"],
                    "highlight": ex0["highlight"],
                    "why": f"Обрати внимание на форму «{ex0['highlight']}». {rule['contrast_tip']}",
                },
                {
                    "badge": "В разговоре",
                    "speaker_a": dlg["messages"][0]["text"],
                    "speaker_a_ru": dlg["messages"][0]["ru"],
                    "en": dlg["correct"],
                    "ru": "Естественный ответ в разговоре",
                    "highlight": hl0 if hl0.lower() in dlg["correct"].lower() else words[0]["word"],
                    "why": dlg["explanation_correct"],
                },
            ],
            "word_keys": [words[0]["key"]],
            "rule_ids": [rule["id"]],
        },
        {
            "id": f"{tid}_l2_ex_1",
            "stage": 4,
            "type": "fill_blank",
            "prompt": "Заполни пропуск по изученному правилу",
            "sentence": blank_sent,
            "translation": ex0["ru"],
            "word_hints": hints_for_sentence(ex0["en"]),
            "nudge_hint": f"Подумай о правиле «{rule['title']}»",
            "clue_hint": rule["contrast_tip"],
            "options": place_options(hl0, rule_distractors[:3], 1),
            "expected": hl0,
            "rule_ids": [rule["id"]],
            "explanation_correct": f"Точно! «{ex0['en']}» — {rule['contrast_tip']}",
            "explanation_wrong": f"Правильный вариант: «{hl0}» → «{ex0['en']}». {rule['contrast_tip']}",
        },
        {
            "id": f"{tid}_l2_ex_2",
            "stage": 5,
            "type": "sentence_builder",
            "prompt": "Собери предложение из слов",
            "source_text": ex1["ru"],
            "word_hints": hints_for_sentence(ex1["en"]),
            "nudge_hint": f"Первое слово в предложении: «{_tokens_for_sentence(ex1['en'])[0]}»",
            "clue_hint": rule["contrast_tip"],
            "tokens": _tokens_for_sentence(ex1["en"]),
            "expected": " ".join(_tokens_for_sentence(ex1["en"])),
            "tts_text": ex1["en"],
            "tts_lang": "en",
            "rule_ids": [rule["id"]],
            "explanation_correct": f"Идеальный порядок слов: «{ex1['en']}».",
            "explanation_wrong": f"Правильный порядок слов: «{ex1['en']}».",
        },
        {
            "id": f"{tid}_l2_ex_3",
            "stage": 5,
            "type": "error_correction",
            "prompt": "Найди и исправь ошибку в предложении",
            "broken_sentence": err["sentence"],
            "wrong_part": err["wrong_part"],
            "word_hints": hints_for_sentence(err["correct_sentence"]),
            "nudge_hint": f"Обрати внимание на выделенный фрагмент «{err['wrong_part']}»",
            "clue_hint": err["explanation"],
            "options": place_options(err["correct_sentence"], [o for o in err["options"] if o != err["correct_sentence"]], 2),
            "expected": err["correct_sentence"],
            "rule_ids": [rule["id"]],
            "explanation_correct": f"Верно! {err['explanation']}",
            "explanation_wrong": f"Правильный вариант: «{err['correct_sentence']}». {err['explanation']}",
        },
    ]

    # LESSON 3: Постепенное добавление слов 5 и 6 + закрепление и сборка предложений
    l3_steps: list[dict[str, Any]] = [
        make_word_discover_step(words[4], f"{tid}_l3_w4", 1),
        make_word_discover_step(words[5], f"{tid}_l3_w5", 2),
        {
            "id": f"{tid}_l3_ex_1",
            "stage": 4,
            "type": "image_word",
            "prompt": "Определи слово по иллюстрации",
            "image": img_word.get("image") or topic["image"],
            "caption_hint": img_word["example_ru"],
            "word_hints": {img_word["word"].lower(): img_word["translation"]},
            "nudge_hint": f"Посмотри на картинку и фразу: «{img_word['example_ru']}»",
            "clue_hint": f"Слово начинается на букву «{img_word['word'][0].upper()}»",
            "options": place_options(img_word["word"], _distractors(img_word["word"], en_pool), 0),
            "expected": img_word["word"],
            "word_keys": [img_word["key"]],
            "explanation_correct": f"Точно! «{img_word['word']}» — «{img_word['translation']}».",
            "explanation_wrong": f"На картинке — «{img_word['word']}» ({img_word['translation']}).",
        },
        {
            "id": f"{tid}_l3_ex_3",
            "stage": 5,
            "type": "sentence_builder",
            "prompt": "Переведите предложение",
            "source_text": words[3]["example_ru"],
            "word_hints": hints_for_sentence(words[3]["example"]),
            "nudge_hint": f"Начни с «{_tokens_for_sentence(words[3]['example'])[0]}»",
            "clue_hint": f"Здесь используется слово «{words[3]['word']}» ({words[3]['translation']})",
            "tokens": _tokens_for_sentence(words[3]["example"]),
            "expected": " ".join(_tokens_for_sentence(words[3]["example"])),
            "tts_text": words[3]["example"],
            "tts_lang": "en",
            "word_keys": [words[3]["key"]],
            "explanation_correct": f"Отлично собрано: «{words[3]['example']}».",
            "explanation_wrong": f"Правильный вариант: «{words[3]['example']}».",
        },
        {
            "id": f"{tid}_l3_ex_5",
            "stage": 4,
            "type": "match_pairs",
            "prompt": "Соедини изученные слова темы",
            "pairs": [{"left": w["word"], "right": w["translation"], "key": w["key"]} for w in words[2:6]],
            "word_keys": [w["key"] for w in words[2:6]],
            "explanation_correct": "Отличная работа — все 4 пары точны!",
            "explanation_wrong": "Слова с ошибками автоматически добавлены в твой план повторения.",
        },
    ]

    # LESSON 4: Этап 5 — Практическое применение (Ввод слова вручную type_word, аудирование, диалог, пропуск!)
    type_target = next((w for w in words if " " not in w["word"] and len(w["word"]) >= 3), words[0])
    l4_steps: list[dict[str, Any]] = [
        {
            "id": f"{tid}_l4_ex_1",
            "stage": 5,
            "type": "listening_choice",
            "prompt": "Прослушай предложение и определи его смысл",
            "tts_text": words[5]["example"],
            "tts_lang": "en",
            "transcript": words[5]["example"],
            "options": place_options(
                words[5]["example_ru"],
                [words[0]["example_ru"], words[1]["example_ru"], words[2]["example_ru"]],
                1,
            ),
            "expected": words[5]["example_ru"],
            "word_keys": [words[5]["key"]],
            "explanation_correct": f"Точно! Прозвучало: «{words[5]['example']}».",
            "explanation_wrong": f"Прозвучала фраза «{words[5]['example']}» — «{words[5]['example_ru']}».",
        },
        {
            "id": f"{tid}_l4_ex_type",
            "stage": 5,
            "type": "type_word",
            "is_hard": True,
            "prompt": "Самостоятельно введи слово по переводу",
            "source_text": type_target["translation"],
            "context_sentence": type_target["example"].replace(type_target["word"], "_____", 1)
            if type_target["word"] in type_target["example"]
            else "",
            "hint_pattern": f"{type_target['word'][0]}{' · ' * (len(type_target['word']) - 1)}",
            "expected": type_target["word"],
            "tts_text": type_target["word"],
            "tts_lang": "en",
            "word_keys": [type_target["key"]],
            "explanation_correct": f"Блестяще! Ты самостоятельно написал «{type_target['word']}» ({type_target['ipa']}).",
            "explanation_wrong": f"Правильное написание: «{type_target['word']}» ({type_target['translation']}).",
        },
        {
            "id": f"{tid}_l4_ex_2",
            "stage": 5,
            "type": "chat_dialogue",
            "prompt": "Продолжи переписку подходящей репликой",
            "contact": dlg["contact"],
            "avatar": dlg["avatar"],
            "status": dlg["status"],
            "messages": dlg["messages"],
            "options": place_options(dlg["correct"], [o for o in dlg["options"] if o != dlg["correct"]], 2),
            "expected": dlg["correct"],
            "word_keys": [words[0]["key"], words[3]["key"]],
            "rule_ids": [rule["id"]],
            "explanation_correct": dlg["explanation_correct"],
            "explanation_wrong": dlg["explanation_wrong"],
        },
        {
            "id": f"{tid}_l4_ex_3",
            "stage": 5,
            "type": "fill_blank",
            "prompt": "Заполни пропуск подходящим словом",
            "sentence": words[2]["example"].replace(words[2]["word"], "_____", 1)
            if words[2]["word"].lower() in words[2]["example"].lower()
            else f"{words[2]['example']} (_____ = {words[2]['translation']})",
            "translation": words[2]["example_ru"],
            "options": place_options(words[2]["word"], _distractors(words[2]["word"], en_pool), 1),
            "expected": words[2]["word"],
            "word_keys": [words[2]["key"]],
            "explanation_correct": f"Верно! «{words[2]['word']}» ({words[2]['translation']}) точно подходит по смыслу.",
            "explanation_wrong": f"Здесь нужно слово «{words[2]['word']}» — «{words[2]['translation']}».",
        },
    ]

    # LESSON 5: Этап 6 — Итоговая проверка знаний (со встроенным подсмотром значения по тапу, >=70% открывает следующую тему)
    cp_type_target = next((w for w in reversed(words) if " " not in w["word"] and len(w["word"]) >= 3), words[-1])
    l5_steps: list[dict[str, Any]] = [
        {
            "id": f"{tid}_cp_1",
            "stage": 6,
            "type": "translate_en_ru",
            "prompt": f"Переведи изученное слово: «{words[3]['word']}»",
            "tts_text": words[3]["word"],
            "tts_lang": "en",
            "word_hints": {words[3]["word"].lower(): words[3]["translation"]},
            "nudge_hint": f"Посмотри на пример: «{words[3]['example']}»",
            "clue_hint": f"Перевод примера: «{words[3]['example_ru']}»",
            "options": place_options(words[3]["translation"], _distractors(words[3]["translation"], ru_pool), 2),
            "expected": words[3]["translation"],
            "word_keys": [words[3]["key"]],
            "explanation_correct": f"Верно: «{words[3]['word']}» = «{words[3]['translation']}».",
            "explanation_wrong": f"«{words[3]['word']}» переводится как «{words[3]['translation']}».",
        },
        {
            "id": f"{tid}_cp_2",
            "stage": 6,
            "type": "fill_blank",
            "prompt": "Примени грамматическое правило темы",
            "sentence": blank_sent,
            "translation": ex0["ru"],
            "word_hints": hints_for_sentence(ex0["en"]),
            "nudge_hint": f"Вспомни паттерн «{rule['title']}»",
            "clue_hint": rule["contrast_tip"],
            "options": place_options(hl0, rule_distractors[:3], 2),
            "expected": hl0,
            "rule_ids": [rule["id"]],
            "explanation_correct": f"Точно! {rule['contrast_tip']}",
            "explanation_wrong": f"Правильный ответ: «{hl0}». {rule['contrast_tip']}",
        },
        {
            "id": f"{tid}_cp_3",
            "stage": 6,
            "type": "sentence_builder",
            "prompt": "Собери предложение по памяти",
            "source_text": words[0]["example_ru"],
            "word_hints": hints_for_sentence(words[0]["example"]),
            "nudge_hint": f"Начни с «{_tokens_for_sentence(words[0]['example'])[0]}»",
            "clue_hint": f"Используй слово «{words[0]['word']}» ({words[0]['translation']})",
            "tokens": _tokens_for_sentence(words[0]["example"]),
            "expected": " ".join(_tokens_for_sentence(words[0]["example"])),
            "tts_text": words[0]["example"],
            "tts_lang": "en",
            "word_keys": [words[0]["key"]],
            "rule_ids": [rule["id"]],
            "explanation_correct": f"Отлично! «{words[0]['example']}».",
            "explanation_wrong": f"Правильное предложение: «{words[0]['example']}».",
        },
        {
            "id": f"{tid}_cp_4",
            "stage": 6,
            "type": "type_word",
            "is_hard": True,
            "prompt": "Напиши слово по памяти",
            "source_text": cp_type_target["translation"],
            "word_hints": {cp_type_target["translation"].lower(): cp_type_target["word"]},
            "nudge_hint": f"Слово из примера: «{cp_type_target['example_ru']}»",
            "clue_hint": f"Первая буква: «{cp_type_target['word'][0].upper()}», длина: {len(cp_type_target['word'])} букв",
            "expected": cp_type_target["word"],
            "word_keys": [cp_type_target["key"]],
            "explanation_correct": f"Точно! «{cp_type_target['word']}» написано без ошибок.",
            "explanation_wrong": f"Правильное написание: «{cp_type_target['word']}».",
        },
        {
            "id": f"{tid}_cp_5",
            "stage": 6,
            "type": "listening_choice",
            "prompt": "Послушай и выбери точный перевод",
            "tts_text": words[5]["word"],
            "tts_lang": "en",
            "transcript": words[5]["word"],
            "ipa": words[5]["ipa"],
            "word_hints": {words[5]["word"].lower(): words[5]["translation"]},
            "nudge_hint": f"Пример использования: «{words[5]['example']}»",
            "clue_hint": f"Перевод примера: «{words[5]['example_ru']}»",
            "options": place_options(words[5]["translation"], _distractors(words[5]["translation"], ru_pool), 0),
            "expected": words[5]["translation"],
            "word_keys": [words[5]["key"]],
            "explanation_correct": f"Верно! «{words[5]['word']}» — «{words[5]['translation']}».",
            "explanation_wrong": f"Прозвучало «{words[5]['word']}» — «{words[5]['translation']}».",
        },
        {
            "id": f"{tid}_cp_6",
            "stage": 6,
            "type": "chat_dialogue",
            "prompt": "Примени изученный материал в переписке",
            "contact": dlg["contact"],
            "avatar": dlg["avatar"],
            "status": dlg["status"],
            "messages": dlg["messages"],
            "word_hints": hints_for_sentence(dlg["messages"][0]["text"]),
            "nudge_hint": f"Собеседник говорит: «{dlg['messages'][0].get('ru', '')}»",
            "clue_hint": rule["contrast_tip"],
            "options": place_options(dlg["correct"], [o for o in dlg["options"] if o != dlg["correct"]], 1),
            "expected": dlg["correct"],
            "rule_ids": [rule["id"]],
            "explanation_correct": dlg["explanation_correct"],
            "explanation_wrong": dlg["explanation_wrong"],
        },
    ]

    lessons = [
        {
            "id": f"{tid}_l1_words",
            "order": 1,
            "kind": "vocab",
            "title": "Урок 1. Знакомство со словами",
            "subtitle": "Изучи новые слова, произношение и примеры",
            "estimated_min": 2,
            "oranges_reward": 10,
            "pass_threshold": 0,
            "steps": l1_steps,
        },
        {
            "id": f"{tid}_l2_grammar",
            "order": 2,
            "kind": "grammar",
            "title": f"Урок 2. Грамматика: {rule['title']}",
            "subtitle": rule["subtitle"],
            "estimated_min": 3,
            "oranges_reward": 12,
            "pass_threshold": 0,
            "steps": l2_steps,
        },
        {
            "id": f"{tid}_l3_practice",
            "order": 3,
            "kind": "practice",
            "title": "Урок 3. Практика слов и предложений",
            "subtitle": "Картинки, перевод, сборка предложений и пары",
            "estimated_min": 3,
            "oranges_reward": 12,
            "pass_threshold": 0,
            "steps": l3_steps,
        },
        {
            "id": f"{tid}_l4_context",
            "order": 4,
            "kind": "dialogue",
            "title": "Урок 4. Аудирование, диалог и ошибки",
            "subtitle": "Примени знания в живой речи и переписке",
            "estimated_min": 3,
            "oranges_reward": 14,
            "pass_threshold": 0,
            "steps": l4_steps,
        },
        {
            "id": f"{tid}_l5_checkpoint",
            "order": 5,
            "kind": "checkpoint",
            "title": "Урок 5. Проверка знаний",
            "subtitle": "Итоговый тест по теме (нужно от 70% для открытия следующей темы)",
            "estimated_min": 4,
            "oranges_reward": 20,
            "pass_threshold": 70,
            "steps": l5_steps,
        },
    ]

    if topic.get("has_adaptive_review"):
        lessons.append(
            {
                "id": f"{tid}_l6_review",
                "order": 6,
                "kind": "adaptive_review",
                "title": "Урок 6. Умное повторение сложных слов",
                "subtitle": "Персональная подборка слов и правил по твоим ошибкам",
                "estimated_min": 2,
                "oranges_reward": 12,
                "pass_threshold": 0,
                "steps": [],  # Dynamically assembled on the server from user's mistakes & SRS!
            }
        )

    return lessons


def build_en_ru_curriculum() -> dict[str, Any]:
    """Parallel structured curriculum for English UI -> Learning Russian."""
    sections: list[dict[str, Any]] = [
        {
            "id": "enru_sec_1",
            "order": 1,
            "cefr": "A1",
            "title": "Section 1. Russian Foundations",
            "subtitle": "Essential greetings, everyday nouns, and polite phrases",
            "accent": "#557DB5",
            "topics": [
                {
                    "id": "ru_greetings",
                    "order": 1,
                    "icon_key": "cyrillic",
                    "image": "/assets/cards/friends_cafe.png",
                    "title": "Greetings & Essentials",
                    "title_target": "Приветствия",
                    "description": "Greet people politely, say thank you, and introduce yourself in Russian.",
                    "words": [
                        _word("privet", "привет", "hi / hello", "/prʲɪˈvʲet/", "Привет! Как дела?", "Hi! How are you?", "/assets/cards/friends_cafe.png"),
                        _word("spasibo", "спасибо", "thank you", "/spɐˈsʲibə/", "Большое спасибо за помощь!", "Thank you very much for the help!"),
                        _word("pozhaluysta", "пожалуйста", "please / you're welcome", "/pɐˈʐalʊjstə/", "Один кофе, пожалуйста.", "One coffee, please.", "/assets/cards/apple_coffee.png"),
                        _word("izvinite", "извините", "excuse me / sorry", "/ɪzvʲɪˈnʲitʲe/", "Извините, где метро?", "Excuse me, where is the metro?"),
                        _word("dobroe_utro", "доброе утро", "good morning", "/ˈdobrəjə ˈutrə/", "Доброе утро, друзья!", "Good morning, friends!", "/assets/cards/alarm_clock.png"),
                        _word("do_svidaniya", "до свидания", "goodbye", "/də svʲɪˈdanʲɪjə/", "До свидания! Увидимся завтра.", "Goodbye! See you tomorrow."),
                    ],
                    "grammar_rules": [
                        _grammar(
                            "rule_ru_ty_vy",
                            "Informal «ты» vs Polite «вы»",
                            "Choosing the right level of politeness",
                            "Russian distinguishes between informal «ты» (friends, family) and polite «вы» (strangers, colleagues, elders). Greetings like «Здравствуйте» and «Извините» use the polite form.",
                            [
                                {"left": "Привет (ты)", "right": "Hi (friends & peers)"},
                                {"left": "Здравствуйте (вы)", "right": "Hello (polite / formal)"},
                                {"left": "Пожалуйста", "right": "Please & You're welcome"},
                            ],
                            [
                                {"en": "Привет! Как дела?", "ru": "Hi! How are you?", "highlight": "Привет"},
                                {"en": "Извините, где вокзал?", "ru": "Excuse me, where is the station?", "highlight": "Извините"},
                            ],
                            "Use «Извините» with strangers and «Привет» only with friends or peers.",
                        )
                    ],
                    "dialogue": {
                        "contact": "Ivan",
                        "avatar": "/assets/avatars/avatar_2.png",
                        "status": "online",
                        "messages": [
                            {"from": "them", "text": "Доброе утро! Что вы будете заказывать?", "ru": "Good morning! What would you like to order?"},
                        ],
                        "options": [
                            "Доброе утро! Один кофе, пожалуйста.",
                            "До свидания! Вчера была книга.",
                            "Спасибо, мой рюкзак зелёный.",
                        ],
                        "correct": "Доброе утро! Один кофе, пожалуйста.",
                        "explanation_correct": "Great! Polite greeting + «пожалуйста» sounds completely natural.",
                        "explanation_wrong": "Use «Доброе утро! Один кофе, пожалуйста.» to order politely.",
                    },
                    "error_task": {
                        "sentence": "До свидания, где находится метро?",
                        "wrong_part": "До свидания",
                        "correct_sentence": "Извините, где находится метро?",
                        "options": [
                            "Извините, где находится метро?",
                            "Спасибо, где находится метро?",
                            "Привет, где находится метро?",
                        ],
                        "explanation": "Use «Извините» (Excuse me) when politely asking a stranger for directions.",
                    },
                },
                {
                    "id": "ru_family",
                    "order": 2,
                    "icon_key": "family",
                    "image": "/assets/cards/happy_family.png",
                    "title": "Family & Possessives",
                    "title_target": "Семья",
                    "description": "Talk about family members and master Russian possessive gender agreement (мой / моя).",
                    "has_adaptive_review": True,
                    "words": [
                        _word("mama", "мама", "mother / mom", "/ˈmamə/", "Это моя мама.", "This is my mom.", "/assets/cards/happy_family.png"),
                        _word("papa", "папа", "father / dad", "/ˈpapə/", "Это мой папа.", "This is my dad.", "/assets/cards/happy_family.png"),
                        _word("sestra", "сестра", "sister", "/sʲɪˈstra/", "Моя сестра живёт в Москве.", "My sister lives in Moscow."),
                        _word("brat", "брат", "brother", "/brat/", "Мой брат любит музыку.", "My brother loves music."),
                        _word("semya", "семья", "family", "/sʲɪˈmʲja/", "У нас дружная семья.", "We have a close family.", "/assets/cards/happy_family.png"),
                        _word("drug", "друг", "friend", "/druk/", "Это мой лучший друг.", "This is my best friend.", "/assets/cards/friends_cafe.png"),
                    ],
                    "grammar_rules": [
                        _grammar(
                            "rule_ru_possessive_gender",
                            "Possessive Gender: мой / моя / мои",
                            "Matching gender with the noun",
                            "In Russian, «my» changes to match the gender and number of the noun: «мой» for masculine, «моя» for feminine, and «мои» for plural.",
                            [
                                {"left": "мой (masc.)", "right": "мой брат, мой папа, мой друг"},
                                {"left": "моя (fem.)", "right": "моя мама, моя сестра, моя семья"},
                                {"left": "мои (plural)", "right": "мои родители, мои друзья"},
                            ],
                            [
                                {"en": "Это моя мама.", "ru": "This is my mom.", "highlight": "моя"},
                                {"en": "Это мой брат.", "ru": "This is my brother.", "highlight": "мой"},
                            ],
                            "Look at the ending of the noun: words ending in -а/-я are usually feminine (моя), except «папа» which is masculine (мой папа)!",
                        )
                    ],
                    "dialogue": {
                        "contact": "Daria",
                        "avatar": "/assets/avatars/avatar_1.png",
                        "status": "online",
                        "messages": [
                            {"from": "them", "text": "Кто это на фотографии?", "ru": "Who is this in the photo?"},
                        ],
                        "options": [
                            "Это моя сестра и мой брат!",
                            "Это мой сестра и моя брат!",
                            "Это мои кофе и стол.",
                        ],
                        "correct": "Это моя сестра и мой брат!",
                        "explanation_correct": "Spot on! Feminine «моя сестра» and masculine «мой брат».",
                        "explanation_wrong": "Remember gender agreement: «моя сестра» (fem.) and «мой брат» (masc.).",
                    },
                    "error_task": {
                        "sentence": "Это мой сестра Анна.",
                        "wrong_part": "мой",
                        "correct_sentence": "Это моя сестра Анна.",
                        "options": [
                            "Это моя сестра Анна.",
                            "Это мои сестра Анна.",
                            "Это моё сестра Анна.",
                        ],
                        "explanation": "«Сестра» is feminine, so it requires «моя».",
                    },
                },
            ],
        },
        {
            "id": "enru_sec_2",
            "order": 2,
            "cefr": "A2",
            "title": "Section 2. Everyday Life & Travel",
            "subtitle": "Ordering food, getting around the city, and practical travel phrases",
            "accent": "#2E9B6B",
            "topics": [
                {
                    "id": "ru_cafe",
                    "order": 3,
                    "icon_key": "cafe",
                    "image": "/assets/cards/apple_coffee.png",
                    "title": "Cafe & Food",
                    "title_target": "Кафе и еда",
                    "description": "Order drinks and dishes politely in a Russian cafe.",
                    "words": [
                        _word("kofe", "кофе", "coffee", "/ˈkofʲe/", "Я люблю горячий кофе.", "I love hot coffee.", "/assets/cards/apple_coffee.png"),
                        _word("voda", "вода", "water", "/vɐˈda/", "Можно стакан воды?", "May I have a glass of water?", "/assets/cards/glass_bottle.png"),
                        _word("menyu", "меню", "menu", "/mʲɪˈnʲu/", "Дайте, пожалуйста, меню.", "Please give me the menu."),
                        _word("schet", "счёт", "bill / check", "/ɕːɵt/", "Принесите счёт, пожалуйста.", "Please bring the bill."),
                        _word("vkusno", "вкусно", "delicious", "/ˈfkusnə/", "Паста очень вкусная!", "The pasta is very delicious!", "/assets/cards/pizza_pasta.png"),
                        _word("zavtrak", "завтрак", "breakfast", "/ˈzaftrək/", "Завтрак готов.", "Breakfast is ready."),
                    ],
                    "grammar_rules": [
                        _grammar(
                            "rule_ru_mozhno",
                            "Polite requests with «Можно...»",
                            "Easy & natural ordering in cafes",
                            "Start a polite request with «Можно...» (May I have...) followed by what you'd like and «пожалуйста».",
                            [
                                {"left": "Можно меню?", "right": "May I see the menu?"},
                                {"left": "Можно счёт?", "right": "May I have the bill?"},
                                {"left": "Очень вкусно!", "right": "Very delicious!"},
                            ],
                            [
                                {"en": "Можно меню, пожалуйста?", "ru": "May I have the menu, please?", "highlight": "Можно"},
                                {"en": "Можно счёт, пожалуйста?", "ru": "May I have the bill, please?", "highlight": "счёт"},
                            ],
                            "«Можно...» works everywhere — cafes, shops, and hotels — without needing complex verb conjugations.",
                        )
                    ],
                    "dialogue": {
                        "contact": "Waiter",
                        "avatar": "/assets/avatars/avatar_3.png",
                        "status": "online",
                        "messages": [
                            {"from": "them", "text": "Вам всё понравилось?", "ru": "Did you enjoy everything?"},
                        ],
                        "options": [
                            "Да, очень вкусно! Можно счёт, пожалуйста?",
                            "Нет, это мой папа и зонт.",
                            "Доброе утро, где вокзал?",
                        ],
                        "correct": "Да, очень вкусно! Можно счёт, пожалуйста?",
                        "explanation_correct": "Natural and polite Russian!",
                        "explanation_wrong": "Use «Да, очень вкусно! Можно счёт, пожалуйста?» to compliment the meal and ask for the check.",
                    },
                    "error_task": {
                        "sentence": "Принесите завтрак, я хочу оплатить.",
                        "wrong_part": "завтрак",
                        "correct_sentence": "Принесите счёт, я хочу оплатить.",
                        "options": [
                            "Принесите счёт, я хочу оплатить.",
                            "Принесите окно, я хочу оплатить.",
                            "Принесите зонт, я хочу оплатить.",
                        ],
                        "explanation": "When you want to pay, ask for the «счёт» (bill).",
                    },
                },
            ],
        },
    ]

    all_words: list[dict[str, Any]] = []
    for sec in sections:
        for topic in sec["topics"]:
            all_words.extend(topic["words"])
    for sec in sections:
        for topic in sec["topics"]:
            topic["section_id"] = sec["id"]
            topic["lessons"] = _build_topic_lessons_ru_en(topic, all_words)
            # Localize lesson titles for English UI
            en_titles = [
                ("Lesson 1. Meet New Words", "Learn new Russian words, pronunciation, and examples"),
                (f"Lesson 2. Grammar: {topic['grammar_rules'][0]['title']}", topic["grammar_rules"][0]["subtitle"]),
                ("Lesson 3. Word & Sentence Practice", "Images, translations, sentence building, and matching"),
                ("Lesson 4. Listening, Dialogue & Errors", "Apply what you learned in real context"),
                ("Lesson 5. Knowledge Checkpoint", "Pass with 70%+ to unlock the next topic"),
                ("Lesson 6. Adaptive Review", "Personalized practice based on your mistakes"),
            ]
            for idx, les in enumerate(topic["lessons"]):
                if idx < len(en_titles):
                    les["title"], les["subtitle"] = en_titles[idx]
                for st in les["steps"]:
                    if st.get("tts_lang") == "en":
                        st["tts_lang"] = "ru"

    return {
        "direction": "en_ru",
        "title": "Russian Course",
        "sections": sections,
    }


def main() -> None:
    for direction, builder in (("ru_en", build_ru_en_curriculum), ("en_ru", build_en_ru_curriculum)):
        data = builder()
        out = ROOT / "content" / direction / "curriculum.json"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        total_topics = sum(len(s["topics"]) for s in data["sections"])
        total_lessons = sum(len(t["lessons"]) for s in data["sections"] for t in s["topics"])
        total_steps = sum(len(l["steps"]) for s in data["sections"] for t in s["topics"] for l in t["lessons"])
        print(f"[{direction}] Wrote {out.name}: {len(data['sections'])} sections, {total_topics} topics, {total_lessons} lessons, {total_steps} steps")


if __name__ == "__main__":
    main()
