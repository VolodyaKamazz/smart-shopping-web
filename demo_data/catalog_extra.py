import random

# Brand|Model|diag|mpn|cfg:price,...   (cfg "RAM/ROM" либо только ROM; ROM в ГБ или 1TB/2TB)
PHONES = """
Apple|iPhone 13|6.1||128:44990,256:54990,512:70990
Apple|iPhone 14|6.1||128:52990,256:62990,512:79990
Apple|iPhone 14 Plus|6.7||128:60990,256:70990,512:88990
Apple|iPhone 15|6.1||256:79990,512:99990
Apple|iPhone 15 Plus|6.7||128:78990,256:88990,512:108990
Apple|iPhone 15 Pro|6.1||128:92990,512:120990,1TB:143990
Apple|iPhone 15 Pro Max|6.7||256:109990,512:129990,1TB:149990
Apple|iPhone 16|6.1||128:79990,256:90990,512:112990
Apple|iPhone 16 Plus|6.7||128:92990,256:103990,512:125990
Apple|iPhone 16 Pro|6.3||128:112990,256:123990,512:145990,1TB:167990
Apple|iPhone 16 Pro Max|6.9||256:137990,512:157990,1TB:177990
Apple|iPhone 16e|6.1||128:62990,256:72990,512:92990
Apple|iPhone 17|6.3||256:89990,512:114990
Apple|iPhone Air|6.5||256:99990,512:124990,1TB:149990
Apple|iPhone 17 Pro|6.3||256:124990,512:144990,1TB:164990
Apple|iPhone 17 Pro Max|6.9||256:134990,512:154990,1TB:174990,2TB:199990
Samsung|Galaxy S23|6.1|SM-S911B|8/128:49990,8/256:55990
Samsung|Galaxy S23+|6.6|SM-S916B|8/256:62990,8/512:72990
Samsung|Galaxy S23 Ultra|6.8|SM-S918B|8/256:79990,12/256:84990,12/512:94990,12/1TB:109990
Samsung|Galaxy S23 FE|6.4|SM-S711B|8/128:39990,8/256:44990
Samsung|Galaxy S24|6.2|SM-S921B|8/128:56990,8/512:77990
Samsung|Galaxy S24+|6.7|SM-S926B|12/256:73990
Samsung|Galaxy S24 Ultra|6.8|SM-S928B|12/256:99990,12/512:114990,12/1TB:134990
Samsung|Galaxy S24 FE|6.7|SM-S721B|8/128:46990,8/256:51990,8/512:61990
Samsung|Galaxy S25|6.2|SM-S931B|12/128:69990,12/256:76990,12/512:89990
Samsung|Galaxy S25+|6.7|SM-S936B|12/256:89990,12/512:102990
Samsung|Galaxy S25 Ultra|6.9|SM-S938B|12/256:114990,12/512:129990,12/1TB:152990
Samsung|Galaxy S25 Edge|6.7|SM-S937B|12/256:99990,12/512:115990
Samsung|Galaxy S25 FE|6.7|SM-S731B|8/128:55990,8/256:61990,8/512:72990
Samsung|Galaxy A05|6.7|SM-A055F|4/64:9490,4/128:10490,6/128:11990
Samsung|Galaxy A05s|6.7|SM-A057F|4/64:11490,4/128:12990,6/128:14490
Samsung|Galaxy A06|6.7|SM-A065F|4/64:9990,4/128:11490,6/128:12990
Samsung|Galaxy A15|6.5|SM-A155F|4/128:13990,6/128:15490,8/256:18490
Samsung|Galaxy A16|6.7|SM-A165F|4/128:15490,6/128:16990,8/256:19990
Samsung|Galaxy A25 5G|6.5|SM-A256E|6/128:21990,8/128:23490,8/256:25990
Samsung|Galaxy A26 5G|6.7|SM-A266B|6/128:23990,8/128:25490,8/256:27990
Samsung|Galaxy A35 5G|6.6|SM-A356E|6/128:26990,8/128:28490,8/256:31990
Samsung|Galaxy A36 5G|6.7|SM-A366B|8/128:31990,8/256:34990,12/256:38490
Samsung|Galaxy A55 5G|6.6|SM-A556B|8/128:30990,12/256:38990
Samsung|Galaxy A56 5G|6.7|SM-A566B|8/128:36990,8/256:39990,12/256:43990
Samsung|Galaxy M15 5G|6.5|SM-M156B|4/128:15990,6/128:17990
Samsung|Galaxy M35 5G|6.6|SM-M356B|6/128:22990,8/128:24490,8/256:26990
Samsung|Galaxy M55 5G|6.7|SM-M556B|8/128:27990,8/256:30990,12/256:34490
Samsung|Galaxy Z Flip5|6.7|SM-F731B|8/256:74990,8/512:84990
Samsung|Galaxy Z Fold5|7.6|SM-F946B|12/256:114990,12/512:124990,12/1TB:139990
Samsung|Galaxy Z Flip6|6.7|SM-F741B|12/256:89990,12/512:99990
Samsung|Galaxy Z Fold6|7.6|SM-F956B|12/256:139990,12/512:152990,12/1TB:169990
Samsung|Galaxy Z Flip7|6.9|SM-F766B|12/256:97990,12/512:110990
Samsung|Galaxy Z Fold7|8.0|SM-F966B|12/256:159990,12/512:174990,16/1TB:199990
Xiaomi|13T|6.67||8/256:34990,12/256:37990,12/512:42990
Xiaomi|13T Pro|6.67||12/256:48990,12/512:53990,12/1TB:59990
Xiaomi|14|6.36||12/256:59990,12/512:67990
Xiaomi|14T|6.67||12/512:49990
Xiaomi|14T Pro|6.67||12/256:54990,12/512:59990,12/1TB:66990
Xiaomi|15|6.36||12/256:69990,12/512:77990
Xiaomi|15T|6.83||12/256:54990,12/512:60990
Xiaomi|15T Pro|6.83||12/256:68990,12/512:74990,12/1TB:82990
Xiaomi|Redmi Note 12|6.67||6/128:14990,8/128:16490,8/256:18990
Xiaomi|Redmi Note 12 Pro|6.67||8/256:23990,12/256:26990
Xiaomi|Redmi Note 13|6.67||6/128:15990,8/128:17490,8/256:19990
Xiaomi|Redmi Note 13 Pro|6.67||12/256:26990,12/512:29990
Xiaomi|Redmi Note 13 Pro+|6.67||8/256:31990,12/512:36990
Xiaomi|Redmi Note 14|6.67||6/128:15990,8/128:17490,8/256:19990
Xiaomi|Redmi Note 14 Pro|6.67||8/256:24990,12/512:29990
Xiaomi|Redmi Note 14 Pro+|6.67||8/256:29990,12/256:32990,12/512:36990
Xiaomi|Redmi 12|6.79||4/128:10990,8/256:13990
Xiaomi|Redmi 12C|6.71||3/64:7990,4/128:9490
Xiaomi|Redmi 13C|6.74||4/128:9990,6/128:11490,8/256:13490
Xiaomi|Redmi 13|6.79||6/128:12990,8/128:14490,8/256:16490
Xiaomi|Redmi 14C|6.88||4/128:10990,6/128:12490,8/256:14490
Xiaomi|Redmi 15C|6.9||4/128:11990,6/128:13490,8/256:15990
Xiaomi|Redmi A3|6.71||3/64:6990,4/128:8490
Xiaomi|Redmi A5|6.88||3/64:7490,4/128:8990
POCO|X6|6.67||8/256:26990,12/512:31990
POCO|X6 Pro|6.67||8/256:29990,12/512:34990
POCO|X7|6.67||8/256:25990,12/256:27990
POCO|X7 Pro|6.67||8/256:31990,12/256:34990,12/512:38990
POCO|F6|6.67||8/256:33990,12/512:39990
POCO|F6 Pro|6.67||12/256:44990,12/512:49990,16/1TB:56990
POCO|F7|6.83||12/256:41990,12/512:46990
POCO|F7 Pro|6.67||12/256:47990,12/512:52990
POCO|M6|6.79||6/128:12990,8/256:15990
POCO|M6 Pro|6.67||8/256:19990,12/512:23990
POCO|M7 Pro|6.67||8/256:21990,12/512:25990
POCO|C65|6.74||6/128:10990,8/256:12990
POCO|C75|6.88||6/128:10990,8/256:12990
Honor|200 Pro|6.78||12/512:49990
Honor|200 Lite|6.7||8/256:21990
Honor|Magic6 Lite|6.78||8/256:24990
Honor|Magic6 Pro|6.8||12/512:74990
Honor|Magic7 Lite|6.78||8/256:29990
Honor|X6b|6.56||4/128:9990,6/128:11490
Honor|X7b|6.8||8/128:15990,8/256:17990
Honor|X7c|6.77||6/128:13990,8/256:15990
Honor|X8b|6.7||8/256:19990
Honor|X9b|6.78||8/256:26990,12/256:29490
Honor|90|6.7||8/256:29990,12/512:34990
Honor|90 Lite|6.7||8/256:19990
Honor|400|6.55||8/256:39990,12/512:46990
Honor|400 Lite|6.7||8/256:24990
Honor|Magic V3|7.92||12/512:149990
Huawei|nova 12i|6.7||8/128:15990,8/256:17990
Huawei|Pura 70|6.6||12/256:74990
Huawei|Pura 70 Pro|6.8||12/512:99990
Huawei|Mate 60 Pro|6.82||12/512:99990
OPPO|Reno11|6.7||8/256:34990
OPPO|Reno11 F|6.7||8/256:27990
OPPO|Reno12|6.7||12/256:39990,12/512:46990
OPPO|A38|6.56||4/128:10990
OPPO|A58|6.72||6/128:14990,8/128:16490
OPPO|A60|6.67||8/128:16990,8/256:18990
vivo|V30|6.78||8/256:36990,12/512:42990
vivo|V40|6.78||8/256:39990,12/512:45990
vivo|Y28|6.56||6/128:12990,8/128:13990
vivo|Y36|6.64||8/128:15990,8/256:17990
realme|12 Pro|6.7||8/256:29990,12/512:34990
realme|12 Pro+|6.7||8/256:36990,12/512:41990
realme|12+|6.67||8/256:23990,12/512:28990
realme|12x|6.67||6/128:13990,8/256:16990
realme|13 Pro|6.83||8/256:32990,12/512:37990
realme|13 Pro+|6.83||12/256:39990,12/512:44990
realme|13+|6.67||8/256:27990,12/512:32990
realme|GT 6|6.78||12/256:49990,16/512:56990
realme|Note 50|6.74||3/64:6990,4/128:8490
realme|C55|6.72||6/128:11990,8/256:13490
realme|C65|6.67||6/128:11990,8/256:13990
realme|C67|6.72||6/128:13990,8/256:15990
Infinix|Note 40|6.78||8/256:17990,12/256:19990
Infinix|Note 40 Pro|6.78||8/256:21990,12/256:23990
Infinix|Note 50 Pro|6.78||8/256:24990
Infinix|Hot 40i|6.56||4/128:8990,8/256:10990
Infinix|Hot 50|6.78||8/128:11990,8/256:13490
Infinix|Smart 8|6.6||4/64:6490,4/128:7490
Infinix|GT 20 Pro|6.78||8/256:27990,12/256:29990
Infinix|Zero 30 5G|6.78||12/256:26990
Tecno|Spark 20C|6.56||4/128:8490,8/128:9490
Tecno|Spark 20 Pro|6.78||8/256:14990
Tecno|Spark 30|6.78||8/256:15990
Tecno|Camon 30|6.78||12/256:25990
Tecno|Pova 6 Pro|6.78||8/256:21990,12/256:23990
Google|Pixel 7a|6.1||8/128:34990
Google|Pixel 8|6.2||8/128:49990,8/256:55990
Google|Pixel 8 Pro|6.7||12/128:64990,12/256:70990,12/512:79990
Google|Pixel 8a|6.1||8/128:42990,8/256:48990
Google|Pixel 9|6.3||12/128:59990,12/256:66990
Google|Pixel 9 Pro|6.3||16/128:79990,16/256:86990,16/512:96990
Google|Pixel 9 Pro XL|6.8||16/128:89990,16/256:96990,16/512:106990,16/1TB:119990
Google|Pixel 9a|6.3||8/128:50990,8/256:56990
Google|Pixel 10|6.3||12/128:67990,12/256:74990
Google|Pixel 10 Pro|6.3||16/256:99990,16/512:112990
Nothing|Phone (2)|6.7||12/256:42990,12/512:49990
Nothing|Phone (2a)|6.7||8/128:28990,8/256:31990,12/256:34990
Nothing|Phone (2a) Plus|6.7||12/256:37990
Nothing|Phone (3a)|6.77||8/128:36990,8/256:40990
Nothing|Phone (3a) Pro|6.77||12/256:47990,12/512:53990
Nothing|Phone (3)|6.67||12/256:79990,16/512:92990
OnePlus|12|6.82||12/256:62990,16/512:72990
OnePlus|12R|6.78||8/128:40990,16/256:46990
OnePlus|13|6.82||12/256:72990,16/512:82990,24/1TB:96990
OnePlus|13R|6.78||12/256:48990,16/512:55990
OnePlus|Nord 4|6.74||12/256:38990,16/512:45990
OnePlus|Nord CE4|6.7||8/128:26990,8/256:29990
OnePlus|Nord CE4 Lite|6.67||8/128:19990,8/256:22990
Motorola|Moto G24|6.56||4/128:9990,8/128:11990
Motorola|Moto G54|6.5||8/256:17990,12/256:19990
Motorola|Moto G84|6.55||8/256:23990,12/256:25990
Motorola|Moto G85|6.67||8/256:22990,12/256:25990
Motorola|Edge 40 Neo|6.55||12/256:29990
Motorola|Edge 50 Fusion|6.7||12/256:33990
Motorola|Edge 50 Pro|6.7||12/256:42990,12/512:47990
Motorola|Razr 40 Ultra|6.9||8/256:59990
"""


