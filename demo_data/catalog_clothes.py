import random

SV, OS, LM = "savage", "ostin", "lamoda"

CLOTHES_CATEGORIES = [
    {"slug": "clothes", "name": "Одежда и обувь", "parent": None,
     "keywords": "одежда, обувь, шопинг, гардероб"},
    {"slug": "tshirts", "name": "Футболки", "parent": "clothes",
     "keywords": "футболка, футболки, лонгслив, майка, поло"},
    {"slug": "hoodies", "name": "Худи и свитшоты", "parent": "clothes",
     "keywords": "худи, толстовка, толстовки, свитшот, свитшоты, кофта"},
    {"slug": "jeans", "name": "Джинсы", "parent": "clothes",
     "keywords": "джинсы, джинс, штаны, брюки, деним"},
    {"slug": "jackets", "name": "Куртки", "parent": "clothes",
     "keywords": "куртка, куртки, бомбер, ветровка, пуховик, верхняя одежда"},
    {"slug": "sneakers", "name": "Кроссовки и кеды", "parent": "clothes",
     "keywords": "кроссовки, кроссовок, кеды, обувь, сникерсы"},
]

CLOTHES_BRANDS = ["OSTIN", "Savage", "Levi's", "Nike", "Adidas", "Puma", "The North Face", "Reebok"]

CLOTHES_WEIGHT = {"tshirts": 0.3, "hoodies": 0.7, "jeans": 0.8, "jackets": 1.4, "sneakers": 1.3}

TYPE = {"tshirts": "Футболка", "hoodies": "Худи", "jeans": "Джинсы", "jackets": "Куртка", "sneakers": "Кроссовки"}


def _p(cat, vendor, model, base, gender, color, fabric, season, type_=None, shops=()):
    params = [("Пол", gender, ""), ("Цвет", color, ""), ("Состав", fabric, ""), ("Сезон", season, "")]
    return dict(cat=cat, type=type_ or TYPE[cat], vendor=vendor, model=model, code="", params=params,
                base=base, kg=CLOTHES_WEIGHT[cat], shops=tuple(shops), warranty=0)


