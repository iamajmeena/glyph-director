"""Small real pictures of things a reel talks about (Microsoft Fluent Emoji 3D, MIT, assets/props/LICENSE.txt): said word -> picture. The styles use them without being asked."""
from pathlib import Path

FOLDER = Path(__file__).resolve().parent.parent / 'assets' / 'props'
# file (name in the Fluent set): words that mean it, English and Hinglish
WORDS = {
    'money_with_wings': 'money paisa paise paison cost costs kharcha kharch spend expensive mehnga lost loss budget', 'money_bag': 'revenue income kamai kamaya kamao salary profit sales rich amir earn earning', 'credit_card': 'pay payment card subscription fees emi loan',
    'sports_medal': 'gold medal champion topper olympics', 'wastebasket': 'delete deleted remove removed hatao hata uninstall trash bin kachra', 'floppy_disk': 'storage save saved memory gb tb space', 'file_folder': 'folder file files project media pool volume drive', 'package': 'cache pack package parcel delivery order',
    'electric_plug': 'offline disconnect unplug power bijli charge', 'laptop': 'laptop computer pc software app website system', 'mobile_phone': 'phone mobile call whatsapp message dm', 'camera': 'camera photo shoot shot picture', 'film_frames': 'reel reels film video videos clip clips edit editing timeline footage',
    'clapper_board': 'scene movie cinema render rendering export', 'magnifying_glass_tilted_left': 'search find dhundo khojo research seo google', 'hourglass_done': 'time samay wait late slow deadline ghante hours jaldi', 'calendar': 'date din kal month mahina year saal schedule week hafta', 'alarm_clock': 'subah morning alarm daily roz',
    'light_bulb': 'idea solution trick tip secret upay tarika hack solve', 'rocket': 'fast growth grow launch speed smooth boost start', 'chart_increasing': 'views growth badha increase viral result results followers', 'chart_decreasing': 'gira down decrease drop kam fail', 'warning': 'problem error warning issue galti mistake danger khatra dhyan',
    'cross_mark': 'wrong galat never nahi mat band stop', 'check_mark_button': 'right sahi done correct yes perfect ready', 'fire': 'trending hot aag best', 'star': 'quality premium favourite top', 'trophy': 'win winner jeet award success safal', 'bullseye': 'goal target focus audience', 'brain': 'mind dimaag brain think socho psychology', 'robot': 'ai claude chatgpt automation automatic bot',
    'speech_balloon': 'comment comments talk baat conversation reply', 'envelope': 'email mail newsletter', 'bell': 'notification subscribe follow alert', 'locked': 'security password lock private safe', 'key': 'key chaabi access important', 'gear': 'setting settings tool tools process machine', 'books': 'learn seekho study padhai course skill class', 'memo': 'script write likho notes content post document',
    'musical_note': 'music song gaana audio sound', 'studio_microphone': 'mic voice podcast awaaz record', 'link': 'link url bio connect', 'globe_with_meridians': 'world duniya online internet global india', 'shopping_cart': 'buy khareedo shop product client customer customers', 'wrapped_gift': 'free muft gift offer bonus', 'handshake': 'deal client partner team trust', 'red_heart': 'love pyar like likes heart', 'eyes': 'dekho watch dekhiye see dikhega dikhaega', 'crown': 'king owner boss founder brand'}
NAMES = {'money_with_wings': 'Money with wings', 'clapper_board': 'Clapper board'}
MEANS = {}
for _file, _words in WORDS.items():
    for _word in _words.split(): MEANS.setdefault(_word, _file)


def plain(word): return word.strip('.,!?"\'').lower()


def thing(words, first=()):
    """The picture that fits these words, or None. first: words that count before the others."""
    for word in [*first, *words]:
        file = MEANS.get(plain(word)); path = FOLDER / f'{file}_3d.png'
        if file and path.is_file(): return path.as_posix()
    return None


def things(texts, count):
    """Up to `count` different pictures for these words, filled up with a pointer, a magnifying glass and a page: what lies on a desktop."""
    found = []
    for name in [MEANS.get(plain(t)) for t in texts] + ['magnifying_glass_tilted_left', 'memo', 'file_folder', 'film_frames']:
        path = FOLDER / f'{name}_3d.png'
        if name and path.is_file() and path.as_posix() not in found: found.append(path.as_posix())
    return found[:count]