# Brand|Model|diag|cpu|gpu|cfg(RAM/ROM):price,...
LAPTOPS = """
Apple|MacBook Air 13 M2|13.6|Apple M2||8/512:109990,16/512:124990
Apple|MacBook Air 15 M2|15.3|Apple M2||8/512:139990,16/512:154990
Apple|MacBook Air 13 M3|13.6|Apple M3||8/256:104990,8/512:119990,16/512:134990
Apple|MacBook Air 15 M3|15.3|Apple M3||8/256:129990,16/512:154990
Apple|MacBook Air 13 M4|13.6|Apple M4||16/256:99990,16/512:119990,24/512:139990
Apple|MacBook Air 15 M4|15.3|Apple M4||16/256:124990,16/512:139990,24/512:159990
Apple|MacBook Pro 14 M3|14.2|Apple M3||8/512:149990,8/1TB:169990
Apple|MacBook Pro 14 M3 Pro|14.2|Apple M3 Pro||18/512:199990,18/1TB:229990
Apple|MacBook Pro 14 M4|14.2|Apple M4||16/512:164990,16/1TB:184990,24/1TB:204990
Apple|MacBook Pro 14 M4 Pro|14.2|Apple M4 Pro||24/512:219990,24/1TB:239990
Apple|MacBook Pro 16 M4 Pro|16.2|Apple M4 Pro||24/512:264990,24/1TB:284990
Apple|MacBook Pro 16 M4 Max|16.2|Apple M4 Max||36/1TB:359990,48/1TB:399990
Apple|MacBook Pro 14 M5|14.2|Apple M5||16/512:179990,16/1TB:199990,24/1TB:219990
ASUS|Vivobook Go 15 E1504FA|15.6|AMD Ryzen 5 7520U||16/512:39990
ASUS|Vivobook 14 X1404ZA|14|Intel Core i3-1215U||8/256:35990,8/512:38990
ASUS|Vivobook 14 X1405VA|14|Intel Core i5-13500H||16/512:54990
ASUS|Vivobook 15 X1502ZA|15.6|Intel Core i3-1220P||8/256:33990,8/512:36990
ASUS|Vivobook 15 X1502VA|15.6|Intel Core i5-13500H||16/512:52990,16/1TB:57990
ASUS|Vivobook 15 X1504ZA|15.6|Intel Core i5-1235U||8/512:42990,16/512:46990
ASUS|Vivobook 16 X1605ZA|16|Intel Core i5-1235U||8/512:45990,16/512:50990
ASUS|Vivobook 16 X1605VA|16|Intel Core i5-13500H||16/512:57990
ASUS|Vivobook S 14 OLED S5406|14|Intel Core Ultra 5 226V||16/512:84990
ASUS|Vivobook S 15 S5507|15.6|Snapdragon X Plus X1P-42-100||16/512:79990
ASUS|Vivobook S 16 S5606|16|Intel Core Ultra 9 285H||32/1TB:139990
ASUS|Zenbook 14 OLED UX3405|14|Intel Core Ultra 7 155H||16/1TB:109990,32/1TB:124990
ASUS|Zenbook S 14 UX5406|14|Intel Core Ultra 7 258V||32/1TB:134990
ASUS|TUF Gaming F15 FX507ZC4|15.6|Intel Core i5-12500H|NVIDIA GeForce RTX 3050|16/512:69990
ASUS|TUF Gaming F15 FX507VU|15.6|Intel Core i7-13620H|NVIDIA GeForce RTX 4050|16/512:84990
ASUS|TUF Gaming F15 FX507VV|15.6|Intel Core i7-13700H|NVIDIA GeForce RTX 4060|16/1TB:99990
ASUS|TUF Gaming A15 FA506NF|15.6|AMD Ryzen 5 7535HS|NVIDIA GeForce RTX 2050|16/512:62990
ASUS|TUF Gaming A15 FA507NV|15.6|AMD Ryzen 7 7735HS|NVIDIA GeForce RTX 4060|16/512:89990
ASUS|ROG Strix G16 G614JV|16|Intel Core i7-13650HX|NVIDIA GeForce RTX 4060|16/1TB:139990
ASUS|ROG Zephyrus G14 GA403UV|14|AMD Ryzen 9 8945HS|NVIDIA GeForce RTX 4060|16/1TB:169990
ASUS|ROG Zephyrus G16 GU605MI|16|Intel Core Ultra 9 185H|NVIDIA GeForce RTX 4070|32/1TB:239990
Lenovo|IdeaPad 1 15IJL7|15.6|Intel Celeron N4500||8/256:27990
Lenovo|IdeaPad Slim 3 15AMN8|15.6|AMD Ryzen 5 7520U||8/512:40990,16/512:44990
Lenovo|IdeaPad Slim 3 15IRU8|15.6|Intel Core i5-1335U||16/512:52990
Lenovo|IdeaPad Slim 5 14ABR8|14|AMD Ryzen 5 7530U||16/512:55990
Lenovo|IdeaPad Slim 5 16IRL8|16|Intel Core i5-13420H||16/512:64990,16/1TB:69990
Lenovo|IdeaPad Slim 5 16AHP9|16|AMD Ryzen 7 8845HS||16/1TB:79990
Lenovo|IdeaPad Pro 5 14AHP9|14|AMD Ryzen 7 8845HS||16/1TB:89990
Lenovo|V15 G4 AMN|15.6|AMD Ryzen 5 7520U||8/256:34990
Lenovo|ThinkPad E14 Gen 5|14|Intel Core i5-1335U||16/512:72990
Lenovo|ThinkPad E16 Gen 1|16|AMD Ryzen 5 7530U||16/512:69990
Lenovo|ThinkPad L14 Gen 4|14|Intel Core i5-1335U||16/512:84990
Lenovo|ThinkBook 14 G6 ABP|14|AMD Ryzen 5 7530U||16/512:62990
Lenovo|ThinkBook 16 G6 IRL|16|Intel Core i5-13500H||16/512:72990
Lenovo|Yoga Slim 7 14IMH9|14|Intel Core Ultra 7 155H||32/1TB:119990
Lenovo|LOQ 15IRH8|15.6|Intel Core i5-13420H|NVIDIA GeForce RTX 4050|16/512:84990
Lenovo|LOQ 15IAX9|15.6|Intel Core i5-12450HX|NVIDIA GeForce RTX 3050|16/512:79990
Lenovo|LOQ 15IRX9|15.6|Intel Core i5-13450HX|NVIDIA GeForce RTX 4050|16/512:94990
Lenovo|Legion Slim 5 16APH8|16|AMD Ryzen 7 7840HS|NVIDIA GeForce RTX 4060|16/1TB:129990
Lenovo|Legion 5 15IRX9|15.6|Intel Core i7-14650HX|NVIDIA GeForce RTX 4060|16/1TB:139990
Lenovo|Legion Pro 5 16IRX9|16|Intel Core i7-14650HX|NVIDIA GeForce RTX 4060|16/1TB:149990
Lenovo|Legion Pro 7 16IRX9H|16|Intel Core i9-14900HX|NVIDIA GeForce RTX 4080|32/1TB:249990
HP|15-fc0xxx|15.6|AMD Ryzen 5 7520U||8/512:39990,16/512:44990
HP|15s-fq5xxx|15.6|Intel Core i5-1235U||8/512:42990,16/512:47990
HP|255 G10|15.6|AMD Ryzen 5 7530U||8/512:41990,16/512:45990
HP|250 G10|15.6|Intel Core i5-1335U||16/512:52990
HP|Pavilion 15-eg3|15.6|Intel Core i5-1335U||16/512:59990
HP|Victus 15-fa1|15.6|Intel Core i5-12450H|NVIDIA GeForce RTX 3050|16/512:69990
HP|Victus 15-fb2|15.6|AMD Ryzen 5 8645HS|NVIDIA GeForce RTX 4050|16/512:89990
HP|Victus 16-r0|16.1|Intel Core i5-13500H|NVIDIA GeForce RTX 4050|16/512:94990
HP|Victus 16-s0|16.1|AMD Ryzen 7 8845HS|NVIDIA GeForce RTX 4060|16/1TB:114990
HP|OMEN 16-xf0|16.1|AMD Ryzen 7 7840HS|NVIDIA GeForce RTX 4060|16/1TB:129990
HP|ProBook 450 G10|15.6|Intel Core i5-1335U||16/512:79990
HP|EliteBook 840 G10|14|Intel Core i5-1335U||16/512:129990
Acer|Aspire 3 A315-58|15.6|Intel Core i3-1115G4||8/256:32990
Acer|Aspire 3 A315-24P|15.6|AMD Ryzen 5 7520U||8/512:38990,16/512:43990
Acer|Aspire 3 A315-59|15.6|Intel Core i5-1235U||16/512:46990
Acer|Aspire Go 15 AG15-31P|15.6|Intel N100||8/256:28990
Acer|Aspire 5 A515-57|15.6|Intel Core i5-12450H||16/512:54990
Acer|Aspire 5 A515-58P|15.6|Intel Core i5-1335U||16/512:55990
Acer|Aspire 7 A715-76G|15.6|Intel Core i5-12450H|NVIDIA GeForce RTX 2050|16/512:67990
Acer|Extensa 15 EX215-54|15.6|Intel Core i5-1135G7||8/512:39990
Acer|Nitro 5 AN515-58|15.6|Intel Core i5-12500H|NVIDIA GeForce RTX 3050|16/512:74990
Acer|Nitro V 15 ANV15-51|15.6|Intel Core i5-13420H|NVIDIA GeForce RTX 4050|16/512:84990
Acer|Nitro V 16 ANV16-41|16|AMD Ryzen 7 8845HS|NVIDIA GeForce RTX 4060|16/1TB:114990
Acer|Nitro 17 AN17-41|17.3|AMD Ryzen 7 7840HS|NVIDIA GeForce RTX 4060|16/1TB:119990
Acer|Predator Helios Neo 16 PHN16-72|16|Intel Core i7-14700HX|NVIDIA GeForce RTX 4060|16/1TB:149990
Acer|Swift Go 14 SFG14-73|14|Intel Core Ultra 5 125H||16/512:84990
Acer|Swift 14 AI SF14-51|14|Intel Core Ultra 7 258V||32/1TB:119990
MSI|Modern 14 C13M|14|Intel Core i5-1335U||16/512:49990
MSI|Modern 15 B7M|15.6|AMD Ryzen 5 7530U||16/512:47990
MSI|Modern 15 H C13M|15.6|Intel Core i5-13420H||16/512:56990
MSI|Prestige 14 AI Evo C1MG|14|Intel Core Ultra 7 155H||16/1TB:99990
MSI|Thin 15 B12UC|15.6|Intel Core i5-12450H|NVIDIA GeForce RTX 3050|16/512:62990
MSI|Thin 15 B13UC|15.6|Intel Core i5-13420H|NVIDIA GeForce RTX 3050|16/512:68990
MSI|Thin GF63 12UC|15.6|Intel Core i5-12450H|NVIDIA GeForce RTX 3050|16/512:63990
MSI|Cyborg 15 A12UCX|15.6|Intel Core i5-12450H|NVIDIA GeForce RTX 2050|16/512:62990
MSI|Cyborg 15 AI A1VE|15.6|Intel Core Ultra 7 155H|NVIDIA GeForce RTX 4050|16/1TB:104990
MSI|Katana 15 B13UDXK|15.6|Intel Core i7-13620H|NVIDIA GeForce RTX 4050|16/512:89990
MSI|Katana 15 B13VFK|15.6|Intel Core i7-13620H|NVIDIA GeForce RTX 4060|16/1TB:104990
MSI|Katana A15 AI B8VF|15.6|AMD Ryzen 7 8845HS|NVIDIA GeForce RTX 4060|16/1TB:109990
MSI|Vector 16 HX A14VFG|16|Intel Core i7-14700HX|NVIDIA GeForce RTX 4060|16/1TB:139990
MSI|Stealth 16 AI Studio A1VGG|16|Intel Core Ultra 9 185H|NVIDIA GeForce RTX 4070|32/2TB:269990
Huawei|MateBook D 14 MDF-X|14|Intel Core i5-12450H||8/512:49990
Huawei|MateBook D 15 BoD-WDI9|15.6|Intel Core i3-1115G4||8/256:39990
Huawei|MateBook D 16 MCLF-X|16|Intel Core i5-12450H||8/512:59990,16/512:64990
Huawei|MateBook D 16 CREM-WFH9|16|Intel Core i9-13900H||16/1TB:79990
Huawei|MateBook 14 KLVG-X|14|Intel Core i5-1135G7||16/512:59990
Huawei|MateBook X Pro MorganG-W7611T|14.2|Intel Core Ultra 7 155H||32/1TB:159990
Honor|MagicBook X14 FRI-F58|14|Intel Core i5-12450H||8/512:46990,16/512:51990
Honor|MagicBook X16 BRN-F58|16|Intel Core i5-12450H||8/512:52990,16/512:57990
Honor|MagicBook X14 Plus FRI-H76|14|Intel Core i5-13500H||16/1TB:74990
Honor|MagicBook X16 Plus BRN-H76|16|Intel Core i5-13500H||16/1TB:74990
Honor|MagicBook Pro 16 HLY-W19R|16|Intel Core Ultra 9 185H|NVIDIA GeForce RTX 4060|32/1TB:149990
Xiaomi|RedmiBook 15|15.6|Intel Core i3-1115G4||8/256:34990
Xiaomi|RedmiBook Pro 15|15.6|Intel Core i5-12450H||16/512:62990
Dell|Inspiron 15 3520|15.6|Intel Core i5-1235U||8/512:52990,16/512:57990
Dell|Inspiron 15 3530|15.6|Intel Core i5-1334U||16/512:64990
Dell|Inspiron 16 5630|16|Intel Core i7-1360P||16/1TB:99990
Dell|Vostro 15 3520|15.6|Intel Core i5-1235U||8/512:57990
Dell|Latitude 3540|15.6|Intel Core i5-1335U||16/512:89990
Dell|G15 5530|15.6|Intel Core i7-13650HX|NVIDIA GeForce RTX 4060|16/1TB:129990
Dell|Alienware m16 R2|16|Intel Core Ultra 7 155H|NVIDIA GeForce RTX 4060|16/1TB:189990
Dell|XPS 13 9340|13.4|Intel Core Ultra 7 155H||16/512:129990
Machenike|L15 Pro|15.6|Intel Core i5-12450H|NVIDIA GeForce RTX 4050|16/512:69990
Machenike|L16 Pro|16|Intel Core i7-13620H|NVIDIA GeForce RTX 4060|16/512:99990
Tecno|Megabook T1|15.6|Intel Core i5-12450H||16/512:43990
Tecno|Megabook T1 R5|15.6|AMD Ryzen 5 5560U||16/512:39990
Infinix|Inbook Y3 Max|16|Intel Core i5-1235U||16/512:49990
Samsung|Galaxy Book4|15.6|Intel Core i5-1335U||16/512:82990
Samsung|Galaxy Book4 Pro 14|14|Intel Core Ultra 7 155H||16/512:119990
DEXP|Aquilon|15.6|Intel Core i3-1115G4||8/256:27990
DEXP|Atlas|15.6|Intel Core i5-12450H||16/512:44990
"""


