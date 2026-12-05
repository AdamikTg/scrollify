"""Structure every topic in content/ru_en and content/en_ru into a complete 6-stage learning sequence:

1. vocab_intro          — New words, translation, transcription & pronunciation
2. grammar_rule         — Concise grammar rule & pattern for this topic
3. usage_examples       — Contextual real-life usage examples combining words + rule
4. basic_practice       — Simple recognition exercises (two_columns, image_guess_mcq, intro quiz)
5. interactive_practice — Deeper active tasks (chat_dialogue, sentence_builder, image_guess_input)
6. final_check          — Capstone final knowledge check for the topic
"""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

STAGE_LABELS = {
    1: ("Новые слова", "New Words"),
    2: ("Грамматика", "Grammar Rule"),
    3: ("Примеры в контексте", "Usage Examples"),
    4: ("Простая тренировка", "Basic Practice"),
    5: ("Интерактивная практика", "Interactive Practice"),
    6: ("Итоговая проверка", "Final Check"),
}

# Tailored Stage 2 grammar rule cards for vocabulary topics (ru_en)
RU_EN_GRAMMAR: dict[str, dict] = {
    "family": {
        "rule_title": "Притяжательный падеж 's и have got",
        "summary": "Чтобы сказать, кому кто принадлежит или рассказать о составе семьи, используем 's (my sister's name) и конструкцию have / has got.",
        "pattern": "I have got a ... / My brother's ... / They are my ...",
        "examples": [
            {"target": "I have got a younger sister and two cousins.", "translation": "У меня есть младшая сестра и двое двоюродных братьев."},
            {"target": "My sister's husband is very friendly.", "translation": "Муж моей сестры очень дружелюбный."},
        ],
        "hints": ["После единственного числа ставим 's: mother's, brother's.", "С he/she/it используем has got."],
    },
    "friends": {
        "rule_title": "Фразовые глаголы о дружбе: hang out, catch up, get along",
        "summary": "В живом английском общение с друзьями чаще описывают фразовыми глаголами, а не сухими словами из словаря.",
        "pattern": "hang out with + smb / catch up / get along well",
        "examples": [
            {"target": "We usually hang out after work on Fridays.", "translation": "Мы обычно тусуемся после работы по пятницам."},
            {"target": "I'd love to catch up with you this week!", "translation": "Очень хочу поболтать и узнать твои новости на этой неделе!"},
        ],
        "hints": ["catch up = наверстать упущенное в общении.", "get along = хорошо ладить."],
    },
    "appearance": {
        "rule_title": "Описание внешности: to be vs have got",
        "summary": "Рост и общее впечатление описываем через is/are (She is tall), а волосы, глаза и детали — через has got (She has got red hair).",
        "pattern": "She is + прилагательное / She has got + часть внешности",
        "examples": [
            {"target": "He is tall and wears round glasses.", "translation": "Он высокий и носит круглые очки."},
            {"target": "She has got wavy brown hair and freckles.", "translation": "У неё волнистые каштановые волосы и веснушки."},
        ],
        "hints": ["С прилагательными роста (tall, short) — глагол to be.", "С волосами и глазами — have/has got."],
    },
    "personality": {
        "rule_title": "Черты характера: be + прилагательное + to-infinitive",
        "summary": "Характер человека часто усиливают наречиями really / quite и конструкцией easy to talk to.",
        "pattern": "He is really + adj / easy to + verb",
        "examples": [
            {"target": "She is really outgoing and easy to talk to.", "translation": "Она очень общительная и с ней легко разговаривать."},
            {"target": "My teammate is calm and reliable.", "translation": "Мой коллега спокойный и надёжный."},
        ],
        "hints": ["Наречие really ставится перед прилагательным.", "easy to talk to = с ним/ней легко общаться."],
    },
    "daily_life": {
        "rule_title": "Present Simple и предлоги времени at / in / on",
        "summary": "Привычки и распорядок дня описываем в Present Simple. Точное время — at (at 7:00), части дня — in (in the morning), дни недели — on (on Monday).",
        "pattern": "Subject + V(s) + at [time] / in the [part of day] / on [day]",
        "examples": [
            {"target": "I wake up at seven in the morning on weekdays.", "translation": "Я просыпаюсь в семь утра по будням."},
            {"target": "My commute takes twenty minutes.", "translation": "Дорога на работу занимает двадцать минут."},
        ],
        "hints": ["С he/she/it добавляем окончание -s: wakes up, takes.", "at 7:00, in the morning, on Sunday."],
    },
    "clothing": {
        "rule_title": "wear vs put on и примерка одежды",
        "summary": "wear означает «носить (быть одетым в)», а put on — действие «надевать». Примерять вещь в магазине — try on.",
        "pattern": "be wearing + одежда / try on + a size up",
        "examples": [
            {"target": "She is wearing a warm wool jacket today.", "translation": "Сегодня на ней тёплая шерстяная куртка."},
            {"target": "Could I try on this coat in a larger size?", "translation": "Можно мне примерить это пальто на размер больше?"},
        ],
        "hints": ["put on — процесс надевания; wear — состояние.", "try on — примерить."],
    },
    "objects": {
        "rule_title": "Предлоги места: in, on, under, next to",
        "summary": "Чтобы сказать, где лежит вещь, используем in (внутри), on (на поверхности), next to (рядом с).",
        "pattern": "It is / They are + in / on / next to + the [place]",
        "examples": [
            {"target": "The scissors are in the second desk drawer.", "translation": "Ножницы лежат во втором ящике стола."},
            {"target": "My backpack is on the chair next to the door.", "translation": "Мой рюкзак на стуле рядом с дверью."},
        ],
        "hints": ["scissors и glasses всегда во множественном числе: They are.", "in the drawer = внутри ящика."],
    },
    "materials": {
        "rule_title": "Из чего сделан предмет: made of vs made from",
        "summary": "Если материал остаётся узнаваемым (дерево, стекло, шерсть), используем made of: made of wood, made of glass.",
        "pattern": "It is made of + [material]",
        "examples": [
            {"target": "This chair is made of solid oak wood.", "translation": "Этот стул сделан из цельного дуба."},
            {"target": "The bottle is made of clear recycled glass.", "translation": "Бутылка сделана из прозрачного переработанного стекла."},
        ],
        "hints": ["made of + материал без артикля (of wood, of wool, of glass)."],
    },
    "food": {
        "rule_title": "Исчисляемые и неисчисляемые продукты: a / some / any",
        "summary": "С неисчисляемыми продуктами (bread, milk, coffee) не ставим артикль a — используем some в просьбах и утверждениях, any в вопросах и отрицаниях.",
        "pattern": "a loaf of bread / some fresh tomatoes / Do we need any ...?",
        "examples": [
            {"target": "Could you buy some bread and fresh apples?", "translation": "Не мог бы ты купить немного хлеба и свежих яблок?"},
            {"target": "Do we need any milk for breakfast?", "translation": "Нам нужно молоко на завтрак?"},
        ],
        "hints": ["В вежливой просьбе (Could you...?) используем some.", "В обычном вопросе (Do we need...?) — any."],
    },
    "cafe_dining": {
        "rule_title": "Вежливый заказ в кафе: I'd like / Could I have",
        "summary": "В кафе вместо прямого 'Give me' всегда используют мягкие формулы I'd like... или Could I have... please.",
        "pattern": "I'd like a ... / Could I have ... takeaway, please?",
        "examples": [
            {"target": "I'd like an iced latte with oat milk, please.", "translation": "Мне, пожалуйста, айс-латте на овсяном молоке."},
            {"target": "Could we have the bill when you have a moment?", "translation": "Можно нам счёт, когда у вас будет минутка?"},
        ],
        "hints": ["I'd like = I would like (я бы хотел)."],
    },
    "travel": {
        "rule_title": "Планы на поездку: be going to и Present Continuous",
        "summary": "О намерениях и заранее запланированных поездках с билетами говорим через going to или Present Continuous.",
        "pattern": "We are flying to ... / I'm going to visit ...",
        "examples": [
            {"target": "We are flying to Prague in three days!", "translation": "Мы летим в Прагу через три дня!"},
            {"target": "I'm going to explore the Old Town on day one.", "translation": "Я собираюсь исследовать Старый город в первый день."},
        ],
        "hints": ["in three days = через три дня."],
    },
    "transport_city": {
        "rule_title": "Как объяснить дорогу: повелительное наклонение",
        "summary": "Инструкции маршрута начинаются прямо с глагола без подлежащего: Go straight, Turn left, Cross the street.",
        "pattern": "Go straight -> Turn left/right -> Take the bus / metro",
        "examples": [
            {"target": "Go straight to the crosswalk and turn left.", "translation": "Идите прямо до пешеходного перехода и поверните налево."},
            {"target": "Take the green line and get off at Central Station.", "translation": "Садитесь на зелёную ветку и выходите на Центральной станции."},
        ],
        "hints": ["get on = сесть в транспорт, get off = выйти из транспорта."],
    },
    "trips_stays": {
        "rule_title": "Вежливые просьбы в отеле: Could we / Would it be possible",
        "summary": "В отелях и апартаментах для раннего/позднего заезда и смены номера используют вежливые вопросы с Could и Would.",
        "pattern": "Could we do a self check-in? / Would it be possible to ...?",
        "examples": [
            {"target": "Our flight lands late, so could we do a self check-in?", "translation": "Наш рейс прилетает поздно, можно оформить самостоятельный заезд?"},
            {"target": "The room is lovely, though the street noise is a bit loud.", "translation": "Номер чудесный, хотя шум с улицы немного громкий."},
        ],
        "hints": ["though в середине фразы мягко вводит оговорку «хотя»."],
    },
}

