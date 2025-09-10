import requests
from telegram import Bot, InputMediaPhoto
import time

VK_TOKEN = "vk1.a.0WWIUhMcecoOSeWZi2t009ObF94PY8ImVnJOXSoUIYJi5dY41cDp92ZF7JsEPlmopD27Vhd1e7OYmAh2otulpitSDirxCaGDHPIbJfmLsmAVZYR3g377-1CIaT1CTimmWqOwXBfbro8l0uSXKZCrBkIdPQI2yjGjXXA-cNIGODGErV9va2fcEoBeBH7DclU8lhp68TODhzD_HB9RnFWQJQ"
VK_GROUP_ID = "-159134608"         # id группы (с минусом, если сообщество)
TG_TOKEN = "8469608569:AAGgZqR4Jbppawy9prxwfRI3jEeMd1WUUWo"     
TG_CHAT_ID = "-1003074360560"       
CHECK_INTERVAL = 60                

bot = Bot(token=TG_TOKEN)
last_post_id = None

def get_last_post():
    url = "https://api.vk.com/method/wall.get"
    params = {
        "access_token": VK_TOKEN,
        "v": "5.131",
        "owner_id": VK_GROUP_ID,
        "count": 1
    }
    r = requests.get(url, params=params).json()
    return r["response"]["items"][0]

def send_post_to_tg(post):
    text = post.get("text", "")
    attachments = post.get("attachments", [])

    photos = []
    extra_links = []

    # собираем вложения
    for att in attachments:
        t = att["type"]

        if t == "photo":
            # берём максимальный размер фото
            photo = sorted(att["photo"]["sizes"], key=lambda x: x["width"])[-1]["url"]
            photos.append(photo)

        elif t == "video":
            video = f'https://vk.com/video{att["video"]["owner_id"]}_{att["video"]["id"]}'
            extra_links.append(f"🎥 Видео: {video}")

        elif t == "link":
            link = att["link"]["url"]
            title = att["link"].get("title", "")
            extra_links.append(f"🔗 {title}: {link}")

        elif t == "doc":
            file_url = att["doc"]["url"]
            extra_links.append(f"📄 Документ: {file_url}")

    # если есть фото — шлём альбом
    if photos:
        media = []
        for i, url in enumerate(photos):
            if i == 0:  # к первой картинке добавляем текст поста
                caption = text + ("\n\n" + "\n".join(extra_links) if extra_links else "")
                media.append(InputMediaPhoto(media=url, caption=caption))
            else:
                media.append(InputMediaPhoto(media=url))
        bot.send_media_group(chat_id=TG_CHAT_ID, media=media)
    else:
        # если фото нет, просто текст + ссылки
        msg = text
        if extra_links:
            msg += "\n\n" + "\n".join(extra_links)
        if msg.strip():
            bot.send_message(chat_id=TG_CHAT_ID, text=msg)

while True:
    try:
        post = get_last_post()
        if post["id"] != last_post_id:
            send_post_to_tg(post)
            last_post_id = post["id"]
    except Exception as e:
        print("Ошибка:", e)
    time.sleep(CHECK_INTERVAL)