# Планшеты: Brand|Model|diag|mpn|cfg:price
TABLETS = """
Apple|iPad 10.9 (10-го поколения) Wi-Fi|10.9||256:56990
Apple|iPad 10.2 (9-го поколения) Wi-Fi|10.2||64:30990,256:40990
Apple|iPad (A16) 11 Wi-Fi|11||128:36990,256:48990,512:66990
Apple|iPad Air 11 M2 Wi-Fi|11||128:59990,256:69990,512:89990
Apple|iPad Air 13 M2 Wi-Fi|13||128:77990,256:87990
Apple|iPad Air 11 M3 Wi-Fi|11||128:57990,256:67990,512:87990
Apple|iPad Air 13 M3 Wi-Fi|13||128:75990,256:85990
Apple|iPad Pro 11 M4 Wi-Fi|11||256:109990,512:129990,1TB:169990
Apple|iPad Pro 13 M4 Wi-Fi|13||256:134990,512:154990,1TB:194990
Apple|iPad mini 6 Wi-Fi|8.3||64:44990,256:56990
Apple|iPad mini 7 Wi-Fi|8.3||128:52990,256:62990,512:82990
Samsung|Galaxy Tab A9 Wi-Fi|8.7|SM-X110|4/64:14990,8/128:17990
Samsung|Galaxy Tab A9+ Wi-Fi|11|SM-X210|8/128:23990
Samsung|Galaxy Tab A9+ 5G|11|SM-X216B|4/64:25990
Samsung|Galaxy Tab S9 FE Wi-Fi|10.9|SM-X510|6/128:39990,8/256:46990
Samsung|Galaxy Tab S9 FE+ Wi-Fi|12.4|SM-X610|8/128:49990
Samsung|Galaxy Tab S9 Wi-Fi|11|SM-X710|8/128:69990,12/256:79990
Samsung|Galaxy Tab S9+ Wi-Fi|12.4|SM-X810|12/256:89990
Samsung|Galaxy Tab S9 Ultra Wi-Fi|14.6|SM-X910|12/256:109990,12/512:119990
Samsung|Galaxy Tab S10 FE Wi-Fi|10.9|SM-X520|8/128:47990,8/256:53990
Samsung|Galaxy Tab S10+ Wi-Fi|12.4|SM-X820|12/256:99990
Samsung|Galaxy Tab S10 Ultra Wi-Fi|14.6|SM-X920|12/256:119990,12/512:129990
Xiaomi|Pad 5|11||6/128:27990,6/256:32990
Xiaomi|Pad 6|11||6/128:29990
Xiaomi|Pad 6S Pro|12.4||8/256:49990,12/512:59990
Xiaomi|Pad 7|11.2||8/128:29990,8/256:32990,12/256:36990
Xiaomi|Pad 7 Pro|11.2||8/256:39990,12/256:44990
Xiaomi|Redmi Pad|10.61||3/64:13990,4/128:15990,6/128:17990
Xiaomi|Redmi Pad SE|11||4/128:14990,6/128:17490,8/256:19990
Xiaomi|Redmi Pad Pro|12.1||6/128:24990,8/256:29990
Honor|Pad X8|10.1||4/64:10990
Honor|Pad X8a|11||4/128:13990
Honor|Pad X9|11.5||4/128:17990
Honor|Pad X9a|11.5||8/256:23990
Honor|Pad 9|12.1||8/256:32990
Honor|MagicPad 2|12.3||12/256:49990
Huawei|MatePad SE 10.4|10.4||4/128:15990
Huawei|MatePad 11.5|11.5||6/128:24990,8/256:29990
Huawei|MatePad Air 11.5|11.5||8/128:34990,8/256:39990
Huawei|MatePad Pro 11|11||8/256:59990
Lenovo|Tab M10 Plus Gen 3|10.6||4/128:19990
Lenovo|Tab M11|11||4/128:17990,8/128:21990
Lenovo|Tab P11 Gen 2|11.5||6/128:24990
Lenovo|Tab P12|12.7||8/256:39990
Lenovo|Legion Tab|8.8||12/256:39990
realme|Pad 2|11.5||6/128:19990,8/256:23990
realme|Pad Mini|8.7||4/64:12990
OPPO|Pad Air2|11.4||8/128:22990
Google|Pixel Tablet|10.95||8/128:49990
"""
# Наушники: Brand|Model|type|anc|conn|price|mpn
HEADPHONES = """
Apple|AirPods 2 with Charging Case|TWS (вкладыши)|Нет|Bluetooth|9990|
Apple|AirPods (3-го поколения) Lightning|TWS (вкладыши)|Нет|Bluetooth|16990|
Apple|AirPods 4|TWS (вкладыши)|Нет|Bluetooth|14990|
Apple|AirPods 4 с активным шумоподавлением|TWS (вкладыши)|Активное|Bluetooth|20990|
Apple|AirPods Pro 3|TWS (вкладыши)|Активное|Bluetooth|29990|
Apple|AirPods Max USB-C|Полноразмерные|Активное|Bluetooth|49990|
Beats|Studio Pro|Полноразмерные|Активное|Bluetooth|24990|
Beats|Solo 4|Накладные|Нет|Bluetooth|17990|
Beats|Fit Pro|TWS (вкладыши)|Активное|Bluetooth|17990|
Beats|Studio Buds+|TWS (вкладыши)|Активное|Bluetooth|12990|
Sony|WH-1000XM4|Полноразмерные|Активное|Bluetooth|22990|WH-1000XM4
Sony|WH-1000XM6|Полноразмерные|Активное|Bluetooth|39990|WH-1000XM6
Sony|WF-1000XM4|TWS (вкладыши)|Активное|Bluetooth|17990|WF-1000XM4
Sony|WF-1000XM5|TWS (вкладыши)|Активное|Bluetooth|21990|WF-1000XM5
Sony|WF-C700N|TWS (вкладыши)|Активное|Bluetooth|9990|WF-C700N
Sony|WF-C510|TWS (вкладыши)|Нет|Bluetooth|6990|WF-C510
Sony|WH-CH520|Накладные|Нет|Bluetooth|4490|WH-CH520
Sony|WH-CH720N|Полноразмерные|Активное|Bluetooth|9990|WH-CH720N
Sony|WH-XB910N|Полноразмерные|Активное|Bluetooth|15990|WH-XB910N
Sony|LinkBuds S|TWS (вкладыши)|Активное|Bluetooth|13990|WF-LS900N
Sony|MDR-ZX110|Накладные|Нет|Проводное|1490|MDR-ZX110
JBL|Tune 510BT|Накладные|Нет|Bluetooth|3990|
JBL|Tune 720BT|Полноразмерные|Нет|Bluetooth|5990|
JBL|Tune 770NC|Полноразмерные|Активное|Bluetooth|8490|
JBL|Tune Beam|TWS (вкладыши)|Активное|Bluetooth|7490|
JBL|Tune Flex|TWS (вкладыши)|Активное|Bluetooth|6490|
JBL|Tune Buds|TWS (вкладыши)|Активное|Bluetooth|6990|
JBL|Live 670NC|Накладные|Активное|Bluetooth|9990|
JBL|Live Buds 3|TWS (вкладыши)|Активное|Bluetooth|14990|
JBL|Wave Beam|TWS (вкладыши)|Нет|Bluetooth|4490|
JBL|Wave Flex|TWS (вкладыши)|Нет|Bluetooth|3990|
JBL|Vibe Beam|TWS (вкладыши)|Нет|Bluetooth|4990|
JBL|Endurance Peak 3|TWS (вкладыши)|Нет|Bluetooth|7490|
JBL|Quantum 100|Игровые (полноразмерные)|Нет|Проводное|2990|
JBL|Quantum 200|Игровые (полноразмерные)|Нет|Проводное|5490|
JBL|Quantum 400|Игровые (полноразмерные)|Нет|Проводное|9490|
JBL|T110|Внутриканальные|Нет|Проводное|990|
Samsung|Galaxy Buds FE|TWS (вкладыши)|Активное|Bluetooth|7990|SM-R400
Samsung|Galaxy Buds3|TWS (вкладыши)|Активное|Bluetooth|12990|SM-R530
Samsung|Galaxy Buds3 Pro|TWS (вкладыши)|Активное|Bluetooth|18990|SM-R630
Samsung|Galaxy Buds Core|TWS (вкладыши)|Активное|Bluetooth|4990|SM-R410
Xiaomi|Redmi Buds 4 Lite|TWS (вкладыши)|Нет|Bluetooth|1790|
Xiaomi|Redmi Buds 5|TWS (вкладыши)|Активное|Bluetooth|3490|
Xiaomi|Redmi Buds 5 Pro|TWS (вкладыши)|Активное|Bluetooth|5990|
Xiaomi|Redmi Buds 6 Active|TWS (вкладыши)|Нет|Bluetooth|1990|
Xiaomi|Buds 4 Pro|TWS (вкладыши)|Активное|Bluetooth|11990|
Xiaomi|Buds 5|TWS (вкладыши)|Активное|Bluetooth|8990|
Huawei|FreeBuds SE 2|TWS (вкладыши)|Нет|Bluetooth|2990|
Huawei|FreeBuds 5i|TWS (вкладыши)|Активное|Bluetooth|5490|
Huawei|FreeBuds 6i|TWS (вкладыши)|Активное|Bluetooth|6990|
Huawei|FreeBuds Pro 3|TWS (вкладыши)|Активное|Bluetooth|13990|
Huawei|FreeClip|TWS (вкладыши)|Нет|Bluetooth|17990|
Honor|Earbuds X5|TWS (вкладыши)|Нет|Bluetooth|2990|
Honor|Earbuds X6|TWS (вкладыши)|Активное|Bluetooth|3490|
Honor|Choice Earbuds X5 Pro|TWS (вкладыши)|Активное|Bluetooth|4490|
Marshall|Major IV|Накладные|Нет|Bluetooth|12990|
Marshall|Major V|Накладные|Нет|Bluetooth|12990|
Marshall|Minor IV|TWS (вкладыши)|Нет|Bluetooth|11990|
Marshall|Motif II A.N.C.|TWS (вкладыши)|Активное|Bluetooth|21990|
Bose|QuietComfort Ultra Earbuds|TWS (вкладыши)|Активное|Bluetooth|29990|
Bose|QuietComfort Ultra Headphones|Полноразмерные|Активное|Bluetooth|39990|
Bose|QuietComfort Earbuds II|TWS (вкладыши)|Активное|Bluetooth|22990|
Sennheiser|Momentum 4 Wireless|Полноразмерные|Активное|Bluetooth|32990|
Sennheiser|Momentum True Wireless 4|TWS (вкладыши)|Активное|Bluetooth|24990|
Sennheiser|CX Plus True Wireless|TWS (вкладыши)|Активное|Bluetooth|9990|
Sennheiser|HD 560S|Полноразмерные|Нет|Проводное|12990|
Sennheiser|HD 599|Полноразмерные|Нет|Проводное|11990|
Logitech|G Pro X 2 Lightspeed|Игровые (полноразмерные)|Нет|2.4 ГГц + Bluetooth|19990|
Logitech|G733 Lightspeed|Игровые (полноразмерные)|Нет|2.4 ГГц|11990|
Logitech|G435 Lightspeed|Игровые (полноразмерные)|Нет|2.4 ГГц + Bluetooth|5990|
HyperX|Cloud II|Игровые (полноразмерные)|Нет|Проводное|7990|
HyperX|Cloud III|Игровые (полноразмерные)|Нет|Проводное|8990|
HyperX|Cloud Alpha|Игровые (полноразмерные)|Нет|Проводное|8490|
Razer|BlackShark V2 X|Игровые (полноразмерные)|Нет|Проводное|4990|
Razer|Kraken V3 X|Игровые (полноразмерные)|Нет|Проводное|4990|
Razer|Barracuda X|Игровые (полноразмерные)|Нет|2.4 ГГц + Bluetooth|8990|
SteelSeries|Arctis Nova 1|Игровые (полноразмерные)|Нет|Проводное|6990|
SteelSeries|Arctis Nova 7|Игровые (полноразмерные)|Нет|2.4 ГГц + Bluetooth|16990|
Corsair|HS55 Wireless|Игровые (полноразмерные)|Нет|2.4 ГГц + Bluetooth|7990|
Corsair|HS80 RGB Wireless|Игровые (полноразмерные)|Нет|2.4 ГГц|11990|
Edifier|W800BT Plus|Накладные|Нет|Bluetooth|5990|
Edifier|W820NB Plus|Накладные|Активное|Bluetooth|6990|
Edifier|X3s|TWS (вкладыши)|Нет|Bluetooth|4990|
Edifier|NeoBuds Pro 2|TWS (вкладыши)|Активное|Bluetooth|12990|
Soundcore|Space One|Полноразмерные|Активное|Bluetooth|7990|
Soundcore|Liberty 4 NC|TWS (вкладыши)|Активное|Bluetooth|8990|
Soundcore|P40i|TWS (вкладыши)|Активное|Bluetooth|4490|
Nothing|Ear (a)|TWS (вкладыши)|Активное|Bluetooth|7990|
Nothing|Headphone (1)|Полноразмерные|Активное|Bluetooth|24990|
Beyerdynamic|DT 770 Pro 80 Ohm|Полноразмерные|Нет|Проводное|14990|
Beyerdynamic|DT 990 Pro|Полноразмерные|Нет|Проводное|13990|
Audio-Technica|ATH-M20x|Полноразмерные|Нет|Проводное|5990|
Audio-Technica|ATH-M40x|Полноразмерные|Нет|Проводное|8490|
Audio-Technica|ATH-M50x|Полноразмерные|Нет|Проводное|14990|
QCY|T13|TWS (вкладыши)|Нет|Bluetooth|1990|
QCY|HT05 MeloBuds ANC|TWS (вкладыши)|Активное|Bluetooth|2990|
"""
# Смарт-часы и браслеты: Brand|Model|diag|price|mpn
WATCHES = """
Apple|Watch Series 9 41mm GPS|1.69|34990|
Apple|Watch Series 9 45mm GPS|1.9|38990|
Apple|Watch Series 10 42mm GPS|1.76|36990|
Apple|Watch Series 10 46mm GPS|1.96|40990|
Apple|Watch Series 11 42mm GPS|1.76|39990|
Apple|Watch Series 11 46mm GPS|1.96|43990|
Apple|Watch SE 3 40mm GPS|1.62|24990|
Apple|Watch SE 3 44mm GPS|1.78|27990|
Apple|Watch Ultra 2 49mm|1.92|69990|
Apple|Watch Ultra 3 49mm|1.92|74990|
Samsung|Galaxy Watch6 40mm|1.3|19990|SM-R930
Samsung|Galaxy Watch6 44mm|1.5|22990|SM-R940
Samsung|Galaxy Watch6 Classic 43mm|1.3|27990|SM-R950
Samsung|Galaxy Watch6 Classic 47mm|1.5|30990|SM-R960
Samsung|Galaxy Watch7 40mm|1.3|23990|SM-L300
Samsung|Galaxy Watch7 44mm|1.5|26990|SM-L310
Samsung|Galaxy Watch Ultra|1.5|52990|SM-L705
Samsung|Galaxy Watch8 40mm|1.34|27990|
Samsung|Galaxy Watch8 44mm|1.47|30990|
Samsung|Galaxy Watch FE|1.2|12990|SM-R861
Samsung|Galaxy Fit3|1.6|6990|SM-R390
Xiaomi|Watch S1|1.43|12990|
Xiaomi|Watch S1 Active|1.43|9990|
Xiaomi|Watch S3|1.43|11990|
Xiaomi|Watch 2 Pro|1.43|19990|
Xiaomi|Smart Band 8|1.62|3290|
Xiaomi|Smart Band 8 Pro|1.74|5490|
Xiaomi|Smart Band 9|1.62|3490|
Xiaomi|Smart Band 9 Pro|1.74|5990|
Xiaomi|Smart Band 10|1.72|3990|
Xiaomi|Redmi Watch 4|1.97|5990|
Xiaomi|Redmi Watch 5 Active|2.0|3490|
Xiaomi|Redmi Smart Band 2|1.47|1990|
Huawei|Watch GT 4 41mm|1.32|16990|
Huawei|Watch GT 4 46mm|1.43|18990|
Huawei|Watch GT 5 41mm|1.32|17990|
Huawei|Watch GT 5 46mm|1.43|19990|
Huawei|Watch GT 5 Pro 46mm|1.43|29990|
Huawei|Watch Fit 3|1.82|8990|
Huawei|Band 9|1.47|3990|
Huawei|Band 10|1.47|4490|
Huawei|Watch D2|1.82|29990|
Amazfit|GTR 4|1.43|14990|
Amazfit|GTS 4|1.75|14990|
Amazfit|Balance|1.5|17990|
Amazfit|Bip 5|1.91|5990|
Amazfit|Active|1.75|9490|
Amazfit|T-Rex 3|1.5|16990|
Garmin|Forerunner 55|1.04|17990|
Garmin|Forerunner 165|1.2|29990|
Garmin|Forerunner 255|1.3|38990|
Garmin|Forerunner 265|1.3|47990|
Garmin|Venu 3|1.4|46990|
Garmin|Vivoactive 5|1.2|29990|
Garmin|Instinct 2|0.9|31990|
Honor|Watch GS 3|1.43|11990|
Honor|Band 9|1.57|3490|
Honor|Watch 5|1.43|9990|
"""
# ТВ: Brand|Series|res|panel|os|size:price,...
TVS = """
Samsung|DU7100|4K UHD 3840x2160|LED|Tizen|43:34990,50:39990,55:44990,65:59990,75:84990
Samsung|DU8000|4K UHD 3840x2160|LED|Tizen|50:44990,55:49990,65:64990
Samsung|DU9000|4K UHD 3840x2160|LED|Tizen|55:59990,65:74990,75:99990
Samsung|Q60D|4K UHD 3840x2160|QLED|Tizen|50:49990,55:54990,65:72990
Samsung|QN90D|4K UHD 3840x2160|Neo QLED|Tizen|55:109990,65:139990,75:189990
Samsung|S90D|4K UHD 3840x2160|OLED|Tizen|55:119990,65:159990
LG|UR78|4K UHD 3840x2160|LED|webOS|43:32990,50:37990,55:42990,65:57990
LG|UT80|4K UHD 3840x2160|LED|webOS|43:31990,50:36990,55:41990,65:55990
LG|QNED82|4K UHD 3840x2160|QNED|webOS|55:57990,65:72990,75:99990
LG|B4 OLED|4K UHD 3840x2160|OLED|webOS|48:99990,55:114990,65:149990
LG|C4 OLED|4K UHD 3840x2160|OLED|webOS|48:119990,55:139990,65:184990,77:329990
Sony|Bravia 3 K-XR30|4K UHD 3840x2160|LED|Google TV|43:59990,50:69990,55:79990,65:109990
Sony|Bravia 2 K-XR20|4K UHD 3840x2160|LED|Google TV|43:44990,50:52990,55:59990
Sony|Bravia 7 K-XR70|4K UHD 3840x2160|Mini LED|Google TV|55:159990,65:199990
Xiaomi|TV A 2025|4K UHD 3840x2160|LED|Google TV|43:27990,50:31990,55:36990,65:49990,75:79990
Xiaomi|TV A Pro 2025|4K UHD 3840x2160|QLED|Google TV|43:32990,55:42990,65:57990,75:89990
Xiaomi|TV A2|Full HD 1920x1080|LED|Google TV|32:15990,43:24990
Xiaomi|TV S Mini LED 2025|4K UHD 3840x2160|Mini LED|Google TV|55:69990,65:89990,75:129990
Haier|S3|4K UHD 3840x2160|LED|Google TV|43:26990,50:31990,55:35990,65:46990
Haier|S1|Full HD 1920x1080|LED|Smart TV|32:12990,43:20990
Haier|Q8 Mini LED|4K UHD 3840x2160|QLED|Google TV|55:54990,65:74990
TCL|P635|4K UHD 3840x2160|LED|Google TV|43:27990,50:32990,55:37990,65:49990,75:79990
TCL|C655|4K UHD 3840x2160|QLED|Google TV|43:33990,50:38990,55:43990,65:59990
TCL|C755|4K UHD 3840x2160|QLED|Google TV|55:54990,65:69990,75:99990
TCL|V6B|Full HD 1920x1080|LED|Android TV|32:12990,43:21990
Hisense|A6N|4K UHD 3840x2160|LED|VIDAA|43:28990,50:33990,55:38990,65:52990,75:84990
Hisense|E7NQ|4K UHD 3840x2160|QLED|VIDAA|43:34990,50:39990,55:44990,65:62990
Hisense|U7N|4K UHD 3840x2160|Mini LED|VIDAA|55:69990,65:89990,75:119990
Hisense|A4N|Full HD 1920x1080|LED|VIDAA|32:12490,43:21990
Philips|PUS7009|4K UHD 3840x2160|LED|Titan OS|43:32990,50:38990,55:43990,65:58990
Philips|PML9009 Mini LED|4K UHD 3840x2160|Mini LED|Google TV|55:89990,65:119990
Яндекс|ТВ Станция с Алисой|4K UHD 3840x2160|LED|Яндекс ТВ|43:31990,50:36990,55:41990
Яндекс|ТВ Станция Бейсик|Full HD 1920x1080|LED|Яндекс ТВ|32:13990,43:23990
DEXP|U50H|4K UHD 3840x2160|LED|Smart TV|50:24990,55:29990,65:39990
"""
# Консоли: Brand|Name|type|storage_gb|price
CONSOLES = """
Sony|PlayStation 5 Slim Digital Edition|Стационарная|1024|44990
Sony|PlayStation 5 Slim Blu-ray|Стационарная|1024|54990
Sony|PlayStation 5 Slim Blu-ray 825GB|Стационарная|825|49990
Sony|PlayStation 5 Pro|Стационарная|2048|89990
Sony|PlayStation Portal|Портативная|0|21990
Microsoft|Xbox Series S 512GB|Стационарная|512|29990
Microsoft|Xbox Series S 1TB|Стационарная|1024|34990
Microsoft|Xbox Series X 1TB|Стационарная|1024|54990
Microsoft|Xbox Series X Digital 1TB|Стационарная|1024|47990
Nintendo|Switch OLED|Портативная|64|31990
Nintendo|Switch V2|Портативная|32|24990
Nintendo|Switch Lite|Портативная|32|17990
Nintendo|Switch 2|Портативная|256|49990
Valve|Steam Deck LCD 256GB|Портативная|256|39990
Valve|Steam Deck OLED 512GB|Портативная|512|54990
Valve|Steam Deck OLED 1TB|Портативная|1024|64990
ASUS|ROG Ally Z1 Extreme 512GB|Портативная|512|49990
ASUS|ROG Ally X 1TB|Портативная|1024|79990
Lenovo|Legion Go 512GB|Портативная|512|59990
Lenovo|Legion Go 1TB|Портативная|1024|74990
MSI|Claw 8 AI+ 1TB|Портативная|1024|89990
"""