# Tailored Stage 2 grammar rule cards for vocabulary topics (en_ru)
EN_RU_GRAMMAR: dict[str, dict] = {
    "family": {
        "rule_title": "У меня есть... (Saying who you have in your family)",
        "summary": "In Russian, 'I have' is expressed with «У меня есть + nominative». Remember Russian nouns change endings by gender (младший брат vs младшая сестра).",
        "pattern": "У меня есть + [прилагательное + существительное]",
        "examples": [
            {"target": "У меня есть младшая сестра и старший брат.", "translation": "I have a younger sister and an older brother."},
            {"target": "В воскресенье мы собираемся всей семьёй.", "translation": "On Sunday we gather with the whole family."},
        ],
        "hints": ["Use «есть» when stating existence: У меня есть сестра."],
    },
    "friends": {
        "rule_title": "Давай + будущее время (Suggesting plans with friends)",
        "summary": "Use «Давай + 1st-person plural verb» to suggest doing something together cleanly and naturally, just like English 'Let's...'.",
        "pattern": "Давай + встретимся / пойдём + во сколько / где",
        "examples": [
            {"target": "Давай встретимся в семь вечера у метро!", "translation": "Let's meet at seven in the evening by the metro!"},
            {"target": "Мы всегда поддерживаем друг друга.", "translation": "We always support each other."},
        ],
        "hints": ["«друг друга» means 'each other'."],
    },
    "appearance": {
        "rule_title": "Внешность: с + Творительный падеж (with dark hair)",
        "summary": "To describe hair or eyes, pair «с» with the Instrumental case (с тёмными волосами, с голубыми глазами), and use «в очках» for wearing glasses.",
        "pattern": "Он/Она + [высокий/ая], с + [Творительный], в + [одежда/очки]",
        "examples": [
            {"target": "Он высокий, с тёмными волосами и в очках.", "translation": "He is tall, with dark hair and wearing glasses."},
            {"target": "У неё светлые волосы и добрая улыбка.", "translation": "She has fair hair and a kind smile."},
        ],
        "hints": ["«в очках» = wearing glasses (Prepositional plural)."],
    },
    "personality": {
        "rule_title": "Какой он по характеру? (Describing character)",
        "summary": "Russian adjectives match the person's gender: надёжный / надёжная, спокойный / спокойная. Add «с ним/ней легко...» to express how someone feels to work with.",
        "pattern": "Он очень + [прилагательное], с ним легко + [инфинитив]",
        "examples": [
            {"target": "Он очень надёжный и спокойный.", "translation": "He is very reliable and calm."},
            {"target": "С ним легко работать в одной команде.", "translation": "He is easy to work with on the same team."},
        ],
        "hints": ["Masculine adjectives often end in -ый/-ий, feminine in -ая/-яя."],
    },
    "daily_life": {
        "rule_title": "Время и распорядок дня: в + час, по + будням",
        "summary": "Use «в» for exact clock time (в семь утра) and «по + Dative plural» for recurring days (по будням = on weekdays).",
        "pattern": "Обычно я + [глагол] + в [время] + по будням",
        "examples": [
            {"target": "Обычно я просыпаюсь в семь утра по будням.", "translation": "I usually wake up at seven in the morning on weekdays."},
            {"target": "Утром я пью кофе и иду на работу.", "translation": "In the morning I drink coffee and go to work."},
        ],
        "hints": ["«в семь утра» = at 7 a.m."],
    },
    "clothing": {
        "rule_title": "Надеть vs Носить (Put on vs Wear)",
        "summary": "Use «надеть» for putting an item on yourself right now (надену куртку — Accusative), and «носить» for habitually wearing something.",
        "pattern": "Сегодня холодно, поэтому я надену + [Винительный]",
        "examples": [
            {"target": "Сегодня сильный ветер, я надену тёплую куртку и шапку.", "translation": "There is a strong wind today, I'll put on a warm jacket and hat."},
            {"target": "Осенью я часто ношу удобный шарф.", "translation": "In autumn I often wear a comfortable scarf."},
        ],
        "hints": ["Feminine -а becomes -у in Accusative: куртка → куртку."],
    },
    "objects": {
        "rule_title": "Где лежит предмет? Предложный падеж (в коридоре, на столе)",
        "summary": "To answer «Где?» (Where?), Russian uses «в / на + Prepositional case», usually ending in -е (коридор → в коридоре, стол → на столе).",
        "pattern": "Он стоит / лежит + в / на + [Предложный -е]",
        "examples": [
            {"target": "Рюкзак стоит в коридоре, рядом с зонтом.", "translation": "The backpack is standing in the hallway, right next to the umbrella."},
            {"target": "Книга лежит на столе.", "translation": "The book is lying on the table."},
        ],
        "hints": ["«рядом с + Instrumental» = right next to."],
    },
    "materials": {
        "rule_title": "Из чего сделано? Из + Родительный падеж",
        "summary": "To say what something is made of, use «из + Genitive case»: из шерсти (of wool), из дерева (of wood), из стекла (of glass).",
        "pattern": "Сделан(о) из + [Родительный падеж]",
        "examples": [
            {"target": "Этот шарф сделан из натуральной шерсти.", "translation": "This scarf is made of natural wool."},
            {"target": "Стул сделан из прочного дерева.", "translation": "The chair is made of sturdy wood."},
        ],
        "hints": ["дерево → из дерева, стекло → из стекла, шерсть → из шерсти."],
    },
    "food": {
        "rule_title": "С и Без в еде и напитках (With & Without)",
        "summary": "Pair «с» with Instrumental (со сметаной, с молоком) and «без» with Genitive (без сахара, без молока).",
        "pattern": "с + [Творительный] / без + [Родительный]",
        "examples": [
            {"target": "Борщ особенно вкусный со сметаной и свежим хлебом!", "translation": "Borscht is especially delicious with sour cream and fresh bread!"},
            {"target": "Мне стакан холодной воды, пожалуйста.", "translation": "A glass of cold water for me, please."},
        ],
        "hints": ["«с» becomes «со» before difficult clusters like сметаной."],
    },
    "food_cafe": {
        "rule_title": "Заказ в кафе: Можно мне... / С молоком, без сахара",
        "summary": "Ordering politely in Russian uses «Можно мне...» or direct noun + «пожалуйста», with «с + Instrumental» and «без + Genitive» for modifiers.",
        "pattern": "Мне кофе с молоком и без сахара, пожалуйста.",
        "examples": [
            {"target": "Вам кофе с молоком или без?", "translation": "Would you like your coffee with milk or without?"},
            {"target": "С молоком, пожалуйста, и без сахара.", "translation": "With milk, please, and without sugar."},
        ],
        "hints": ["молоко → с молоком; сахар → без сахара."],
    },
    "travel": {
        "rule_title": "Куда? (Direction with Accusative) vs Где? (Location)",
        "summary": "Movement toward a destination uses «в / на + Accusative» (в аэропорт, на вокзал), while location uses Prepositional (в рюкзаке).",
        "pattern": "ехать в + [Винительный] / лежать в + [Предложный]",
        "examples": [
            {"target": "Паспорт и билеты уже лежат в рюкзаке.", "translation": "The passport and tickets are already in the backpack."},
            {"target": "Мы выезжаем в аэропорт через час.", "translation": "We are heading to the airport in an hour."},
        ],
        "hints": ["Movement (куда?) -> в аэропорт; static place (где?) -> в рюкзаке."],
    },
    "travel_transport": {
        "rule_title": "Навигация в метро: пересадка на + Винительный",
        "summary": "For metro transfers use «пересадка на + Accusative» (на Кольцевую линию), and «нужен / нужна / нужно» agreeing with the noun's gender.",
        "pattern": "Тебе нужна + [линия] / На следующей станции пересадка на + [Винительный]",
        "examples": [
            {"target": "Тебе нужна коричневая Кольцевая линия.", "translation": "You need the brown Circle line."},
            {"target": "На следующей станции пересадка на Кольцевую.", "translation": "At the next station there is a transfer to the Circle line."},
        ],
        "hints": ["линия is feminine, so use «нужна»."],
    },
}