OSTIN_ONLY = (OS,)
CLOTHES_PRODUCTS = [
    _p("tshirts", "OSTIN", "базовая из хлопка", 799, "Женский", "белый", "хлопок 100%", "всесезонный", shops=(OS, LM)),
    _p("hoodies", "OSTIN", "оверсайз с капюшоном", 2499, "Женский", "серый меланж", "хлопок 80%, полиэстер 20%",
       "демисезон", shops=(OS, LM)),
    _p("tshirts", "OSTIN", "с принтом", 999, "Мужской", "чёрный", "хлопок 100%", "лето", shops=(OS,)),
    _p("jeans", "OSTIN", "straight", 2999, "Мужской", "синий", "хлопок 98%, эластан 2%", "всесезонный", shops=(OS,)),
    _p("jeans", "OSTIN", "mom fit", 3199, "Женский", "голубой", "хлопок 100%", "всесезонный", shops=(OS,)),
    _p("jackets", "OSTIN", "бомбер", 4999, "Мужской", "хаки", "полиэстер 100%", "демисезон", shops=(OS,)),
    _p("hoodies", "OSTIN", "круглый вырез", 1999, "Женский", "бежевый", "хлопок 100%", "демисезон",
       type_="Свитшот", shops=(OS,)),
    _p("sneakers", "OSTIN", "низкие", 2799, "Унисекс", "белый", "текстиль, резина", "лето", type_="Кеды", shops=(OS,)),
    _p("jackets", "OSTIN", "стёганый", 6999, "Женский", "чёрный", "полиэстер 100%", "зима", type_="Пуховик",
       shops=(OS,)),
    _p("tshirts", "OSTIN", "в рубчик", 1199, "Женский", "молочный", "хлопок 95%, эластан 5%", "демисезон",
       type_="Лонгслив", shops=(OS,)),
    _p("tshirts", "Savage", "Classic Logo", 1490, "Мужской", "чёрный", "хлопок 100%", "лето", shops=(SV, LM)),
    _p("hoodies", "Savage", "Street Fleece", 3990, "Унисекс", "графитовый", "хлопок 80%, полиэстер 20%", "демисезон",
       shops=(SV, LM)),
    _p("tshirts", "Savage", "Oversize Print", 1690, "Унисекс", "белый", "хлопок 100%", "лето", shops=(SV,)),
    _p("hoodies", "Savage", "Zip", 4290, "Мужской", "чёрный", "хлопок 85%, полиэстер 15%", "демисезон",
       shops=(SV,)),
    _p("jeans", "Savage", "Baggy", 4990, "Унисекс", "синий", "хлопок 100%", "всесезонный", shops=(SV,)),
    _p("jeans", "Savage", "Cargo", 5290, "Мужской", "оливковый", "хлопок 100%", "всесезонный", shops=(SV,)),
    _p("jackets", "Savage", "Varsity", 7990, "Унисекс", "чёрный с белым", "шерсть 40%, полиэстер 60%", "демисезон",
       type_="Бомбер", shops=(SV,)),
    _p("jackets", "Savage", "Windbreaker", 5490, "Унисекс", "красный", "нейлон 100%", "весна-осень",
       type_="Ветровка", shops=(SV,)),
    _p("sneakers", "Savage", "Chunky", 6990, "Унисекс", "белый с серым", "кожа, текстиль, резина", "всесезонный",
       shops=(SV,)),
    _p("hoodies", "Savage", "Crewneck", 3290, "Унисекс", "тёмно-зелёный", "хлопок 100%", "демисезон",
       type_="Свитшот", shops=(SV,)),
    _p("jeans", "Levi's", "501 Original", 8990, "Мужской", "синий", "хлопок 100%", "всесезонный", shops=(LM,)),
    _p("sneakers", "Nike", "Air Force 1 '07", 11990, "Мужской", "белый", "кожа, резина", "всесезонный", shops=(LM,)),
    _p("sneakers", "Adidas", "Samba OG", 9990, "Унисекс", "чёрный с белым", "кожа, замша, резина", "всесезонный",
       shops=(LM,)),
    _p("hoodies", "Puma", "Essentials Big Logo", 5490, "Мужской", "чёрный", "хлопок 70%, полиэстер 30%", "демисезон",
       shops=(LM,)),
    _p("jackets", "The North Face", "Thermoball Eco", 17990, "Мужской", "синий", "полиэстер 100%", "зима",
       shops=(LM,)),
    _p("tshirts", "Reebok", "Classic Vector", 2990, "Мужской", "белый", "хлопок 100%", "лето", shops=(LM,)),
]

CLOTHES_PRICE_FACTOR = {SV: 1.00, OS: 1.00, LM: 1.05}
LAMODA_BRANDS_ONLY = {"Levi's", "Nike", "Adidas", "Puma", "The North Face", "Reebok"}


def round_clothes_price(x):
    return int(round(x / 10.0) * 10 - 1)


def build_clothes_offers(id_prefix):
    rnd = random.Random(20261213)
    result = {SV: [], OS: [], LM: []}
    for prod in CLOTHES_PRODUCTS:
        for key in prod["shops"]:
            jitter = 1 + rnd.uniform(-0.03, 0.03)
            price = round_clothes_price(prod["base"] * CLOTHES_PRICE_FACTOR[key] * jitter)
            old = round_clothes_price(price * 1.2) if rnd.random() < 0.4 else None
            result[key].append({
                "id": f"{id_prefix[key]}{1000 + len(result[key]) + 1}", "prod": prod, "price": price,
                "old": old, "available": rnd.random() > 0.1, "no_weight": False,
            })
    return result