# Видеокарты: чипы  key -> (вендор GPU, название, ГБ, тип памяти, базовая цена)
CHIPS = {
 'gtx1650':('NVIDIA','GeForce GTX 1650',4,'GDDR6',15990),
 'rtx3050_6':('NVIDIA','GeForce RTX 3050',6,'GDDR6',19990),
 'rtx3050_8':('NVIDIA','GeForce RTX 3050',8,'GDDR6',23990),
 'rtx3060':('NVIDIA','GeForce RTX 3060',12,'GDDR6',29990),
 'rtx4060':('NVIDIA','GeForce RTX 4060',8,'GDDR6',32990),
 'rtx4060ti8':('NVIDIA','GeForce RTX 4060 Ti',8,'GDDR6',42990),
 'rtx4060ti16':('NVIDIA','GeForce RTX 4060 Ti',16,'GDDR6',52990),
 'rtx4070':('NVIDIA','GeForce RTX 4070',12,'GDDR6X',57990),
 'rtx4070s':('NVIDIA','GeForce RTX 4070 SUPER',12,'GDDR6X',62990),
 'rtx4070tis':('NVIDIA','GeForce RTX 4070 Ti SUPER',16,'GDDR6X',92990),
 'rtx4080s':('NVIDIA','GeForce RTX 4080 SUPER',16,'GDDR6X',125990),
 'rtx4090':('NVIDIA','GeForce RTX 4090',24,'GDDR6X',249990),
 'rtx5050':('NVIDIA','GeForce RTX 5050',8,'GDDR6',25990),
 'rtx5060':('NVIDIA','GeForce RTX 5060',8,'GDDR7',35990),
 'rtx5060ti8':('NVIDIA','GeForce RTX 5060 Ti',8,'GDDR7',42990),
 'rtx5060ti16':('NVIDIA','GeForce RTX 5060 Ti',16,'GDDR7',49990),
 'rtx5070':('NVIDIA','GeForce RTX 5070',12,'GDDR7',59990),
 'rtx5070ti':('NVIDIA','GeForce RTX 5070 Ti',16,'GDDR7',94990),
 'rtx5080':('NVIDIA','GeForce RTX 5080',16,'GDDR7',129990),
 'rtx5090':('NVIDIA','GeForce RTX 5090',32,'GDDR7',299990),
 'rx6600':('AMD','Radeon RX 6600',8,'GDDR6',21990),
 'rx7600':('AMD','Radeon RX 7600',8,'GDDR6',27990),
 'rx7600xt':('AMD','Radeon RX 7600 XT',16,'GDDR6',34990),
 'rx7700xt':('AMD','Radeon RX 7700 XT',12,'GDDR6',45990),
 'rx7800xt':('AMD','Radeon RX 7800 XT',16,'GDDR6',54990),
 'rx7900gre':('AMD','Radeon RX 7900 GRE',16,'GDDR6',61990),
 'rx7900xtx':('AMD','Radeon RX 7900 XTX',24,'GDDR6',99990),
 'rx9060xt8':('AMD','Radeon RX 9060 XT',8,'GDDR6',33990),
 'rx9060xt16':('AMD','Radeon RX 9060 XT',16,'GDDR6',38990),
 'rx9070':('AMD','Radeon RX 9070',16,'GDDR6',62990),
 'rx9070xt':('AMD','Radeon RX 9070 XT',16,'GDDR6',72990),
 'arcb570':('Intel','Arc B570',10,'GDDR6',21990),
 'arcb580':('Intel','Arc B580',12,'GDDR6',25990),
 'arca750':('Intel','Arc A750',8,'GDDR6',19990),
}
# Партнёр|серия|чип|коэффициент цены
GPUS = """
ASUS|Dual|rtx3050_6|1.0
ASUS|Dual OC|rtx3060|1.03
ASUS|Dual OC|rtx4060|1.04
ASUS|TUF Gaming OC|rtx4060ti8|1.10
ASUS|Dual OC|rtx4070s|1.04
ASUS|TUF Gaming OC|rtx4070s|1.12
ASUS|ROG Strix OC|rtx4080s|1.18
ASUS|TUF Gaming OC|rtx4090|1.10
ASUS|Prime OC|rtx5060|1.03
ASUS|TUF Gaming OC|rtx5060ti16|1.12
ASUS|Prime OC|rtx5070|1.04
ASUS|TUF Gaming OC|rtx5070ti|1.12
ASUS|ROG Astral OC|rtx5080|1.25
ASUS|ROG Astral OC|rtx5090|1.20
ASUS|TUF Gaming OC|rx7800xt|1.10
ASUS|TUF Gaming OC|rx9070xt|1.12
ASUS|Prime OC|rx9060xt16|1.03
MSI|Ventus 2X|gtx1650|1.0
MSI|Ventus 2X OC|rtx3050_8|1.03
MSI|Ventus 2X Black OC|rtx4060|1.04
MSI|Ventus 3X OC|rtx4060ti16|1.08
MSI|Gaming X Trio|rtx4070s|1.15
MSI|Ventus 3X OC|rtx4070tis|1.06
MSI|Gaming X Trio|rtx4080s|1.12
MSI|Gaming X Trio|rtx4090|1.08
MSI|Ventus 2X OC|rtx5060ti8|1.03
MSI|Ventus 3X OC|rtx5070|1.06
MSI|Gaming Trio OC|rtx5070ti|1.12
MSI|Suprim SOC|rtx5080|1.20
MSI|Gaming X Trio|rx7900gre|1.08
MSI|Gaming Trio|rx9070xt|1.12
MSI|Shadow 2X OC|rtx5050|1.0
Gigabyte|Eagle OC|rtx4060|1.03
Gigabyte|Windforce OC|rtx4060ti8|1.05
Gigabyte|Gaming OC|rtx4070|1.10
Gigabyte|Windforce OC|rtx4070s|1.04
Gigabyte|Gaming OC|rtx4070tis|1.10
Gigabyte|Windforce OC|rtx5060|1.02
Gigabyte|Gaming OC|rtx5060ti16|1.10
Gigabyte|Windforce OC SFF|rtx5070|1.04
Gigabyte|Gaming OC|rtx5070ti|1.10
Gigabyte|Aorus Master|rtx5090|1.18
Gigabyte|Gaming OC|rx7700xt|1.08
Gigabyte|Gaming OC|rx9070|1.10
Palit|StormX|gtx1650|0.97
Palit|Dual|rtx3050_6|0.98
Palit|Dual|rtx3060|0.98
Palit|Dual|rtx4060|0.98
Palit|JetStream|rtx4070s|1.0
Palit|GamingPro OC|rtx5070|1.04
Palit|GameRock OC|rtx5080|1.10
Palit|GameRock OC|rtx5090|1.06
KFA2|1-Click OC|rtx3060|0.99
KFA2|EX Gamer|rtx4060ti8|1.02
KFA2|SG|rtx4070s|1.02
Inno3D|Twin X2|rtx4060|0.98
Inno3D|iChill X3|rtx4070tis|1.06
Inno3D|Twin X2|rtx5060ti16|0.99
Zotac|Gaming Twin Edge|rtx4060|1.0
Zotac|Gaming Twin Edge OC|rtx4070s|1.03
Zotac|Gaming Solid OC|rtx5070|1.04
Sapphire|Pulse|rx6600|1.0
Sapphire|Pulse|rx7600|1.0
Sapphire|Pulse|rx7800xt|1.02
Sapphire|Nitro+|rx7900xtx|1.12
Sapphire|Pulse|rx9060xt16|1.02
Sapphire|Nitro+|rx9070xt|1.15
PowerColor|Fighter|rx7600xt|1.0
PowerColor|Hellhound|rx7700xt|1.04
PowerColor|Hellhound|rx9070|1.06
PowerColor|Red Devil|rx9070xt|1.15
XFX|Speedster SWFT 210|rx7600|0.99
XFX|Speedster QICK 319|rx7800xt|1.03
XFX|Swift|rx9070xt|1.07
ASRock|Challenger|rx7600|0.99
ASRock|Challenger|rx9060xt8|1.0
ASRock|Steel Legend|rx9070xt|1.10
ASRock|Challenger|arcb580|1.0
Intel|Arc|arcb570|1.0
"""
# SSD: Brand|Model|interface|form|cap:price
SSDS = """
Samsung|870 EVO|SATA III|2.5"|250:3990,500:5990,1TB:9990,2TB:18990,4TB:36990
Samsung|980|PCIe 3.0 x4|M.2 2280|500:6490,1TB:9990
Samsung|980 PRO|PCIe 4.0 x4|M.2 2280|1TB:12990,2TB:21990
Samsung|990 PRO|PCIe 4.0 x4|M.2 2280|1TB:13990,2TB:24990,4TB:44990
Samsung|990 EVO|PCIe 4.0 x4|M.2 2280|1TB:9990,2TB:17990
Samsung|990 EVO Plus|PCIe 4.0 x4|M.2 2280|1TB:10990,2TB:18990
Samsung|9100 PRO|PCIe 5.0 x4|M.2 2280|1TB:17990,2TB:29990
WD|Blue SN580|PCIe 4.0 x4|M.2 2280|500:5490,1TB:7990,2TB:14490
WD|Black SN770|PCIe 4.0 x4|M.2 2280|500:6490,1TB:9490,2TB:16990
WD|Black SN850X|PCIe 4.0 x4|M.2 2280|1TB:12990,2TB:21990,4TB:42990
WD|Blue SA510|SATA III|2.5"|500:4490,1TB:7490,2TB:13990
Kingston|NV2|PCIe 4.0 x4|M.2 2280|500:4490,1TB:6990,2TB:12490,4TB:26990
Kingston|KC3000|PCIe 4.0 x4|M.2 2280|512:6490,1TB:10990,2TB:19990
Kingston|Fury Renegade|PCIe 4.0 x4|M.2 2280|1TB:11990,2TB:20990
Kingston|A400|SATA III|2.5"|240:2490,480:3990,960:7490
Crucial|P3|PCIe 3.0 x4|M.2 2280|1TB:7490
Crucial|P3 Plus|PCIe 4.0 x4|M.2 2280|500:5490,1TB:8490,2TB:15490,4TB:33990
Crucial|T500|PCIe 4.0 x4|M.2 2280|1TB:11990,2TB:19990
Crucial|T705|PCIe 5.0 x4|M.2 2280|1TB:21990,2TB:35990
Crucial|MX500|SATA III|2.5"|500:5490,1TB:9490,2TB:17990
Lexar|NM790|PCIe 4.0 x4|M.2 2280|1TB:9990,2TB:16990,4TB:34990
Lexar|NM620|PCIe 3.0 x4|M.2 2280|512:4490,1TB:7990
Seagate|FireCuda 530|PCIe 4.0 x4|M.2 2280|1TB:14990,2TB:25990
Seagate|BarraCuda Q5|PCIe 3.0 x4|M.2 2280|1TB:7990
Netac|NV3000|PCIe 3.0 x4|M.2 2280|500:3990,1TB:6490,2TB:11990
Patriot|P300|PCIe 3.0 x4|M.2 2280|256:2490,512:3990,1TB:6490
Patriot|Viper VP4300|PCIe 4.0 x4|M.2 2280|1TB:11490,2TB:19990
Silicon Power|UD90|PCIe 4.0 x4|M.2 2280|500:3990,1TB:6490,2TB:11990
ADATA|Legend 800|PCIe 4.0 x4|M.2 2280|1TB:8990
ADATA|Legend 960|PCIe 4.0 x4|M.2 2280|1TB:11990
ADATA|SU650|SATA III|2.5"|240:2490,480:3990,960:7490
Gigabyte|AORUS Gen4 7300|PCIe 4.0 x4|M.2 2280|1TB:12990,2TB:21990
TeamGroup|MP33|PCIe 3.0 x4|M.2 2280|512:3990,1TB:6490
TeamGroup|T-Force Cardea A440|PCIe 4.0 x4|M.2 2280|1TB:11990,2TB:21990
Solidigm|P44 Pro|PCIe 4.0 x4|M.2 2280|1TB:12990
"""
# Роутеры: Brand|Model|standard|speed_mbps|price
ROUTERS = """
TP-Link|Archer C54|Wi-Fi 5|1200|2990
TP-Link|Archer C64|Wi-Fi 5|1200|3290
TP-Link|Archer A6|Wi-Fi 5|1200|3990
TP-Link|Archer AX10|Wi-Fi 6|1500|5490
TP-Link|Archer AX23|Wi-Fi 6|1800|4990
TP-Link|Archer AX53|Wi-Fi 6|3000|7990
TP-Link|Archer AX55|Wi-Fi 6|3000|7490
TP-Link|Archer AX73|Wi-Fi 6|5400|11990
TP-Link|Archer BE230|Wi-Fi 7|3600|9990
TP-Link|Archer BE400|Wi-Fi 7|8000|17990
TP-Link|Deco M4 (2 шт.)|Wi-Fi 5|1200|9990
TP-Link|Deco X20 (2 шт.)|Wi-Fi 6|1800|14990
TP-Link|TL-WR840N|Wi-Fi 4|300|1190
TP-Link|TL-WR844N|Wi-Fi 4|300|1590
Keenetic|Start|Wi-Fi 4|300|2490
Keenetic|Extra|Wi-Fi 5|1200|4290
Keenetic|Air|Wi-Fi 5|1200|4990
Keenetic|Viva|Wi-Fi 5|1300|9990
Keenetic|Giga|Wi-Fi 5|1300|8990
Keenetic|Hero|Wi-Fi 6|1800|7990
Keenetic|Hopper|Wi-Fi 6|1800|10990
Xiaomi|Router AX1800|Wi-Fi 6|1800|3490
Xiaomi|Router AX3000T|Wi-Fi 6|3000|3990
Xiaomi|Router AX6000|Wi-Fi 6|6000|9990
Xiaomi|Redmi Router AX5400|Wi-Fi 6|5400|6990
Mercusys|MR30G|Wi-Fi 5|1200|2990
Mercusys|MR50G|Wi-Fi 5|1900|3990
Mercusys|MR70X|Wi-Fi 6|1800|3990
ASUS|RT-AX55|Wi-Fi 6|1800|6490
ASUS|RT-AX58U|Wi-Fi 6|3000|10990
ASUS|TUF Gaming AX3000 V2|Wi-Fi 6|3000|9990
ASUS|RT-AX86U Pro|Wi-Fi 6|5700|19990
ASUS|RT-BE58U|Wi-Fi 7|3600|12990
D-Link|DIR-815|Wi-Fi 5|1200|3490
D-Link|DIR-825|Wi-Fi 5|1200|3990
D-Link|DIR-1260|Wi-Fi 6|1800|5490
Tenda|AC6|Wi-Fi 5|1200|1990
Tenda|AX1803|Wi-Fi 6|1800|3990
Netis|N1|Wi-Fi 5|1200|1990
Huawei|WiFi AX3|Wi-Fi 6|3000|5990
Zyxel|NBG6615|Wi-Fi 5|1200|3990
"""
# Мониторы: Brand|Model|diag|res|Hz|panel|price
MONITORS = """
Samsung|Odyssey G3 S24DG30|24|1920x1080|165|VA|13990
Samsung|Odyssey G3 S27DG30|27|1920x1080|180|VA|16990
Samsung|Odyssey G5 S27CG55|27|2560x1440|165|VA|24990
Samsung|Odyssey G5 S32CG55|32|2560x1440|165|VA|29990
Samsung|Odyssey G7 S28BG70|28|3840x2160|144|IPS|44990
Samsung|Odyssey OLED G6 S27DG60|27|2560x1440|360|OLED|59990
Samsung|ViewFinity S6 S27C61|27|2560x1440|75|IPS|23990
Samsung|ViewFinity S8 S27B80|27|3840x2160|60|IPS|32990
Samsung|S24C310|24|1920x1080|75|IPS|9990
LG|UltraGear 24GS60F|24|1920x1080|180|IPS|13990
LG|UltraGear 27GS75Q|27|2560x1440|180|IPS|24990
LG|UltraGear 27GP850-B|27|2560x1440|165|IPS|32990
LG|UltraGear 27GR93U|27|3840x2160|144|IPS|44990
LG|UltraGear 32GS95UE OLED|32|3840x2160|240|OLED|94990
LG|24MR400|24|1920x1080|100|IPS|8990
LG|27MR400|27|1920x1080|100|IPS|10990
LG|34WP65C|34|3440x1440|160|VA|29990
AOC|24B2XH|23.8|1920x1080|75|IPS|8990
AOC|24G2SP|23.8|1920x1080|165|IPS|13990
AOC|27G2SPU|27|1920x1080|165|IPS|16990
AOC|Q27G3XMN|27|2560x1440|180|VA|22990
AOC|27G4X|27|1920x1080|180|IPS|15990
AOC|CQ32G3SU|31.5|2560x1440|165|VA|27990
ASUS|VY249HE|23.8|1920x1080|75|IPS|9490
ASUS|VG249Q1A|23.8|1920x1080|165|IPS|13990
ASUS|VG27AQ|27|2560x1440|165|IPS|27990
ASUS|VG27AQL1A|27|2560x1440|170|IPS|26990
ASUS|TUF Gaming VG259QM|24.5|1920x1080|280|IPS|21990
ASUS|ProArt PA278QV|27|2560x1440|75|IPS|29990
ASUS|ROG Swift PG27AQDM|26.5|2560x1440|240|OLED|79990
Acer|Nitro VG240Y|23.8|1920x1080|165|IPS|12990
Acer|Nitro VG270|27|1920x1080|165|IPS|15990
Acer|Nitro XV272U|27|2560x1440|170|IPS|24990
Acer|Nitro KG271|27|1920x1080|165|VA|14990
Acer|Vero V247Y|23.8|1920x1080|75|IPS|9990
MSI|G244F|23.8|1920x1080|180|IPS|11990
MSI|G274QPF-QD|27|2560x1440|170|IPS|24990
MSI|MAG 274QRF-QD|27|2560x1440|165|IPS|27990
MSI|MAG 27C6X|27|1920x1080|250|VA|17990
MSI|MPG 321URX QD-OLED|32|3840x2160|240|OLED|99990
Gigabyte|G24F 2|23.8|1920x1080|180|IPS|12490
Gigabyte|M27Q|27|2560x1440|170|IPS|24990
Gigabyte|M32U|32|3840x2160|144|IPS|44990
Gigabyte|GS27Q|27|2560x1440|165|VA|21990
Philips|242V8A|23.8|1920x1080|75|IPS|8990
Philips|271V8|27|1920x1080|75|IPS|10990
Philips|27M1N3200ZS|27|1920x1080|165|VA|14990
Xiaomi|Redmi A24|23.8|1920x1080|100|IPS|7990
Xiaomi|Redmi A27Q|27|2560x1440|100|IPS|13990
Xiaomi|G27i|27|1920x1080|165|IPS|13990
Xiaomi|Mi Curved Gaming 34|34|3440x1440|144|VA|29990
ViewSonic|VA2432-H|23.8|1920x1080|75|IPS|9490
ViewSonic|VX2428|23.8|1920x1080|165|IPS|13490
HP|P24 G5|23.8|1920x1080|75|IPS|11990
HP|M24f|23.8|1920x1080|75|IPS|10990
Dell|S2421H|23.8|1920x1080|75|IPS|13990
Dell|G2724D|27|2560x1440|165|IPS|27990
Dell|U2723QE|27|3840x2160|60|IPS|59990
Dell|P2423D|23.8|2560x1440|60|IPS|24990
BenQ|GW2480|23.8|1920x1080|60|IPS|11990
BenQ|GW2780|27|1920x1080|60|IPS|14990
BenQ|MOBIUZ EX2710|27|1920x1080|144|IPS|19990
Titan Army|P2510G|24.5|1920x1080|240|IPS|13990
"""
# Стиральные машины: Brand|Model|load_kg|rpm|price
WASHERS = """
Indesit|IWUB 4085|4|800|17990
Indesit|IWSB 5085|5|800|19990
Indesit|IWSC 6105|6|1000|21990
Indesit|EWUC 4105 CIS|4|1000|20990
Indesit|EWSD 51031 BK CIS|5|1000|21490
Indesit|BWSA 61051 WSV RU|6|1000|23990
Indesit|BWSE 71280 X WWV RU|7|1200|27990
Candy|CS34 1051D1/2-07|5|1000|21990
Candy|CS4 1051D1/2-07|5|1000|23990
Candy|CS4 1061DB1/2-07|6|1000|25990
Candy|RO41276DWMC7-07|7|1200|33990
Hotpoint|NSS 6015 W RU|6|1000|24990
LG|F2J3HS0W|6.5|1200|32990
LG|F2V5HS0W|8|1200|42990
LG|F4V3TS6W|7|1400|39990
LG|F4V5VS0W|9|1400|47990
Samsung|WW60A3120WE|6|1200|31990
Samsung|WW80T534DAW/LP|8|1400|39990
Samsung|WW90T534DAW/LP|9|1400|44990
Haier|HW60-BP12929A|6|1200|29990
Haier|HW70-BP12929A|7|1200|33990
Haier|HW80-B14979|8|1400|37990
Beko|WSRE6512ZAA|6|1000|23990
Beko|WRE 6512 BWW|6|1000|22990
Beko|WSPE7612W|7|1200|27990
Hansa|WHC 1038|6|1000|21990
Weissgauff|WM 4126 D|6|1200|25990
Zanussi|ZWSE 680V|6|800|23990
Electrolux|EW6S4R06W|6|1000|34990
Hisense|WFQP6012EVM|6|1200|27990
"""
# Холодильники: Brand|Model|type|volume_l|height_cm|price
FRIDGES = """
Indesit|ITR 4200 W|Двухкамерный|325|200|27990
Indesit|ITS 4200 W|Двухкамерный|325|200|26990
Indesit|ITR 5180 W|Двухкамерный|298|185|29990
Indesit|DS 4180 W|Двухкамерный|285|185|28990
ATLANT|ХМ 4208-000|Двухкамерный|253|181|27990
ATLANT|ХМ 4214-000|Двухкамерный|230|161|25990
ATLANT|ХМ 4012-022|Двухкамерный|320|186|30990
ATLANT|ХМ 4425-049 ND|Двухкамерный|341|206|44990
Pozis|RK-102|Двухкамерный|285|202|24990
Pozis|RK-103|Двухкамерный|230|168|22990
Pozis|RK FNF-170|Двухкамерный|330|195|32990
Бирюса|118|Однокамерный|122|145|12990
Бирюса|122|Однокамерный|150|145|13990
Бирюса|133|Двухкамерный|225|175|21990
Бирюса|6|Двухкамерный|345|200|24990
LG|GA-B459CLWL|Двухкамерный|341|200|58990
LG|GA-B509CLWL|Двухкамерный|384|203|64990
Samsung|RB34T600FWW/WT|Двухкамерный|340|185|57990
Samsung|RB37A5200WW/WT|Двухкамерный|367|203|69990
Haier|C2F636CWRG|Двухкамерный|364|190|56990
Haier|C2F537CWMV|Двухкамерный|349|190|49990
Beko|RCSK 270M20 W|Двухкамерный|270|171|29990
Beko|B1RCSK312W|Двухкамерный|316|186|36990
Hisense|RB390N4AW1|Двухкамерный|304|180|39990
Hisense|RT267D4AW1|Двухкамерный|206|143|28990
Candy|CCT3L517FW|Двухкамерный|260|176|28990
Hotpoint|HT 4180 W|Двухкамерный|298|185|29990
Hotpoint|HT 5201I W|Двухкамерный|344|200|38990
Weissgauff|WRK 2000 D Full NoFrost|Двухкамерный|310|180|34990
Midea|MDRB521MIE02|Двухкамерный|310|188|36990
"""