def build_usage_card(direction: str, topic: dict, topic_cards: list[dict], grammar_card: dict | None) -> dict:
    """Create a Stage 3 contextual Usage Examples card combining the topic's words and grammar rule."""
    tid = topic["id"]
    is_ru = direction == "ru_en"
    examples: list[dict] = []

    # Collect real example sentences from this topic's word_intro & grammar_card
    for c in topic_cards:
        if c.get("format") == "word_intro" and c.get("example_target"):
            examples.append(
                {
                    "target": c["example_target"],
                    "translation": c.get("example_translation", ""),
                }
            )
        if len(examples) >= 2:
            break

    if grammar_card:
        for ex in grammar_card.get("examples") or []:
            if ex.get("target") and all(e["target"] != ex["target"] for e in examples):
                examples.append(ex)
            if len(examples) >= 3:
                break

    if not examples:
        for c in topic_cards:
            for m in c.get("messages") or []:
                if m.get("text"):
                    examples.append({"target": m["text"], "translation": m.get("translation", "")})
                    break
            if len(examples) >= 2:
                break

    title = topic["title_ru"] if is_ru else topic["title_en"]
    return {
        "id": f"{direction}_stage3_ex_{tid}",
        "topic_id": tid,
        "format": "grammar_card",
        "card_role": "usage_examples",
        "learning_stage": 3,
        "difficulty": int(topic.get("level_min", 1)),
        "prompt_title": "Примеры в контексте" if is_ru else "Usage in Context",
        "rule_title": (
            f"Как это звучит в речи: {title}"
            if is_ru
            else f"How it sounds in context: {title}"
        ),
        "summary": (
            "Прочитай и послушай живые примеры с новыми словами и правилом — сразу после этого перейдём к практике!"
            if is_ru
            else "Read and listen to natural examples combining your new vocabulary and grammar before practicing!"
        ),
        "pattern": "",
        "examples": examples[:3],
        "audio_text": examples[0]["target"] if examples else title,
        "hints": [
            "Нажми на динамик, чтобы услышать естественную интонацию."
            if is_ru
            else "Tap the speaker icon to hear natural pronunciation."
        ],
    }


