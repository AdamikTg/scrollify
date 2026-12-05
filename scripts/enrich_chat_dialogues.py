"""Enrich all 32 chat_dialogue cards with speaker_avatar and natural followup_reply."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

SPEAKER_AVATAR = {
    # RU -> EN speakers
    "Maya": "avatar_1",
    "Alex": "avatar_2",
    "Chloe": "avatar_3",
    "Sam": "avatar_5",
    "Liam": "avatar_5",
    "Kate": "avatar_1",
    "Max": "avatar_2",
    "Ben": "avatar_8",
    "Olga": "avatar_3",
    "Emma": "avatar_6",
    "Daniel": "avatar_7",
    "Lucas": "avatar_8",
    "Sofia (Host)": "avatar_6",
    "Hotel Front Desk": "avatar_7",
    "Olivia": "avatar_6",
    "Noah": "avatar_2",
    # EN -> RU speakers
    "Dasha": "avatar_1",
    "Artem": "avatar_2",
    "Katya": "avatar_1",
    "Maxim": "avatar_5",
    "Anya": "avatar_6",
    "Sasha": "avatar_8",
    "Lena": "avatar_3",
    "Dima": "avatar_2",
    "Olya": "avatar_6",
    "Ilya": "avatar_7",
    "Nastya": "avatar_1",
    "Igor": "avatar_5",
    "Barista": "avatar_4",
    "Masha": "avatar_3",
    "Nikita": "avatar_2",
    "Pavel": "avatar_5",
}

FOLLOWUPS = {
    # RU -> EN
    "ru_en_005": {
        "text": "Aww, family dinner sounds lovely! Let's do next Saturday instead!",
        "translation": "Ой, семейный ужин — это здорово! Давай тогда в следующую субботу!",
    },
    "ru_en_013": {
        "text": "Awesome, see you at six by the entrance!",
        "translation": "Супер, увидимся в шесть у входа!",
    },
    "ru_en_014": {
        "text": "Yay! Thursday it is — I'll book our favorite table!",
        "translation": "Ура! Значит в четверг — я забронирую наш любимый столик!",
    },
    "ru_en_020": {
        "text": "That's great to hear! Introduce me to him tomorrow!",
        "translation": "Здорово слышать! Познакомь нас завтра!",
    },
    "ru_en_027": {
        "text": "Oh, I see her right by the window! Thanks a lot!",
        "translation": "О, я уже вижу её прямо у окна! Большое спасибо!",
    },
    "ru_en_035": {
        "text": "Good call — I'll grab the medium size right now!",
        "translation": "Хорошая идея — сейчас возьму размер побольше!",
    },
    "ru_en_044": {
        "text": "No rush at all, I saved you a cup of coffee!",
        "translation": "Не торопись, я оставил тебе чашку кофе!",
    },
    "ru_en_052": {
        "text": "Found them right away, you're a lifesaver!",
        "translation": "Сразу нашёл, ты просто спаситель!",
    },
    "ru_en_067": {
        "text": "Got it! Adding fresh bread and tomatoes to the basket.",
        "translation": "Понял! Кладу свежий хлеб и помидоры в корзину.",
    },
    "ru_en_072": {
        "text": "Coming right up — one iced oat latte on the way!",
        "translation": "Уже беру — один айс-латте на овсяном молоке в пути!",
    },
    "ru_en_080": {
        "text": "Perfect balance! Can't wait to explore Prague together!",
        "translation": "Идеальный баланс! Не терпится исследовать Прагу вместе!",
    },
    "ru_en_086": {
        "text": "Super clear directions, I can already spot the sign!",
        "translation": "Очень понятный маршрут, я уже вижу вывеску!",
    },
    "ru_en_091": {
        "text": "Of course! I'll send you the smart-lock code before your flight.",
        "translation": "Конечно! Пришлю вам код от умного замка перед вылетом.",
    },
    "ru_en_093": {
        "text": "We'd be happy to move you to a quiet courtyard room right away.",
        "translation": "Мы с радостью прямо сейчас переселим вас в тихий номер с видом во двор.",
    },
    "ru_en_107": {
        "text": "Whoa, now I'm jealous! Next time I'm definitely coming with you!",
        "translation": "Вау, теперь я завидую! В следующий раз точно пойду с тобой!",
    },
    "ru_en_113": {
        "text": "Thanks so much! I'll be right back in two minutes.",
        "translation": "Огромное спасибо! Вернусь буквально через две минуты.",
    },
    # EN -> RU
    "en_ru_025": {
        "text": "Как здорово! Сколько ей лет?",
        "translation": "How nice! How old is she?",
    },
    "en_ru_029": {
        "text": "Отлично, тогда давай в субботу днём пойдём в кино!",
        "translation": "Great, then let's go to the movies Saturday afternoon!",
    },
    "en_ru_034": {
        "text": "У меня тоже всё супер! Давай выпьем кофе на неделе?",
        "translation": "Everything's great with me too! Want to grab coffee this week?",
    },
    "en_ru_035": {
        "text": "Договорились! Буду ждать тебя у выхода из метро.",
        "translation": "Deal! I'll be waiting for you by the metro exit.",
    },
    "en_ru_038": {
        "text": "Это правда редкая и очень тёплая дружба!",
        "translation": "That really is a rare and wonderful friendship!",
    },
    "en_ru_044": {
        "text": "А, точно! Я сразу его узнал, спасибо!",
        "translation": "Oh right! I recognized him right away, thanks!",
    },
    "en_ru_052": {
        "text": "Звучит отлично — с такими людьми приятно в одной команде!",
        "translation": "Sounds great — it's a pleasure having people like that on a team!",
    },
    "en_ru_060": {
        "text": "Ничего себе, настоящий жаворонок!",
        "translation": "Wow, a true early bird!",
    },
    "en_ru_072": {
        "text": "Правильно, и шарф не забудь — ветер сегодня ледяной!",
        "translation": "Good call, and don't forget a scarf — the wind is freezing today!",
    },
    "en_ru_083": {
        "text": "Точно, вот он! Спасибо, что подсказал!",
        "translation": "Right, there it is! Thanks for letting me know!",
    },
    "en_ru_086": {
        "text": "Класс, надо и себе такой тёплый шарф присмотреть!",
        "translation": "Nice, I should get myself a warm scarf like that too!",
    },
    "en_ru_093": {
        "text": "Сейчас принесу свежую холодную воду!",
        "translation": "I'll bring you some fresh cold water right away!",
    },
    "en_ru_099": {
        "text": "Отлично, будет готово через пару минут!",
        "translation": "Great, it will be ready in a couple of minutes!",
    },
    "en_ru_102": {
        "text": "Звучит аппетитно! Обязательно закажу его сегодня!",
        "translation": "Sounds delicious! I'll definitely order it today!",
    },
    "en_ru_108": {
        "text": "Отлично, тогда выезжаем в аэропорт!",
        "translation": "Awesome, then let's head to the airport!",
    },
    "en_ru_115": {
        "text": "Супер, удачной дороги! Напиши, как приедешь.",
        "translation": "Great, have a smooth ride! Text me when you arrive.",
    },
}


def main() -> None:
    for direction in ("ru_en", "en_ru"):
        path = ROOT / "content" / direction / "materials.json"
        items = json.loads(path.read_text(encoding="utf-8"))
        updated = 0
        for item in items:
            if item.get("format") != "chat_dialogue":
                continue
            msgs = item.get("messages") or []
            speaker = msgs[0].get("name", "") if msgs else ""
            item["speaker_avatar"] = SPEAKER_AVATAR.get(speaker, "avatar_1")
            fu = FOLLOWUPS.get(item["id"])
            if fu:
                item["followup_reply"] = fu
            updated += 1
        path.write_text(json.dumps(items, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"Enriched {updated} chat_dialogue cards in {path}")


if __name__ == "__main__":
    main()