KEYS = ("citilink", "dns", "2droida")
CL, DN, DR = KEYS
EXTRA_SEED = 20261211
MIN_EXTRA_OFFERS = 744
HEAVY = ("washers", "fridges", "gpus")
SHOP_CFG = {
    CL: dict(factor=(0.995, 1.02), old=0.15, stock=0.93, share=0.80),
    DN: dict(factor=(0.985, 1.005), old=0.18, stock=0.88, share=0.88),
    DR: dict(factor=(1.02, 1.06), old=0.15, stock=0.85, share=0.72),
}
HEAVY_SHARE_2DROIDA = 0.62
DNS_NO_WEIGHT_SHARE = 0.08

TYPE_PREFIX = {
    "smartphones": "Смартфон", "laptops": "Ноутбук", "tablets": "Планшет", "headphones": "Наушники",
    "tvs": "Телевизор", "consoles": "Игровая консоль", "gpus": "Видеокарта", "ssd": "SSD накопитель",
    "routers": "Wi-Fi роутер", "monitors": "Монитор", "washers": "Стиральная машина", "fridges": "Холодильник",
}
TV_WEIGHT_G = {32: 6500, 43: 9500, 48: 15000, 50: 13500, 55: 16500, 65: 25000, 75: 35000, 77: 36000}
HEADPHONE_WEIGHT_G = {"TWS (вкладыши)": 200, "Накладные": 400, "Полноразмерные": 900,
                      "Игровые (полноразмерные)": 800, "Внутриканальные": 150}


