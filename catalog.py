"""Independent demo catalog inspired by classic creme sandwich cookies.
All prices, availability and campaign terms are illustrative, not official.
"""
PRODUCTS = [
 {"id":"original","name_uz":"OREO Original","name_ru":"OREO Original","description_uz":"Qarsildoq kakao pechenyesi va mayin kremning klassik uyg‘unligi.","description_ru":"Классическое сочетание хрустящего какао-печенья и нежного крема.","price":18000,"weight":"154 g","category":"classic","stock":40,"image":"original"},
 {"id":"double_creme","name_uz":"OREO Double Creme","name_ru":"OREO Double Creme","description_uz":"Kremi yanada ko‘proq — har bir luqmada ikki karra zavq.","description_ru":"Больше крема — вдвое больше удовольствия в каждом кусочке.","price":24000,"weight":"170 g","category":"classic","stock":18,"image":"double_creme"},
 {"id":"vanilla","name_uz":"OREO Golden","name_ru":"OREO Golden","description_uz":"Oltin rangli pechenye va mayin vanilli krem.","description_ru":"Золотистое печенье и нежный ванильный крем.","price":20000,"weight":"154 g","category":"golden","stock":29,"image":"golden"},
 {"id":"mini","name_uz":"OREO Mini","name_ru":"OREO Mini","description_uz":"Kichik format, ulashish va yo‘lda zavqlanish uchun.","description_ru":"Мини-формат, чтобы делиться и наслаждаться в пути.","price":19000,"weight":"120 g","category":"mini","stock":35,"image":"mini"},
 {"id":"thins","name_uz":"OREO Thins","name_ru":"OREO Thins","description_uz":"Yupqa, yengil va qarsildoq nafis pechenye.","description_ru":"Тонкое, лёгкое и хрустящее печенье для изящного перекуса.","price":21000,"weight":"96 g","category":"mini","stock":21,"image":"thins"},
 {"id":"chocolate","name_uz":"OREO Chocolate Creme","name_ru":"OREO Chocolate Creme","description_uz":"Kakao ta’mini yanada boyituvchi shokoladli krem.","description_ru":"Шоколадный крем с глубоким насыщенным вкусом какао.","price":22000,"weight":"160 g","category":"chocolate","stock":32,"image":"chocolate"},
 {"id":"cakesters","name_uz":"OREO Birthday Cake","name_ru":"OREO Birthday Cake","description_uz":"Bayram kayfiyatidagi shirin kremli maxsus demo ta’m.","description_ru":"Праздничный вариант с нежным сладким кремом — демо-вкус.","price":26000,"weight":"154 g","category":"limited","stock":16,"image":"birthday_cake"},
]
PRODUCT_IDS = tuple(p["id"] for p in PRODUCTS)