def classify_stage_for_existing(card: dict) -> int:
    fmt = card.get("format", "word_intro")
    if fmt == "word_intro":
        return 1
    if fmt == "grammar_card":
        return 2
    if fmt in ("image_guess_mcq", "two_columns"):
        return 4
    if fmt in ("chat_dialogue", "sentence_builder", "image_guess_input"):
        return 5
    # standard_quiz defaults to Stage 4 (the hardest one per topic gets promoted to Stage 6!)
    return 4


def process_direction(direction: str) -> None:
    t_path = ROOT / "content" / direction / "topics.json"
    m_path = ROOT / "content" / direction / "materials.json"
    topics = json.loads(t_path.read_text(encoding="utf-8"))
    materials = json.loads(m_path.read_text(encoding="utf-8"))

    # Remove previously generated synthetic stage2/stage3 cards so script is 100% idempotent
    materials = [
        m for m in materials
        if not str(m.get("id", "")).startswith((f"{direction}_stage2_gr_", f"{direction}_stage3_ex_"))
    ]

    by_topic: dict[str, list[dict]] = {}
    for m in materials:
        m["learning_stage"] = classify_stage_for_existing(m)
        by_topic.setdefault(m["topic_id"], []).append(m)

    grammar_bank = RU_EN_GRAMMAR if direction == "ru_en" else EN_RU_GRAMMAR
    additions: list[dict] = []

    for t in topics:
        if t.get("tier", 1) == 0:
            continue
        tid = t["id"]
        t_cards = by_topic.get(tid, [])
        if not t_cards:
            continue

        # 1. Ensure Stage 2 (Grammar Rule) exists for every topic
        existing_grammar = [c for c in t_cards if c.get("format") == "grammar_card"]
        primary_grammar = existing_grammar[0] if existing_grammar else None
        if not primary_grammar and tid in grammar_bank:
            g = grammar_bank[tid]
            is_ru = direction == "ru_en"
            primary_grammar = {
                "id": f"{direction}_stage2_gr_{tid}",
                "topic_id": tid,
                "format": "grammar_card",
                "card_role": "grammar_rule",
                "learning_stage": 2,
                "difficulty": int(t.get("level_min", 1)),
                "prompt_title": "Грамматическое правило" if is_ru else "Grammar Rule",
                "rule_title": g["rule_title"],
                "summary": g["summary"],
                "pattern": g["pattern"],
                "examples": g["examples"],
                "audio_text": g["examples"][0]["target"] if g.get("examples") else g["rule_title"],
                "hints": g.get("hints", []),
            }
            additions.append(primary_grammar)
            t_cards.append(primary_grammar)

        # 2. Ensure Stage 3 (Usage Examples) exists for every topic
        usage_card = build_usage_card(direction, t, t_cards, primary_grammar)
        additions.append(usage_card)
        t_cards.append(usage_card)

        # 3. Ensure Stage 6 (Final Check) exists for every topic by designating the best capstone graded card
        # Prefer a standard_quiz (highest difficulty / last), else sentence_builder, else chat_dialogue
        graded_candidates = [
            c for c in t_cards
            if c.get("format") in ("standard_quiz", "sentence_builder", "chat_dialogue", "two_columns")
        ]
        if graded_candidates:
            std_quizzes = [c for c in graded_candidates if c.get("format") == "standard_quiz"]
            if len(std_quizzes) >= 1:
                capstone = sorted(std_quizzes, key=lambda x: (int(x.get("difficulty", 1)), x["id"]))[-1]
            else:
                capstone = sorted(graded_candidates, key=lambda x: (int(x.get("difficulty", 1)), x["id"]))[-1]
            capstone["learning_stage"] = 6
            capstone["card_role"] = "final_check"

    all_out = materials + additions
    m_path.write_text(json.dumps(all_out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # Summary stats
    stage_counts = {s: sum(1 for c in all_out if c.get("learning_stage") == s) for s in range(1, 7)}
    print(f"{direction}: {len(all_out)} total cards | stages 1..6 = {stage_counts}")


if __name__ == "__main__":
    process_direction("ru_en")
    process_direction("en_ru")