def _round90(x):
    return int(round(x / 100.0)) * 100 - 10  # цены вида 12 990


def _param(name, value, unit=""):
    return (name, str(value), unit)


def _storage_gb(cfg):
    return {"1TB": "1024", "2TB": "2048", "4TB": "4096"}.get(cfg, cfg)


def _cfg_title(cfg):
    if "/" in cfg:
        ram, rom = cfg.split("/")
        return f"{ram}/{rom}" + ("" if rom.endswith("TB") else "GB")
    return cfg if cfg.endswith("TB") else cfg + "GB"


def _rows(block):
    return [line.split("|") for line in block.strip().splitlines()]


def _product(cat, type_, vendor, model, code, params, base, grams, warranty=12):
    return dict(cat=cat, type=type_, vendor=vendor, model=model, code=code, params=params,
                base=int(base), kg=grams / 1000, warranty=warranty)


def _memory_params(cfg):
    if "/" in cfg:
        ram, rom = cfg.split("/")
        return [_param("Оперативная память", ram, "ГБ"), _param("Встроенная память", _storage_gb(rom), "ГБ")]
    return [_param("Встроенная память", _storage_gb(cfg), "ГБ")]


def _phones():
    for vendor, model, diag, code, variants in _rows(PHONES):
        for variant in variants.split(","):
            cfg, price = variant.split(":")
            grams = 400 if vendor == "Apple" else 450
            if any(word in model for word in ("Ultra", "Max", "Plus", "Pro XL")):
                grams = 500
            if any(word in model for word in ("Fold", "Flip", "Magic V", "Razr")):
                grams = 600
            yield _product("smartphones", "Смартфон", vendor, f"{model} {_cfg_title(cfg)}", code,
                           [_param("Диагональ экрана", diag, "дюйм")] + _memory_params(cfg), price, grams)


