"""
Upgrade Scrollify curriculum pedagogy and rewrite all 32 chat dialogues (16 RU->EN + 16 EN->RU)
with plausible, context-bound linguistic distractors and strict taught-before-tested alignment.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(r"d:\Загрузки\scrollify google")

RU_EN_CHATS = {
    "ru_en_005": {
        "difficulty": 1,
        "speaker_avatar": "avatar_1",
        "messages": [
            {
                "sender": "friend",
                "name": "Maya",
                "text": "Are you free this Sunday? Let's go to the park!",
                "translation": "Ты свободен в это воскресенье? Пойдём в парк!",
            },
            {
                "sender": "friend",
                "name": "Maya",
                "text": "Or do you have plans with your family?",
                "translation": "Или у тебя уже планы с семьёй?",
            },
        ],
        "options": [
            "Sorry, my siblings visited me on Sunday.",
            "Sorry, my siblings are visiting me on Sunday!",
            "Sorry, my siblings are visiting me at Sunday!",
        ],
        "correct_index": 1,
        "reply_followup": "No problem! Say hi to your siblings from me — let's meet next week!",
        "reply_followup_translation": "Без проблем! Передавай привет братьям и сёстрам — увидимся на следующей неделе!",
        "explanation_wrong": "Для запланированной встречи в будущем нужен Present Continuous (are visiting), а с днями недели всегда используется предлог on (on Sunday), а не at.",
        "hints": [
            "Речь идёт о планах на ближайшее воскресенье и предлоге с днём недели.",
            "После 'my siblings' для планов используется 'are visiting', а с днём недели — 'on Sunday'.",
            "Верный ответ: 'Sorry, my siblings are visiting me on Sunday!'",
        ],
    },
    "ru_en_013": {
        "difficulty": 1,
        "speaker_avatar": "avatar_2",
        "messages": [
            {
                "sender": "friend",
                "name": "Alex",
                "text": "Hey! Are you busy after work today?",
                "translation": "Привет! Ты занят сегодня после работы?",
            },
            {
                "sender": "friend",
                "name": "Alex",
                "text": "Want to hang out near the cinema?",
                "translation": "Хочешь увидеться возле кинотеатра?",
            },
        ],
        "options": [
            "Sounds great! Let's meet at six.",
            "Sounds great! Let's meeting on six.",
            "Sounds great! Let's met in six.",
        ],
        "correct_index": 0,
        "reply_followup": "Awesome! I'll grab us two coffees before you get there.",
        "reply_followup_translation": "Супер! Возьму нам два кофе, пока ты будешь идти.",
        "explanation_wrong": "После Let's всегда идёт начальная форма глагола без окончаний (Let's meet), а с точным временем — предлог at (at six).",
        "hints": [
            "Проверь форму глагола после Let's и предлог перед временем.",
            "Let's + глагол (meet), время + at (at six).",
            "Верный ответ: 'Sounds great! Let's meet at six.'",
        ],
    },
    "ru_en_014": {
        "difficulty": 2,
        "speaker_avatar": "avatar_3",
        "messages": [
            {
                "sender": "friend",
                "name": "Liam",
                "text": "I'm in town all week — when are you free?",
                "translation": "Я в городе всю неделю — когда ты свободен?",
            },
        ],
        "options": [
            "Thursday evening works for me — I'd love to catch up!",
            "Thursday evening work for me — I love catch up!",
            "Thursday evening is working to me — I'd love catching up!",
        ],
        "correct_index": 0,
        "reply_followup": "Thursday evening is perfect! I'll book a cozy table for us.",
        "reply_followup_translation": "Вечер четверга — идеально! Забронирую нам уютный столик.",
        "explanation_wrong": "С подлежащим в 3-м лице ед. числа (Thursday evening) глагол требует -s (works for me), а после I'd love нужен инфинитив с to (to catch up).",
        "hints": [
            "Обрати внимание на окончание глагола после 'Thursday evening' и форму после 'I'd love'.",
            "'works for me' + 'I'd love to catch up'.",
            "Верный ответ: 'Thursday evening works for me — I'd love to catch up!'",
        ],
    },
    "ru_en_020": {
        "difficulty": 2,
        "speaker_avatar": "avatar_4",
        "messages": [
            {
                "sender": "friend",
                "name": "Sofia",
                "text": "Have you talked to the new designer on your team?",
                "translation": "Ты уже пообщался с новым дизайнером в вашей команде?",
            },
            {
                "sender": "friend",
                "name": "Sofia",
                "text": "What is he like?",
                "translation": "Какой он по характеру?",
            },
        ],
        "options": [
            "He's really outgoing and easy to talk to!",
            "He's really outgoing and easy for talking!",
            "He looks tall and has curly dark hair.",
        ],
        "correct_index": 0,
        "reply_followup": "That's so good to hear! Friendly teammates make work much nicer.",
        "reply_followup_translation": "Как здорово! С дружелюбными коллегами работать намного приятнее.",
        "explanation_wrong": "Вопрос 'What is he like?' спрашивает про характер (а не внешность 'What does he look like?'), и правильная связка — 'easy to talk to'.",
        "hints": [
            "Отличи вопрос о характере (What is he like?) от вопроса о внешности.",
            "После 'easy' используется инфинитив с to: 'easy to talk to'.",
            "Верный ответ: 'He's really outgoing and easy to talk to!'",
        ],
    },
    "ru_en_027": {
        "difficulty": 2,
        "speaker_avatar": "avatar_5",
        "messages": [
            {
                "sender": "friend",
                "name": "Kate",
                "text": "I'm at the café, but I've never met your cousin Anna.",
                "translation": "Я у кафе, но никогда не видела твою кузину Анну.",
            },
            {
                "sender": "friend",
                "name": "Kate",
                "text": "What does she look like?",
                "translation": "Как она выглядит?",
            },
        ],
        "options": [
            "She is very kind, polite, and patient.",
            "She's tall, has red hair, and is wearing a green scarf.",
            "She's tall, have red hairs, and wears green scarf now.",
        ],
        "correct_index": 1,
        "reply_followup": "Got it — I see her waving by the window right now!",
        "reply_followup_translation": "Поняла — вижу, как она машет прямо у окна!",
        "explanation_wrong": "'What does she look like?' спрашивает о внешности; существительное hair неисчисляемое (без -s), с she нужен has, а одежда в момент речи — is wearing.",
        "hints": [
            "Вопрос про внешность; вспомни, что hair — неисчисляемое существительное.",
            "She has red hair + Present Continuous 'is wearing a green scarf'.",
            "Верный ответ: 'She's tall, has red hair, and is wearing a green scarf.'",
        ],
    },
    "ru_en_035": {
        "difficulty": 2,
        "speaker_avatar": "avatar_6",
        "messages": [
            {
                "sender": "friend",
                "name": "Emma",
                "text": "That wool sweater looks great on you!",
                "translation": "Этот шерстяной свитер отлично на тебе смотрится!",
            },
            {
                "sender": "friend",
                "name": "Emma",
                "text": "Does it fit well in the shoulders?",
                "translation": "Хорошо сидит в плечах?",
            },
        ],
        "options": [
            "It's a bit tight, so I'll try on a larger size.",
            "It's a bit tight, so I'll try in a more big size.",
            "It's too loose, so I'll try on a larger size.",
        ],
        "correct_index": 0,
        "reply_followup": "Smart call — let me grab the next size up for you!",
        "reply_followup_translation": "Правильное решение — сейчас принесу тебе следующий размер!",
        "explanation_wrong": "«Примерить» по-английски — фразовый глагол try on (а не try in), и «больший размер» нужен, когда вещь жмёт (tight), а не велика (loose).",
        "hints": [
            "Если вещь жмёт (tight), берём больший размер (larger size).",
            "Фразовый глагол «примерить» — 'try on'.",
            "Верный ответ: 'It's a bit tight, so I'll try on a larger size.'",
        ],
    },
    "ru_en_044": {
        "difficulty": 2,
        "speaker_avatar": "avatar_7",
        "messages": [
            {
                "sender": "friend",
                "name": "Noah",
                "text": "Are you already at the office? Traffic is awful today!",
                "translation": "Ты уже в офисе? Пробки сегодня ужасные!",
            },
        ],
        "options": [
            "My commute took twice as long — I'll be there in five minutes.",
            "My commute took twice as long — I'll be there on five minutes.",
            "My commute takes twice as long yesterday — I'm there for five minutes.",
        ],
        "correct_index": 0,
        "reply_followup": "Take your time, the stand-up doesn't start until ten.",
        "reply_followup_translation": "Не торопись, планёрка начнётся только в десять.",
        "explanation_wrong": "«Через пять минут» по-английски всегда передаётся с предлогом in (in five minutes), а прошедшая дорога — Past Simple (took).",
        "hints": [
            "Проверь предлог в выражении «через пять минут».",
            "Предлог 'in' используется для значения «через» (in five minutes).",
            "Верный ответ: 'My commute took twice as long — I'll be there in five minutes.'",
        ],
    },
    "ru_en_052": {
        "difficulty": 2,
        "speaker_avatar": "avatar_8",
        "messages": [
            {
                "sender": "friend",
                "name": "Lucas",
                "text": "I'm opening a delivery box — where are the scissors?",
                "translation": "Я открываю посылку — где ножницы?",
            },
        ],
        "options": [
            "It is usually in the second desk drawer on the right.",
            "They're usually in the second desk drawer on the right.",
            "They're usually at the second desk drawer in the right.",
        ],
        "correct_index": 1,
        "reply_followup": "Found them! Thanks, you saved me ten minutes.",
        "reply_followup_translation": "Нашёл! Спасибо, сэкономил мне десять минут.",
        "explanation_wrong": "Слово scissors в английском всегда во множественном числе (They're, а не It is), «в ящике» — in the drawer, «справа» — on the right.",
        "hints": [
            "Вспомни число существительного scissors и предлоги места.",
            "Scissors = they; внутри ящика = in; справа = on the right.",
            "Верный ответ: 'They're usually in the second desk drawer on the right.'",
        ],
    },
    "ru_en_067": {
        "difficulty": 1,
        "speaker_avatar": "avatar_1",
        "messages": [
            {
                "sender": "friend",
                "name": "Mia",
                "text": "I'm making breakfast! Would you like coffee or tea?",
                "translation": "Я готовлю завтрак! Тебе кофе или чай?",
            },
        ],
        "options": [
            "I'd like a cup of coffee with milk, please.",
            "I like cup of coffee with milk, please.",
            "I'd like a coffee's cup with milk, please.",
        ],
        "correct_index": 0,
        "reply_followup": "Coming right up! Do you want some fresh toast too?",
        "reply_followup_translation": "Сейчас сделаю! Тебе ещё свежих тостов?",
        "explanation_wrong": "Для вежливой просьбы используется I'd like (а не I like), и устойчивая форма — 'a cup of coffee'.",
        "hints": [
            "Как вежливо сказать «Я бы хотел чашку кофе»?",
            "Используй 'I'd like' + 'a cup of coffee'.",
            "Верный ответ: 'I'd like a cup of coffee with milk, please.'",
        ],
    },
    "ru_en_072": {
        "difficulty": 2,
        "speaker_avatar": "avatar_2",
        "messages": [
            {
                "sender": "friend",
                "name": "Waiter",
                "text": "Welcome! Are you ready to order, or do you need a minute?",
                "translation": "Добро пожаловать! Вы готовы заказать или нужна минутка?",
            },
        ],
        "options": [
            "We're ready! Could I have the pasta and sparkling water?",
            "We're ready! Can I having the pasta and sparkling water?",
            "We're ready! Could I take the bill, please?",
        ],
        "correct_index": 0,
        "reply_followup": "Certainly! Your pasta and sparkling water will be out shortly.",
        "reply_followup_translation": "Конечно! Ваша паста и газированная вода скоро будут готовы.",
        "explanation_wrong": "В начале ужина мы заказываем еду ('Could I have...'), а не просим счёт ('bill'), и после модального Could глагол стоит в начальной форме (have).",
        "hints": [
            "Официант спрашивает про заказ в начале визита.",
            "Вежливый заказ: 'Could I have...' + название блюда.",
            "Верный ответ: 'We're ready! Could I have the pasta and sparkling water?'",
        ],
    },
    "ru_en_080": {
        "difficulty": 3,
        "speaker_avatar": "avatar_3",
        "messages": [
            {
                "sender": "friend",
                "name": "Gate Agent",
                "text": "Good morning! May I see your passport and boarding pass?",
                "translation": "Доброе утро! Можно ваш паспорт и посадочный талон?",
            },
        ],
        "options": [
            "Sure, here you are! Is the flight boarding on time?",
            "Sure, here are you! Does the flight boarding in time?",
            "Sure, here you are! Did the flight land yesterday?",
        ],
        "correct_index": 0,
        "reply_followup": "Thank you! Yes, boarding starts at Gate 14 in ten minutes.",
        "reply_followup_translation": "Спасибо! Да, посадка начинается у выхода 14 через десять минут.",
        "explanation_wrong": "При передаче предмета говорят 'Here you are', для процесса посадки — 'Is the flight boarding', а «по расписанию» — 'on time'.",
        "hints": [
            "Проверь устойчивую фразу «вот, пожалуйста» и форму вопроса в Present Continuous.",
            "'Here you are' + 'Is the flight boarding on time?'",
            "Верный ответ: 'Sure, here you are! Is the flight boarding on time?'",
        ],
    },
    "ru_en_086": {
        "difficulty": 2,
        "speaker_avatar": "avatar_4",
        "messages": [
            {
                "sender": "friend",
                "name": "Daniel",
                "text": "How do I get to the central station from here?",
                "translation": "Как мне добраться отсюда до центрального вокзала?",
            },
        ],
        "options": [
            "Take the blue line and get off at the third stop.",
            "Take the blue line and get out on the third stop.",
            "Take the blue line and get on at the third stop.",
        ],
        "correct_index": 0,
        "reply_followup": "Super clear, thank you! I should make my train easily.",
        "reply_followup_translation": "Всё предельно понятно, спасибо! Спокойно успею на поезд.",
        "explanation_wrong": "«Выйти из метро/автобуса/поезда» — фразовый глагол get off (get on — зайти), а с остановкой используется предлог at (at the third stop).",
        "hints": [
            "Отличи get on (войти) от get off (выйти из транспорта).",
            "Правильная связка: 'get off at the third stop'.",
            "Верный ответ: 'Take the blue line and get off at the third stop.'",
        ],
    },
    "ru_en_091": {
        "difficulty": 3,
        "speaker_avatar": "avatar_5",
        "messages": [
            {
                "sender": "friend",
                "name": "Receptionist",
                "text": "Welcome to Hotel Nord! Do you have a reservation?",
                "translation": "Добро пожаловать в отель Nord! У вас есть бронь?",
            },
        ],
        "options": [
            "Yes, I booked a double room under the name Petrov.",
            "Yes, I have booked double room on the name Petrov.",
            "Yes, I'm checking out a double room under Petrov.",
        ],
        "correct_index": 0,
        "reply_followup": "Found it! Here is your key card — breakfast starts at seven.",
        "reply_followup_translation": "Нашёл! Вот ваша ключ-карта — завтрак начинается в семь.",
        "explanation_wrong": "При заселении говорят 'I booked a double room under the name...' (check out означает выезд из отеля).",
        "hints": [
            "Ты заселяешься в отель и называешь бронь на свою фамилию.",
            "Устойчивая фраза: 'booked a double room under the name...'",
            "Верный ответ: 'Yes, I booked a double room under the name Petrov.'",
        ],
    },
    "ru_en_093": {
        "difficulty": 4,
        "speaker_avatar": "avatar_6",
        "messages": [
            {
                "sender": "friend",
                "name": "Receptionist",
                "text": "Our standard check-out is at noon. Will you need anything else?",
                "translation": "Наш стандартный выезд в полдень. Вам понадобится что-нибудь ещё?",
            },
        ],
        "options": [
            "Could we leave our luggage at reception until our evening train?",
            "Could we borrow our luggage to reception until our evening train?",
            "Could we check in our luggage from reception after yesterday's train?",
        ],
        "correct_index": 0,
        "reply_followup": "Of course! We'll keep your suitcases safely tagged in the storage room.",
        "reply_followup_translation": "Конечно! Мы бережно сохраним ваши чемоданы с бирками в камере хранения.",
        "explanation_wrong": "«Оставить багаж на ресепшене» — leave our luggage at reception (borrow означает «одолжить», а check in — заселение/регистрация).",
        "hints": [
            "Нужен глагол «оставить вещи на хранение» + предлог 'at reception'.",
            "'Could we leave our luggage at reception...'",
            "Верный ответ: 'Could we leave our luggage at reception until our evening train?'",
        ],
    },
    "ru_en_107": {
        "difficulty": 3,
        "speaker_avatar": "avatar_7",
        "messages": [
            {
                "sender": "friend",
                "name": "Oliver",
                "text": "You speak English so smoothly! How long have you studied it?",
                "translation": "Ты так свободно говоришь по-английски! Как давно ты его учишь?",
            },
        ],
        "options": [
            "I've been learning it for two years, and I practice every day.",
            "I learn it since two years, and I practiced every day.",
            "I've been learning it since two years, and I'm practice every day.",
        ],
        "correct_index": 0,
        "reply_followup": "Daily practice really pays off — keep it up!",
        "reply_followup_translation": "Ежедневная практика правда окупается — так держать!",
        "explanation_wrong": "Для действия, начавшегося в прошлом и продолжающегося сейчас, нужен Present Perfect Continuous (I've been learning), а с периодом времени (two years) используется for, а не since.",
        "hints": [
            "С периодом времени («два года») всегда ставится for, а не since.",
            "Present Perfect Continuous: 'I've been learning it for two years'.",
            "Верный ответ: 'I've been learning it for two years, and I practice every day.'",
        ],
    },
    "ru_en_113": {
        "difficulty": 4,
        "speaker_avatar": "avatar_8",
        "messages": [
            {
                "sender": "friend",
                "name": "Chloe",
                "text": "The sky looks really dark — should we still walk to the museum?",
                "translation": "Небо совсем тёмное — мы всё равно пойдём в музей пешком?",
            },
        ],
        "options": [
            "We should take umbrellas in case it rains on the way.",
            "We should to take umbrellas in case it will rain on the way.",
            "We mustn't take umbrellas unless it rains on the way.",
        ],
        "correct_index": 0,
        "reply_followup": "Good thinking! Let's grab two umbrellas and head out.",
        "reply_followup_translation": "Отличная идея! Берём два зонта и выходим.",
        "explanation_wrong": "После модального should нет частицы to, а после союза 'in case' (на случай если) используется Present Simple (it rains), а не will.",
        "hints": [
            "После 'should' не ставится 'to', а после 'in case' используется Present Simple.",
            "'We should take umbrellas in case it rains...'",
            "Верный ответ: 'We should take umbrellas in case it rains on the way.'",
        ],
    },
}

EN_RU_CHATS = {
    "en_ru_025": {
        "difficulty": 1,
        "speaker_avatar": "avatar_1",
        "messages": [
            {
                "sender": "friend",
                "name": "Аня",
                "text": "Привет! У тебя большая семья?",
                "translation": "Hi! Do you have a big family?",
            },
            {
                "sender": "friend",
                "name": "Аня",
                "text": "У тебя есть братья или сёстры?",
                "translation": "Do you have brothers or sisters?",
            },
        ],
        "options": [
            "Да, у меня есть младшая сестра.",
            "Да, я имею младший сестра.",
            "Да, у меня есть младший сестра.",
        ],
        "correct_index": 0,
        "reply_followup": "Как здорово! Сколько ей лет?",
        "reply_followup_translation": "How lovely! How old is she?",
        "explanation_wrong": "In Russian, 'I have' is naturally 'У меня есть', and feminine 'сестра' requires feminine adjective agreement: 'младшая сестра'.",
        "hints": [
            "Check the natural Russian 'I have' pattern and feminine adjective ending for 'сестра'.",
            "'У меня есть' + feminine 'младшая сестра'.",
            "Correct reply: 'Да, у меня есть младшая сестра.'",
        ],
    },
    "en_ru_029": {
        "difficulty": 2,
        "speaker_avatar": "avatar_2",
        "messages": [
            {
                "sender": "friend",
                "name": "Дима",
                "text": "Пойдём в парк в это воскресенье?",
                "translation": "Shall we go to the park this Sunday?",
            },
            {
                "sender": "friend",
                "name": "Дима",
                "text": "Или ты снова занят с родными?",
                "translation": "Or are you busy with your family again?",
            },
        ],
        "options": [
            "В воскресенье мы собираемся у бабушки — давай в субботу!",
            "На воскресенье мы собираемся в бабушка — давай на суббота!",
            "В воскресенье мы собирался у бабушка — давай в субботу!",
        ],
        "correct_index": 0,
        "reply_followup": "Отлично, тогда договорились на субботу днём!",
        "reply_followup_translation": "Awesome, Saturday afternoon it is then!",
        "explanation_wrong": "Days of the week take 'в' + Accusative ('в воскресенье', 'в субботу'), 'at grandma's' uses 'у' + Genitive ('у бабушки'), and 'мы' takes plural 'собираемся'.",
        "hints": [
            "Check preposition with days ('в воскресенье') and 'at grandma's' ('у бабушки').",
            "'мы собираемся у бабушки — давай в субботу!'",
            "Correct reply: 'В воскресенье мы собираемся у бабушки — давай в субботу!'",
        ],
    },
    "en_ru_034": {
        "difficulty": 1,
        "speaker_avatar": "avatar_3",
        "messages": [
            {
                "sender": "friend",
                "name": "Максим",
                "text": "Привет! Давно не виделись. Как дела?",
                "translation": "Hey! Long time no see. How are you?",
            },
        ],
        "options": [
            "Привет! Всё отлично, спасибо! А у тебя?",
            "Привет! Всё отлично, спасибо! А на тебя?",
            "Спокойной ночи! Всё отлично, спасибо!",
        ],
        "correct_index": 0,
        "reply_followup": "У меня тоже всё супер! Давай выпьем кофе на неделе.",
        "reply_followup_translation": "Everything's great with me too! Let's grab coffee this week.",
        "explanation_wrong": "'And how about you?' when returning 'Как дела?' is 'А у тебя?' (not 'на тебя'), and 'Спокойной ночи' means 'Good night'.",
        "hints": [
            "Look for the natural greeting and 'How about you?'",
            "'А у тебя?' returns 'Как дела?' naturally.",
            "Correct reply: 'Привет! Всё отлично, спасибо! А у тебя?'",
        ],
    },
    "en_ru_035": {
        "difficulty": 2,
        "speaker_avatar": "avatar_4",
        "messages": [
            {
                "sender": "friend",
                "name": "Лена",
                "text": "Во сколько мы встречаемся сегодня?",
                "translation": "What time are we meeting today?",
            },
        ],
        "options": [
            "Давай в семь вечера у метро!",
            "Давай на семь вечера в метро!",
            "Давай в семь вечера из метро!",
        ],
        "correct_index": 0,
        "reply_followup": "Супер, буду ровно в семь у главного выхода!",
        "reply_followup_translation": "Great, I'll be right at the main exit at seven!",
        "explanation_wrong": "Clock time uses 'в' ('в семь вечера'), and 'by/near the metro' uses 'у' ('у метро').",
        "hints": [
            "Time takes 'в' ('в семь вечера'), meeting near a spot takes 'у' ('у метро').",
            "'Давай в семь вечера у метро!'",
            "Correct reply: 'Давай в семь вечера у метро!'",
        ],
    },
    "en_ru_038": {
        "difficulty": 3,
        "speaker_avatar": "avatar_5",
        "messages": [
            {
                "sender": "friend",
                "name": "Олег",
                "text": "Вы дружите со школы! Как вам удаётся оставаться близкими друзьями?",
                "translation": "You've been friends since school! How do you stay so close?",
            },
        ],
        "options": [
            "Мы всегда поддерживаем друг друга и честно говорим обо всём.",
            "Мы всегда поддерживаем себя и честно говорим о всё.",
            "Мы никогда не поддерживаем друг друга, но часто спорим.",
        ],
        "correct_index": 0,
        "reply_followup": "Это дорогого стоит — таких друзей нужно беречь!",
        "reply_followup_translation": "That's priceless — friends like that are worth cherishing!",
        "explanation_wrong": "'Each other' in Russian is 'друг друга' (not 'себя'), and 'about everything' takes Prepositional case: 'обо всём'.",
        "hints": [
            "Check how Russian expresses 'each other' and 'about everything'.",
            "'друг друга' + 'обо всём'.",
            "Correct reply: 'Мы всегда поддерживаем друг друга и честно говорим обо всём.'",
        ],
    },
    "en_ru_044": {
        "difficulty": 2,
        "speaker_avatar": "avatar_6",
        "messages": [
            {
                "sender": "friend",
                "name": "Маша",
                "text": "Я ещё не знакома с твоим братом. Как он выглядит?",
                "translation": "I haven't met your brother yet. What does he look like?",
            },
        ],
        "options": [
            "Он высокий, с тёмными волосами и в очках.",
            "Он высокая, с тёмный волосы и на очки.",
            "Он очень добрый, спокойный и весёлый.",
        ],
        "correct_index": 0,
        "reply_followup": "Поняла! Думаю, я его сразу узнаю на вокзале.",
        "reply_followup_translation": "Got it! I think I'll recognize him right away at the station.",
        "explanation_wrong": "'Как он выглядит?' asks about physical appearance (not personality), masculine 'высокий', Instrumental plural 'с тёмными волосами', and 'в очках' (wearing glasses).",
        "hints": [
            "The question asks about appearance, not character.",
            "Masculine 'высокий', Instrumental 'с тёмными волосами', 'в очках'.",
            "Correct reply: 'Он высокий, с тёмными волосами и в очках.'",
        ],
    },
    "en_ru_052": {
        "difficulty": 3,
        "speaker_avatar": "avatar_7",
        "messages": [
            {
                "sender": "friend",
                "name": "Игорь",
                "text": "Расскажи про нового коллегу! Какой он по характеру?",
                "translation": "Tell me about the new colleague! What's his personality like?",
            },
        ],
        "options": [
            "Очень надёжный и спокойный, с ним легко работать.",
            "Очень надёжная и спокойная, с него легко работать.",
            "Он высокого роста и носит синий пиджак.",
        ],
        "correct_index": 0,
        "reply_followup": "Отлично, с такими людьми приятно вести проекты!",
        "reply_followup_translation": "Awesome, it's a pleasure to run projects with people like that!",
        "explanation_wrong": "Masculine 'он' requires masculine adjectives ('надёжный и спокойный') and Instrumental 'с ним' ('with him'), while the third option describes appearance instead of personality.",
        "hints": [
            "Match masculine adjectives and 'with him' = 'с ним'.",
            "'надёжный и спокойный, с ним легко работать'.",
            "Correct reply: 'Очень надёжный и спокойный, с ним легко работать.'",
        ],
    },
    "en_ru_060": {
        "difficulty": 2,
        "speaker_avatar": "avatar_8",
        "messages": [
            {
                "sender": "friend",
                "name": "Катя",
                "text": "Во сколько ты обычно просыпаешься в будни?",
                "translation": "What time do you usually wake up on weekdays?",
            },
        ],
        "options": [
            "Обычно в семь утра, сразу после будильника.",
            "Обычно на семь утро, сразу после будильник.",
            "Обычно в семь вечера, перед ужином.",
        ],
        "correct_index": 0,
        "reply_followup": "Ого, ты настоящий жаворонок! Я раньше восьми не встаю.",
        "reply_followup_translation": "Wow, you're a real early bird! I don't get up before eight.",
        "explanation_wrong": "Clock time uses 'в' + Genitive 'утра' ('в семь утра'), and 'после' requires Genitive case ('после будильника').",
        "hints": [
            "Look for 'в семь утра' and Genitive after 'после'.",
            "'в семь утра, сразу после будильника'.",
            "Correct reply: 'Обычно в семь утра, сразу после будильника.'",
        ],
    },
    "en_ru_072": {
        "difficulty": 3,
        "speaker_avatar": "avatar_1",
        "messages": [
            {
                "sender": "friend",
                "name": "Вика",
                "text": "На улице похолодало и сильный ветер!",
                "translation": "It got cold outside and it's really windy!",
            },
            {
                "sender": "friend",
                "name": "Вика",
                "text": "Ты точно не замёрзнешь?",
                "translation": "Are you sure you won't freeze?",
            },
        ],
        "options": [
            "Не волнуйся, я уже надел тёплый свитер и шарф.",
            "Не волнуйся, я уже одел тёплый свитер и шарф.",
            "Не волнуйся, я уже снял тёплый свитер и шарф.",
        ],
        "correct_index": 0,
        "reply_followup": "Молодец! Тогда бери зонт на всякий случай, и выходим.",
        "reply_followup_translation": "Good job! Grab an umbrella just in case, and let's head out.",
        "explanation_wrong": "In Russian, you 'надеть' clothing onto yourself ('надел свитер'), whereas 'одеть' is used for dressing someone else, and 'снял' means took off!",
        "hints": [
            "Remember the classic Russian rule: надеть (put on clothes) vs. одеть (dress someone).",
            "'я уже надел тёплый свитер и шарф'.",
            "Correct reply: 'Не волнуйся, я уже надел тёплый свитер и шарф.'",
        ],
    },
    "en_ru_083": {
        "difficulty": 2,
        "speaker_avatar": "avatar_2",
        "messages": [
            {
                "sender": "friend",
                "name": "Рома",
                "text": "Не могу найти ключи от квартиры! Ты их не видел?",
                "translation": "I can't find the apartment keys! Have you seen them?",
            },
        ],
        "options": [
            "Они лежат на столе рядом с рюкзаком.",
            "Он лежит в стол рядом с рюкзак.",
            "Они лежат под столом вчера утром.",
        ],
        "correct_index": 0,
        "reply_followup": "Точно, прямо перед глазами! Спасибо!",
        "reply_followup_translation": "Right there in front of my eyes! Thanks!",
        "explanation_wrong": "'Ключи' is plural ('Они лежат'), 'on the table' takes Prepositional 'на столе', and 'рядом с' takes Instrumental ('с рюкзаком').",
        "hints": [
            "'Ключи' is plural -> 'Они лежат'; 'рядом с' takes Instrumental.",
            "'Они лежат на столе рядом с рюкзаком.'",
            "Correct reply: 'Они лежат на столе рядом с рюкзаком.'",
        ],
    },
    "en_ru_086": {
        "difficulty": 3,
        "speaker_avatar": "avatar_3",
        "messages": [
            {
                "sender": "friend",
                "name": "Нина",
                "text": "Какой красивый стул! Из чего он сделан?",
                "translation": "What a lovely chair! What is it made of?",
            },
        ],
        "options": [
            "Он сделан из натурального дерева, очень прочный.",
            "Она сделана из натуральный дерево, очень прочная.",
            "Он сделан в натуральное дерево, очень холодный.",
        ],
        "correct_index": 0,
        "reply_followup": "Обожаю деревянную мебель — она сразу делает комнату уютнее!",
        "reply_followup_translation": "I love wooden furniture — it makes a room feel cozy right away!",
        "explanation_wrong": "'Стул' is masculine ('Он сделан'), and 'made of' uses 'из' + Genitive case ('из натурального дерева').",
        "hints": [
            "'Стул' is masculine, and 'из' requires Genitive case.",
            "'Он сделан из натурального дерева'.",
            "Correct reply: 'Он сделан из натурального дерева, очень прочный.'",
        ],
    },
    "en_ru_093": {
        "difficulty": 1,
        "speaker_avatar": "avatar_4",
        "messages": [
            {
                "sender": "friend",
                "name": "Оля",
                "text": "Я заварила свежий чай! Будешь с лимоном или с молоком?",
                "translation": "I brewed fresh tea! Would you like it with lemon or milk?",
            },
        ],
        "options": [
            "С лимоном и без сахара, пожалуйста!",
            "С лимон и без сахар, пожалуйста!",
            "В лимоне и на сахаре, пожалуйста!",
        ],
        "correct_index": 0,
        "reply_followup": "Уже несу! И ещё тёплый пирог к чаю.",
        "reply_followup_translation": "Bringing it right over! Plus warm pie to go with the tea.",
        "explanation_wrong": "'С' (with) takes Instrumental ('с лимоном'), and 'без' (without) takes Genitive ('без сахара').",
        "hints": [
            "Check endings after 'с' (Instrumental) and 'без' (Genitive).",
            "'С лимоном и без сахара, пожалуйста!'",
            "Correct reply: 'С лимоном и без сахара, пожалуйста!'",
        ],
    },
    "en_ru_099": {
        "difficulty": 2,
        "speaker_avatar": "avatar_5",
        "messages": [
            {
                "sender": "friend",
                "name": "Бариста",
                "text": "Добрый день! Что для вас приготовить?",
                "translation": "Good afternoon! What can I make for you?",
            },
        ],
        "options": [
            "Можно мне, пожалуйста, большой капучино с собой?",
            "Можно я, пожалуйста, большая капучино в собой?",
            "Принесите, пожалуйста, вчерашний счёт.",
        ],
        "correct_index": 0,
        "reply_followup": "Конечно! Один большой капучино с собой — будет готов через пару минут.",
        "reply_followup_translation": "Of course! One large cappuccino to go — ready in a couple of minutes.",
        "explanation_wrong": "A polite Russian order uses 'Можно мне...' (Dative), masculine 'большой капучино', and 'с собой' (to go).",
        "hints": [
            "Polite café order: 'Можно мне...' + 'с собой' (to go).",
            "'Можно мне, пожалуйста, большой капучино с собой?'",
            "Correct reply: 'Можно мне, пожалуйста, большой капучино с собой?'",
        ],
    },
    "en_ru_102": {
        "difficulty": 3,
        "speaker_avatar": "avatar_6",
        "messages": [
            {
                "sender": "friend",
                "name": "Официант",
                "text": "Вам понравился ужин? Может быть, десерт или кофе?",
                "translation": "Did you enjoy dinner? Perhaps dessert or coffee?",
            },
        ],
        "options": [
            "Спасибо, всё было очень вкусно! Принесите, пожалуйста, счёт.",
            "Спасибо, всё было очень вкусно! Принесите, пожалуйста, меню на завтрак.",
            "Спасибо, всё был очень вкусный! Принесите, пожалуйста, счёту.",
        ],
        "correct_index": 0,
        "reply_followup": "Рад, что вам понравилось! Сейчас принесу счёт — оплата картой или наличными?",
        "reply_followup_translation": "Glad you enjoyed it! I'll bring the bill right away — card or cash?",
        "explanation_wrong": "Neuter 'всё' takes 'было вкусно', and asking for the bill uses Accusative 'счёт' ('Принесите, пожалуйста, счёт').",
        "hints": [
            "You're finishing dinner and ready to pay.",
            "'всё было очень вкусно! Принесите, пожалуйста, счёт.'",
            "Correct reply: 'Спасибо, всё было очень вкусно! Принесите, пожалуйста, счёт.'",
        ],
    },
    "en_ru_108": {
        "difficulty": 3,
        "speaker_avatar": "avatar_7",
        "messages": [
            {
                "sender": "friend",
                "name": "Сергей",
                "text": "Мы вылетаем в шесть утра! Ты уже собрал чемодан?",
                "translation": "Our flight leaves at 6 AM! Have you packed your suitcase yet?",
            },
        ],
        "options": [
            "Почти! Осталось только положить паспорт и зарядку.",
            "Почти! Осталось только забыть паспорт и зарядку.",
            "Почти! Осталось только положить паспортах и зарядках.",
        ],
        "correct_index": 0,
        "reply_followup": "Отлично, проверь паспорт дважды — такси приедет в четыре!",
        "reply_followup_translation": "Great, double-check your passport — the taxi comes at four!",
        "explanation_wrong": "'Положить' (to put/pack) takes direct object Accusative ('паспорт и зарядку'), whereas 'забыть' means to forget!",
        "hints": [
            "You want to say you just need to pack ('положить') your passport and charger.",
            "'Осталось только положить паспорт и зарядку.'",
            "Correct reply: 'Почти! Осталось только положить паспорт и зарядку.'",
        ],
    },
    "en_ru_115": {
        "difficulty": 4,
        "speaker_avatar": "avatar_8",
        "messages": [
            {
                "sender": "friend",
                "name": "Прохожий",
                "text": "Вам нужно на центральный вокзал? Лучше поехать на метро.",
                "translation": "Do you need the central station? Better to take the metro.",
            },
            {
                "sender": "friend",
                "name": "Прохожий",
                "text": "Там будет одна пересадка на синюю ветку.",
                "translation": "There'll be one transfer to the blue line.",
            },
        ],
        "options": [
            "Спасибо! А на какой станции мне лучше выйти?",
            "Спасибо! А в какая станция мне лучше выйти?",
            "Спасибо! А на какой станции мне лучше прилететь?",
        ],
        "correct_index": 0,
        "reply_followup": "Выходите на третьей остановке — выход прямо к главному входу вокзала!",
        "reply_followup_translation": "Get off at the third stop — the exit leads straight to the station's main entrance!",
        "explanation_wrong": "'At which station' takes 'на' + Prepositional ('на какой станции'), and getting off the metro is 'выйти' (not 'прилететь' — to arrive by plane).",
        "hints": [
            "Check Prepositional case with 'станция' ('на какой станции') and the right verb for getting off.",
            "'А на какой станции мне лучше выйти?'",
            "Correct reply: 'Спасибо! А на какой станции мне лучше выйти?'",
        ],
    },
}


def upgrade_direction(direction: str, chat_updates: dict[str, dict]) -> None:
    path = ROOT / "content" / direction / "materials.json"
    materials = json.loads(path.read_text(encoding="utf-8"))

    # 1. Rewrite all chat dialogues with plausible linguistic distractors
    updated_chats = 0
    for m in materials:
        if m["id"] in chat_updates:
            m.update(chat_updates[m["id"]])
            m["learning_phase"] = 5
            m["learning_stage"] = 5
            updated_chats += 1

    # 2. Enforce strict taught-before-tested alignment on RU->EN entry topic "family"
    #    (No untaught idioms like "take after" or "get along" before they are introduced!)
    if direction == "ru_en":
        by_id = {m["id"]: m for m in materials}

        if "ru_en_stage2_gr_family" in by_id:
            by_id["ru_en_stage2_gr_family"].update({
                "rule_title": "Притяжательный падеж 's и планы с Present Continuous",
                "summary": "Чтобы сказать, кому принадлежит вещь или родственник, добавь 's к имени (my sister's bag). А чтобы рассказать о запланированной семейной встрече в будущем, используй am/is/are + глагол-ing и предлог on с днём недели.",
                "pattern": "my sister's house · my siblings are visiting me on Sunday",
                "examples": [
                    {"target": "My sibling's room is very cozy.", "translation": "Комната моего брата/сестры очень уютная."},
                    {"target": "My relatives are visiting us on Sunday.", "translation": "Наши родственники приедут к нам в гости в воскресенье."},
                ],
                "learning_phase": 0,
                "learning_stage": 1,
                "card_role": "grammar_rule",
            })

        if "ru_en_stage3_ex_family" in by_id:
            by_id["ru_en_stage3_ex_family"].update({
                "rule_title": "Живые фразы темы «Семья»",
                "summary": "Посмотри, как изученные слова sibling и relative работают вместе с 's и планами на выходные:",
                "pattern": "sibling · relative · 's · are visiting on Sunday",
                "examples": [
                    {"target": "I have two siblings — an older brother and a younger sister.", "translation": "У меня двое братьев и сестёр — старший брат и младшая сестра."},
                    {"target": "We visit our relatives every Sunday.", "translation": "Мы навещаем наших родственников каждое воскресенье."},
                    {"target": "My brother's family is visiting us on Sunday.", "translation": "Семья моего брата приедет к нам в воскресенье."},
                ],
                "learning_phase": 0,
                "learning_stage": 1,
                "card_role": "usage_examples",
            })

        # Phase 1 Recognition: directly checks taught word "sibling"
        if "ru_en_007" in by_id:
            by_id["ru_en_007"].update({
                "prompt_title": "Узнавание слова в контексте",
                "question": "Что означает слово «sibling» в предложении: «I have two siblings»?",
                "subtext": "Вспомни первое слово, которое ты только что изучил в этой теме.",
                "tts_text": "I have two siblings.",
                "options": [
                    "Родной брат или родная сестра",
                    "Сосед по лестничной клетке",
                    "Дальний знакомый по работе",
                    "Двоюродный дядя",
                ],
                "correct_index": 0,
                "explanation_wrong": "Слово sibling объединяет родных братьев и сестёр независимо от пола.",
                "hints": [
                    "Это слово относится к самым близким членам семьи твоего поколения.",
                    "В русском нет одного слова — мы говорим «родной брат или сестра».",
                    "Верный ответ: «Родной брат или родная сестра».",
                ],
                "intro_prereq_id": "ru_en_001",
                "learning_phase": 1,
                "learning_stage": 2,
                "card_role": "recognition",
                "difficulty": 1,
            })

        # Add dedicated Phase 3 Active Recall card for "family" testing exact taught rule ('s + on Sunday)
        if "ru_en_family_recall" not in by_id:
            materials.append({
                "id": "ru_en_family_recall",
                "topic_id": "family",
                "format": "standard_quiz",
                "skill": "grammar",
                "difficulty": 1,
                "prompt_title": "Воспроизведение правила",
                "question": "Выбери правильную форму: «___ relatives are visiting us ___ Sunday» (Родственники моей сестры приедут к нам в воскресенье).",
                "subtext": "Примени изученное правило притяжательного 's и предлог с днём недели.",
                "tts_text": "My sister's relatives are visiting us on Sunday.",
                "options": [
                    "My sister's ... on",
                    "My sisters ... at",
                    "My sister ... in",
                    "Sister of my ... on",
                ],
                "correct_index": 0,
                "explanation_wrong": "Принадлежность передаётся через 's (My sister's), а с днями недели всегда используется предлог on (on Sunday).",
                "hints": [
                    "Вспомни, как образуется притяжательный падеж с одним человеком и какой предлог нужен перед Sunday.",
                    "Нужны 's (sister's) и предлог on.",
                    "Верный ответ: 'My sister's ... on'.",
                ],
                "intro_prereq_id": "ru_en_stage2_gr_family",
                "learning_phase": 3,
                "learning_stage": 3,
                "card_role": "recall",
            })

        # Phase 6 Final Mastery Check: synthesizes ONLY taught vocabulary & grammar of "family"!
        if "ru_en_008" in by_id:
            by_id["ru_en_008"].update({
                "prompt_title": "Итоговая проверка темы «Семья»",
                "question": "Как правильно сказать: «Брат моей сестры и наши родственники приедут к нам в воскресенье»?",
                "subtext": "Объедини изученные слова (relative), притяжательный падеж ('s) и Present Continuous для планов.",
                "tts_text": "My sister's husband and our relatives are visiting us on Sunday.",
                "options": [
                    "My sister's husband and our relatives are visiting us on Sunday.",
                    "My sister husband and our relatives visited us at Sunday.",
                    "My sister's husband and our siblings is visiting us in Sunday.",
                    "Husband my sister and our relatives visit us at Sunday.",
                ],
                "correct_index": 0,
                "explanation_wrong": "Нужны притяжательный падеж (My sister's), множественное число глагола для планов (are visiting) и предлог on перед днём недели (on Sunday).",
                "hints": [
                    "Проверь 3 элемента: притяжательное 's, глагол are visiting и предлог on Sunday.",
                    "Только один вариант содержит и 'My sister's', и 'are visiting', и 'on Sunday'.",
                    "Верный ответ: 'My sister's husband and our relatives are visiting us on Sunday.'",
                ],
                "intro_prereq_id": "ru_en_stage2_gr_family",
                "learning_phase": 6,
                "learning_stage": 6,
                "card_role": "final_check",
                "difficulty": 1,
            })

    # 3. Assign clean learning_phase (0..6), learning_stage (1..6), and intro_prereq_id across ALL topics
    by_topic: dict[str, list[dict]] = {}
    for m in materials:
        by_topic.setdefault(m["topic_id"], []).append(m)

    for tid, cards in by_topic.items():
        first_word = next((c["id"] for c in cards if c["format"] == "word_intro"), None)
        first_grammar = next(
            (c["id"] for c in cards if c["format"] == "grammar_card" and c.get("card_role") != "usage_examples"),
            None,
        )
        for c in cards:
            fmt = c.get("format")
            role = c.get("card_role", "")
            if fmt in ("word_intro", "grammar_card"):
                c["learning_phase"] = 0
                c["learning_stage"] = 1
            elif role == "final_check":
                c["learning_phase"] = 6
                c["learning_stage"] = 6
            elif fmt == "chat_dialogue":
                c["learning_phase"] = 5
                c["learning_stage"] = 5
            elif fmt == "sentence_builder":
                c["learning_phase"] = 4
                c["learning_stage"] = 4
            elif fmt == "image_guess_input" or role == "recall":
                c["learning_phase"] = 3
                c["learning_stage"] = 3
            elif fmt == "two_columns":
                c["learning_phase"] = 2
                c["learning_stage"] = 2
            elif fmt == "image_guess_mcq" or role == "recognition":
                c["learning_phase"] = 1
                c["learning_stage"] = 2
            else:
                # Standard quiz: split cleanly between recognition (phase 1) and active recall (phase 3)
                if int(c.get("difficulty", 1)) >= 2:
                    c["learning_phase"] = 3
                    c["learning_stage"] = 3
                    c.setdefault("card_role", "recall")
                else:
                    c["learning_phase"] = 1
                    c["learning_stage"] = 2
                    c.setdefault("card_role", "recognition")

            # Wire real prerequisite link inside the topic for adaptive remediation
            if c["learning_phase"] > 0 and not c.get("intro_prereq_id"):
                if c.get("skill") == "grammar" and first_grammar:
                    c["intro_prereq_id"] = first_grammar
                elif first_word:
                    c["intro_prereq_id"] = first_word
                elif first_grammar:
                    c["intro_prereq_id"] = first_grammar

        # Ensure EVERY topic has an explicit final_check card
        if not any(c.get("card_role") == "final_check" for c in cards):
            graded = [c for c in cards if c["learning_phase"] > 0]
            if graded:
                last_q = next((c for c in reversed(graded) if c["format"] == "standard_quiz"), graded[-1])
                last_q["card_role"] = "final_check"
                last_q["learning_phase"] = 6
                last_q["learning_stage"] = 6

    path.write_text(json.dumps(materials, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[{direction}] Upgraded {len(materials)} cards, rewrote {updated_chats} chat dialogues.")


if __name__ == "__main__":
    upgrade_direction("ru_en", RU_EN_CHATS)
    upgrade_direction("en_ru", EN_RU_CHATS)