def _laptops():
    for vendor, model, diag, cpu, gpu, variants in _rows(LAPTOPS):
        for variant in variants.split(","):
            cfg, price = variant.split(":")
            ram, rom = cfg.split("/")
            params = [_param("Диагональ экрана", diag, "дюйм"), _param("Процессор", cpu)]
            if gpu:
                params.append(_param("Видеокарта", gpu))
            params += _memory_params(cfg)
            size = float(diag)
            grams = (2000 if size <= 13.6 else 2300 if size <= 14.2 else 2500 if size <= 15.3
                     else 3000 if size <= 15.6 else 3300 if size <= 16.2 else 3800) + (500 if gpu else 0)
            yield _product("laptops", "Ноутбук", vendor, f"{model} {_cfg_title(cfg)}", "", params, price, grams)


def _tablets():
    for vendor, model, diag, code, variants in _rows(TABLETS):
        for variant in variants.split(","):
            cfg, price = variant.split(":")
            size = float(diag)
            grams = 600 if size <= 8.7 else 900 if size <= 11.5 else 1100 if size <= 12.7 else 1500
            yield _product("tablets", "Планшет", vendor, f"{model} {_cfg_title(cfg)}", code,
                           [_param("Диагональ экрана", diag, "дюйм")] + _memory_params(cfg), price, grams)


def _headphones():
    for vendor, model, kind, anc, connection, price, code in _rows(HEADPHONES):
        params = [_param("Тип", kind), _param("Шумоподавление", anc), _param("Подключение", connection)]
        yield _product("headphones", "Наушники", vendor, model, code, params, price, HEADPHONE_WEIGHT_G[kind])


def _watches():
    for vendor, model, diag, price, code in _rows(WATCHES):
        band = "Band" in model or model == "Galaxy Fit3"
        kind = "Фитнес-браслет" if band else "Смарт-часы"
        yield _product("smartwatches", kind, vendor, model, code,
                       [_param("Диагональ экрана", diag, "дюйм"), _param("Тип", kind)], price, 100 if band else 200)


def _tvs():
    for vendor, series, resolution, panel, platform, variants in _rows(TVS):
        short = " ".join(resolution.split()[:2]) if resolution.startswith("4K") else "Full HD"
        for variant in variants.split(","):
            size, price = variant.split(":")
            params = [_param("Диагональ экрана", size, "дюйм"), _param("Разрешение", resolution.split()[-1]),
                      _param("Тип матрицы", panel), _param("Платформа Smart TV", platform)]
            yield _product("tvs", "Телевизор", vendor, f'{series} {size}" {short} {panel}', "", params, price,
                           TV_WEIGHT_G[int(size)])


def _consoles():
    for vendor, name, kind, storage, price in _rows(CONSOLES):
        params = [_param("Тип", kind)]
        if int(storage) > 0:
            params.append(_param("Встроенная память", storage, "ГБ"))
        grams = 6000 if kind == "Стационарная" else 1200
        if "Series S" in name:
            grams = 4000
        if "Switch" in name:
            grams = 800
        yield _product("consoles", "Игровая консоль", vendor, name, "", params, price, grams)


def _gpus():
    for partner, series, chip, multiplier in _rows(GPUS):
        maker, chip_name, memory, memory_type, base = CHIPS[chip]
        model = f"{chip_name} {series} {memory}GB" if series != "Arc" else f"{chip_name} {memory}GB"
        params = [_param("Графический процессор", f"{maker} {chip_name}"), _param("Объем видеопамяти", memory, "ГБ"),
                  _param("Тип видеопамяти", memory_type)]
        yield _product("gpus", "Видеокарта", partner, model, "", params, _round90(base * float(multiplier)),
                       3500 if base > 100000 else 1800, warranty=36)


def _ssds():
    for vendor, model, interface, form, variants in _rows(SSDS):
        for variant in variants.split(","):
            capacity, price = variant.split(":")
            gb = {"1TB": "1000", "2TB": "2000", "4TB": "4000"}.get(capacity, capacity)
            params = [_param("Объем накопителя", gb, "ГБ"), _param("Интерфейс", interface),
                      _param("Форм-фактор", form)]
            yield _product("ssd", "SSD накопитель", vendor, f"{model} {_cfg_title(capacity)}", "", params, price,
                           150 if form.startswith("2.5") else 100, warranty=36)


def _routers():
    for vendor, model, standard, speed, price in _rows(ROUTERS):
        params = [_param("Стандарт Wi-Fi", standard), _param("Макс. скорость", speed, "Мбит/с")]
        yield _product("routers", "Wi-Fi роутер", vendor, model, "", params, price, 1500 if "Deco" in model else 600)


def _monitors():
    for vendor, model, diag, resolution, hz, panel, price in _rows(MONITORS):
        size = float(diag)
        grams = 4000 if size < 26 else 6000 if size < 30 else 8500 if size < 33 else 9500
        params = [_param("Диагональ экрана", diag, "дюйм"), _param("Разрешение", resolution),
                  _param("Частота обновления", hz, "Гц"), _param("Тип матрицы", panel)]
        yield _product("monitors", "Монитор", vendor, f'{model} {diag}" {resolution} {panel} {hz}Hz', "", params,
                       price, grams, warranty=36)


def _washers():
    for vendor, model, load, rpm, price in _rows(WASHERS):
        params = [_param("Загрузка белья", load, "кг"), _param("Макс. скорость отжима", rpm, "об/мин"),
                  _param("Тип загрузки", "Фронтальная")]
        grams = 58000 if float(load) <= 6 else 66000 if float(load) < 9 else 74000
        yield _product("washers", "Стиральная машина", vendor, model, "", params, price, grams, warranty=24)


def _fridges():
    for vendor, model, kind, volume, height, price in _rows(FRIDGES):
        params = [_param("Тип", kind), _param("Общий объем", volume, "л"), _param("Высота", height, "см")]
        yield _product("fridges", "Холодильник", vendor, model, "", params, price, 45000 + int(volume) * 100,
                       warranty=24)


def extra_products():
    products = []
    for part in (_phones, _laptops, _tablets, _headphones, _watches, _tvs, _consoles, _gpus, _ssds, _routers,
                 _monitors, _washers, _fridges):
        products.extend(part())
    models = [(p["vendor"].lower(), p["model"]) for p in products]
    assert len(models) == len(set(models)), "в расширенном каталоге есть повторяющиеся модели"
    return products


def extra_brands(products, known=(), normalize=str.lower):
    seen = {normalize(brand) for brand in known}
    result = []
    for product in products:
        key = normalize(product["vendor"])
        if key not in seen:
            seen.add(key)
            result.append(product["vendor"])
    return result


def _choose(products):
    rnd = random.Random(EXTRA_SEED)
    chosen = {key: set() for key in KEYS}
    for index, product in enumerate(products):
        for key in KEYS:
            share = SHOP_CFG[key]["share"]
            if product["cat"] in HEAVY and key == DR:
                share = HEAVY_SHARE_2DROIDA
            if rnd.random() < share:
                chosen[key].add(index)
    for index in range(len(products)):
        if not any(index in chosen[key] for key in KEYS):
            chosen[DN].add(index)
    for key in KEYS:
        missing = [index for index in range(len(products)) if index not in chosen[key]]
        rnd.shuffle(missing)
        while len(chosen[key]) < MIN_EXTRA_OFFERS and missing:
            chosen[key].add(missing.pop())
    return chosen, rnd


def assign_shops(products):
    chosen, _ = _choose(products)
    for index, product in enumerate(products):
        product["shops"] = tuple(key for key in KEYS if index in chosen[key])


def build_extra_offers(products, counters, id_prefix):
    _, rnd = _choose(products)
    result = {key: [] for key in KEYS}
    for key in KEYS:
        cfg = SHOP_CFG[key]
        for product in products:
            if key not in product["shops"]:
                continue
            price = _round90(product["base"] * rnd.uniform(*cfg["factor"]))
            old = int(price * 1.08 // 10 * 10) if rnd.random() < cfg["old"] else None
            available = rnd.random() < cfg["stock"]
            no_weight = key == DN and rnd.random() < DNS_NO_WEIGHT_SHARE
            counters[key] += 1
            result[key].append({"id": f"{id_prefix[key]}{1000 + counters[key]}", "prod": product, "price": price,
                                "old": old, "available": available, "no_weight": no_weight})
    return result
