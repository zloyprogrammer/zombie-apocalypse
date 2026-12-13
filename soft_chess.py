# -*- coding: utf-8 -*-
"""DEAD ZONE / МЁРТВАЯ ЗОНА — 2D zombie survival shooter (pygame).
WASD move · mouse aim · LMB attack (hold for beam classes) · SPACE dash · E ability · P pause · M sound · L language
Run:  pip install pygame  &&  python dead_zone.py
"""
import io, json, math, os, random, struct
from array import array
import pygame

TAU = math.pi * 2
rand = random.uniform
clamp = lambda v, a, b: a if v < a else b if v > b else v
lerp = lambda a, b, t: a + (b - a) * t
angdiff = lambda a, b: (a - b + math.pi) % TAU - math.pi
mix = lambda c1, c2, t: (int(lerp(c1[0], c2[0], t)), int(lerp(c1[1], c2[1], t)), int(lerp(c1[2], c2[2], t)))

BG=(10,14,8); SURF=(22,31,19); SURF2=(29,40,24); BONE=(233,230,216); MUTED=(150,162,138)
LINE=(45,59,38); LINE2=(60,79,51); TOXIC=(140,255,58); TOXIC_D=(63,125,30)
BLOOD=(255,46,63); BLOOD_D=(143,16,28); AMBER=(255,176,32); CYAN=(56,225,255)
MAGENTA=(255,61,240); VIOLET=(180,75,255); ICE=(150,225,255); ICE_L=(185,242,255)
VENOM=(174,255,60); MAGE=(190,110,255); HBOMB=(255,140,50); HOLY=(255,226,150); HOLY_L=(255,246,214)
SNOW=(214,238,252); SNOW_D=(120,164,196); XMAS=(228,64,58); PINE=(56,196,124); CARROT=(255,146,44)
RAR_COL=(BONE, CYAN, MAGENTA)
WORLD_W, WORLD_H, WALL = 2560, 1920, 46
CAP_ALLY, CAP_HUMAN, CAP_SNOW, CAP_FORT = 5, 3, 14, 2
SAVE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dead_zone_save.json")

# ------------------------------------------------------------------ language
LANGS = (("ru", "RU", "Рус"), ("en", "EN", "Eng"), ("uk", "UK", "Укр"))
LANG = 0
def loc(v): return v[LANG] if isinstance(v, (tuple, list)) else v
UI = {
 "title": ("МЁРТВАЯ ЗОНА — 10 классов", "DEAD ZONE — 10 classes", "МЕРТВА ЗОНА — 10 класів"),
 "language": ("ЯЗЫК", "LANGUAGE", "МОВА"),
 "tag": ("СЕКТОР 7 · КАРАНТИН · ВЫЖИВШИЙ №044", "SECTOR 7 · QUARANTINE · SURVIVOR #044", "СЕКТОР 7 · КАРАНТИН · ВИЖИЛИЙ №044"),
 "t1": ("МЁРТВАЯ", "DEAD", "МЕРТВА"), "t2": ("ЗОНА", "ZONE", "ЗОНА"),
 "lede": ("Выберите класс и сложность. WASD + мышь, E — способность класса, L — язык. Каждый уровень — улучшение на выбор.",
          "Pick class and difficulty. WASD + mouse, E — class ability, L — language. Each level grants an upgrade of your choice.",
          "Оберіть клас і складність. WASD + миша, E — здібність класу, L — мова. Кожен рівень — покращення на вибір."),
 "pick": ("КЛАСС ВЫЖИВШЕГО · клавиши 1–9 и 0", "SURVIVOR CLASS · keys 1–9 and 0", "КЛАС ВИЖИЛОГО · клавіші 1–9 і 0"),
 "play": ("▸ ИГРАТЬ: {}", "▸ PLAY: {}", "▸ ГРАТИ: {}"),
 "threats": ("СВОДКА УГРОЗ", "THREAT BRIEFING", "ЗВЕДЕННЯ ЗАГРОЗ"),
 "best": ("ЛУЧШИЙ РЕЗУЛЬТАТ", "BEST SCORE", "НАЙКРАЩИЙ РЕЗУЛЬТАТ"),
 "best_sub": ("очков за вылазку", "points per run", "очок за вилазку"),
 "c_move": ("движение", "move", "рух"), "c_atk": ("атака", "attack", "атака"), "c_hold": ("удерживать", "hold", "утримувати"),
 "c_ab": ("способность", "ability", "здібність"), "c_dash": ("рывок", "dash", "ривок"),
 "c_pause": ("пауза", "pause", "пауза"), "c_snd": ("звук", "sound", "звук"),
 "rar": (("ОБЫЧНОЕ", "РЕДКОЕ", "ЭПИЧЕСКОЕ"), ("COMMON", "RARE", "EPIC"), ("ЗВИЧАЙНЕ", "РІДКІСНЕ", "ЕПІЧНЕ")),
 "lvl": ("УР. {}", "LV. {}", "РІВ. {}"), "wave": ("ВОЛНА {}", "WAVE {}", "ХВИЛЯ {}"),
 "calm": ("затишье · орда через {}с", "lull · horde in {}s", "затишшя · орда за {}с"),
 "killboss": ("уничтожьте колосса", "destroy the colossus", "знищіть колоса"),
 "idle": ("периметр под наблюдением", "perimeter under watch", "периметр під наглядом"),
 "boss": ("⚠ КОЛОСС ⚠", "⚠ COLOSSUS ⚠", "⚠ КОЛОС ⚠"),
 "nova": ("❄ {} · {}с · ТИК {}/10 · СЛЕД. УРОН {}", "❄ {} · {}s · TICK {}/10 · NEXT DMG {}", "❄ {} · {}с · ТІК {}/10 · НАСТ. ШКОДА {}"),
 "frozen": ("❄ ЗАМОРОЖЕНО: {}", "❄ FROZEN: {}", "❄ ЗАМОРОЖЕНО: {}"),
 "conv": ("☃ СТАНОВЯТСЯ СНЕГОВИКАМИ: {}", "☃ BECOMING SNOWMEN: {}", "☃ СТАЮТЬ СНІГОВИКАМИ: {}"),
 "inf": ("☣ ЗАРАЖЕНО: {} · ЦЕПЬ АКТИВНА", "☣ INFECTED: {} · CHAIN ACTIVE", "☣ ЗАРАЖЕНО: {} · ЛАНЦЮГ АКТИВНИЙ"),
 "airstrike": ("☢ ЗАХОД НА ЦЕЛЬ…", "☢ ATTACK RUN…", "☢ ЗАХІД НА ЦІЛЬ…"),
 "beam_l": ("✦ СВЕТ ПОТОКОМ · ЛЕЧИТ СОЮЗНИКОВ", "✦ STREAMING LIGHT · HEALS ALLIES", "✦ СВІТЛО ПОТОКОМ · ЛІКУЄ СОЮЗНИКІВ"),
 "beam_s": ("❄ МОРОЗ ПОТОКОМ · ЗОМБИ → СНЕГОВИКИ", "❄ STREAMING FROST · ZOMBIES → SNOWMEN", "❄ МОРОЗ ПОТОКОМ · ЗОМБІ → СНІГОВИКИ"),
 "allies": ("СОЮЗНИКИ-ЗОМБИ {}/5", "ZOMBIE ALLIES {}/5", "СОЮЗНИКИ-ЗОМБІ {}/5"),
 "humans": ("ЛЮДИ {}/{} · СПОСОБНОСТИ АВТО", "HUMANS {}/{} · AUTO ABILITIES", "ЛЮДИ {}/{} · ЗДІБНОСТІ АВТО"),
 "snows": ("СНЕГОВИКИ {}/{}", "SNOWMEN {}/{}", "СНІГОВИКИ {}/{}"),
 "fort": ("КРЕПОСТЬ · {}с · ВРАГИ НЕ ПРОЙДУТ", "FORTRESS · {}s · ENEMIES BLOCKED", "ФОРТЕЦЯ · {}с · ВОРОГИ НЕ ПРОЙДУТЬ"),
 "infort": ("ВНУТРИ · +2.2 ОЗ/с", "INSIDE · +2.2 HP/s", "ВСЕРЕДИНІ · +2.2 ОЗ/с"),
 "pandemic": ("ПАНДЕМИЯ ×1.6 · {}с", "PANDEMIC ×1.6 · {}s", "ПАНДЕМІЯ ×1.6 · {}с"),
 "combo": ("СЕРИЯ ×{} · {}", "STREAK ×{} · {}", "СЕРІЯ ×{} · {}"),
 "ab": ("[E] {}", "[E] {}", "[E] {}"), "active": ("АКТИВНО {}с", "ACTIVE {}s", "АКТИВНО {}с"),
 "hbready": ("☢ ВОДОРОДНАЯ БОМБА — ЛКМ", "☢ H-BOMB READY — LMB", "☢ ВОДНЕВА БОМБА — ЛКМ"),
 "dash": ("РЫВОК — SPACE", "DASH — SPACE", "РИВОК — SPACE"),
 "chip": ("{} — ур. {}/{}", "{} — lv. {}/{}", "{} — рів. {}/{}"),
 "t_start": ("{} · [E] {}", "{} · [E] {}", "{} · [E] {}"),
 "t_med": ("АПТЕЧКА · +{} ОЗ", "MED KIT · +{} HP", "АПТЕЧКА · +{} ОЗ"),
 "t_wave": ("ВОЛНА {} ЗАЧИЩЕНА · +{}", "WAVE {} CLEARED · +{}", "ХВИЛЮ {} ЗАЧИЩЕНО · +{}"),
 "t_up": ("{} — ПОЛУЧЕНО", "{} — ACQUIRED", "{} — ОТРИМАНО"),
 "t_hmax": ("ЛЮДЕЙ УЖЕ {} — МАКСИМУМ", "ALREADY {} HUMANS — MAX", "ЛЮДЕЙ ВЖЕ {} — МАКСИМУМ"),
 "t_norev": ("РЯДОМ НЕТ ЗОМБИ", "NO ZOMBIE NEARBY", "ПОРУЧ НЕМАЄ ЗОМБІ"),
 "t_amax": ("СОЮЗНИКОВ УЖЕ 5 — МАКСИМУМ", "ALREADY 5 ALLIES — MAX", "СОЮЗНИКІВ ВЖЕ 5 — МАКСИМУМ"),
 "t_nocharm": ("НЕТ ЦЕЛЕЙ ДЛЯ ПОДЧИНЕНИЯ", "NO TARGETS TO DOMINATE", "НЕМАЄ ЦІЛЕЙ ДЛЯ ПІДКОРЕННЯ"),
 "t_smax": ("СНЕГОВИКОВ {} — МАКСИМУМ", "{} SNOWMEN — MAX", "СНІГОВИКІВ {} — МАКСИМУМ"),
 "t_hbc": ("БОМБА ОТМЕНЕНА", "BOMB CANCELLED", "БОМБУ СКАСОВАНО"),
 "t_hbr": ("☢ БОМБА ГОТОВА — ЛКМ ПО ЦЕЛИ", "☢ BOMB READY — LMB ON TARGET", "☢ БОМБА ГОТОВА — ЛКМ ПО ЦІЛІ"),
 "t_hbd": ("☢ СБРОШЕНА — ЖДИТЕ ВЗРЫВА", "☢ DROPPED — BRACE FOR BLAST", "☢ СКИНУТО — ЧЕКАЙТЕ ВИБУХУ"),
 "t_human": ("ЧЕЛОВЕК: {} · способность авто", "HUMAN: {} · ability automatic", "ЛЮДИНА: {} · здібність авто"),
 "a_boss": ("ВОЛНА {} — КОЛОСС", "WAVE {} — COLOSSUS", "ХВИЛЯ {} — КОЛОС"),
 "a_bsub": ("что-то огромное приближается", "something huge is coming", "щось величезне наближається"),
 "a_dead": ("КОЛОСС ПОВЕРЖЕН", "COLOSSUS SLAIN", "КОЛОСА ПОВЕРЖЕНО"),
 "a_pts": ("+{} очков", "+{} points", "+{} очок"),
 "f_snow": ("В СНЕГОВИКА!", "INTO A SNOWMAN!", "У СНІГОВИКА!"),
 "f_ing": ("ПРЕВРАЩЕНИЕ…", "TURNING…", "ПЕРЕТВОРЕННЯ…"),
 "f_ally": ("СОЮЗНИК", "ALLY", "СОЮЗНИК"), "f_ad": ("СОЮЗНИК ПАЛ", "ALLY FELL", "СОЮЗНИК ПАВ"),
 "f_hd": ("ЧЕЛОВЕК ПАЛ", "HUMAN FELL", "ЛЮДИНА ПАЛА"), "f_sd": ("СНЕГОВИК РАСТАЯЛ", "SNOWMAN MELTED", "СНІГОВИК РОЗТАНУВ"),
 "f_rev": ("ВОСКРЕШЁН", "RESURRECTED", "ВОСКРЕСЛИЙ"),
 "f_fort": ("КРЕПОСТЬ ВОЗВЕДЕНА", "FORTRESS RAISED", "ФОРТЕЦЮ ЗВЕДЕНО"),
 "f_melt": ("КРЕПОСТЬ РАСТАЯЛА", "FORTRESS MELTED", "ФОРТЕЦЯ РОЗТАНУЛА"),
 "f_push": ("ВЫТОЛКНУТО: {}", "PUSHED OUT: {}", "ВИШТОВХНУТО: {}"),
 "f_hit": ("ПОРАЖЕНО ЦЕЛЕЙ: {}", "TARGETS HIT: {}", "УРАЖЕНО ЦІЛЕЙ: {}"),
 "f_stun": ("ОГЛУШЕНО: {}", "STUNNED: {}", "ОГЛУШЕНО: {}"),
 "f_psn": ("ЯД: {}", "POISON: {}", "ОТРУТА: {}"),
 "f_charm": ("ПОДЧИНЕНО: {}", "DOMINATED: {}", "ПІДКОРЕНО: {}"),
 "f_heal": ("ЛЕЧЕНИЕ {} · ЯД {}", "HEALED {} · POISON {}", "ЛІКУВАННЯ {} · ОТРУТА {}"),
 "f_n5": ("❄ {} · 5с · УРОН ×2/с", "❄ {} · 5s · DMG ×2/s", "❄ {} · 5с · ШКОДА ×2/с"),
 "f_n10": ("ЗАМОРОЖЕНО: {}", "FROZEN: {}", "ЗАМОРОЖЕНО: {}"),
 "f_x2": ("УРОН ×2 КАЖДУЮ СЕК", "DAMAGE ×2 EVERY SECOND", "ШКОДА ×2 ЩОСЕКУНДИ"),
 "f_chain": ("ЦЕПЬ ×1.6", "CHAIN ×1.6", "ЛАНЦЮГ ×1.6"),
 "f_air": ("АВИАУДАР 250", "AIRSTRIKE 250", "АВІАУДАР 250"),
 "f_revby": ("ВОСКРЕСИЛ: {}", "RESURRECTED: {}", "ВОСКРЕСИВ: {}"),
 "f_holy": ("СВЯТАЯ ВСПЫШКА", "HOLY FLASH", "СВЯТИЙ СПАЛАХ"),
 "f_fs": ("ФОРТ + СНЕГОВИКИ {}", "FORT + SNOWMEN {}", "ФОРТ + СНІГОВИКИ {}"),
 "f_adr": ("АДРЕНАЛИН", "ADRENALINE", "АДРЕНАЛІН"),
 "f_buff": ("×1.8 ТЕМП И БЕГ", "×1.8 RATE AND SPEED", "×1.8 ТЕМП І БІГ"),
 "f_pan": ("ПАНДЕМИЯ", "PANDEMIC", "ПАНДЕМІЯ"),
 "lu_k": ("ПОЛЕВАЯ МОДИФИКАЦИЯ", "FIELD MODIFICATION", "ПОЛЬОВА МОДИФІКАЦІЯ"),
 "lu_t": ("УРОВЕНЬ {}", "LEVEL {}", "РІВЕНЬ {}"),
 "lu_s": ("ВЫБЕРИТЕ ОДНО УЛУЧШЕНИЕ", "CHOOSE ONE UPGRADE", "ОБЕРІТЬ ОДНЕ ПОКРАЩЕННЯ"),
 "lu_h": ("1 / 2 / 3 — быстрый выбор · время остановлено", "1 / 2 / 3 — quick pick · time frozen", "1 / 2 / 3 — швидкий вибір · час зупинено"),
 "lu_l": ("УР. {}/{}", "LV. {}/{}", "РІВ. {}/{}"),
 "rv_k": ("ВОСКРЕШЕНИЕ", "RESURRECTION", "ВОСКРЕСІННЯ"),
 "rv_t": ("ВЫБЕРИТЕ КЛАСС ЧЕЛОВЕКА", "CHOOSE THE HUMAN'S CLASS", "ОБЕРІТЬ КЛАС ЛЮДИНИ"),
 "rv_tgt": ("Цель: {}", "Target: {}", "Ціль: {}"),
 "rv_lost": ("Цель будет выбрана заново", "A new target will be picked", "Ціль буде обрано заново"),
 "rv_sub": (" · человек держит дистанцию, стреляет И применяет способность", " · the human keeps distance, shoots AND uses its ability", " · людина тримає дистанцію, стріляє І застосовує здібність"),
 "rv_i": ("дистанция {} · ОЗ {}", "range {} · HP {}", "дистанція {} · ОЗ {}"),
 "rv_h": ("1–9 и 0 или клик · ESC — отмена (КД не тратится)", "1–9 and 0 or click · ESC — cancel (cooldown kept)", "1–9 і 0 або клік · ESC — скасування (КД не витрачається)"),
 "p_t": ("ПАУЗА", "PAUSED", "ПАУЗА"), "p_s": ("{} · орда ждёт за периметром", "{} · the horde waits outside", "{} · орда чекає за периметром"),
 "s_dmg": ("Урон", "Damage", "Шкода"), "s_rate": ("Темп", "Rate", "Темп"), "s_bul": ("Снарядов", "Projectiles", "Снарядів"),
 "s_prc": ("Пробитие", "Pierce", "Пробиття"), "s_crt": ("Крит", "Crit", "Крит"), "s_spd": ("Скорость", "Speed", "Швидкість"),
 "s_mag": ("Магнит", "Magnet", "Магніт"), "s_reg": ("Реген", "Regen", "Реген"),
 "s_snw": ("Снеговики", "Snowmen", "Сніговики"), "s_frn": ("Люди / союзники", "Humans / allies", "Люди / союзники"),
 "b_res": ("▸ ПРОДОЛЖИТЬ", "▸ RESUME", "▸ ПРОДОВЖИТИ"), "b_rst": ("ЗАНОВО", "RESTART", "ЗАНОВО"),
 "b_mnu": ("В МЕНЮ", "TO MENU", "У МЕНЮ"), "b_try": ("⟲ ЕЩЁ РАЗ", "⟲ AGAIN", "⟲ ЩЕ РАЗ"),
 "o_t": ("ВЫ ПОГИБЛИ", "YOU DIED", "ВИ ЗАГИНУЛИ"),
 "o_sc": ("очки", "points", "очки"), "o_tm": ("время", "time", "час"), "o_wv": ("волна", "wave", "хвиля"),
 "o_kl": ("убийства", "kills", "вбивства"), "o_lv": ("уровень", "level", "рівень"),
 "o_rec": ("★ НОВЫЙ РЕКОРД СЕКТОРА ★", "★ NEW SECTOR RECORD ★", "★ НОВИЙ РЕКОРД СЕКТОРА ★"),
 "o_best": ("лучший результат: {}", "best score: {}", "найкращий результат: {}"),
 "o_h": ("R — мгновенный реванш", "R — instant rematch", "R — миттєвий реванш"),
 "u_dmg": ("урона", "damage", "шкоди"), "u_rate": ("имп/с", "pulses/s", "імп/с"), "u_spd": ("скорости", "speed", "швидкості"),
 "u_rad": ("радиус", "radius", "радіус"), "u_prc": ("пробитие", "pierce", "пробиття"), "u_reg": ("ОЗ/с", "HP/s", "ОЗ/с"),
 "u_crt": ("крита", "crit", "криту"), "u_sec": ("с", "s", "с"), "u_bul": ("снарядов", "projectiles", "снарядів"),
 "u_life": ("ОЗ/уб.", "HP/kill", "ОЗ/вб."), "u_ric": ("отскок", "bounce", "відскок"), "u_max": ("макс. ОЗ", "max HP", "макс. ОЗ"),
 "u_slow": ("замедление {}%", "slow {}%", "сповільнення {}%"), "u_blast": ("радиус {}", "radius {}", "радіус {}"),
}
def tr(k, *a):
    v = UI.get(k)
    s = loc(v) if v else k
    return s.format(*a) if a else s
def set_lang(i):
    global LANG
    LANG = clamp(int(i), 0, len(LANGS) - 1)
    try: pygame.display.set_caption(tr("title"))
    except Exception: pass

def load():
    try:
        d = json.load(open(SAVE, encoding="utf-8"))
        return dict(best=int(d.get("best", 0)), diff=clamp(int(d.get("diff", 1)), 0, 2),
                    muted=bool(d.get("muted", False)), cls=clamp(int(d.get("cls", 0)), 0, 9),
                    lang=clamp(int(d.get("lang", 0)), 0, 2))
    except Exception:
        return dict(best=0, diff=1, muted=False, cls=0, lang=0)
def store(d):
    try: json.dump(d, open(SAVE, "w", encoding="utf-8"))
    except Exception: pass

# ------------------------------------------------------------------ audio
RATE = 22050; AUDIO = True; SND = {}; GEMS = []; MOANS = []; CH_W = CH_D = None
def _wav(samples):
    data = array("h", samples).tobytes(); n = len(data)
    return (b"RIFF" + struct.pack("<I", 36 + n) + b"WAVEfmt " + struct.pack("<IHHIIHH", 16, 1, 1, RATE, RATE * 2, 2, 16)
            + b"data" + struct.pack("<I", n) + data)
def synth(dur, fn, vol=1.0):
    st = {}; out = array("h")
    for i in range(int(dur * RATE)): out.append(int(clamp(fn(i / RATE, st), -1, 1) * vol * 32767))
    return pygame.mixer.Sound(file=io.BytesIO(_wav(out)))
saw = lambda f, t: 2 * ((f * t) % 1) - 1
def nz(st, k=.5):
    e = rand(-1, 1); st["e"] = st.get("e", 0) * k + e * (1 - k); return e, st["e"]
def build_audio():
    global CH_W, CH_D
    if not AUDIO: return
    R = {}
    def add(name, dur, fn, vol): R[name] = (dur, fn, vol)
    add("shoot", .09, lambda t, s: (nz(s, .35)[1] * .7 + (1 if math.sin(TAU * (210 * t - 150 * t * t)) > 0 else -1) * .35 * math.exp(-t * 30)) * min(1, t / .004) * math.exp(-t * 40), .5)
    add("shotgun", .16, lambda t, s: (nz(s, .5)[1] * 1.3 + math.sin(TAU * (120 * t - 200 * t * t)) * .6) * min(1, t / .003) * math.exp(-t * 22), .6)
    add("venom", .14, lambda t, s: ((lambda e, f: (e - f) * .55)(*nz(s, .72)) + math.sin(TAU * (520 - 260 * t) * t) * .3) * math.exp(-t * 26), .45)
    add("orb", .4, lambda t, s: (math.sin(TAU * (140 + 90 * t) * t) * .5 + math.sin(TAU * (210 + 135 * t) * t) * .22 + rand(-1, 1) * .08) * math.exp(-t * 7) * min(1, t / .02), .45)
    add("flash", .28, lambda t, s: (sum(math.sin(TAU * f * t) * .09 * math.exp(-t * 9) for f in (1200, 1800, 2400, 3000)) + (lambda e, f: (e - f) * .3)(*nz(s, .5)) * math.exp(-t * 14)) * min(1, t / .006), .5)
    add("beam", .16, lambda t, s: (math.sin(TAU * (900 + 220 * math.sin(TAU * 7 * t)) * t) * .32 + rand(-1, 1) * .06) * math.exp(-t * 12), .3)
    add("frost", .18, lambda t, s: (math.sin(TAU * (1500 - 500 * t + 180 * math.sin(TAU * 11 * t)) * t) * .26 + (lambda e, f: (e - f) * .3)(*nz(s, .6))) * math.exp(-t * 11), .34)
    add("snowball", .13, lambda t, s: ((lambda e, f: (e - f) * .6)(*nz(s, .45)) + math.sin(TAU * (420 - 200 * t) * t) * .2) * math.exp(-t * 24), .4)
    add("pop", .35, lambda t, s: sum(math.sin(TAU * f * (t - i * .05)) * .16 * math.exp(-(t - i * .05) * 16) for i, f in enumerate((660, 990, 1320)) if t > i * .05) + (lambda e, f: (e - f) * .25)(*nz(s, .5)) * math.exp(-t * 20), .5)
    add("build", 1.0, lambda t, s: sum(saw(f, t - i * .11) * .13 * math.exp(-(t - i * .11) * 4) for i, f in enumerate((196, 262, 330, 392)) if t > i * .11) + nz(s, .86)[1] * .5 * math.exp(-t * 3.4), .6)
    add("revive", 1.1, lambda t, s: sum(math.sin(TAU * f * (t - i * .09)) * .14 * math.exp(-(t - i * .09) * 3.2) for i, f in enumerate((392, 523, 659, 880, 1046)) if t > i * .09), .6)
    add("whistle", .6, lambda t, s: (math.sin(TAU * (1100 - 1400 * t) * t) * .5 + rand(-1, 1) * .05) * math.exp(-t * 2), .4)
    add("bigboom", .7, lambda t, s: (nz(s, .88)[1] * 1.6 + math.sin(TAU * (60 * t - 70 * t * t)) * .8) * math.exp(-t * 6), .8)
    add("hbomb", 1.3, lambda t, s: (nz(s, .92)[1] * 1.8 + math.sin(TAU * (42 * t - 40 * t * t)) + math.sin(TAU * 120 * t) * .2 * math.exp(-t * 3)) * min(1, t / .02) * math.exp(-t * 2.6), .9)
    add("jet", .5, lambda t, s: (lambda e, f: (e - f))(*nz(s, .5)) * math.exp(-t * 3) * min(1, t / .05) * 1.2, .5)
    add("charm", .9, lambda t, s: sum(math.sin(TAU * f * (t - i * .06)) * .16 * math.exp(-(t - i * .06) * 5) for i, f in enumerate((392, 523, 659, 880, 1046)) if t > i * .06) + nz(s, .9)[1] * .18 * math.exp(-t * 3), .55)
    add("cryo", .13, lambda t, s: ((lambda e, f: (e - f) * .5)(*nz(s, .6)) + math.sin(TAU * (1500 - 700 * t) * t) * .35) * math.exp(-t * 30), .45)
    add("freeze", 1.0, lambda t, s: (sum(math.sin(TAU * f * t) * .11 * math.exp(-t * 3) for f in (880, 1320, 1760, 2640)) + (lambda e, f: (e - f) * .3)(*nz(s, .85)) * math.exp(-t * 4.5) + math.sin(TAU * (72 * t - 45 * t * t)) * .6 * math.exp(-t * 6)) * min(1, t / .012), .6)
    add("shatter", .28, lambda t, s: (lambda e, f: (e - f) * .75)(*nz(s, .4)) * math.exp(-t * 26) + sum(math.sin(TAU * f * t) * .09 * math.exp(-t * 34) for f in (2200, 3100, 4300)), .5)
    add("swing", .15, lambda t, s: (lambda e, f: (e - f))(*nz(s, .7)) * math.sin(math.pi * min(1, t / .14)) * .8, .45)
    add("slam", .5, lambda t, s: (nz(s, .9)[1] * 1.8 + math.sin(TAU * (50 * t - 60 * t * t))) * math.exp(-t * 7), .75)
    add("pulse", .6, lambda t, s: (math.sin(TAU * (520 + 300 * math.sin(TAU * 2 * t)) * t) * .5 + rand(-1, 1) * .12) * math.exp(-t * 4) * min(1, t / .02), .5)
    add("hit", .07, lambda t, s: (nz(s, .7)[1] * .8 + math.sin(TAU * (150 * t - 400 * t * t)) * .4) * math.exp(-t * 45), .4)
    add("death", .24, lambda t, s: (nz(s, .82)[1] * 1.4 + saw(110 - 300 * t, t) * .25) * min(1, t / .005) * math.exp(-t * 14), .5)
    add("hurt", .3, lambda t, s: (math.sin(TAU * (130 * t - 160 * t * t)) * .8 + nz(s, .6)[1] * .5) * math.exp(-t * 11), .7)
    add("dash", .18, lambda t, s: (lambda e, f: (e - f))(*nz(s, .55)) * math.exp(-t * 16) * min(1, t / .01), .4)
    add("boom", .4, lambda t, s: (nz(s, .86)[1] * 1.6 + math.sin(TAU * (72 * t - 90 * t * t)) * .7) * math.exp(-t * 9), .7)
    add("spit", .2, lambda t, s: (math.sin(TAU * (320 - 1200 * t + 30 * math.sin(TAU * 18 * t)) * t) * .7 + rand(-1, 1) * .15) * math.exp(-t * 16), .35)
    add("roar", .8, lambda t, s: (saw(82 - 60 * t, t) * .7 + nz(s, .8)[1] * .6) * min(1, t / .03) * math.exp(-t * 3.4), .55)
    add("alarm", .65, lambda t, s: 0 if .3 <= t < .32 else saw(196 if t < .3 else 147, t if t < .3 else t - .32) * .5 * math.exp(-(t if t < .3 else t - .32) * 7), .4)
    add("level", .6, lambda t, s: sum((1 if math.sin(TAU * f * (t - i * .07)) > 0 else -1) * .22 * math.exp(-(t - i * .07) * 12) for i, f in enumerate((392, 494, 587, 784)) if 0 <= t - i * .07 < .22) + rand(-1, 1) * .05 * math.exp(-t * 5), .5)
    add("select", .25, lambda t, s: math.sin(TAU * (523 if t < .1 else 784) * t) * .6 * math.exp(-t * 9), .45)
    add("over", 1.4, lambda t, s: sum(saw(f, t - i * .22) * .3 * math.exp(-(t - i * .22) * 5) for i, f in enumerate((311, 247, 196, 147)) if 0 <= t - i * .22 < .5) + nz(s, .9)[1] * .25 * math.exp(-t * 2.2), .5)
    add("medkit", .4, lambda t, s: math.sin(TAU * (660 if t < .12 else 990 if t < .24 else 1320) * t) * .55 * math.exp(-t * 7), .45)
    add("ric", .06, lambda t, s: (1 if math.sin(TAU * (1400 + 9000 * t) * t) > 0 else -1) * .4 * math.exp(-t * 60), .3)
    add("tick", .04, lambda t, s: (1 if math.sin(TAU * 1100 * t) > 0 else -1) * .3 * math.exp(-t * 90), .25)
    add("heart", .45, lambda t, s: math.sin(TAU * 56 * t) * math.exp(-t * 26) + (math.sin(TAU * 50 * (t - .18)) * .7 * math.exp(-(t - .18) * 26) if t > .18 else 0), .8)
    for k, (d, f, v) in R.items(): SND[k] = synth(d, f, v)
    for i in range(8):
        b = 620 + i * 30
        GEMS.append(synth(.09, lambda t, s, b=b: math.sin(TAU * (b + 260 * t) * t) * .5 * math.exp(-t * 30), .35))
    for b in (95, 110, 125):
        MOANS.append(synth(1.4, lambda t, s, b=b: (saw(b - b * .45 * t + 6 * math.sin(TAU * 5 * t), t) * .5 + nz(s, .9)[1] * .3) * min(1, t / .15) * math.exp(-t * 2.2), .16))
    wind = synth(4, lambda t, s: nz(s, .97)[1] * 3.2 * (.55 + .45 * math.sin(TAU * t / 4)) * min(1, t / .05, (4 - t) / .05), .5)
    drone = synth(4, lambda t, s: (math.sin(TAU * 55 * t) + math.sin(TAU * 55.75 * t)) * .3, .35)
    CH_W = pygame.mixer.Channel(0); CH_D = pygame.mixer.Channel(1)
    CH_W.set_volume(.5); CH_D.set_volume(.4); CH_W.play(wind, loops=-1); CH_D.play(drone, loops=-1)
GATE = {}
def gate(k, i):
    n = pygame.time.get_ticks()
    if k in GATE and n - GATE[k] < i * 1000: return False
    GATE[k] = n; return True

# ------------------------------------------------------------------ text & draw
FONTS = {}; TXT = {}
def font(s):
    if s not in FONTS: FONTS[s] = pygame.font.Font(None, s)
    return FONTS[s]
def tsurf(t, s, c, ol=True):
    k = (t, s, c, ol); v = TXT.get(k)
    if v is None:
        if len(TXT) > 1500: TXT.clear()
        f = font(s); b = f.render(t, True, c)
        if ol:
            sh = f.render(t, True, (5, 8, 4)); v = pygame.Surface((b.get_width() + 4, b.get_height() + 4), pygame.SRCALPHA)
            for d in ((0, 2), (2, 0), (2, 4), (4, 2), (2, 2)): v.blit(sh, d)
            v.blit(b, (2, 2))
        else: v = b
        TXT[k] = v
    return v
def txt(dst, t, s, c, pos, anchor="topleft", ol=True, a=255):
    sf = tsurf(t, s, c, ol); r = sf.get_rect(**{anchor: pos})
    if a < 255: sf = sf.copy(); sf.set_alpha(a)
    dst.blit(sf, r); return r
def wrap(t, s, w, maxlines=9):
    f = font(s); out = []; cur = ""
    for wd in t.split():
        x = (cur + " " + wd).strip()
        if f.size(x)[0] <= w: cur = x
        else:
            if cur: out.append(cur)
            cur = wd
    if cur: out.append(cur)
    if len(out) > maxlines:
        out = out[:maxlines]; out[-1] = out[-1][:-1] + "…"
    return out
def panel(dst, r, bg=SURF):
    pygame.draw.rect(dst, bg, r); pygame.draw.rect(dst, LINE2, r, 1)
    x, y, w, h = r
    pygame.draw.line(dst, TOXIC, (x, y + 8), (x, y), 2); pygame.draw.line(dst, TOXIC, (x, y), (x + 8, y), 2)
    pygame.draw.line(dst, TOXIC, (x + w - 9, y + h - 1), (x + w - 1, y + h - 1), 2)
    pygame.draw.line(dst, TOXIC, (x + w - 1, y + h - 9), (x + w - 1, y + h - 1), 2)
def hazard(dst, r):
    old = dst.get_clip(); dst.set_clip(r); x, y, w, h = r
    pygame.draw.rect(dst, (16, 20, 12), r)
    for sx in range(x - h, x + w + h, 20): pygame.draw.polygon(dst, AMBER, [(sx, y + h), (sx + h, y), (sx + h + 10, y), (sx + 10, y + h)])
    dst.set_clip(old)
def keycap(dst, x, y, l, w=30):
    r = pygame.Rect(x, y, w, 26)
    pygame.draw.rect(dst, (34, 45, 27), r, border_radius=5); pygame.draw.rect(dst, LINE2, r, 1, border_radius=5)
    pygame.draw.line(dst, (12, 16, 9), (r.x + 3, r.bottom - 2), (r.right - 3, r.bottom - 2), 2)
    txt(dst, l, 15, BONE, r.center, "center", False); return r
def bar(dst, r, f, c1, c2, seg=0):
    x, y, w, h = r; pygame.draw.rect(dst, (12, 17, 10), r); fw = int(w * clamp(f, 0, 1))
    if fw > 0: pygame.draw.rect(dst, mix(c1, c2, .5), (x, y, fw, h))
    if seg:
        for sx in range(x + seg, x + w, seg): pygame.draw.line(dst, (0, 0, 0), (sx, y), (sx, y + h - 1))
    pygame.draw.rect(dst, LINE2, r, 1)
def icon(dst, n, cx, cy, s, col):
    h = s / 2
    P = lambda pts: [(cx + p[0] * h, cy + p[1] * h) for p in pts]
    L = lambda a, b, w=2: pygame.draw.line(dst, col, (cx + a[0] * h, cy + a[1] * h), (cx + b[0] * h, cy + b[1] * h), max(1, w))
    C = lambda x, y, r, w=0: pygame.draw.circle(dst, col, (int(cx + x * h), int(cy + y * h)), max(1, int(r * h)), w)
    if n == "bullet":
        pygame.draw.polygon(dst, col, P([(-.3, -.9), (.3, -.9), (.3, -.1), (0, .3), (-.3, -.1)]))
        pygame.draw.rect(dst, col, pygame.Rect(cx - .3 * h, cy + .35 * h, .6 * h, .55 * h))
    elif n == "globe":
        C(0, 0, .85, 2); pygame.draw.ellipse(dst, col, pygame.Rect(cx - .4 * h, cy - .85 * h, .8 * h, 1.7 * h), 1); L((-.85, 0), (.85, 0), 1)
    elif n == "rate": pygame.draw.polygon(dst, col, P([(.15, -1), (-.6, .2), (-.05, .2), (-.15, 1), (.6, -.2), (.05, -.2)]))
    elif n == "multi": L((0, .9), (0, -.2)); L((0, -.2), (-.7, -.9)); L((0, -.2), (.7, -.9)); L((0, -.2), (0, -.95))
    elif n == "pierce": L((-.9, 0), (.5, 0)); L((.2, -.4), (.7, 0)); L((.2, .4), (.7, 0)); L((-.4, -.7), (-.4, .7), 1); L((0, -.7), (0, .7), 1)
    elif n in ("speed", "dash"): L((-.7, -.6), (0, 0)); L((0, 0), (-.7, .6)); L((.1, -.6), (.8, 0)); L((.8, 0), (.1, .6))
    elif n == "heart": C(-.32, -.25, .38); C(.32, -.25, .38); pygame.draw.polygon(dst, col, P([(-.68, -.05), (.68, -.05), (0, .85)]))
    elif n == "regen": C(0, 0, .85, 2); L((0, -.45), (0, .45)); L((-.45, 0), (.45, 0))
    elif n in ("vamp", "venom"):
        pygame.draw.polygon(dst, col, P([(0, -.95), (.55, .25), (.35, .75), (-.35, .75), (-.55, .25)])); C(0, .35, .42)
        if n == "venom": C(-.7, -.55, .16); C(.72, -.3, .12)
    elif n == "orb": C(0, 0, .55, 2); C(0, 0, .2); pygame.draw.ellipse(dst, col, pygame.Rect(cx - .95 * h, cy - .4 * h, 1.9 * h, .8 * h), 1)
    elif n == "plane":
        pygame.draw.polygon(dst, col, P([(-.9, 0), (.6, -.12), (.95, 0), (.6, .12)]))
        pygame.draw.polygon(dst, col, P([(-.1, -.08), (.3, -.7), (.5, -.66), (.15, -.05)]))
        pygame.draw.polygon(dst, col, P([(-.1, .08), (.3, .7), (.5, .66), (.15, .05)]))
    elif n == "cross": L((0, -.95), (0, .95), 3); L((-.55, -.35), (.55, -.35), 3); C(0, -.35, .72, 1)
    elif n == "santa": pygame.draw.polygon(dst, col, P([(-.7, .35), (.15, -.85), (.62, .2)])); L((-.8, .45), (.7, .45), 3); C(.66, -.2, .24)
    elif n == "fort":
        L((-.85, .7), (-.85, -.2), 2); L((.85, .7), (.85, -.2), 2); L((-.85, .7), (.85, .7), 2)
        for xx in (-.85, -.35, .35, .85): L((xx, -.2), (xx, -.55), 2)
        pygame.draw.arc(dst, col, pygame.Rect(cx - .35 * h, cy - .1 * h, .7 * h, .8 * h), math.pi, TAU, 2)
    elif n == "magnet":
        pygame.draw.arc(dst, col, pygame.Rect(cx - .6 * h, cy - .5 * h, 1.2 * h, 1.3 * h), math.pi, TAU, max(2, int(.28 * h)))
        L((-.6, -.5), (-.6, -.9), 3); L((.6, -.5), (.6, -.9), 3)
    elif n == "crit": C(0, 0, .6, 2); L((0, -1), (0, -.55)); L((0, .55), (0, 1)); L((-1, 0), (-.55, 0)); L((.55, 0), (1, 0)); C(0, 0, .14)
    elif n == "boom":
        pygame.draw.polygon(dst, col, P([(math.cos(i / 16 * TAU) * (.95 if i % 2 == 0 else .4), math.sin(i / 16 * TAU) * (.95 if i % 2 == 0 else .4)) for i in range(16)]))
    elif n == "frost":
        for i in range(3):
            a = i * math.pi / 3; L((-math.cos(a), -math.sin(a)), (math.cos(a), math.sin(a)))
        C(0, 0, .14)
    elif n == "knock": L((-.9, 0), (.1, 0)); L((-.2, -.4), (.3, 0)); L((-.2, .4), (.3, 0)); pygame.draw.arc(dst, col, pygame.Rect(cx + .1 * h, cy - .7 * h, .9 * h, 1.4 * h), -1.2, 1.2, 2)
    elif n == "rico": L((-.9, .7), (-.2, 0)); L((-.2, 0), (.2, .4)); L((.2, .4), (.8, -.6)); L((.4, -.6), (.8, -.6)); L((.8, -.6), (.8, -.2))
    elif n == "skull":
        C(0, -.15, .7); pygame.draw.rect(dst, col, pygame.Rect(cx - .35 * h, cy + .3 * h, .7 * h, .5 * h))
        pygame.draw.circle(dst, BG, (int(cx - .28 * h), int(cy - .2 * h)), max(1, int(.16 * h)))
        pygame.draw.circle(dst, BG, (int(cx + .28 * h), int(cy - .2 * h)), max(1, int(.16 * h)))
    elif n == "clock": C(0, 0, .85, 2); L((0, 0), (0, -.5)); L((0, 0), (.35, .2))
    elif n == "trophy": pygame.draw.rect(dst, col, pygame.Rect(cx - .5 * h, cy - .85 * h, h, .8 * h), 2); L((0, -.05), (0, .5)); L((-.4, .85), (.4, .85), 3)
    elif n == "med": pygame.draw.rect(dst, col, pygame.Rect(cx - .8 * h, cy - .5 * h, 1.6 * h, 1.2 * h), 2, border_radius=2); L((0, -.25), (0, .45), 3); L((-.35, .1), (.35, .1), 3)
    elif n == "sound": pygame.draw.polygon(dst, col, P([(-.8, -.25), (-.35, -.25), (.15, -.7), (.15, .7), (-.35, .25), (-.8, .25)])); pygame.draw.arc(dst, col, pygame.Rect(cx - .1 * h, cy - .55 * h, 1.1 * h, 1.1 * h), -.9, .9, 2)
    elif n == "mute": pygame.draw.polygon(dst, col, P([(-.8, -.25), (-.35, -.25), (.15, -.7), (.15, .7), (-.35, .25), (-.8, .25)])); L((.35, -.35), (.9, .35)); L((.9, -.35), (.35, .35))
    elif n == "pause": L((-.3, -.7), (-.3, .7), 4); L((.3, -.7), (.3, .7), 4)
    elif n == "hammer": L((-.6, .8), (.3, -.2), 3); pygame.draw.rect(dst, col, pygame.Rect(cx + .1 * h, cy - .75 * h, .8 * h, .5 * h))
    elif n == "flask": pygame.draw.polygon(dst, col, P([(-.25, -.9), (.25, -.9), (.25, -.2), (.6, .7), (-.6, .7), (-.25, -.2)]), 2); L((-.35, .35), (.35, .35))
    elif n == "crosshair": C(0, 0, .7, 2); L((0, -1), (0, -.6)); L((0, .6), (0, 1)); L((-1, 0), (-.6, 0)); L((.6, 0), (1, 0))

# ------------------------------------------------------------------ data
CLASSES = [
 dict(id="assault", icon="bullet", col=TOXIC, hp=100, speed=240, damage=12, rate=3.2, r=14, weapon="rifle", bullets=1, keep=250, acd=.38, ab_cd=10,
      name=("ШТУРМОВИК", "ASSAULT", "ШТУРМОВИК"), tile=("ШТУРМ", "ASLT", "ШТУРМ"),
      wd=("Штурмовая винтовка, точный одиночный огонь", "Assault rifle, precise single fire", "Штурмова гвинтівка, точний одиночний вогонь"),
      ab=("АДРЕНАЛИН", "ADRENALINE", "АДРЕНАЛІН"), ad=("Скорость и темп огня ×1.8 на 3.5с", "Speed and fire rate ×1.8 for 3.5s", "Швидкість і темп вогню ×1.8 на 3.5с")),
 dict(id="tank", icon="hammer", col=AMBER, hp=170, speed=185, damage=34, rate=1.6, r=17, weapon="hammer", bullets=1, keep=215, acd=1.1, ab_cd=9,
      name=("ТАНК", "TANK", "ТАНК"), tile=("ТАНК", "TANK", "ТАНК"),
      wd=("Молот: дуговой удар с сильным отбрасыванием", "Hammer: arc strike with heavy knockback", "Молот: дуговий удар із сильним відкиданням"),
      ab=("УДАР ЗЕМЛИ", "GROUND SLAM", "УДАР ЗЕМЛІ"), ad=("Оглушает всех зомби вокруг на 2.6с", "Stuns every zombie around for 2.6s", "Оглушує всіх зомбі навколо на 2.6с")),
 dict(id="hunter", icon="crosshair", col=BLOOD, hp=90, speed=260, damage=9, rate=1.5, r=13, weapon="shotgun", bullets=1, keep=195, acd=1.0, ab_cd=7,
      name=("ОХОТНИК", "HUNTER", "МИСЛИВЕЦЬ"), tile=("ОХОТН", "HUNT", "МИСЛ"),
      wd=("Дробовик: 6 дробин веером, короткая дистанция", "Shotgun: 6 pellets in a fan, short range", "Рушниця: 6 дробин віялом, коротка дистанція"),
      ab=("КРУГОВОЙ ЗАЛП", "CIRCLE VOLLEY", "КРУГОВИЙ ЗАЛП"), ad=("Веер дроби во все стороны на 360°", "A 360° fan of shot", "Віяло дробу в усі боки на 360°")),
 dict(id="medic", icon="flask", col=CYAN, hp=95, speed=235, damage=8, rate=4.2, r=14, weapon="dart", bullets=1, keep=265, acd=.32, ab_cd=10,
      name=("ЛЕКАРЬ", "MEDIC", "ЛІКАР"), tile=("ЛЕКАРЬ", "MED", "ЛІКАР"),
      wd=("Дротики: быстрые попадания и слабый яд", "Darts: fast hits and mild poison", "Дротики: швидкі влучання й слабка отрута"),
      ab=("БИОПОЛЕ", "BIOFIELD", "БІОПОЛЕ"), ad=("Лечит 35 ОЗ и травит зомби вокруг", "Heals 35 HP and poisons zombies around", "Лікує 35 ОЗ і труїть зомбі навколо")),
 dict(id="glacier", icon="frost", col=ICE, hp=105, speed=225, damage=10, rate=2.6, r=14, weapon="cryo", bullets=1, keep=255, acd=.5, ab_cd=22,
      name=("ЛЕДНИК", "GLACIER", "ЛЬОДОВИК"), tile=("ЛЕДНИК", "ICE", "ЛЕД"),
      wd=("Крио-осколки: обморожение, 4 стака — заморозка", "Cryo shards: chill, 4 stacks freeze", "Кріо-уламки: обмороження, 4 стеки — заморозка"),
      ab=("АБСОЛЮТНЫЙ НОЛЬ", "ABSOLUTE ZERO", "АБСОЛЮТНИЙ НУЛЬ"), ad=("Все видимые на 10с, урон ×2/сек (1→512)", "All in view for 10s, damage ×2/sec (1→512)", "Усі видимі на 10с, шкода ×2/сек (1→512)")),
 dict(id="venom", icon="venom", col=VENOM, hp=95, speed=235, damage=7, rate=3.0, r=14, weapon="venom", bullets=2, keep=250, acd=.55, ab_cd=14,
      name=("ЯДОВИК", "VENOM", "ОТРУЙНИК"), tile=("ЯДОВ", "VENOM", "ОТРУ"),
      wd=("Два ядовитых патрона; яд прыгает по цепочке", "Two toxic rounds; poison chains between foes", "Два отруйні набої; отрута стрибає по ланцюгу"),
      ab=("ПАНДЕМИЯ", "PANDEMIC", "ПАНДЕМІЯ"), ad=("Облако яда у прицела, цепь заражения ×1.6", "Poison cloud at cursor, contagion ×1.6", "Хмара отрути біля прицілу, ланцюг ×1.6")),
 dict(id="mage", icon="orb", col=MAGE, hp=85, speed=230, damage=14, rate=1.1, r=14, weapon="orb", bullets=1, keep=275, acd=1.4, ab_cd=18,
      name=("МАГ", "MAGE", "МАГ"), tile=("МАГ", "MAGE", "МАГ"),
      wd=("Шар растёт в полёте: размер и урон до ×3.8", "Orb grows in flight: size and damage up to ×3.8", "Куля росте в польоті: розмір і шкода до ×3.8"),
      ab=("ПОДЧИНЕНИЕ", "DOMINATION", "ПІДКОРЕННЯ"), ad=("До 5 зомби (даже Колосс) — ваши союзники", "Up to 5 zombies (even Colossus) become allies", "До 5 зомбі (навіть Колос) — ваші союзники")),
 dict(id="airborne", icon="plane", col=AMBER, hp=110, speed=235, damage=12, rate=.55, r=14, weapon="airstrike", bullets=1, keep=300, acd=2.2, ab_cd=25,
      name=("ДЕСАНТНИК", "AIRBORNE", "ДЕСАНТНИК"), tile=("ДЕСАН", "AIR", "ДЕСАНТ"),
      wd=("Взлёт на самолёте, 3 бомбы по 100, перелёт к точке", "Take off, drop 3 bombs of 100, fly to the point", "Зліт на літаку, 3 бомби по 100, переліт до точки"),
      ab=("ВОДОРОДНЫЙ УДАР", "HYDROGEN STRIKE", "ВОДНЕВИЙ УДАР"), ad=("Следующий залп: самолёт без вас сбрасывает бомбу (500)", "Next shot: a pilotless plane drops an H-bomb (500)", "Наступний залп: літак без вас скидає бомбу (500)")),
 dict(id="priest", icon="cross", col=HOLY, hp=100, speed=235, damage=9, rate=5.0, r=14, weapon="light", bullets=1, keep=235, acd=.9, ab_cd=20,
      name=("СВЯЩЕННИК", "PRIEST", "СВЯЩЕНИК"), tile=("СВЯЩЕН", "PRIEST", "СВЯЩ"),
      wd=("ЛКМ: конус света жжёт, толкает и лечит союзников", "LMB: light cone burns, pushes and heals allies", "ЛКМ: конус світла палить, штовхає й лікує союзників"),
      ab=("ВОСКРЕШЕНИЕ", "RESURRECTION", "ВОСКРЕСІННЯ"), ad=("Зомби → человек выбранного класса со своей способностью", "Zombie → human of a chosen class with its own ability", "Зомбі → людина обраного класу зі своєю здібністю")),
 dict(id="santa", icon="santa", col=XMAS, hp=115, speed=225, damage=8, rate=4.5, r=15, weapon="santa", bullets=1, keep=245, acd=.8, ab_cd=28,
      name=("САНТА КЛАУС", "SANTA CLAUS", "САНТА КЛАУС"), tile=("САНТА", "SANTA", "САНТА"),
      wd=("ЛКМ: морозный конус → зомби становятся снеговиками", "LMB: frost cone → zombies become snowmen", "ЛКМ: морозний конус → зомбі стають сніговиками"),
      ab=("КРЕПОСТЬ", "FORTRESS", "ФОРТЕЦЯ"), ad=("Ледяной форт: союзники входят, враги — никогда", "Ice fort: allies enter freely, enemies never", "Крижаний форт: союзники входять, вороги — ніколи")),
]
ZTYPES = {
 "walker": dict(hp=26, spd=(55, 72), r=15, dmg=10, xp=1, score=10, letter=("Х", "W", "Х"),
   name=("Ходок", "Walker", "Ходок"), desc=("Медленный, но идёт толпой. Основа орды.", "Slow but comes in crowds.", "Повільний, але йде натовпом."),
   cause=("Растерзан ходками. Медленно. Неотвратимо.", "Torn apart by walkers.", "Розтерзаний ходаками.")),
 "runner": dict(hp=14, spd=(118, 142), r=12, dmg=8, xp=1, score=15, letter=("Б", "R", "Б"),
   name=("Бегун", "Runner", "Бігун"), desc=("Хилый и стремительный. Срезает углы.", "Frail and fast. Cuts corners.", "Кволий і стрімкий."),
   cause=("Бегун оказался быстрее вас.", "A runner was faster.", "Бігун виявився швидшим.")),
 "brute": dict(hp=130, spd=(34, 42), r=26, dmg=22, xp=5, score=40, letter=("Г", "B", "Г"),
   name=("Громила", "Brute", "Громило"), desc=("Бронированный танк. Почти не отбрасывается.", "Armoured tank. Barely knockable.", "Броньований танк."),
   cause=("Громила не оставил шансов.", "A brute left no chance.", "Громило не лишив шансів.")),
 "spitter": dict(hp=30, spd=(52, 64), r=15, dmg=12, xp=3, score=25, letter=("П", "S", "П"),
   name=("Плевун", "Spitter", "Плювач"), desc=("Держит дистанцию и плюётся кислотой.", "Keeps distance, spits acid.", "Тримає дистанцію й плюється кислотою."),
   cause=("Кислота прожгла последнюю защиту.", "Acid ate your last defence.", "Кислота пропалила захист.")),
 "boss": dict(hp=900, spd=(40, 44), r=44, dmg=30, xp=0, score=500, letter=("К", "C", "К"),
   name=("Колосс", "Colossus", "Колос"), desc=("Каждая 5-я волна. Разгоняется и таранит.", "Every 5th wave. Charges and rams.", "Кожна 5-та хвиля. Таранить."),
   cause=("Колосс завершил охоту.", "The Colossus finished the hunt.", "Колос завершив полювання.")),
}
DIFFS = [dict(spawn=.75, hp=.85, dmg=.7, score=.8, name=("ЛЁГКИЙ", "EASY", "ЛЕГКИЙ"), desc=("редкая орда · разминка", "sparse horde · warm-up", "рідка орда · розминка")),
         dict(spawn=1, hp=1, dmg=1, score=1, name=("НОРМАЛЬНЫЙ", "NORMAL", "НОРМАЛЬНИЙ"), desc=("честный бой за сектор", "a fair fight", "чесний бій за сектор")),
         dict(spawn=1.35, hp=1.25, dmg=1.35, score=1.5, name=("КОШМАР", "NIGHTMARE", "ЖАХ"), desc=("толпы · ×1.5 очков", "crowds · ×1.5 score", "натовпи · ×1.5 очок"))]
FLAVOR = [("они чуют кровь", "they smell blood", "вони чують кров"), ("периметр дрогнул", "the perimeter buckled", "периметр здригнувся"),
          ("тишина обманчива", "the silence lies", "тиша оманлива"), ("орда растёт", "the horde grows", "орда зростає"),
          ("сектор стонет", "the sector groans", "сектор стогне"), ("они были людьми", "they were human once", "вони були людьми"),
          ("держите строй", "hold the line", "тримайте стрій")]
fmt = lambda n: str(round(n)) if n >= 100 else str(round(n, 1))
UPGRADES = [
 dict(id="damage", icon="bullet", rar=0, max=8, name=("Разрывные патроны", "Hollow Rounds", "Розривні набої"),
      desc=("Урон всего оружия класса +22%.", "All weapon damage +22%.", "Шкода всієї зброї +22%."),
      det=lambda s, p: f"{fmt(s['damage'])} → {fmt(s['damage']*1.22)} " + tr("u_dmg"), ap=lambda s, p: s.update(damage=s["damage"] * 1.22)),
 dict(id="rate", icon="rate", rar=0, max=8, name=("Спусковой крючок", "Hair Trigger", "Спусковий гачок"),
      desc=("Темп атаки / частота импульсов +18%.", "Attack rate / pulse frequency +18%.", "Темп атаки / частота імпульсів +18%."),
      det=lambda s, p: f"{fmt(s['rate'])} → {fmt(min(12,s['rate']*1.18))} " + tr("u_rate"), ap=lambda s, p: s.update(rate=min(12, s["rate"] * 1.18))),
 dict(id="speed", icon="speed", rar=0, max=5, name=("Адреналин", "Adrenaline", "Адреналін"),
      desc=("Скорость бега +12%.", "Run speed +12%.", "Швидкість бігу +12%."),
      det=lambda s, p: f"{fmt(s['speed'])} → {fmt(s['speed']*1.12)}", ap=lambda s, p: s.update(speed=s["speed"] * 1.12)),
 dict(id="magnet", icon="magnet", rar=0, max=4, name=("Магнитный пояс", "Magnet Belt", "Магнітний пояс"),
      desc=("Радиус сбора опыта +45%.", "XP pickup radius +45%.", "Радіус збору досвіду +45%."),
      det=lambda s, p: f"{fmt(s['magnet'])} → {fmt(s['magnet']*1.45)}", ap=lambda s, p: s.update(magnet=s["magnet"] * 1.45)),
 dict(id="knock", icon="knock", rar=0, max=4, name=("Кинетический удар", "Kinetic Impact", "Кінетичний удар"),
      desc=("Отбрасывание +35%.", "Knockback +35%.", "Відкидання +35%."),
      det=lambda s, p: f"{fmt(s['knock'])} → {fmt(s['knock']*1.35)}", ap=lambda s, p: s.update(knock=s["knock"] * 1.35)),
 dict(id="maxhp", icon="heart", rar=0, max=6, name=("Бронежилет", "Body Armour", "Бронежилет"),
      desc=("+25 макс. ОЗ и лечение на 25.", "+25 max HP and heal 25.", "+25 макс. ОЗ і лікування 25."),
      det=lambda s, p: f"{p.maxhp} → {p.maxhp+25} " + tr("u_max"),
      ap=lambda s, p: (setattr(p, "maxhp", p.maxhp + 25), setattr(p, "hp", min(p.maxhp + 25, p.hp + 25)))),
 dict(id="crit", icon="crit", rar=1, max=5, name=("Мёртвая хватка", "Dead Grip", "Мертва хватка"),
      desc=("+12% шанс крита (×2.2).", "+12% crit chance (×2.2).", "+12% шанс криту (×2.2)."),
      det=lambda s, p: f"{round(s['crit']*100)}% → {round(min(.65,s['crit']+.12)*100)}%", ap=lambda s, p: s.update(crit=min(.65, s["crit"] + .12))),
 dict(id="pierce", icon="pierce", rar=1, max=4, name=("Бронебойные", "Armour Piercing", "Бронебійні"),
      desc=("Снаряды пробивают +1 зомби.", "Projectiles pierce +1 zombie.", "Снаряди пробивають +1 зомбі."),
      det=lambda s, p: f"{s['pierce']} → {s['pierce']+1}", ap=lambda s, p: s.update(pierce=s["pierce"] + 1)),
 dict(id="regen", icon="regen", rar=1, max=4, name=("Полевой хирург", "Field Surgeon", "Польовий хірург"),
      desc=("Регенерация +0.8 ОЗ/с.", "Regeneration +0.8 HP/s.", "Регенерація +0.8 ОЗ/с."),
      det=lambda s, p: f"{fmt(s['regen'])} → {fmt(s['regen']+.8)} " + tr("u_reg"), ap=lambda s, p: s.update(regen=s["regen"] + .8)),
 dict(id="frost", icon="frost", rar=1, max=3, name=("Криопатроны", "Cryo Rounds", "Кріонабої"),
      desc=("Попадания замедляют зомби.", "Hits slow zombies down.", "Влучання сповільнюють зомбі."),
      det=lambda s, p: tr("u_slow", 45 + 8 * s["frost"]), ap=lambda s, p: s.update(frost=s["frost"] + 1)),
 dict(id="dash", icon="dash", rar=1, max=2, name=("Штурмовой рывок", "Assault Dash", "Штурмовий ривок"),
      desc=("Перезарядка рывка −22%.", "Dash cooldown −22%.", "Перезарядка ривка −22%."),
      det=lambda s, p: f"{fmt(s['dash_cd_max'])} → {fmt(max(.9,s['dash_cd_max']*.78))} " + tr("u_sec"), ap=lambda s, p: s.update(dash_cd_max=max(.9, s["dash_cd_max"] * .78))),
 dict(id="multi", icon="multi", rar=2, max=3, name=("Дополнительный ствол", "Extra Barrel", "Додатковий ствол"),
      desc=("+1 снаряд / +2 дроби / шире конус.", "+1 projectile / +2 pellets / wider cone.", "+1 снаряд / +2 дробини / ширший конус."),
      det=lambda s, p: f"{s['bullets']} → {s['bullets']+1}", ap=lambda s, p: s.update(bullets=s["bullets"] + 1)),
 dict(id="explosive", icon="boom", rar=2, max=3, name=("Осколочные", "Fragmentation", "Осколкові"),
      desc=("Попадания детонируют по площади.", "Hits detonate in an area.", "Влучання детонують по площі."),
      det=lambda s, p: tr("u_blast", 55 + 15 * (s["explosive"] + 1)), ap=lambda s, p: s.update(explosive=s["explosive"] + 1)),
 dict(id="vamp", icon="vamp", rar=2, max=3, name=("Вампиризм", "Vampirism", "Вампіризм"),
      desc=("+1 ОЗ за каждое убийство.", "+1 HP per kill.", "+1 ОЗ за кожне вбивство."),
      det=lambda s, p: f"{s['lifesteal']} → {s['lifesteal']+1} " + tr("u_life"), ap=lambda s, p: s.update(lifesteal=s["lifesteal"] + 1)),
 dict(id="rico", icon="rico", rar=2, max=2, name=("Рикошет", "Ricochet", "Рикошет"),
      desc=("Снаряд перескакивает на ближайшего зомби.", "Projectiles bounce to the nearest zombie.", "Снаряд перескакує на найближчого зомбі."),
      det=lambda s, p: f"{s['ricochet']} → {s['ricochet']+1} " + tr("u_ric"), ap=lambda s, p: s.update(ricochet=s["ricochet"] + 1)),
]
FALLBACK = [dict(id="fb_heal", special=True, icon="med", rar=0, name=("Аптечка", "Med Kit", "Аптечка"),
                 desc=("Восстанавливает 40 ОЗ.", "Restores 40 HP.", "Відновлює 40 ОЗ."), det=lambda s, p: "+40 HP",
                 ap=lambda s, p: setattr(p, "hp", min(p.maxhp, p.hp + 40))),
            dict(id="fb_score", special=True, icon="trophy", rar=0, name=("Заначка", "Stash", "Схованка"),
                 desc=("Тайник с ценностями.", "A cache of valuables.", "Сховок із цінностями."), det=lambda s, p: "+400",
                 ap=lambda s, p: None)]

# ------------------------------------------------------------------ sprites
ANG, FR = 36, 3
ZSPR = {}; TINT = {}; PSPR = {}; GHOST = {}; LIGHT = {}; SMOKE = {}; PORT = {}; CPORT = {}; CARD = {}; ICE_SHELL = {}
CLOUD = None
def light(rad, st):
    k = (rad, round(st, 2)); s = LIGHT.get(k)
    if s is None:
        s = pygame.Surface((rad * 2, rad * 2), pygame.SRCALPHA)
        for i in range(48, 0, -1):
            t = i / 48; pygame.draw.circle(s, (255, 255, 255, int(255 * st * (1 - t) ** 1.5)), (rad, rad), max(1, int(rad * t)))
        LIGHT[k] = s
    return s
def iceshell(r):
    k = int(r); s = ICE_SHELL.get(k)
    if s is None:
        w = int(r * 2.7) + 8; h = int(r * 2.9) + 8; s = pygame.Surface((w, h), pygame.SRCALPHA); cx, cy = w / 2, h / 2
        pts = [(cx + math.cos(i * TAU / 6 + .35) * r * (1.18 if i % 2 else 1.32),
                cy + math.sin(i * TAU / 6 + .35) * r * (1.18 if i % 2 else 1.32) * 1.05) for i in range(6)]
        pygame.draw.polygon(s, (150, 225, 255, 85), pts); pygame.draw.polygon(s, (220, 248, 255, 180), pts, 2)
        pygame.draw.line(s, (255, 255, 255, 130), (cx - r * .55, cy - r * .75), (cx - r * .1, cy + r * .25), 2)
        ICE_SHELL[k] = s
    return s
def tinted(spr, col):
    k = (id(spr), col); v = TINT.get(k)
    if v is None:
        if len(TINT) > 2000: TINT.clear()
        v = spr.copy(); v.fill(col, special_flags=pygame.BLEND_RGB_MULT); TINT[k] = v
    return v
def white(spr):
    k = (id(spr), "w"); v = TINT.get(k)
    if v is None:
        v = spr.copy(); v.fill((255, 255, 255), special_flags=pygame.BLEND_RGB_ADD); TINT[k] = v
    return v
def zframe(type_, r, fr):
    size = int(r * (4.6 if type_ == "runner" else 3.4)) + 6
    s = pygame.Surface((size, size), pygame.SRCALPHA); cx = cy = size // 2
    reach = math.sin(fr / FR * TAU) * r * .18
    C = lambda x, y, rad, c: pygame.draw.circle(s, c, (int(cx + x), int(cy + y)), max(1, int(rad)))
    E = lambda x, y, rx, ry, c: pygame.draw.ellipse(s, c, pygame.Rect(int(cx + x - rx), int(cy + y - ry), int(rx * 2), int(ry * 2)))
    L = lambda x1, y1, x2, y2, c, w: pygame.draw.line(s, c, (cx + x1, cy + y1), (cx + x2, cy + y2), max(1, int(w)))
    if type_ in ("walker", "runner"):
        lean = type_ == "runner"
        arm = (125, 154, 78) if lean else (76, 102, 58); body = (143, 174, 90) if lean else (90, 122, 68)
        dark = (109, 138, 62) if lean else (63, 90, 48); head = (163, 192, 110) if lean else (113, 144, 79)
        if lean:
            L(-r * .2, -r * .5, -r * 1.1, -r * .7, arm, 4); L(-r * .2, r * .5, -r * 1.1, r * .7, arm, 4)
        else:
            L(r * .1, -r * .55, r * 1.05 + reach, -r * .45, arm, 5); L(r * .1, r * .55, r * 1.05 - reach, r * .45, arm, 5)
            C(r * 1.05 + reach, -r * .45, 3.4, (143, 174, 90)); C(r * 1.05 - reach, r * .45, 3.4, (143, 174, 90))
        E(0, 0, r * (1.1 if lean else .95), r * (.62 if lean else .8), body); E(-r * .25, 0, r * .5, r * .45, dark)
        C(r * .15, r * .2, r * .2, (109, 15, 20)); C(r * .55, 0, r * .52, head)
        C(r * .72, -r * .2, 3.6, (255, 46, 63, 80)); C(r * .72, r * .2, 3.6, (255, 46, 63, 80))
        C(r * .72, -r * .2, 1.8, BLOOD); C(r * .72, r * .2, 1.8, BLOOD)
    elif type_ in ("brute", "boss"):
        body = (76, 107, 60) if type_ == "boss" else (70, 96, 58)
        L(r * .15, -r * .6, r * .85 + reach, -r * .75, (60, 85, 48), r * .34)
        L(r * .15, r * .6, r * .85 - reach, r * .75, (60, 85, 48), r * .34)
        C(r * .85 + reach, -r * .75, r * .3, (51, 72, 42)); C(r * .85 - reach, r * .75, r * .3, (51, 72, 42))
        E(0, 0, r, r * .85, body)
        for px, pw in ((-r * .7, r * .5), (-r * .1, r * .45)):
            pygame.draw.rect(s, (44, 61, 36), pygame.Rect(int(cx + px), int(cy - r * .6), int(pw), int(r * 1.2)), border_radius=int(r * .15))
        for sy in (-1, 1):
            pygame.draw.polygon(s, (216, 210, 188), [(cx - r * .15, cy + sy * r * .75), (cx + r * .1, cy + sy * r * 1.05), (cx + r * .3, cy + sy * r * .7)])
        if type_ == "boss":
            for k in range(-2, 3):
                pygame.draw.polygon(s, BONE, [(cx + r * .45, cy + k * r * .22), (cx + r * .85, cy + k * r * .22 - r * .08), (cx + r * .62, cy + k * r * .22 + r * .1)])
        C(r * .62, 0, r * .34, (93, 122, 69)); C(r * .75, -r * .12, 2.4, BLOOD); C(r * .75, r * .12, 2.4, BLOOD)
    else:
        L(r * .1, -r * .5, r * .9, -r * .5, (92, 74, 128), 4); L(r * .1, r * .5, r * .9, r * .5, (92, 74, 128), 4)
        E(0, 0, r * .95, r * .8, (110, 90, 148))
        C(-r * .3, 0, r * .75, (180, 75, 255, 90 + int(60 * (.5 + .5 * math.sin(fr / FR * TAU)))))
        C(-r * .3, 0, r * .55, (132, 101, 176)); C(r * .55, 0, r * .45, (149, 120, 159))
        C(r * .7, -r * .15, 1.7, TOXIC); C(r * .7, r * .15, 1.7, TOXIC)
    return s
def pframe(cid):
    s = pygame.Surface((92, 64), pygame.SRCALPHA); cx, cy = 46, 32
    C = lambda x, y, r, c: pygame.draw.circle(s, c, (cx + x, cy + y), r)
    R = lambda x, y, w, h, c, br=2: pygame.draw.rect(s, c, pygame.Rect(cx + x, cy + y, w, h), border_radius=br)
    L = lambda x1, y1, x2, y2, c, w: pygame.draw.line(s, c, (cx + x1, cy + y1), (cx + x2, cy + y2), w)
    base = {"tank": ((74, 80, 66), (52, 56, 48), AMBER), "hunter": ((96, 72, 44), (58, 44, 30), AMBER),
            "medic": ((214, 220, 212), (180, 186, 178), BLOOD), "glacier": ((196, 222, 236), (46, 66, 86), ICE_L),
            "venom": ((72, 96, 48), (46, 64, 32), VENOM), "mage": ((84, 54, 124), (58, 36, 86), MAGE),
            "airborne": ((150, 130, 95), (120, 105, 75), AMBER), "priest": ((236, 232, 218), (214, 210, 196), HOLY),
            "santa": ((196, 52, 48), (150, 40, 38), SNOW)}.get(cid, ((85, 102, 63), (58, 66, 48), CYAN))
    body, pack, acc = base
    R(-16, -9, 9, 18, pack, 3); R(-10, -12, 21, 24, body, 7)
    C(-2, -12, 5, pack); C(-2, 12, 5, pack)
    L(2, -7, 14, -3, body, 5); L(2, 7, 14, 3, body, 5)
    C(15, -3, 3, (216, 200, 170)); C(16, 3, 3, (216, 200, 170))
    if cid == "hunter":
        R(11, -4, 15, 3, (30, 28, 24), 1); R(11, 1, 15, 3, (30, 28, 24), 1)
    elif cid == "venom":
        R(11, -5, 13, 4, (34, 42, 28), 1); R(11, 1, 13, 4, (34, 42, 28), 1); R(23, -4, 7, 8, VENOM, 1)
    elif cid in ("priest", "santa", "mage"):
        pygame.draw.line(s, (110, 90, 56), (cx + 13, cy + 9), (cx + 27, cy - 9), 4); C(28, -10, 5, acc)
    else:
        R(11, -3, 13, 6, (35, 38, 31), 2); R(23, -2, 9, 4, (21, 23, 15), 1)
    C(3, 0, 8, (214, 200, 176)); C(5, 0, 7, mix(body, (30, 34, 30), .55))
    C(7, -3, 2, acc); C(7, 3, 2, acc)
    if cid == "santa":
        pygame.draw.polygon(s, (206, 54, 50), [(cx - 4, cy - 11), (cx + 6, cy - 6), (cx - 4, cy - 4)]); C(-4, -11, 3, (248, 248, 244))
    if cid == "priest": R(-3, -12, 4, 24, HOLY, 1)
    return s
def build_sprites():
    global CLOUD
    for t, T in ZTYPES.items():
        r = T["r"]; ZSPR[t] = {False: [], True: []}
        for fr in range(FR):
            b = zframe(t, r, fr)
            big = pygame.transform.smoothscale(b, (int(b.get_width() * 1.22), int(b.get_height() * 1.22)))
            for el, src in ((False, b), (True, big)):
                ZSPR[t][el].append([pygame.transform.rotate(src, -a * 10) for a in range(ANG)])
        p = ZSPR[t][False][0][33]; sc = 52 / max(p.get_size())
        PORT[t] = pygame.transform.smoothscale(p, (max(1, int(p.get_width() * sc)), max(1, int(p.get_height() * sc))))
    for c in CLASSES:
        b = pframe(c["id"]); g = b.copy(); g.fill((120, 235, 255), special_flags=pygame.BLEND_RGB_MULT)
        PSPR[c["id"]] = [pygame.transform.rotate(b, -a * 10) for a in range(ANG)]
        GHOST[c["id"]] = [pygame.transform.rotate(g, -a * 10) for a in range(ANG)]
        p = PSPR[c["id"]][33]; sc = 38 / max(p.get_size())
        CPORT[c["id"]] = pygame.transform.smoothscale(p, (max(1, int(p.get_width() * sc)), max(1, int(p.get_height() * sc))))
    for sz in (8, 12, 16, 22, 28):
        s = pygame.Surface((sz * 2, sz * 2), pygame.SRCALPHA)
        pygame.draw.circle(s, (120, 130, 105, 70), (sz, sz), sz); pygame.draw.circle(s, (120, 130, 105, 60), (sz, sz), int(sz * .6))
        SMOKE[sz] = s
    for rar in range(3):
        g = pygame.Surface((238, 300), pygame.SRCALPHA); top = mix(SURF2, RAR_COL[rar], .1)
        for y in range(300): pygame.draw.line(g, mix(top, (17, 24, 14), y / 300), (0, y), (238, y))
        CARD[rar] = g
    for rad, st in ((260, .95), (260, .85), (520, .8), (520, .5), (180, 1.), (180, .6), (180, .3), (30, .5), (40, .6), (34, .55),
                    (120, .5), (110, .9), (130, .8), (150, .65), (165, .5), (180, .4), (190, .3), (200, .2), (420, .55), (420, .3),
                    (90, .5), (200, .45), (150, .4), (140, .9), (170, .8), (210, .6), (240, .45), (270, .3), (300, .2)): light(rad, st)
    for r in (12, 15, 26, 44, 18, 32, 54): iceshell(r)
    CLOUD = pygame.Surface((380, 380), pygame.SRCALPHA)
    for i in range(40, 0, -1):
        t = i / 40; pygame.draw.circle(CLOUD, (120, 220, 60, int(70 * (1 - t) ** 1.2)), (190, 190), max(1, int(190 * t)))

# ------------------------------------------------------------------ world art
def build_ground():
    R = random.Random(1337); g = pygame.Surface((WORLD_W, WORLD_H)).convert(); g.fill((20, 26, 16))
    for _ in range(46):
        x, y, r = R.uniform(0, WORLD_W), R.uniform(0, WORLD_H), R.uniform(80, 340)
        col = (20, 28, 14) if R.random() < .5 else (10, 14, 8)
        for i in range(10, 0, -1): pygame.draw.circle(g, mix((20, 26, 16), col, (1 - i / 10) * .6), (int(x), int(y)), int(r * i / 10))
    ry, rh = int(WORLD_H * .54), 210
    pygame.draw.rect(g, (16, 20, 8), (0, ry, WORLD_W, rh))
    pygame.draw.line(g, (52, 54, 44), (0, ry + 8), (WORLD_W, ry + 8), 4)
    pygame.draw.line(g, (52, 54, 44), (0, ry + rh - 8), (WORLD_W, ry + rh - 8), 4)
    for x in range(0, WORLD_W, 84): pygame.draw.line(g, (90, 70, 26), (x, ry + rh // 2), (x + 46, ry + rh // 2), 6)
    for _ in range(30):
        x, y = R.uniform(0, WORLD_W), R.uniform(0, WORLD_H); pts = [(x, y)]
        for _ in range(R.randint(3, 6)): x += R.uniform(-60, 60); y += R.uniform(-60, 60); pts.append((x, y))
        pygame.draw.lines(g, (8, 11, 6), False, pts, 2)
    for _ in range(34): pygame.draw.ellipse(g, (12, 16, 9), (R.uniform(0, WORLD_W), R.uniform(0, WORLD_H), R.uniform(40, 140), R.uniform(28, 92)))
    for _ in range(14):
        x, y = R.uniform(0, WORLD_W), R.uniform(0, WORLD_H)
        pygame.draw.ellipse(g, (58, 13, 17), (x, y, R.uniform(28, 68), R.uniform(20, 44)))
    for _ in range(110):
        x, y = R.uniform(0, WORLD_W), R.uniform(0, WORLD_H); col = (R.randint(60, 100), R.randint(100, 150), 40)
        for j in range(3): pygame.draw.line(g, col, (x + j * 3, y), (x + j * 3 + R.uniform(-3, 3), y - R.uniform(5, 12)), 1)
    t1 = pygame.transform.rotate(font(120).render("SECTOR 7", True, (34, 38, 28)), 3)
    g.blit(t1, (WORLD_W * .28 - t1.get_width() // 2, WORLD_H * .3))
    t2 = pygame.transform.rotate(font(64).render("QUARANTINE", True, (52, 22, 22)), -3)
    g.blit(t2, (WORLD_W * .72 - t2.get_width() // 2, WORLD_H * .78))
    for i in range(16):
        x, y = R.uniform(120, WORLD_W - 120), R.uniform(120, WORLD_H - 120)
        if math.hypot(x - WORLD_W / 2, y - WORLD_H / 2) < 300: continue
        pygame.draw.ellipse(g, (8, 10, 6), (x - 26, y - 14, 60, 40))
        t = i % 4
        if t == 0:
            pygame.draw.rect(g, (58, 50, 34), (x - 22, y - 22, 44, 44), border_radius=4)
            pygame.draw.rect(g, (36, 31, 20), (x - 22, y - 22, 44, 44), 3, border_radius=4)
        elif t == 1:
            pygame.draw.circle(g, (74, 53, 36), (int(x), int(y)), 17); pygame.draw.circle(g, (42, 30, 18), (int(x), int(y)), 17, 3)
        elif t == 2:
            pygame.draw.rect(g, (60, 47, 40), (x - 46, y - 22, 92, 44), border_radius=10)
            pygame.draw.rect(g, (36, 29, 24), (x - 24, y - 16, 44, 32), border_radius=6)
        else:
            pygame.draw.circle(g, (28, 28, 24), (int(x), int(y)), 14); pygame.draw.circle(g, (16, 20, 8), (int(x), int(y)), 7)
    for r in ((0, 0, WORLD_W, WALL), (0, WORLD_H - WALL, WORLD_W, WALL), (0, 0, WALL, WORLD_H), (WORLD_W - WALL, 0, WALL, WORLD_H)):
        pygame.draw.rect(g, (26, 32, 21), r)
    for x in range(WALL - 10, WORLD_W - WALL + 10, 44):
        pygame.draw.line(g, (120, 86, 24), (x, WALL - 10), (x + 22, WALL - 10), 8)
        pygame.draw.line(g, (120, 86, 24), (x, WORLD_H - WALL + 10), (x + 22, WORLD_H - WALL + 10), 8)
    for y in range(WALL - 10, WORLD_H - WALL + 10, 44):
        pygame.draw.line(g, (120, 86, 24), (WALL - 10, y), (WALL - 10, y + 22), 8)
        pygame.draw.line(g, (120, 86, 24), (WORLD_W - WALL + 10, y), (WORLD_W - WALL + 10, y + 22), 8)
    return g
def build_fog():
    s = pygame.Surface((620, 460), pygame.SRCALPHA)
    for i in range(24, 0, -1):
        t = i / 24
        pygame.draw.ellipse(s, (168, 205, 150, int(34 * (1 - t) ** 1.4)), (int(310 - 310 * t), int(230 - 230 * t), int(620 * t), int(460 * t)))
    return s

# ------------------------------------------------------------------ entities
class Zombie:
    def __init__(self, t, x, y, elite, wn, diff):
        T = ZTYPES[t]; hm = (1 + (wn - 1) * .13) * diff["hp"] * (2.2 if elite else 1)
        self.type = t; self.x = x; self.y = y; self.r = T["r"] * (1.22 if elite else 1)
        self.hp = self.maxhp = T["hp"] * hm
        self.spd = rand(*T["spd"]) * (1 + min(.3, (wn - 1) * .02)) * (.92 if elite else 1)
        self.dmg = T["dmg"]; self.xp = T["xp"] * (2 if elite else 1); self.score = T["score"] * (2 if elite else 1)
        self.ang = rand(0, TAU); self.phase = rand(0, TAU); self.seed = rand(0, TAU); self.elite = elite
        self.flash = self.slow_t = self.kx = self.ky = self.atk = self.stun_t = 0.
        self.poison_t = self.poison_dps = self.ptick = self.freeze_t = self.chill_t = 0.
        self.chill = 0; self.contagious = False; self.inf_cd = rand(0, .5); self.hit_cd = 0.
        self.nova_t = 0.; self.nova_tick = 1.; self.nova_dmg = 0; self.nova_n = 0
        self.convert_t = 0.; self.dead = False
        self.spit_t = rand(1.5, 3); self.charge = 0.; self.windup = 0.; self.charge_t = 0.; self.charge_dir = 0.
        self.boss_t = rand(4, 7); self.exhaust = 0.; self.wx = x; self.wy = y
class Minion:
    """kind: ally (charmed zombie) | human (resurrected, class weapon+ability) | snow (snowman)."""
    def __init__(self, kind, z, cls_idx=None):
        self.kind = kind; self.x = z.x; self.y = z.y; self.ang = z.ang; self.phase = z.phase
        self.seed = rand(0, TAU); self.flash = self.kx = self.ky = 0.; self.atk_cd = rand(.2, .8)
        self.strafe = 1 if random.random() < .5 else -1; self.buff_t = 0.; self.ab_flash = 0.; self.heal_cd = 0.
        self.cls = cls_idx; self.C = CLASSES[cls_idx] if cls_idx is not None else None
        self.ztype = z.type; self.elite = z.elite; self.tier = 0; self.scarf = XMAS
        bonus = 120 if z.type == "boss" else 45 if z.type == "brute" else 18 if z.elite else 0
        if kind == "ally":
            self.r = z.r; self.hp = self.maxhp = z.maxhp; self.spd = z.spd * 1.15; self.dmg = z.dmg * 1.3; self.keep = 0
        elif kind == "human":
            C = self.C; self.r = 14; self.hp = self.maxhp = 70 + C["hp"] * .35 + bonus
            self.spd = C["speed"] * .92; self.dmg = C["damage"] * 1.15 + bonus * .06; self.keep = C["keep"]
        else:
            power = z.maxhp; self.r = clamp(11 + math.sqrt(power) * .85, 11, 34)
            self.hp = self.maxhp = 40 + power * .4; self.dmg = 5 + power * .035
            self.spd = clamp(158 - power * .02, 96, 158)
            self.tier = 0 if self.r < 16 else 1 if self.r < 21 else 2 if self.r < 28 else 3
            self.keep = 200 + self.tier * 18; self.scarf = XMAS if self.tier % 2 == 0 else PINE
        self.ab_max = (self.C["ab_cd"] * 1.6 + 5) if kind == "human" else 0
        self.ab_cd = rand(2.5, self.ab_max * .55) if kind == "human" else 0
class Shot:
    def __init__(self, x, y, vx, vy, dmg, col, life=.9, knock=60, kind="", crit=False, pierce=0, bounce=0):
        self.x = x; self.y = y; self.vx = vx; self.vy = vy; self.dmg = dmg; self.col = col; self.life = life
        self.knock = knock; self.kind = kind; self.crit = crit; self.pierce = pierce; self.bounce = bounce
        self.hit = set(); self.exploded = False
class Player:
    def __init__(self, idx):
        C = CLASSES[idx]; self.idx = idx; self.C = C
        self.x, self.y = WORLD_W / 2, WORLD_H / 2; self.vx = self.vy = 0.; self.r = C["r"]
        self.hp = self.maxhp = C["hp"]; self.aim = 0.; self.move_ang = 0.; self.walk = 0.
        self.recoil = self.flash_t = self.hurt_t = self.iframes = self.fire_cd = 0.
        self.dash_t = self.dash_cd = 0.; self.dash_dir = 0.; self.ghost_t = 0.; self.dash_ready = True
        self.ab_cd = 0.; self.ab_max = C["ab_cd"]; self.buff_t = 0.
        self.swing_t = 0.; self.swing_ang = 0.
        self.flight_t = 0.; self.flight_dur = .9; self.f_from = (0, 0); self.f_to = (0, 0); self.drops = 0; self.hbomb = False
        self.beam = False; self.beam_tick = 0.; self.beam_len = 300.; self.beam_arc = .62; self.glow = 0.
        self.level = 1; self.xp = 0; self.xp_next = self.need(1)
        self.stats = dict(damage=C["damage"], rate=C["rate"], bullets=C["bullets"], pierce=0, crit=.05, crit_mult=2.2,
                          speed=C["speed"], magnet=90, knock=110, regen=(.5 if C["id"] == "medic" else 0), lifesteal=0,
                          explosive=0, frost=0, ricochet=0, bullet_speed=640, dash_cd_max=2.6)
    @staticmethod
    def need(l): return int(7 + l * 4 + l ** 1.8)

# ------------------------------------------------------------------ game
class Game:
    def __init__(self, screen):
        self.sc = screen; self.W, self.H = screen.get_size()
        cfg = load(); set_lang(cfg["lang"])
        self.best = cfg["best"]; self.diff = cfg["diff"]; self.muted = cfg["muted"]; self.cls = cfg["cls"]
        self.ground = build_ground(); self.decal = pygame.Surface((WORLD_W, WORLD_H), pygame.SRCALPHA); self.fog = build_fog()
        self.p = Player(self.cls); self.state = "menu"
        self.zombies = []; self.minions = []; self.shots = []; self.orbs = []; self.bombs = []; self.planes = []
        self.acids = []; self.clouds = []; self.gems = []; self.meds = []; self.parts = []; self.floats = []
        self.swings = []; self.forts = []; self.hash = {}
        self.stacks = {u["id"]: 0 for u in UPGRADES}
        self.cam = [WORLD_W / 2, WORLD_H / 2]; self.trauma = self.shx = self.shy = 0.
        self.score = self.kills = 0; self.time = self.gt = self.rt = 0.; self.chain = 0; self.chain_t = 0.
        self.gem_pitch = 0; self.gem_pt = 0.; self.pandemic = 0.; self.blast = 0.; self.freeze_fx = 0.; self.pulse_fx = 0.
        self.wave = dict(n=0, t=0., dur=1., inter=1.4, spawn=.6, boss=None, flavor="")
        self.dying = False; self.death_t = 0.; self.ramp = 0.; self.slowmo = 0.; self.hurt_fx = 0.; self.hint = 0.; self.hb = 0.
        self.moan = rand(6, 12); self.last_hit = "walker"; self.ann = None; self.toast_m = None
        self.offers = []; self.cards = []; self.lu_t = 0.; self.rev_target = None; self.rev_cards = []; self.rev_t = 0.
        self.rev_top = 0; self.rev_bot = 0
        self.menu_btn = []; self.class_cards = []; self.lang_menu = []; self.pause_btn = []; self.lang_pause = []; self.over_btn = []
        self.record = False; self.mouse = (self.W // 2, self.H // 2)
        self.fx(); self.layout_menu(); self.menu_scene(); self.apply_mute()
    # ---------- infra ----------
    def save(self): store(dict(best=self.best, diff=self.diff, muted=self.muted, cls=self.cls, lang=LANG))
    def sfx(self, n, v=1.):
        if AUDIO and not self.muted and n in SND: SND[n].set_volume(v); SND[n].play()
    def apply_mute(self):
        if not AUDIO: return
        if self.muted:
            pygame.mixer.stop()
            if CH_W: CH_W.pause()
            if CH_D: CH_D.pause()
        else:
            if CH_W: CH_W.unpause()
            if CH_D: CH_D.unpause()
    def set_state(self, s): self.state = s; pygame.mouse.set_visible(s != "playing")
    def pick_lang(self, i):
        set_lang(i); self.save(); TXT.clear(); self.sfx("tick"); self.layout_menu(); self.layout_pause()
        if self.state == "revive": self.layout_revive()
        if self.state == "levelup": self.layout_cards()
        self.layout_over()
    def fx(self):
        self.W, self.H = self.sc.get_size()
        self.dark = pygame.Surface((self.W, self.H), pygame.SRCALPHA)
        self.vig = pygame.Surface((self.W, self.H), pygame.SRCALPHA)
        self.hvig = pygame.Surface((self.W, self.H), pygame.SRCALPHA)
        self.frost = pygame.Surface((self.W, self.H), pygame.SRCALPHA); self.frost.fill((140, 220, 255, 26))
        self.flash = pygame.Surface((self.W, self.H), pygame.SRCALPHA); self.flash.fill((255, 235, 190, 255))
        cx, cy = self.W / 2, self.H / 2
        for i in range(50):
            t = i / 50; f = .55 + t * .55
            r = pygame.Rect(int(cx - cx * f * 1.3), int(cy - cy * f * 1.3), int(self.W * f * 1.3), int(self.H * f * 1.3))
            pygame.draw.ellipse(self.vig, (3, 6, 3, int(130 * t * t)), r, 12)
            pygame.draw.ellipse(self.hvig, (217, 4, 25, int(160 * t * t)), r, 12)
            pygame.draw.ellipse(self.frost, (190, 240, 255, int(120 * t * t)), r, 12)
        self.grain = pygame.Surface((self.W, self.H), pygame.SRCALPHA); R = random.Random(7)
        for _ in range(3200):
            self.grain.set_at((R.randint(0, self.W - 1), R.randint(0, self.H - 1)),
                              (255, 255, 255, R.randint(6, 16)) if R.random() < .5 else (0, 0, 0, R.randint(6, 16)))
    def resize(self, w, h):
        self.sc = pygame.display.set_mode((max(960, w), max(600, h)), pygame.RESIZABLE)
        self.fx(); self.layout_menu(); self.layout_pause(); self.layout_over()
        if self.state == "levelup": self.layout_cards()
        if self.state == "revive": self.layout_revive()
    def w2s(self, x, y): return x - self.cam[0] + self.W / 2 + self.shx, y - self.cam[1] + self.H / 2 + self.shy
    def cursor(self): return self.cam[0] + (self.mouse[0] - self.W / 2), self.cam[1] + (self.mouse[1] - self.H / 2)
    def count(self, kind): return sum(1 for m in self.minions if m.kind == kind)
    # ---------- layout ----------
    def layout_menu(self):
        W, H = self.W, self.H; comp = H < 700; left = max(30, W // 2 - 580); top = max(18, (H - 700) // 2)
        self.m_left, self.m_top, self.m_comp = left, top, comp
        self.m_fs = 44 if comp else 60
        ty = top + (176 if comp else 236); th = 96 if comp else 112
        self.class_cards = [dict(rect=pygame.Rect(left + i * 64, ty, 62, th), idx=i) for i in range(10)]
        self.detail_y = ty + th + 6; self.m_dh = 76 if comp else 90
        dy = self.detail_y + self.m_dh + 10
        self.diff_btn = [dict(rect=pygame.Rect(left + i * 180, dy, 168, 44 if comp else 52), idx=i) for i in range(3)]
        self.start_rect = pygame.Rect(left, dy + (52 if comp else 60), 340, 42 if comp else 48)
        self.ctrl_y = self.start_rect.bottom + 8
        self.lang_menu = [dict(rect=pygame.Rect(left + 344 + i * 62, top, 58, 28), idx=i) for i in range(3)]
        self.right_x = min(W - 372, left + 660); self.right_y = top + (40 if self.right_x + 356 > W - 170 else 0)
    def layout_pause(self):
        cx, y = self.W // 2, self.H // 2 + 152
        self.pause_btn = [dict(rect=pygame.Rect(cx - 260, y, 180, 50), label=tr("b_res"), kind="primary", act="resume"),
                          dict(rect=pygame.Rect(cx - 60, y, 140, 50), label=tr("b_rst"), kind="normal", act="restart"),
                          dict(rect=pygame.Rect(cx + 100, y, 140, 50), label=tr("b_mnu"), kind="ghost", act="menu")]
        self.lang_pause = [dict(rect=pygame.Rect(self.W // 2 - 150 + i * 100, self.H // 2 + 100, 92, 28), idx=i) for i in range(3)]
    def layout_over(self):
        cx, y = self.W // 2, self.H // 2 + 168
        self.over_btn = [dict(rect=pygame.Rect(cx - 200, y, 190, 52), label=tr("b_try"), kind="danger", act="restart"),
                         dict(rect=pygame.Rect(cx + 10, y, 190, 52), label=tr("b_mnu"), kind="ghost", act="menu")]
    def layout_cards(self):
        cw, ch, gap = 238, 300, 18; x0 = (self.W - (cw * 3 + gap * 2)) // 2; y0 = self.H // 2 - ch // 2 + 30
        self.cards = [dict(rect=pygame.Rect(x0 + i * (cw + gap), y0, cw, ch), u=u, lift=0.) for i, u in enumerate(self.offers)]
    def layout_revive(self):
        cw, ch, gx, gy = 208, 112, 12, 12
        tw, th = cw * 4 + gx * 3, ch * 3 + gy * 2
        x0, y0 = (self.W - tw) // 2, (self.H - th) // 2 + 18
        self.rev_cards = [dict(rect=pygame.Rect(x0 + (i % 4) * (cw + gx), y0 + (i // 4) * (ch + gy), cw, ch), idx=i, lift=0.) for i in range(10)]
        self.rev_top, self.rev_bot = y0, y0 + th
    # ---------- flow ----------
    def start(self):
        for a in (self.zombies, self.minions, self.shots, self.orbs, self.bombs, self.planes, self.acids, self.clouds,
                  self.gems, self.meds, self.parts, self.floats, self.swings, self.forts): a.clear()
        self.decal.fill((0, 0, 0, 0)); self.p = Player(self.cls); self.stacks = {u["id"]: 0 for u in UPGRADES}
        self.score = self.kills = 0; self.time = self.gt = 0.; self.chain = 0; self.chain_t = 0.
        self.pandemic = self.blast = self.freeze_fx = self.pulse_fx = 0.
        self.wave = dict(n=0, t=0., dur=1., inter=1.4, spawn=.6, boss=None, flavor="")
        self.dying = False; self.death_t = 0.; self.ramp = 0.; self.slowmo = 0.; self.hurt_fx = 0.; self.hint = 11.; self.hb = 0.
        self.rev_target = None; self.ann = None; self.cam = [self.p.x, self.p.y]; self.trauma = 0.
        self.set_state("playing"); self.toast(tr("t_start", loc(self.p.C["name"]), loc(self.p.C["ab"])))
    def to_menu(self):
        for a in (self.zombies, self.minions, self.shots, self.orbs, self.bombs, self.planes, self.acids, self.clouds,
                  self.gems, self.meds, self.parts, self.floats, self.swings, self.forts): a.clear()
        self.decal.fill((0, 0, 0, 0)); self.rev_target = None; self.menu_scene(); self.layout_menu(); self.set_state("menu")
    def menu_scene(self):
        self.cam = [WORLD_W / 2, WORLD_H / 2]
        for t in ("walker", "walker", "runner", "brute", "spitter", "walker", "runner", "walker", "spitter", "walker"):
            z = Zombie(t, rand(300, WORLD_W - 300), rand(300, WORLD_H - 300), False, 1, DIFFS[1])
            z.wx, z.wy = rand(300, WORLD_W - 300), rand(300, WORLD_H - 300); z.spd *= .45; self.zombies.append(z)
    def game_over(self):
        self.set_state("over"); self.record = self.score > self.best
        if self.record: self.best = self.score
        self.save(); self.layout_over(); self.sfx("over")
    def pause(self): self.set_state("paused"); self.layout_pause()
    def resume(self):
        if self.state == "paused": self.set_state("playing"); self.ramp = .2
    def announce(self, t, s, danger=False): self.ann = dict(t=t, s=s, d=danger, e=0., dur=2.9)
    def toast(self, m): self.toast_m = dict(m=m, e=0., dur=2.3)
    # ---------- fx helpers ----------
    def part(self, **kw):
        if len(self.parts) > 800: self.parts.pop(0)
        self.parts.append(kw)
    def blood(self, x, y, a, n, spd=180):
        for _ in range(n):
            aa = a + rand(-.9, .9); s = rand(40, spd)
            self.part(t="blood", x=x, y=y, vx=math.cos(aa) * s, vy=math.sin(aa) * s, life=rand(.35, .8), max=.8, size=rand(1.8, 4.4), layer=0)
    def sparks(self, x, y, n, col=AMBER):
        for _ in range(n):
            a = rand(0, TAU); s = rand(90, 320)
            self.part(t="spark", x=x, y=y, vx=math.cos(a) * s, vy=math.sin(a) * s, life=rand(.1, .3), max=.3, col=col, layer=1)
    def flakes(self, x, y, n, sp=40):
        for _ in range(n):
            a = rand(0, TAU); s = rand(10, 70)
            self.part(t="flake", x=x + rand(-sp, sp), y=y + rand(-sp, sp), vx=math.cos(a) * s, vy=math.sin(a) * s, life=rand(.6, 1.4), max=1.4, size=rand(1.5, 3), layer=1)
    def motes(self, x, y, n, sp, col):
        for _ in range(n):
            self.part(t="mote", x=x + rand(-sp, sp), y=y + rand(-sp, sp), vx=rand(-14, 14), vy=-rand(8, 26), life=rand(.7, 1.5), max=1.5, size=rand(1.5, 3.4), col=col, layer=1)
    def smoke(self, x, y, n):
        for _ in range(n):
            a = rand(0, TAU); s = rand(10, 60)
            self.part(t="smoke", x=x, y=y, vx=math.cos(a) * s, vy=math.sin(a) * s, life=rand(.4, .9), max=.9, size=rand(6, 14), layer=1)
    def ring(self, x, y, r1, col, w=4, life=.32): self.part(t="ring", x=x, y=y, r0=6, r1=r1, life=life, max=life, col=col, w=w, layer=1)
    def link(self, x1, y1, x2, y2, col): self.part(t="link", x=x1, y=y1, x2=x2, y2=y2, life=.3, max=.3, col=col, layer=1)
    def float(self, x, y, t, c, s=14):
        if len(self.floats) > 60: self.floats.pop(0)
        self.floats.append(dict(x=x + rand(-6, 6), y=y, t=t, c=c, s=s, life=.85, max=.85))
    def stamp(self, x, y, r, col, a=110):
        s = pygame.Surface((int(r * 2) + 2, int(r * 2) + 2), pygame.SRCALPHA)
        pygame.draw.circle(s, (col[0], col[1], col[2], a), (int(r) + 1, int(r) + 1), int(r)); self.decal.blit(s, (x - r - 1, y - r - 1))
    def corpse(self, z):
        r = z.r; pool = pygame.Surface((int(r * 4), int(r * 4)), pygame.SRCALPHA)
        for i in range(16, 0, -1): pygame.draw.circle(pool, (96, 13, 19, int(140 * (1 - i / 16))), (int(r * 2), int(r * 2)), int(r * 1.9 * i / 16))
        self.decal.blit(pool, (z.x - r * 2, z.y - r * 2))
        b = pygame.Surface((int(r * 3), int(r * 2.4)), pygame.SRCALPHA); cx, cy = b.get_width() // 2, b.get_height() // 2
        pygame.draw.ellipse(b, (49, 64, 42, 190), (cx - r, cy - r * .7, r * 2, r * 1.4))
        pygame.draw.ellipse(b, (38, 51, 31, 190), (cx + r * .1, cy - r * .36, r * .84, r * .72))
        b = pygame.transform.rotate(b, -math.degrees(z.ang) + rand(-25, 25))
        self.decal.blit(b, (z.x - b.get_width() // 2, z.y - b.get_height() // 2))
    # ---------- spatial hash ----------
    def rehash(self):
        self.hash.clear()
        for z in self.zombies:
            if not z.dead: self.hash.setdefault((int(z.x // 76), int(z.y // 76)), []).append(z)
    def near(self, x, y, r):
        out = []; c = 76
        for cx in range(int((x - r) // c), int((x + r) // c) + 1):
            for cy in range(int((y - r) // c), int((y + r) // c) + 1): out.extend(self.hash.get((cx, cy), ()))
        return out
    def nearest(self, x, y, pool=None):
        best, bd = None, 1e9
        for z in (pool if pool is not None else self.zombies):
            if z.dead: continue
            d = math.hypot(z.x - x, z.y - y)
            if d < bd: bd, best = d, z
        return best, bd
    # ---------- combat ----------
    def chain_mult(self):
        c = self.chain
        return 3 if c >= 35 else 2.5 if c >= 22 else 2 if c >= 12 else 1.5 if c >= 5 else 1
    def hurt_z(self, z, dmg, ang, crit=False, knock=None, raw=False, fs=0):
        frozen = z.freeze_t > 0
        if frozen and not raw: dmg *= 1.4
        z.hp -= dmg; z.flash = 1
        res = .1 if z.type == "boss" else .35 if z.type == "brute" else 1
        kn = (self.p.stats["knock"] if knock is None else knock) * res * (.35 if frozen else 1)
        z.kx += math.cos(ang) * kn; z.ky += math.sin(ang) * kn
        if self.p.stats["frost"] > 0 and not raw: z.slow_t = 1 + .4 * (self.p.stats["frost"] - 1)
        self.float(z.x, z.y - z.r - 6, str(round(dmg)), AMBER if crit else ICE_L if frozen else BONE, fs or (18 if crit else 13))
        if not raw:
            if frozen: self.sparks(z.x, z.y, 3, ICE_L)
            self.blood(z.x, z.y, ang, (8 if crit else 5) if not frozen else 3)
            if gate("ht", .04): self.sfx("hit")
        if z.hp <= 0 and not z.dead: self.kill_z(z, ang)
    def kill_z(self, z, ang):
        z.dead = True; self.kills += 1; self.chain += 1; self.chain_t = 2.2
        pts = round(z.score * self.chain_mult() * DIFFS[self.diff]["score"]); self.score += pts
        self.float(z.x, z.y - z.r - 20, f"+{pts}", AMBER, 12)
        if z.freeze_t > 0:
            self.sparks(z.x, z.y, 14, ICE_L); self.flakes(z.x, z.y, 8, z.r); self.ring(z.x, z.y, z.r * 2.6, ICE, 3, .35)
            self.blood(z.x, z.y, ang, 6, 200); self.sfx("shatter")
        else: self.blood(z.x, z.y, ang, 16, 260)
        if z.poison_t > 0: self.motes(z.x, z.y, 6, z.r, VENOM if z.contagious else TOXIC)
        self.corpse(z); self.smoke(z.x, z.y, 2)
        if z.type == "boss":
            for _ in range(10): self.gem(z.x + rand(-40, 40), z.y + rand(-40, 40), 4)
            self.meds.append([z.x + 50, z.y, rand(0, TAU)]); self.meds.append([z.x - 50, z.y, rand(0, TAU)])
            self.wave["boss"] = None; self.announce(tr("a_dead"), tr("a_pts", pts)); self.slowmo = .5; self.trauma = 1
            self.ring(z.x, z.y, 150, AMBER, 7); self.sfx("roar")
        else:
            self.gem(z.x, z.y, z.xp)
            if random.random() < .03: self.meds.append([z.x, z.y, rand(0, TAU)])
        ls = self.p.stats["lifesteal"]
        if ls:
            self.p.hp = min(self.p.maxhp, self.p.hp + ls)
            if gate("ls", .4): self.float(self.p.x, self.p.y - 24, f"+{ls}", TOXIC, 11)
        if gate("de", .06): self.sfx("death")
    def gem(self, x, y, v):
        if len(self.gems) > 240: self.p.xp += self.gems.pop(0)[2]
        self.gems.append([x + rand(-10, 10), y + rand(-10, 10), v, rand(0, TAU), 0., 0.])
    def poison(self, z, dps, dur, contagious):
        z.poison_t = max(z.poison_t, dur); z.poison_dps = max(z.poison_dps, dps)
        if contagious: z.contagious = True
        if z.ptick <= 0: z.ptick = .55
    def freeze(self, z, dur, quiet=False):
        z.freeze_t = max(z.freeze_t, dur); z.chill = 0; z.chill_t = 0
        self.sparks(z.x, z.y, 5, ICE_L); self.ring(z.x, z.y, z.r * 2.3, ICE, 2, .3); self.stamp(z.x, z.y, z.r * 1.2, (150, 225, 255), 60)
        if not quiet and gate("frz", .09): self.sfx("cryo", .4)
    def nova(self, z, dur):
        self.freeze(z, dur, True); z.nova_t = dur; z.nova_tick = 1.; z.nova_dmg = 1; z.nova_n = 0
    def nova_tick(self, z, dmg):
        tier = int(math.log2(max(1, dmg)))
        self.hurt_z(z, dmg, rand(0, TAU), knock=0, raw=True, fs=min(32, 13 + tier * 2))
        self.freeze_fx = max(self.freeze_fx, .2)
        if z.dead: return
        self.sparks(z.x, z.y, 3 + min(9, tier), ICE_L); self.ring(z.x, z.y, z.r * 1.9, ICE, 2, .25)
        if tier >= 6: self.flakes(z.x, z.y, 4, z.r); self.trauma = min(1, self.trauma + .1)
        if gate("nv", .05): self.sfx("shatter", min(1., .25 + dmg / 300))
        if dmg >= 128 and gate("nb", .2): self.sfx("boom", .3)
    def shock(self, x, y, rad, knock, dmg):
        for z in self.zombies:
            if z.dead: continue
            if math.hypot(z.x - x, z.y - y) < rad + z.r:
                a = math.atan2(z.y - y, z.x - x); res = .1 if z.type == "boss" else .35 if z.type == "brute" else 1
                z.kx += math.cos(a) * knock * res; z.ky += math.sin(a) * knock * res
                if dmg > 0: self.hurt_z(z, dmg, a, knock=0, raw=True)
    def explode(self, x, y):
        s = self.p.stats; lvl = s["explosive"]; r = 55 + 15 * lvl; dmg = s["damage"] * (.35 + .1 * lvl)
        self.ring(x, y, r, (255, 122, 46), 5); self.sparks(x, y, 10, (255, 154, 62)); self.smoke(x, y, 6)
        self.trauma = min(1, self.trauma + .22)
        if gate("bo", .07): self.sfx("boom")
        for z in self.near(x, y, r + 40):
            if z.dead: continue
            d = math.hypot(z.x - x, z.y - y)
            if d < r + z.r: self.hurt_z(z, dmg * (1 - d / (r + z.r) * .5), math.atan2(z.y - y, z.x - x), knock=120)
    def frost_hit(self, z, stacks, dmg, ang, knock=55):
        if dmg > 0: self.hurt_z(z, dmg, ang, knock=knock, fs=12)
        if z.dead: return
        z.slow_t = max(z.slow_t, .65); z.chill_t = 2.8; z.chill += stacks
        if z.chill >= min(16, 4 + int(z.maxhp / 70)) and z.convert_t <= 0:
            z.chill = 0; z.freeze_t = max(z.freeze_t, 1.15); z.convert_t = .85
            self.sparks(z.x, z.y, 6, SNOW); self.ring(z.x, z.y, z.r * 2.4, SNOW, 3, .35)
            self.stamp(z.x, z.y, z.r * 1.3, (150, 225, 255), 60); self.float(z.x, z.y - z.r - 6, "❄", SNOW, 16)
            if gate("fh", .09): self.sfx("frost", .5)
    def to_snow(self, z):
        if self.count("snow") >= CAP_SNOW:
            if gate("sc", 3.): self.toast(tr("t_smax", CAP_SNOW))
            return False
        if self.wave["boss"] is z: self.wave["boss"] = None
        self.minions.append(Minion("snow", z)); z.dead = True
        self.gem(z.x, z.y, max(1, z.xp))
        pts = round(z.score * .7 * self.chain_mult() * DIFFS[self.diff]["score"]); self.score += pts; self.kills += 1
        self.chain += 1; self.chain_t = 2.2
        self.flakes(z.x, z.y, 16, z.r + 10); self.ring(z.x, z.y, z.r * 3.2, SNOW, 4, .5); self.sparks(z.x, z.y, 8, SNOW)
        self.stamp(z.x, z.y, z.r * 1.6, (214, 238, 252), 52)
        self.float(z.x, z.y - z.r - 18, tr("f_snow"), SNOW, 15); self.float(z.x, z.y - z.r - 36, f"+{pts}", AMBER, 12)
        if gate("pop", .07): self.sfx("pop", .7)
        return True
    def hurt_player(self, dmg, ang, t):
        p = self.p
        if self.dying or p.iframes > 0 or p.dash_t > 0 or p.flight_t > 0: return
        p.hp -= dmg * DIFFS[self.diff]["dmg"]; p.iframes = .7; p.hurt_t = .35; self.hurt_fx = .65
        self.trauma = min(1, self.trauma + .45); p.vx += math.cos(ang) * 180; p.vy += math.sin(ang) * 180
        self.blood(p.x, p.y, ang, 8, 200); self.last_hit = t; self.sfx("hurt")
        if p.hp <= 0: p.hp = 0; self.die()
    def die(self):
        self.dying = True; self.death_t = 1.15; self.trauma = 1; p = self.p; p.beam = False
        self.blood(p.x, p.y, rand(0, TAU), 30, 320); self.stamp(p.x, p.y, 46, (96, 13, 19), 160); self.ring(p.x, p.y, 90, BLOOD, 6)
    def dash(self):
        p = self.p
        if self.state != "playing" or self.dying or p.dash_cd > 0 or p.flight_t > 0: return
        mx, my = self.move_input(); p.dash_dir = math.atan2(my, mx) if (mx or my) else p.aim
        p.dash_t = .17; p.dash_cd = p.stats["dash_cd_max"]; p.iframes = max(p.iframes, .28); p.ghost_t = 0.; p.dash_ready = False
        self.sfx("dash"); self.ring(p.x, p.y, 34, CYAN, 3)
    # ---------- weapons ----------
    def cone_hit(self, x, y, aim, length, arc, dmg, kind, knock):
        def inside(o):
            d = math.hypot(o.x - x, o.y - y)
            if d > length + o.r: return False
            if d < 26: return True
            return abs(angdiff(math.atan2(o.y - y, o.x - x), aim)) < arc / 2 + math.atan2(o.r, max(20, d))
        for z in self.zombies:
            if z.dead or not inside(z): continue
            a = math.atan2(z.y - y, z.x - x)
            if kind == "frost": self.frost_hit(z, 1, dmg, a, knock)
            else:
                self.hurt_z(z, dmg, a, knock=knock, fs=12)
                if not z.dead: z.slow_t = max(z.slow_t, .32); self.motes(z.x, z.y, 1, z.r * .7, HOLY_L)
        if kind == "light":
            for m in self.minions:
                if inside(m) and m.hp < m.maxhp:
                    m.hp = min(m.maxhp, m.hp + 1.3)
                    if random.random() < .25: self.motes(m.x, m.y, 1, m.r, HOLY)
    def shoot(self, x, y, aim, w, dmg, bullets=1, pierce=0, bounce=0, crit_chance=0., scale=1.):
        d = dmg * scale
        if w == "shotgun":
            for _ in range(5 + bullets):
                a = aim + rand(-.3, .3); cr = random.random() < crit_chance; sp = rand(560, 700)
                self.shots.append(Shot(x + math.cos(aim) * 22, y + math.sin(aim) * 22, math.cos(a) * sp, math.sin(a) * sp,
                                       d * (2.2 if cr else 1), AMBER if cr else (255, 224, 170), .42, 70, "plain", cr, pierce, bounce))
            self.sparks(x + math.cos(aim) * 28, y + math.sin(aim) * 28, 6, (255, 212, 121)); self.sfx("shotgun", .5 if scale < 1 else 1)
        elif w == "hammer":
            self.shots.append(Shot(x + math.cos(aim) * 20, y + math.sin(aim) * 20, math.cos(aim) * 430, math.sin(aim) * 430,
                                   d * 1.7, AMBER, .85, 280, "plain", False, max(1, pierce), bounce))
            self.sparks(x, y, 4, AMBER); self.sfx("swing", .5)
        elif w in ("cryo", "venom", "dart"):
            col = {"cryo": ICE_L, "venom": VENOM, "dart": TOXIC}[w]
            n = max(1, bullets)
            for i in range(n):
                a = aim + (i - (n - 1) / 2) * .08 + rand(-.02, .02); cr = random.random() < crit_chance
                self.shots.append(Shot(x + math.cos(aim) * 22, y + math.sin(aim) * 22, math.cos(a) * 620, math.sin(a) * 620,
                                       d * (2.2 if cr else 1), AMBER if cr else col, .85, 55, w, cr, pierce, bounce))
            self.sparks(x + math.cos(aim) * 26, y + math.sin(aim) * 26, 3, col)
            self.sfx({"cryo": "cryo", "venom": "venom", "dart": "shoot"}[w], .4 if scale < 1 else .8)
        elif w == "orb":
            self.orbs.append(dict(x=x + math.cos(aim) * 24, y=y + math.sin(aim) * 24, vx=math.cos(aim) * 250, vy=math.sin(aim) * 250,
                                  r=9., life=2.6, max=2.6, dmg=d, hit=set(), seed=rand(0, TAU)))
            self.sparks(x, y, 4, MAGE); self.sfx("orb", .5)
        elif w == "airstrike":
            self.bombs.append(dict(x=x + math.cos(aim) * 220, y=y + math.sin(aim) * 220, fall=0., dur=.5, dmg=45, rad=72, h=False))
            self.sfx("whistle", .4)
        elif w in ("light", "santa"):
            self.cone_hit(x, y, aim, 230, .66, d, "frost" if w == "santa" else "light", 80)
            self.ring(x, y, 60, SNOW if w == "santa" else HOLY, 3, .25)
            self.sfx("frost" if w == "santa" else "flash", .35)
        else:
            for i in range(max(1, bullets)):
                a = aim + (i - (bullets - 1) / 2) * .11 + rand(-.02, .02); cr = random.random() < crit_chance
                col = (255, 122, 46) if self.p.stats["explosive"] else (127, 232, 255) if self.p.stats["frost"] else AMBER if cr else (255, 233, 176)
                self.shots.append(Shot(x + math.cos(aim) * 24, y + math.sin(aim) * 24, math.cos(a) * 640, math.sin(a) * 640,
                                       d * (2.2 if cr else 1), col, .9, 70, "plain", cr, pierce, bounce))
            self.sparks(x + math.cos(aim) * 28, y + math.sin(aim) * 28, 3, (255, 212, 121))
            if gate("sh", .03): self.sfx("shoot", .4 if scale < 1 else 1)
    def player_fire(self):
        p, s = self.p, self.p.stats; w = p.C["weapon"]; aim = p.aim
        if w in ("light", "santa"): return
        if w == "airstrike":
            if p.flight_t > 0: return
            tx, ty = self.cursor()
            if p.hbomb:
                self.hbomb_run(tx, ty, 500, 230); p.hbomb = False; p.ab_cd = p.ab_max; p.fire_cd = 1.
                self.toast(tr("t_hbd")); return
            self.takeoff(tx, ty); return
        if w == "hammer":
            arc = 1.9 + .15 * (s["bullets"] - 1); rng = 92 + 6 * (s["bullets"] - 1)
            p.swing_t = .22; p.swing_ang = aim; p.vx += math.cos(aim) * 120; p.vy += math.sin(aim) * 120
            self.swings.append(dict(x=p.x, y=p.y, ang=aim, t=.24, max=.24, arc=arc, rng=rng))
            for z in self.near(p.x, p.y, rng + 50):
                if z.dead: continue
                d = math.hypot(z.x - p.x, z.y - p.y)
                if d < rng + z.r and abs(angdiff(math.atan2(z.y - p.y, z.x - p.x), aim)) < arc / 2:
                    cr = random.random() < s["crit"]
                    self.hurt_z(z, s["damage"] * (s["crit_mult"] if cr else 1), math.atan2(z.y - p.y, z.x - p.x), cr, 300)
            self.trauma = min(1, self.trauma + .12); self.sfx("swing"); p.recoil = 1; return
        self.shoot(p.x, p.y, aim, w, s["damage"], s["bullets"], s["pierce"], s["ricochet"], s["crit"])
        p.recoil = 1; p.flash_t = .07
    def takeoff(self, tx, ty):
        p = self.p; dx, dy = tx - p.x, ty - p.y; d = math.hypot(dx, dy) or 1
        if d > 560: tx, ty = p.x + dx / d * 560, p.y + dy / d * 560
        if d < 120: tx, ty = p.x + dx / d * 120, p.y + dy / d * 120
        tx = clamp(tx, WALL + 20, WORLD_W - WALL - 20); ty = clamp(ty, WALL + 20, WORLD_H - WALL - 20)
        p.f_from = (p.x, p.y); p.f_to = (tx, ty); p.flight_t = p.flight_dur; p.drops = 0
        p.iframes = max(p.iframes, p.flight_dur + .3)
        self.shock(p.x, p.y, 150, 380, 20); self.ring(p.x, p.y, 150, AMBER, 5, .4)
        self.trauma = min(1, self.trauma + .3); self.sfx("jet"); p.fire_cd = p.flight_dur + .9
    def hbomb_run(self, tx, ty, dmg=500, rad=230):
        tx = clamp(tx, WALL + 20, WORLD_W - WALL - 20); ty = clamp(ty, WALL + 20, WORLD_H - WALL - 20)
        a = rand(0, TAU); dx, dy = math.cos(a), math.sin(a); ap, ov = 900., 420.
        self.planes.append(dict(fx=tx - dx * ap, fy=ty - dy * ap, tx=tx + dx * ov, ty=ty + dy * ov, bx=tx, by=ty,
                                t=0., dur=1.25, drop=ap / (ap + ov), done=False, dmg=dmg, rad=rad))
        self.sfx("jet"); self.trauma = min(1, self.trauma + .2)
    def bomb_boom(self, b):
        x, y, h, rad, dmg = b["x"], b["y"], b["h"], b["rad"], b["dmg"]
        self.ring(x, y, rad, HBOMB if h else AMBER, 8 if h else 6, .55 if h else .4)
        self.ring(x, y, rad * .55, (255, 240, 205), 5, .35)
        self.sparks(x, y, 40 if h else 20, AMBER); self.smoke(x, y, 16 if h else 8)
        self.stamp(x, y, rad * .6, (15, 12, 8), 150)
        self.trauma = min(1, self.trauma + (1. if h else .4)); self.sfx("hbomb" if h else "bigboom")
        if h: self.blast = 1.
        n = 0
        for z in self.zombies:
            if z.dead: continue
            if math.hypot(z.x - x, z.y - y) < rad + z.r:
                n += 1; self.hurt_z(z, dmg, math.atan2(z.y - y, z.x - x), knock=220, raw=True, fs=26 if h else 20)
        self.float(x, y - 34, ("☢ " if h else "") + str(dmg), HBOMB if h else AMBER, 28 if h else 21)
        self.float(x, y - 60, tr("f_hit", n), HBOMB if h else AMBER, 15)
    def build_fort(self, x, y, r=152, life=20.):
        x = clamp(x, WALL + r + 10, WORLD_W - WALL - r - 10); y = clamp(y, WALL + r + 10, WORLD_H - WALL - r - 10)
        f = dict(x=x, y=y, r=r, life=life, max=life, gate=math.atan2(self.p.y - y, self.p.x - x), born=0.)
        self.forts.append(f)
        while len(self.forts) > CAP_FORT: self.forts.pop(0)
        n = 0
        for z in self.zombies:
            if z.dead: continue
            dx, dy = z.x - x, z.y - y; d = math.hypot(dx, dy) or 1
            if d < r + z.r + 8:
                lim = r + z.r + 10; z.x = x + dx / d * lim; z.y = y + dy / d * lim
                a = math.atan2(dy, dx); res = .25 if z.type == "boss" else 1
                z.kx += math.cos(a) * 420 * res; z.ky += math.sin(a) * 420 * res
                self.hurt_z(z, 25, a, knock=0, raw=True, fs=15); n += 1
        self.ring(x, y, r, SNOW, 7, .7); self.ring(x, y, r * .6, ICE_L, 4, .5); self.flakes(x, y, 34, int(r * .8))
        self.stamp(x, y, r * .9, (214, 238, 252), 52); self.trauma = min(1, self.trauma + .4)
        self.sfx("build"); self.sfx("freeze", .4); self.float(x, y - r - 26, tr("f_fort"), SNOW, 20)
        if n: self.float(x, y - r - 48, tr("f_push", n), ICE_L, 14)
    def fort_block(self, e):
        for f in self.forts:
            dx, dy = e.x - f["x"], e.y - f["y"]; d = math.hypot(dx, dy); lim = f["r"] + e.r + 6
            if d < lim:
                if d < 1: dx, dy, d = 1., 0., 1.
                e.x = f["x"] + dx / d * lim; e.y = f["y"] + dy / d * lim; e.kx *= .25; e.ky *= .25
    def in_fort(self, x, y, pad=0):
        for f in self.forts:
            if math.hypot(x - f["x"], y - f["y"]) < f["r"] - pad: return f
        return None
    # ---------- abilities (player + humans share) ----------
    def ability(self, a, is_player):
        C = a.C; cid = C["id"]; col = C["col"]
        if is_player:
            tx, ty = self.cursor(); tgt, td = self.nearest(tx, ty)
        else:
            tgt, td = self.nearest(a.x, a.y)
            tx, ty = (tgt.x, tgt.y) if tgt else (a.x + math.cos(a.ang) * 240, a.y + math.sin(a.ang) * 240)
        if cid == "priest" and is_player: self.open_revive(); return
        if cid == "airborne" and is_player:
            if a.hbomb: a.hbomb = False; self.toast(tr("t_hbc")); self.sfx("tick"); return
            a.hbomb = True; a.fire_cd = min(a.fire_cd, .12); self.toast(tr("t_hbr")); self.sfx("select")
            self.ring(a.x, a.y, 50, HBOMB, 3, .4); return
        if cid == "mage":
            room = CAP_ALLY - self.count("ally")
            if room <= 0:
                if is_player: self.toast(tr("t_amax")); self.sfx("tick")
                return
            pool = [z for z in self.zombies if not z.dead and (is_player or math.hypot(z.x - a.x, z.y - a.y) < 340)]
            pool.sort(key=lambda z: math.hypot(z.x - tx, z.y - ty))
            pickn = pool[:room] if is_player else pool[:min(2, room)]
            if not pickn:
                if is_player: self.toast(tr("t_nocharm")); self.sfx("tick")
                return
            a.ab_cd = a.ab_max
            for z in pickn:
                if self.wave["boss"] is z: self.wave["boss"] = None
                m = Minion("ally", z); self.minions.append(m); z.dead = True; self.zombies.remove(z)
                self.link(a.x, a.y, m.x, m.y, MAGE); self.ring(m.x, m.y, m.r * 2.6, MAGE, 4, .5)
                self.sparks(m.x, m.y, 8, MAGE); self.float(m.x, m.y - m.r - 14, tr("f_ally"), MAGE, 15)
            self.ring(a.x, a.y, 150, MAGE, 5, .5); self.sfx("charm"); self.float(a.x, a.y - 44, tr("f_charm", len(pickn)), MAGE, 17)
            if not is_player: a.ab_flash = .9
            return
        a.ab_cd = a.ab_max
        if not is_player: a.ab_flash = .9; self.float(a.x, a.y - 44, "[E] " + loc(C["ab"]), col, 13)
        self.ring(a.x, a.y, 96, col, 4, .5); self.sparks(a.x, a.y, 8, col)
        if cid == "assault":
            a.buff_t = 3.5; self.sfx("dash", .6); self.ring(a.x, a.y, 56, CYAN, 3, .4); self.float(a.x, a.y - 62, tr("f_buff"), CYAN, 12)
        elif cid == "tank":
            R = 230 if is_player else 205; self.ring(a.x, a.y, R, AMBER, 7, .5); self.smoke(a.x, a.y, 8)
            self.trauma = min(1, self.trauma + (.9 if is_player else .3)); self.sfx("slam", 1 if is_player else .6); n = 0
            for z in self.zombies:
                if z.dead: continue
                if math.hypot(z.x - a.x, z.y - a.y) < R + z.r:
                    res = .35 if z.type == "boss" else .7 if z.type == "brute" else 1
                    z.stun_t = max(z.stun_t, (2.6 if is_player else 2.2) * res); n += 1
                    dmg = (self.p.stats["damage"] * .6) if is_player else a.dmg * 1.1
                    self.hurt_z(z, dmg, math.atan2(z.y - a.y, z.x - a.x), knock=320)
            self.float(a.x, a.y - 40, tr("f_stun", n), AMBER, 15)
        elif cid == "hunter":
            n = 20 if is_player else 16
            dmg = (self.p.stats["damage"] * 1.2) if is_player else a.dmg * .75
            for k in range(n):
                ang = k / n * TAU + rand(-.03, .03)
                self.shots.append(Shot(a.x + math.cos(ang) * 22, a.y + math.sin(ang) * 22, math.cos(ang) * 640, math.sin(ang) * 640,
                                       dmg, (255, 224, 170), .5, 90, "plain"))
            self.ring(a.x, a.y, 120, AMBER, 5, .35); self.sparks(a.x, a.y, 14, (255, 212, 121))
            self.trauma = min(1, self.trauma + .3); self.sfx("shotgun", .8)
        elif cid == "medic":
            R = max(380, min(self.W, self.H) // 2) if is_player else 300
            heal = 35 if is_player else 20; healed = 0
            for u in [self.p] + self.minions:
                if u is a: continue
                if math.hypot(u.x - a.x, u.y - a.y) < R and u.hp < u.maxhp:
                    u.hp = min(u.maxhp, u.hp + heal); healed += 1; self.motes(u.x, u.y, 3, 14, TOXIC)
            if is_player: self.p.hp = min(self.p.maxhp, self.p.hp + heal); self.float(self.p.x, self.p.y - 30, f"+{heal}", TOXIC, 17)
            dps = (6 + self.p.stats["damage"] * .6) if is_player else (5 + a.dmg * .4); n = 0
            for z in self.zombies:
                if z.dead: continue
                if math.hypot(z.x - a.x, z.y - a.y) < R + z.r: self.poison(z, dps, 6 if is_player else 5, False); n += 1
            self.pulse_fx = max(self.pulse_fx, .7 if is_player else .3)
            self.ring(a.x, a.y, R, TOXIC, 6, .7); self.sfx("pulse", .8); self.float(a.x, a.y - 62, tr("f_heal", healed, n), TOXIC, 13)
        elif cid == "glacier":
            n = 0
            if is_player:
                R = math.hypot(self.W, self.H) / 2
                for z in self.zombies:
                    if z.dead: continue
                    sx, sy = self.w2s(z.x, z.y)
                    if -z.r <= sx <= self.W + z.r and -z.r <= sy <= self.H + z.r: self.nova(z, 10.); n += 1
                self.freeze_fx = .85; self.trauma = min(1, self.trauma + .55)
                self.float(a.x, a.y - 42, tr("f_n10", n), ICE_L, 18); self.float(a.x, a.y - 64, tr("f_x2"), ICE, 14)
            else:
                R = 310
                for z in self.zombies:
                    if z.dead: continue
                    if math.hypot(z.x - a.x, z.y - a.y) < R + z.r: self.nova(z, 5.); n += 1
                self.freeze_fx = max(self.freeze_fx, .5); self.float(a.x, a.y - 62, tr("f_n5", n), ICE_L, 12)
            self.sfx("freeze", .9 if is_player else .6); self.ring(a.x, a.y, R, ICE_L, 7, .8)
            self.flakes(a.x, a.y, 36, int(min(R, 500) * .7))
        elif cid == "venom":
            if is_player:
                d = min(430, math.hypot(tx - a.x, ty - a.y)); ang = math.atan2(ty - a.y, tx - a.x)
                cx, cy = a.x + math.cos(ang) * d, a.y + math.sin(ang) * d; rad, life = 190, 7.
                dps = 12 + self.p.stats["damage"] * .5; self.pandemic = 8.
            else:
                cx, cy, rad, life = tx, ty, 165, 6.; dps = 8 + a.dmg * .4; self.pandemic = max(self.pandemic, 6.)
            self.clouds.append(dict(x=cx, y=cy, r=rad, life=life, max=life, dps=dps))
            self.link(a.x, a.y, cx, cy, VENOM); self.ring(cx, cy, rad, VENOM, 6, .6); self.motes(cx, cy, 22, int(rad * .8), VENOM)
            self.sfx("venom", .8); self.float(a.x, a.y - 62, tr("f_pan") if is_player else tr("f_chain"), VENOM, 15)
        elif cid == "airborne":
            self.hbomb_run(tx, ty, 250, 160); self.float(a.x, a.y - 62, tr("f_air"), HBOMB, 13)
        elif cid == "priest":
            if self.count("human") < CAP_HUMAN and tgt is not None and math.hypot(tgt.x - a.x, tgt.y - a.y) < 380:
                ci = random.randrange(len(CLASSES)); m = self.spawn_human(tgt, ci)
                self.link(a.x, a.y, m.x, m.y, HOLY); self.sfx("revive", .6)
                self.float(a.x, a.y - 62, tr("f_revby", loc(CLASSES[ci]["tile"])), HOLY_L, 12)
            else:
                R = 230; self.ring(a.x, a.y, R, HOLY_L, 5, .5); self.sfx("flash", .6)
                for z in self.zombies:
                    if z.dead: continue
                    if math.hypot(z.x - a.x, z.y - a.y) < R + z.r:
                        self.hurt_z(z, a.dmg * 1.6, math.atan2(z.y - a.y, z.x - a.x), knock=140, fs=13)
                for u in [self.p] + self.minions:
                    if u is a: continue
                    if math.hypot(u.x - a.x, u.y - a.y) < R and u.hp < u.maxhp:
                        u.hp = min(u.maxhp, u.hp + 12); self.motes(u.x, u.y, 2, 12, HOLY)
                self.float(a.x, a.y - 62, tr("f_holy"), HOLY_L, 13)
        elif cid == "santa":
            if is_player:
                d = min(360, math.hypot(tx - a.x, ty - a.y)); ang = math.atan2(ty - a.y, tx - a.x)
                self.build_fort(a.x + math.cos(ang) * d, a.y + math.sin(ang) * d, 152, 20.)
            else:
                n = 0
                pool = [z for z in self.zombies if not z.dead and math.hypot(z.x - a.x, z.y - a.y) < 260]
                pool.sort(key=lambda z: math.hypot(z.x - a.x, z.y - a.y))
                for z in pool[:3]:
                    self.frost_hit(z, 99, a.dmg * .5, math.atan2(z.y - a.y, z.x - a.x), 60)
                    if not z.dead and z.convert_t <= 0: z.freeze_t = max(z.freeze_t, 1.); z.convert_t = .7; n += 1
                self.build_fort(a.x, a.y, 118, 12.); self.float(a.x, a.y - 62, tr("f_fs", n), SNOW, 12)
    def spawn_human(self, z, ci):
        if self.wave["boss"] is z: self.wave["boss"] = None
        m = Minion("human", z, ci); self.minions.append(m); z.dead = True
        if z in self.zombies: self.zombies.remove(z)
        self.ring(m.x, m.y, 110, HOLY_L, 5, .55); self.sparks(m.x, m.y, 16, HOLY_L); self.motes(m.x, m.y, 14, 30, HOLY)
        self.float(m.x, m.y - 34, tr("f_rev"), HOLY_L, 18)
        self.float(m.x, m.y - 54, loc(CLASSES[ci]["name"]), CLASSES[ci]["col"], 14)
        return m
    def open_revive(self):
        if self.count("human") >= CAP_HUMAN: self.toast(tr("t_hmax", CAP_HUMAN)); self.sfx("tick"); return
        cand = [z for z in self.zombies if not z.dead]
        if not cand: self.toast(tr("t_norev")); self.sfx("tick"); return
        self.rev_target = min(cand, key=lambda z: math.hypot(z.x - self.p.x, z.y - self.p.y))
        self.rev_t = 0.; self.layout_revive(); self.set_state("revive"); self.sfx("revive")
        self.ring(self.rev_target.x, self.rev_target.y, self.rev_target.r * 3, HOLY, 4, .6)
    def cancel_revive(self):
        self.rev_target = None; self.set_state("playing"); self.ramp = .2; self.sfx("tick")
    def do_revive(self, ci):
        z = self.rev_target
        if z is None or z.dead or z not in self.zombies:
            cand = [q for q in self.zombies if not q.dead]
            if not cand: self.cancel_revive(); return
            z = min(cand, key=lambda q: math.hypot(q.x - self.p.x, q.y - self.p.y))
        m = self.spawn_human(z, ci); self.p.ab_cd = self.p.ab_max; self.rev_target = None
        self.set_state("playing"); self.ramp = .35
        self.link(self.p.x, self.p.y, m.x, m.y, HOLY); self.trauma = min(1, self.trauma + .3)
        self.sfx("revive"); self.sfx("select", .7); self.toast(tr("t_human", loc(m.C["name"])))
    # ---------- upgrades ----------
    def roll(self):
        avail = [u for u in UPGRADES if self.stacks[u["id"]] < u["max"]]; out = []; W = (62, 27, 11)
        while len(out) < 3 and avail:
            tot = sum(W[u["rar"]] for u in avail); r = random.random() * tot; rar = 0
            for i in range(3):
                r -= W[i]
                if r <= 0: rar = i; break
            pool = [u for u in avail if u["rar"] == rar] or avail
            u = random.choice(pool); out.append(u); avail.remove(u)
        i = 0
        while len(out) < 3: out.append(FALLBACK[i % 2]); i += 1
        return out
    def level_up(self):
        self.offers = self.roll(); self.lu_t = 0.; self.layout_cards(); self.set_state("levelup"); self.sfx("level")
    def choose(self, u):
        if self.state != "levelup": return
        u["ap"](self.p.stats, self.p)
        if u["id"] == "fb_score": self.score += 400
        if not u.get("special"): self.stacks[u["id"]] += 1
        self.toast(tr("t_up", loc(u["name"]))); self.sfx("select"); self.set_state("playing"); self.ramp = .35
        self.p.iframes = max(self.p.iframes, .6); self.ring(self.p.x, self.p.y, 50, TOXIC, 3)
    # ---------- waves ----------
    def begin_wave(self, n):
        self.wave.update(n=n, t=0., dur=28 + min(20, n * 2), spawn=.5, flavor=random.choice(FLAVOR))
        if n % 5 == 0:
            self.announce(tr("a_boss", n), tr("a_bsub"), True)
            z = self.spawn_z("boss"); z.hp = z.maxhp = (850 + n * 140) * DIFFS[self.diff]["hp"]; self.wave["boss"] = z
            self.sfx("roar"); self.trauma = min(1, self.trauma + .5)
        else: self.announce(tr("wave", n), loc(self.wave["flavor"]))
        self.sfx("alarm")
    def end_wave(self):
        bonus = round((80 + 40 * self.wave["n"]) * DIFFS[self.diff]["score"]); self.score += bonus
        self.p.hp = min(self.p.maxhp, self.p.hp + 4); self.toast(tr("t_wave", self.wave["n"], bonus))
        self.sfx("select"); self.wave["inter"] = 3.2
    def spawn_pos(self):
        vr = math.hypot(self.W, self.H) / 2 + 70; p = self.p
        for _ in range(8):
            a = rand(0, TAU)
            x = clamp(p.x + math.cos(a) * vr, WALL + 30, WORLD_W - WALL - 30)
            y = clamp(p.y + math.sin(a) * vr, WALL + 30, WORLD_H - WALL - 30)
            if math.hypot(x - p.x, y - p.y) > 340: return x, y
        return (WORLD_W - WALL - 60 if p.x < WORLD_W / 2 else WALL + 60, WORLD_H - WALL - 60 if p.y < WORLD_H / 2 else WALL + 60)
    def spawn_z(self, t, elite=False):
        x, y = self.spawn_pos(); z = Zombie(t, x, y, elite, self.wave["n"], DIFFS[self.diff]); self.zombies.append(z); return z
    def wave_type(self):
        n = self.wave["n"]; w = [("walker", 100)]
        if n >= 2: w.append(("runner", 26 + n * 3))
        if n >= 3: w.append(("brute", 10 + n * 2))
        if n >= 4: w.append(("spitter", 12 + n * 2))
        r = random.random() * sum(x[1] for x in w)
        for t, wt in w:
            r -= wt
            if r <= 0: return t
        return "walker"
    def update_wave(self, dt):
        d = DIFFS[self.diff]; wv = self.wave
        if wv["inter"] > 0:
            wv["inter"] -= dt
            if wv["inter"] <= 0: self.begin_wave(wv["n"] + 1)
            return
        wv["t"] += dt; cap = min(110, round((26 + wv["n"] * 7) * d["spawn"])); ba = wv["boss"] is not None
        wv["spawn"] -= dt
        if wv["spawn"] <= 0 and len(self.zombies) < cap:
            batch = min(5, 1 + wv["n"] // 3 + (1 if self.diff == 2 else 0))
            if ba and wv["t"] > wv["dur"]: batch = 1
            for _ in range(batch):
                if len(self.zombies) >= cap: break
                self.spawn_z(self.wave_type(), wv["n"] >= 6 and random.random() < min(.18, .05 + wv["n"] * .006))
            wv["spawn"] = clamp(1.6 - wv["n"] * .09, .4, 1.6) / d["spawn"] * (2.2 if ba and wv["t"] > wv["dur"] else 1)
        if wv["t"] >= wv["dur"] and not ba: self.end_wave()
    # ---------- input ----------
    def move_input(self):
        k = pygame.key.get_pressed(); x = y = 0
        if k[pygame.K_w] or k[pygame.K_UP]: y -= 1
        if k[pygame.K_s] or k[pygame.K_DOWN]: y += 1
        if k[pygame.K_a] or k[pygame.K_LEFT]: x -= 1
        if k[pygame.K_d] or k[pygame.K_RIGHT]: x += 1
        m = math.hypot(x, y)
        if m > 1: x /= m; y /= m
        return x, y
    def r_mute(self): return pygame.Rect(self.W - 56, 14, 42, 42)
    def r_pause(self): return pygame.Rect(self.W - 106, 14, 42, 42)
    def r_lang(self): return pygame.Rect(self.W - 176, 14, 64, 42)
    def event(self, e):
        if e.type == pygame.QUIT: self.save(); return False
        if e.type == pygame.VIDEORESIZE: self.resize(e.w, e.h)
        if e.type == getattr(pygame, "WINDOWFOCUSLOST", -1) and self.state == "playing" and not self.dying: self.pause()
        if e.type == pygame.KEYDOWN:
            if e.key == pygame.K_m: self.muted = not self.muted; self.apply_mute(); self.save()
            elif e.key == pygame.K_l: self.pick_lang((LANG + 1) % 3)
            if self.state == "playing":
                if e.key in (pygame.K_SPACE, pygame.K_LSHIFT): self.dash()
                elif e.key in (pygame.K_e, pygame.K_q):
                    if self.p.ab_cd <= 0 and not self.dying: self.ability(self.p, True)
                elif e.key in (pygame.K_p, pygame.K_ESCAPE) and not self.dying: self.pause()
            elif self.state == "paused":
                if e.key in (pygame.K_p, pygame.K_ESCAPE, pygame.K_RETURN): self.resume()
            elif self.state == "revive":
                i = {pygame.K_1: 0, pygame.K_2: 1, pygame.K_3: 2, pygame.K_4: 3, pygame.K_5: 4,
                     pygame.K_6: 5, pygame.K_7: 6, pygame.K_8: 7, pygame.K_9: 8, pygame.K_0: 9}.get(e.key)
                if i is not None: self.do_revive(i)
                elif e.key == pygame.K_ESCAPE: self.cancel_revive()
            elif self.state == "levelup":
                i = {pygame.K_1: 0, pygame.K_2: 1, pygame.K_3: 2}.get(e.key)
                if i is not None and i < len(self.offers): self.choose(self.offers[i])
            elif self.state == "over":
                if e.key in (pygame.K_r, pygame.K_RETURN): self.start()
            elif self.state == "menu":
                if e.key == pygame.K_RETURN: self.start()
                i = {pygame.K_1: 0, pygame.K_2: 1, pygame.K_3: 2, pygame.K_4: 3, pygame.K_5: 4,
                     pygame.K_6: 5, pygame.K_7: 6, pygame.K_8: 7, pygame.K_9: 8, pygame.K_0: 9}.get(e.key)
                if i is not None: self.cls = i; self.save(); self.sfx("tick")
        if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
            pos = e.pos
            if self.r_mute().collidepoint(pos): self.muted = not self.muted; self.apply_mute(); self.save(); return True
            if self.r_lang().collidepoint(pos): self.pick_lang((LANG + 1) % 3); return True
            if self.state == "playing" and self.r_pause().collidepoint(pos) and not self.dying: self.pause(); return True
            if self.state == "menu":
                for b in self.lang_menu:
                    if b["rect"].collidepoint(pos): self.pick_lang(b["idx"]); return True
                if self.start_rect.collidepoint(pos): self.sfx("select"); self.start()
                for b in self.class_cards:
                    if b["rect"].collidepoint(pos): self.cls = b["idx"]; self.save(); self.sfx("tick")
                for b in self.diff_btn:
                    if b["rect"].collidepoint(pos): self.diff = b["idx"]; self.save(); self.sfx("tick")
            elif self.state == "revive":
                for c in self.rev_cards:
                    if c["rect"].collidepoint(pos): self.do_revive(c["idx"]); break
            elif self.state == "levelup":
                for c in self.cards:
                    if c["rect"].collidepoint(pos): self.choose(c["u"]); break
            elif self.state == "paused":
                for b in self.lang_pause:
                    if b["rect"].collidepoint(pos): self.pick_lang(b["idx"]); return True
                for b in self.pause_btn:
                    if b["rect"].collidepoint(pos):
                        self.sfx("tick")
                        if b["act"] == "resume": self.resume()
                        elif b["act"] == "restart": self.start()
                        else: self.to_menu()
            elif self.state == "over":
                for b in self.over_btn:
                    if b["rect"].collidepoint(pos):
                        self.sfx("tick")
                        if b["act"] == "restart": self.start()
                        else: self.to_menu()
        return True
    # ---------- update ----------
    def update(self, dt):
        self.time += dt; self.gt += dt; self.update_wave(dt)
        p, s = self.p, self.p.stats
        spd_mul = 1.5 if p.buff_t > 0 else 1.; rate_mul = 1.8 if p.buff_t > 0 else 1.
        mx, my = self.move_input()
        if p.flight_t > 0:
            p.flight_t -= dt; t = clamp(1 - p.flight_t / p.flight_dur, 0, 1)
            p.x = lerp(p.f_from[0], p.f_to[0], t); p.y = lerp(p.f_from[1], p.f_to[1], t)
            marks = (.22, .5, .78)
            while p.drops < 3 and t >= marks[p.drops]:
                self.bombs.append(dict(x=p.x, y=p.y, fall=0., dur=.55, dmg=100, rad=90, h=False))
                self.sfx("whistle", .5); p.drops += 1
            if random.random() < dt * 30: self.motes(p.x, p.y, 1, 18, (210, 210, 200))
            if p.flight_t <= 0:
                p.flight_t = 0.; self.shock(p.x, p.y, 150, 320, 20); self.ring(p.x, p.y, 150, AMBER, 5, .4)
                self.trauma = min(1, self.trauma + .35); self.sfx("boom", .5)
        else:
            p.vx += mx * 2400 * dt; p.vy += my * 2400 * dt; p.vx -= p.vx * 10 * dt; p.vy -= p.vy * 10 * dt
            if p.dash_t > 0:
                p.dash_t -= dt; p.vx = math.cos(p.dash_dir) * 760; p.vy = math.sin(p.dash_dir) * 760; p.ghost_t -= dt
                if p.ghost_t <= 0:
                    p.ghost_t = .03
                    self.part(t="ghost", x=p.x, y=p.y, aim=p.aim, life=.28, max=.28, layer=1, cls=p.C["id"])
            p.x = clamp(p.x + p.vx * dt * spd_mul, WALL + p.r, WORLD_W - WALL - p.r)
            p.y = clamp(p.y + p.vy * dt * spd_mul, WALL + p.r, WORLD_H - WALL - p.r)
            sp = math.hypot(p.vx, p.vy)
            if sp > 20: p.move_ang = math.atan2(p.vy, p.vx)
            p.walk += sp * dt * .055
        wx, wy = self.cursor(); p.aim = math.atan2(wy - p.y, wx - p.x)
        over = self.r_mute().collidepoint(self.mouse) or self.r_pause().collidepoint(self.mouse) or self.r_lang().collidepoint(self.mouse)
        firing = pygame.mouse.get_pressed()[0] and not self.dying and not over and p.flight_t <= 0
        if p.C["weapon"] in ("light", "santa"):
            was = p.beam; p.beam = firing
            b = s["bullets"]; p.beam_len, p.beam_arc = 300 + 46 * (b - 1), .62 + .07 * (b - 1)
            if firing:
                if not was:
                    self.sfx("flash" if p.C["weapon"] == "light" else "frost", .6); p.flash_t = .09
                    self.ring(p.x, p.y, 44, HOLY_L if p.C["weapon"] == "light" else SNOW, 3, .25)
                p.glow = min(1., p.glow + dt * 6); p.beam_tick -= dt
                itv = 1. / max(1., s["rate"] * rate_mul * 1.7); n = 0
                dmg = s["damage"] * (.46 if p.C["weapon"] == "light" else .34)
                while p.beam_tick <= 0 and n < 4:
                    self.cone_hit(p.x, p.y, p.aim, p.beam_len, p.beam_arc, dmg,
                                  "light" if p.C["weapon"] == "light" else "frost", s["knock"] * .3)
                    p.beam_tick += itv; n += 1
                if p.beam_tick < 0: p.beam_tick = 0.
                if random.random() < dt * 40:
                    dd = rand(40, p.beam_len); aa = p.aim + rand(-p.beam_arc / 2, p.beam_arc / 2)
                    px, py = p.x + math.cos(aa) * dd, p.y + math.sin(aa) * dd
                    if p.C["weapon"] == "light": self.motes(px, py, 1, 6, HOLY_L)
                    else: self.flakes(px, py, 1, 8)
            else: p.beam_tick = 0.; p.glow = max(0., p.glow - dt * 5)
            p.fire_cd = 0.
        else:
            p.beam = False; p.glow = max(0., p.glow - dt * 5); p.fire_cd -= dt; shots = 0
            while firing and p.fire_cd <= 0 and shots < 3:
                self.player_fire()
                if p.C["weapon"] == "airstrike": shots = 3
                else: p.fire_cd += 1 / (s["rate"] * rate_mul); shots += 1
            if p.fire_cd < 0: p.fire_cd = 0.
        for k in ("iframes", "hurt_t", "flash_t", "dash_cd", "ab_cd", "buff_t", "swing_t"):
            setattr(p, k, max(0., getattr(p, k) - dt))
        p.recoil = max(0., p.recoil - dt * 6); self.pandemic = max(0., self.pandemic - dt)
        if self.in_fort(p.x, p.y, 6):
            p.hp = min(p.maxhp, p.hp + 2.2 * dt)
            if random.random() < dt * 4: self.motes(p.x, p.y, 1, 16, SNOW)
        if s["regen"]: p.hp = min(p.maxhp, p.hp + s["regen"] * dt)
        if p.dash_cd == 0 and not p.dash_ready: p.dash_ready = True; self.sfx("ric", .5)
        cid = p.C["id"]
        if cid == "glacier" and random.random() < dt * 6: self.flakes(p.x, p.y, 1, 16)
        if cid == "venom" and random.random() < dt * 4: self.motes(p.x, p.y, 1, 14, VENOM)
        if cid == "mage" and random.random() < dt * 4: self.motes(p.x, p.y, 1, 16, MAGE)
        if cid == "priest" and random.random() < dt * 3: self.motes(p.x, p.y, 1, 16, HOLY)
        if cid == "santa" and random.random() < dt * 5: self.flakes(p.x, p.y, 1, 16)
        for i in range(len(self.forts) - 1, -1, -1):
            f = self.forts[i]; f["life"] -= dt; f["born"] += dt
            if random.random() < dt * 10: self.flakes(f["x"], f["y"], 1, int(f["r"] * .85))
            if f["life"] <= 0:
                self.flakes(f["x"], f["y"], 26, int(f["r"] * .8)); self.ring(f["x"], f["y"], f["r"], SNOW_D, 4, .5)
                self.float(f["x"], f["y"] - f["r"] - 20, tr("f_melt"), SNOW_D, 15); self.sfx("shatter", .4); self.forts.pop(i)
        for i in range(len(self.swings) - 1, -1, -1):
            self.swings[i]["t"] -= dt
            if self.swings[i]["t"] <= 0: self.swings.pop(i)
        for i in range(len(self.planes) - 1, -1, -1):
            pr = self.planes[i]; pr["t"] += dt
            if pr["t"] / pr["dur"] >= pr["drop"] and not pr["done"]:
                pr["done"] = True
                self.bombs.append(dict(x=pr["bx"], y=pr["by"], fall=0., dur=.6, dmg=pr["dmg"], rad=pr["rad"], h=pr["dmg"] >= 400))
                self.sfx("whistle", .8)
            if pr["t"] >= pr["dur"]: self.planes.pop(i)
        for i in range(len(self.bombs) - 1, -1, -1):
            b = self.bombs[i]; b["fall"] += dt
            if b["fall"] >= b["dur"]: self.bomb_boom(b); self.bombs.pop(i)
        for i in range(len(self.clouds) - 1, -1, -1):
            c = self.clouds[i]; c["life"] -= dt
            if c["life"] <= 0: self.clouds.pop(i); continue
            if random.random() < dt * 14: self.motes(c["x"], c["y"], 1, c["r"] * .8, VENOM)
            for z in self.near(c["x"], c["y"], c["r"] + 40):
                if not z.dead and math.hypot(z.x - c["x"], z.y - c["y"]) < c["r"] + z.r: self.poison(z, c["dps"], 2.6, True)
        for i in range(len(self.orbs) - 1, -1, -1):
            o = self.orbs[i]; o["life"] -= dt
            if o["life"] <= 0:
                self.sparks(o["x"], o["y"], 8, MAGE); self.orbs.pop(i); continue
            prog = clamp((o["max"] - o["life"]) / 2.2, 0, 1); o["r"] = 9 + 25 * prog; slow = 1 - .45 * prog
            o["x"] += o["vx"] * slow * dt; o["y"] += o["vy"] * slow * dt
            if random.random() < dt * 30: self.motes(o["x"], o["y"], 1, o["r"] * .7, MAGE)
            if o["x"] < WALL or o["x"] > WORLD_W - WALL or o["y"] < WALL or o["y"] > WORLD_H - WALL:
                self.sparks(o["x"], o["y"], 8, MAGE); self.orbs.pop(i); continue
            for z in self.near(o["x"], o["y"], o["r"] + 46):
                if z.dead or id(z) in o["hit"]: continue
                if math.hypot(z.x - o["x"], z.y - o["y"]) < o["r"] + z.r:
                    o["hit"].add(id(z)); self.hurt_z(z, o["dmg"] * (o["r"] / 9), math.atan2(z.y - o["y"], z.x - o["x"]), knock=90 + o["r"] * 4)
                    self.sparks(z.x, z.y, 5, MAGE)
                    if gate("oh", .06): self.sfx("hit", .7)
        for i in range(len(self.shots) - 1, -1, -1):
            b = self.shots[i]; b.life -= dt
            if b.life <= 0: self.shots.pop(i); continue
            if b.kind == "snow" and random.random() < dt * 30: self.flakes(b.x, b.y, 1, 4)
            gone = False
            for _ in range(2):
                b.x += b.vx * dt / 2; b.y += b.vy * dt / 2
                if b.x < WALL or b.x > WORLD_W - WALL or b.y < WALL or b.y > WORLD_H - WALL:
                    self.sparks(clamp(b.x, WALL, WORLD_W - WALL), clamp(b.y, WALL, WORLD_H - WALL), 3, (255, 212, 121)); gone = True; break
                for z in self.near(b.x, b.y, 42):
                    if z.dead or id(z) in b.hit: continue
                    if math.hypot(b.x - z.x, b.y - z.y) < z.r + 5:
                        b.hit.add(id(z)); a = math.atan2(b.vy, b.vx)
                        if b.kind == "snow":
                            self.frost_hit(z, 2, b.dmg, a, b.knock); self.flakes(z.x, z.y, 4, z.r)
                        else:
                            if s["explosive"] and not b.exploded: b.exploded = True; self.explode(b.x, b.y)
                            if b.kind == "dart": self.poison(z, 3 + s["damage"] * .25, 2.5, False)
                            if b.kind == "venom": self.poison(z, 5 + s["damage"] * .55, 5., True); self.motes(z.x, z.y, 3, z.r, VENOM)
                            if b.kind == "cryo" and z.freeze_t <= 0:
                                z.slow_t = max(z.slow_t, 1.4); z.chill_t = 3; z.chill += 1
                                if z.chill >= 4: self.freeze(z, 1.6)
                            self.hurt_z(z, b.dmg, a, b.crit, b.knock)
                        if b.pierce > 0: b.pierce -= 1
                        elif b.bounce > 0:
                            tgt, bd = None, 280
                            for zz in self.near(b.x, b.y, 280):
                                if zz.dead or id(zz) in b.hit: continue
                                d = math.hypot(zz.x - b.x, zz.y - b.y)
                                if d < bd: bd, tgt = d, zz
                            if tgt:
                                b.bounce -= 1; na = math.atan2(tgt.y - b.y, tgt.x - b.x); sp2 = math.hypot(b.vx, b.vy)
                                b.vx, b.vy = math.cos(na) * sp2, math.sin(na) * sp2; self.sparks(b.x, b.y, 3, CYAN); self.sfx("ric")
                            else: gone = True
                        else: gone = True
                        break
                if gone: break
            if gone: self.shots.pop(i)
        for i in range(len(self.acids) - 1, -1, -1):
            a = self.acids[i]; a["life"] -= dt; a["x"] += a["vx"] * dt; a["y"] += a["vy"] * dt
            if random.random() < .35: self.part(t="acid", x=a["x"], y=a["y"], vx=0, vy=0, life=.3, max=.3, size=rand(2, 4), layer=0)
            dead = a["life"] <= 0 or a["x"] < WALL or a["x"] > WORLD_W - WALL or a["y"] < WALL or a["y"] > WORLD_H - WALL
            if not dead:
                for f in self.forts:
                    if math.hypot(a["x"] - f["x"], a["y"] - f["y"]) < f["r"] + 9:
                        dead = True; self.sparks(a["x"], a["y"], 5, SNOW); break
            if not dead and not self.dying and math.hypot(a["x"] - p.x, a["y"] - p.y) < p.r + 7:
                self.hurt_player(12, math.atan2(a["vy"], a["vx"]), "spitter"); dead = True
            if not dead:
                for m in self.minions:
                    if math.hypot(a["x"] - m.x, a["y"] - m.y) < m.r + 7:
                        m.hp -= 10; m.flash = 1; self.sparks(m.x, m.y, 4, VIOLET); dead = True; break
            if dead: self.stamp(a["x"], a["y"], rand(6, 10), (96, 13, 19), 60); self.acids.pop(i)
        for i in range(len(self.zombies) - 1, -1, -1):
            z = self.zombies[i]
            if z.dead: self.zombies.pop(i); continue
            for k in ("flash", "slow_t", "atk", "stun_t", "freeze_t", "chill_t", "hit_cd"):
                setattr(z, k, max(0., getattr(z, k) - dt * (5 if k == "flash" else 1)))
            if z.chill_t <= 0: z.chill = 0
            if z.convert_t > 0:
                z.convert_t -= dt
                if random.random() < dt * 14: self.flakes(z.x, z.y, 1, z.r)
                if z.convert_t <= 0:
                    if self.to_snow(z): self.zombies.pop(i); continue
                    z.convert_t = 0.
            if z.nova_t > 0:
                z.nova_t = max(0., z.nova_t - dt); z.nova_tick -= dt
                while z.nova_tick <= 0 and z.nova_n < 10 and not z.dead:
                    self.nova_tick(z, z.nova_dmg); z.nova_dmg *= 2; z.nova_n += 1; z.nova_tick += 1.
                if z.dead: self.zombies.pop(i); continue
                if z.nova_t <= 0 or z.nova_n >= 10: z.nova_t = 0.; z.nova_dmg = 0
            frozen = z.freeze_t > 0
            if frozen and random.random() < dt * 1.4: self.flakes(z.x, z.y - z.r * .4, 1, z.r * .7)
            if z.poison_t > 0:
                z.poison_t -= dt; z.hp -= z.poison_dps * dt; z.ptick -= dt
                if z.ptick <= 0:
                    z.ptick = .55; self.motes(z.x, z.y, 1, z.r * .8, VENOM if z.contagious else TOXIC)
                    if gate("ps", .6): self.float(z.x, z.y - z.r - 4, str(round(z.poison_dps * .55)), VENOM if z.contagious else TOXIC, 11)
                if z.contagious:
                    z.inf_cd -= dt
                    if z.inf_cd <= 0:
                        z.inf_cd = .55; rad = 78 * (1.6 if self.pandemic > 0 else 1)
                        for o in self.near(z.x, z.y, rad + 30):
                            if o is z or o.dead: continue
                            if math.hypot(o.x - z.x, o.y - z.y) < rad + o.r:
                                if o.poison_t < z.poison_t - .2 or o.poison_dps < z.poison_dps or not o.contagious:
                                    self.poison(o, z.poison_dps, z.poison_t, True); o.inf_cd = .55
                                    self.link(z.x, z.y, o.x, o.y, VENOM)
                if z.poison_t <= 0: z.contagious = False; z.poison_dps = 0.
                if z.hp <= 0: self.kill_z(z, rand(0, TAU)); self.zombies.pop(i); continue
            slowf = max(.26, .55 - .08 * (s["frost"] - 1)) if z.slow_t > 0 else 1.
            tx, ty, ref = p.x, p.y, None; bd = math.hypot(p.x - z.x, p.y - z.y)
            for m in self.minions:
                d2 = math.hypot(m.x - z.x, m.y - z.y)
                if d2 < bd: bd, tx, ty, ref = d2, m.x, m.y, m
            dx, dy = tx - z.x, ty - z.y; d = math.hypot(dx, dy) or 1; z.ang = math.atan2(dy, dx)
            mvx, mvy = dx / d, dy / d; sp = z.spd * slowf * (0 if (z.stun_t > 0 or frozen) else 1)
            strafe = math.sin(self.gt * 1.7 + z.seed) * .35; px, py = -mvy, mvx
            mvx += px * strafe; mvy += py * strafe
            if frozen: mvx = mvy = 0.
            elif z.stun_t <= 0:
                if z.type == "spitter":
                    if d < 260: mvx, mvy = -dx / d, -dy / d
                    elif d < 400:
                        sg = 1 if math.sin(z.seed) > 0 else -1; mvx, mvy = px * sg, py * sg; sp *= .6
                    z.spit_t -= dt; z.charge = 1 - z.spit_t / .5 if 0 < z.spit_t <= .5 else 0.
                    if z.spit_t <= 0 and d < 560:
                        txx, tyy = (tx + p.vx * .25, ty + p.vy * .25) if ref is None else (tx, ty)
                        ta = math.atan2(tyy - z.y, txx - z.x)
                        self.acids.append(dict(x=z.x + math.cos(ta) * z.r, y=z.y + math.sin(ta) * z.r,
                                               vx=math.cos(ta) * 270, vy=math.sin(ta) * 270, life=2.4))
                        z.spit_t = rand(2.4, 3.1); self.sfx("spit")
                if z.type == "boss":
                    if z.windup > 0:
                        z.windup -= dt; sp = 0.
                        if z.windup <= 0: z.charge_t = .75; z.charge_dir = math.atan2(ty - z.y, tx - z.x); self.sfx("roar")
                    elif z.charge_t > 0:
                        z.charge_t -= dt; mvx, mvy = math.cos(z.charge_dir), math.sin(z.charge_dir); sp = 430
                        if random.random() < .4: self.smoke(z.x, z.y, 1)
                        if z.charge_t <= 0: z.exhaust = .8
                    elif z.exhaust > 0: z.exhaust -= dt; sp *= .35
                    else:
                        z.boss_t -= dt
                        if z.boss_t <= 0 and d < 700: z.windup = .7; z.boss_t = rand(5, 8); self.trauma = min(1, self.trauma + .2)
            sx = sy = 0.
            for o in self.near(z.x, z.y, z.r + 30):
                if o is z or o.dead: continue
                ddx, ddy = z.x - o.x, z.y - o.y; dd = math.hypot(ddx, ddy); mn = z.r + o.r - 4
                if 0 < dd < mn: f = (mn - dd) / mn; sx += ddx / dd * f; sy += ddy / dd * f
            if frozen: sx *= .25; sy *= .25
            z.kx -= z.kx * 8 * dt; z.ky -= z.ky * 8 * dt
            z.x = clamp(z.x + (mvx * sp + z.kx + sx * 90) * dt, WALL + z.r, WORLD_W - WALL - z.r)
            z.y = clamp(z.y + (mvy * sp + z.ky + sy * 90) * dt, WALL + z.r, WORLD_H - WALL - z.r)
            self.fort_block(z)
            z.x = clamp(z.x, WALL + z.r, WORLD_W - WALL - z.r); z.y = clamp(z.y, WALL + z.r, WORLD_H - WALL - z.r)
            if not frozen: z.phase += dt * (sp * .09 + 2)
            if z.stun_t <= 0 and not frozen and d < z.r + (ref.r if ref else p.r) - 2:
                if ref is not None:
                    if z.hit_cd <= 0:
                        z.hit_cd = .8; ref.hp -= z.dmg * .55; ref.flash = 1; z.atk = 1
                        col = MAGE if ref.kind == "ally" else SNOW if ref.kind == "snow" else HOLY
                        self.sparks(ref.x, ref.y, 4, col)
                        if gate("ah", .12): self.sfx("hit", .5)
                elif not self.dying:
                    self.hurt_player(z.dmg, math.atan2(p.y - z.y, p.x - z.x), z.type); z.atk = 1
                z.kx -= dx / d * 140; z.ky -= dy / d * 140
        for i in range(len(self.minions) - 1, -1, -1):
            m = self.minions[i]
            m.flash = max(0., m.flash - dt * 5); m.atk_cd = max(0., m.atk_cd - dt)
            m.ab_cd = max(0., m.ab_cd - dt); m.buff_t = max(0., m.buff_t - dt)
            m.ab_flash = max(0., m.ab_flash - dt); m.heal_cd = max(0., m.heal_cd - dt)
            if m.hp <= 0:
                col = MAGE if m.kind == "ally" else SNOW if m.kind == "snow" else HOLY
                key = "f_ad" if m.kind == "ally" else "f_sd" if m.kind == "snow" else "f_hd"
                self.sparks(m.x, m.y, 14, col); self.ring(m.x, m.y, m.r * 2.4, col, 3, .45)
                if m.kind == "snow": self.flakes(m.x, m.y, 18, m.r + 8); self.stamp(m.x, m.y, m.r * 1.4, (214, 238, 252), 52)
                else: self.motes(m.x, m.y, 10, m.r, col)
                self.float(m.x, m.y - m.r - 12, tr(key), col, 13); self.sfx("death", .6); self.minions.pop(i); continue
            if self.in_fort(m.x, m.y, 4): m.hp = min(m.maxhp, m.hp + 1.7 * dt)
            tgt, bd = self.nearest(m.x, m.y); mvx = mvy = 0.
            if tgt is not None:
                m.ang = math.atan2(tgt.y - m.y, tgt.x - m.x); ax, ay = math.cos(m.ang), math.sin(m.ang)
                if m.kind == "ally":
                    if bd < m.r + tgt.r + 2:
                        if m.atk_cd <= 0:
                            m.atk_cd = .6; self.hurt_z(tgt, m.dmg, m.ang, knock=170); self.sparks(tgt.x, tgt.y, 5, MAGE)
                    else: mvx, mvy = ax, ay
                else:
                    if bd < m.keep - 40: mvx, mvy = -ax, -ay
                    elif bd > m.keep + 70: mvx, mvy = ax, ay
                    else: mvx, mvy = -ay * m.strafe, ax * m.strafe
                    if bd < m.keep + 140 and m.atk_cd <= 0:
                        m.flash = .3
                        if m.kind == "snow":
                            m.atk_cd = clamp(1.15 - m.r * .012, .55, 1.15); aa = m.ang + rand(-.05, .05)
                            self.shots.append(Shot(m.x + ax * m.r, m.y + ay * m.r, math.cos(aa) * 440, math.sin(aa) * 440,
                                                   m.dmg, SNOW, .8, 45, "snow"))
                            self.flakes(m.x + ax * m.r, m.y + ay * m.r, 2, 5)
                            if gate("sb", .06): self.sfx("snowball", .4)
                        else:
                            m.atk_cd = m.C["acd"] / (1.8 if m.buff_t > 0 else 1.)
                            self.shoot(m.x, m.y, m.ang, m.C["weapon"], m.dmg, 1, 0, 0, 0., .55)
                    if random.random() < dt * .3: m.strafe *= -1
            else:
                dp0 = math.hypot(p.x - m.x, p.y - m.y); m.ang = math.atan2(p.y - m.y, p.x - m.x)
                if dp0 > 100: mvx, mvy = math.cos(m.ang), math.sin(m.ang)
            dp = math.hypot(p.x - m.x, p.y - m.y)
            if dp > 540:
                aa = math.atan2(p.y - m.y, p.x - m.x); mvx, mvy = math.cos(aa), math.sin(aa)
            if m.kind == "human" and m.ab_cd <= 0:
                cid = m.C["id"]; ready = False
                if cid == "medic":
                    hurt = any(u.hp < u.maxhp * .75 for u in self.minions if u is not m)
                    ready = (p.hp < p.maxhp * .8 and dp < 320) or hurt or (tgt is not None and bd < 330)
                elif cid == "mage": ready = self.count("ally") < CAP_ALLY and tgt is not None and bd < 340
                elif cid in ("priest", "santa"): ready = tgt is not None and bd < 380
                elif cid in ("glacier", "airborne", "venom"): ready = tgt is not None and bd < 430
                else: ready = tgt is not None and bd < 270
                if ready: self.ability(m, False)
            if m.kind == "human" and m.C["id"] == "medic" and m.heal_cd <= 0 and dp < 170 and p.hp < p.maxhp:
                m.heal_cd = 3.; p.hp = min(p.maxhp, p.hp + 6); self.link(m.x, m.y, p.x, p.y, CYAN); self.float(p.x, p.y - 30, "+6", TOXIC, 13)
            sx = sy = 0.
            for o in self.near(m.x, m.y, m.r + 30):
                if o.dead: continue
                ddx, ddy = m.x - o.x, m.y - o.y; dd = math.hypot(ddx, ddy); mn = m.r + o.r - 2
                if 0 < dd < mn: f = (mn - dd) / mn; sx += ddx / dd * f; sy += ddy / dd * f
            for o in self.minions:
                if o is m: continue
                ddx, ddy = m.x - o.x, m.y - o.y; dd = math.hypot(ddx, ddy); mn = m.r + o.r
                if 0 < dd < mn: f = (mn - dd) / mn; sx += ddx / dd * f; sy += ddy / dd * f
            m.kx -= m.kx * 8 * dt; m.ky -= m.ky * 8 * dt
            spd = m.spd * (1.5 if m.buff_t > 0 else 1.)
            m.x = clamp(m.x + (mvx * spd + m.kx + sx * 95) * dt, WALL + m.r, WORLD_W - WALL - m.r)
            m.y = clamp(m.y + (mvy * spd + m.ky + sy * 95) * dt, WALL + m.r, WORLD_H - WALL - m.r)
            m.phase += dt * (math.hypot(mvx, mvy) * spd * .08 + 1.8)
            if m.kind == "snow":
                if random.random() < dt * 2.5: self.flakes(m.x, m.y - m.r * .5, 1, m.r * .7)
            elif random.random() < dt * 2.5:
                self.motes(m.x, m.y - m.r * .6, 1, m.r * .7, MAGE if m.kind == "ally" else HOLY)
        for i in range(len(self.gems) - 1, -1, -1):
            g = self.gems[i]; d = math.hypot(g[0] - p.x, g[1] - p.y) or 1
            if d < s["magnet"]:
                pull = lerp(700, 240, d / s["magnet"])
                g[4] = lerp(g[4], (p.x - g[0]) / d * pull, dt * 8); g[5] = lerp(g[5], (p.y - g[1]) / d * pull, dt * 8)
            else: g[4] *= 1 - dt * 4; g[5] *= 1 - dt * 4
            g[0] += g[4] * dt; g[1] += g[5] * dt
            if d < 20:
                self.gems.pop(i); p.xp += g[2]; self.gem_pitch = min(7, self.gem_pitch + 1); self.gem_pt = .8
                if AUDIO and not self.muted: GEMS[self.gem_pitch].play()
                self.sparks(g[0], g[1], 4, TOXIC); self.float(g[0], g[1] - 10, f"+{g[2]}", TOXIC, 10)
        self.gem_pt -= dt
        if self.gem_pt <= 0: self.gem_pitch = 0
        for i in range(len(self.meds) - 1, -1, -1):
            m = self.meds[i]; d = math.hypot(m[0] - p.x, m[1] - p.y)
            if d < s["magnet"] * .8: m[0] = lerp(m[0], p.x, dt * 6); m[1] = lerp(m[1], p.y, dt * 6)
            if d < 24:
                self.meds.pop(i); h = min(30, p.maxhp - p.hp); p.hp += h
                self.float(p.x, p.y - 26, f"+{round(h)}", TOXIC, 15); self.toast(tr("t_med", round(h))); self.sfx("medkit")
        self.update_parts(dt); self.chain_t -= dt
        if self.chain_t <= 0: self.chain = 0
        self.hint -= dt; self.hb -= dt
        self.pulse_fx = max(0., self.pulse_fx - dt); self.freeze_fx = max(0., self.freeze_fx - dt)
        if p.hp / p.maxhp < .3 and self.hb <= 0 and not self.dying: self.hb = 1.05; self.sfx("heart")
        self.moan -= dt
        if self.moan <= 0:
            self.moan = rand(7, 15)
            if AUDIO and not self.muted: random.choice(MOANS).play()
        if not self.dying and p.xp >= p.xp_next:
            p.xp -= p.xp_next; p.level += 1; p.xp_next = Player.need(p.level); p.hp = min(p.maxhp, p.hp + 8); self.level_up()
    def update_parts(self, dt):
        for i in range(len(self.parts) - 1, -1, -1):
            q = self.parts[i]; q["life"] -= dt
            if q["life"] <= 0:
                if q["t"] == "blood": self.stamp(q["x"], q["y"], q["size"] * .8, (96, 13, 19), 90)
                self.parts.pop(i); continue
            t = q["t"]
            if t in ("blood", "spark", "acid"):
                q["x"] += q["vx"] * dt; q["y"] += q["vy"] * dt; q["vx"] *= 1 - dt * 5; q["vy"] *= 1 - dt * 5
            elif t == "flake":
                q["x"] += q["vx"] * dt; q["y"] += q["vy"] * dt + 14 * dt; q["vx"] *= 1 - dt * 1.6; q["vy"] *= 1 - dt * 1.6
            elif t == "mote":
                q["x"] += q["vx"] * dt; q["y"] += q["vy"] * dt; q["vx"] *= 1 - dt * 1.2; q["vy"] *= 1 - dt * .6
            elif t == "smoke": q["x"] += q["vx"] * dt; q["y"] += q["vy"] * dt; q["size"] += dt * 14
        for i in range(len(self.floats) - 1, -1, -1):
            f = self.floats[i]; f["life"] -= dt; f["y"] -= 42 * dt
            if f["life"] <= 0: self.floats.pop(i)
    def update_menu(self, dt):
        self.gt += dt
        for z in self.zombies:
            if math.hypot(z.wx - z.x, z.wy - z.y) < 30: z.wx, z.wy = rand(300, WORLD_W - 300), rand(300, WORLD_H - 300)
            z.ang = math.atan2(z.wy - z.y, z.wx - z.x)
            z.x += math.cos(z.ang) * z.spd * dt; z.y += math.sin(z.ang) * z.spd * dt; z.phase += dt * 3
        self.cam[0] = WORLD_W / 2 + math.sin(self.gt * .07) * 340; self.cam[1] = WORLD_H / 2 + math.cos(self.gt * .05) * 220
        self.moan -= dt
        if self.moan <= 0:
            self.moan = rand(6, 12)
            if AUDIO and not self.muted: random.choice(MOANS).play()
        self.update_parts(dt)
    # ---------- render ----------
    def draw_beam(self, ox, oy, ang, length, arc, glow, col):
        sc = self.sc; core = HOLY_L if col == HOLY else (245, 252, 255)
        for wf, cf in ((1., .2), (.72, .3), (.44, .46), (.2, .7)):
            pts = [(ox, oy)] + [(ox + math.cos(ang - arc * wf / 2 + arc * wf * k / 14) * length,
                                 oy + math.sin(ang - arc * wf / 2 + arc * wf * k / 14) * length) for k in range(15)]
            pygame.draw.polygon(sc, mix(BG, col, cf * glow), pts)
        pygame.draw.line(sc, mix(BG, core, .85 * glow), (ox, oy), (ox + math.cos(ang) * length * .96, oy + math.sin(ang) * length * .96), 3)
        pygame.draw.circle(sc, mix(BG, core, .9 * glow), (int(ox), int(oy)), int(10 + 4 * glow))
    def draw_fort(self, f, layer):
        sc = self.sc; x, y = self.w2s(f["x"], f["y"]); r = f["r"]
        fade = min(1., f["born"] * 3) * min(1., clamp(f["life"] / f["max"], 0, 1) * 4 + .15)
        if x < -r - 160 or x > self.W + r + 160 or y < -r - 160 or y > self.H + r + 160: return
        if layer == 0:
            pygame.draw.circle(sc, mix(BG, (196, 224, 242), .16 * fade), (int(x), int(y)), int(r))
            pygame.draw.circle(sc, mix(BG, SNOW, .1 * fade), (int(x), int(y)), int(r * .62))
            return
        blocks = max(16, int(TAU * r / 27))
        for k in range(blocks):
            a = k / blocks * TAU
            if abs(angdiff(a, f["gate"])) < .3: continue
            bx, by = x + math.cos(a) * r, y + math.sin(a) * r
            ca, sa = math.cos(a), math.sin(a)
            T = lambda px, py: (bx + px * ca - py * sa, by + px * sa + py * ca)
            body = [T(-8, -13), T(8, -13), T(8, 13), T(-8, 13)]
            pygame.draw.polygon(sc, mix(BG, (176, 204, 224), .92 * fade), body)
            pygame.draw.polygon(sc, mix(BG, (104, 138, 166), .95 * fade), body, 2)
            pygame.draw.polygon(sc, mix(BG, (226, 242, 252), .75 * fade), [T(-8, -13), T(8, -13), T(8, -7), T(-8, -7)])
        ga = f["gate"]
        for sgn in (-1, 1):
            a = ga + sgn * .3; px, py = x + math.cos(a) * r, y + math.sin(a) * r
            pygame.draw.circle(sc, mix(BG, (216, 236, 250), .95 * fade), (int(px), int(py)), 11)
            pygame.draw.circle(sc, mix(BG, (104, 138, 166), .95 * fade), (int(px), int(py)), 11, 2)
            tx, ty = x + math.cos(a) * (r + 16), y + math.sin(a) * (r + 16)
            fl = .7 + .3 * math.sin(self.rt * 9 + sgn)
            pygame.draw.circle(sc, mix(BG, AMBER, .5 * fade * fl), (int(tx), int(ty)), 10)
            pygame.draw.circle(sc, mix(BG, HOLY, .95 * fade * fl), (int(tx), int(ty)), 4)
        rect = pygame.Rect(x - r - 20, y - r - 20, (r + 20) * 2, (r + 20) * 2)
        pygame.draw.arc(sc, mix(BG, SNOW, .85 * fade), rect, -math.pi / 2, -math.pi / 2 + TAU * clamp(f["life"] / f["max"], 0, 1), 3)
    def draw_snow(self, m):
        x, y = self.w2s(m.x, m.y)
        if x < -140 or x > self.W + 140 or y < -140 or y > self.H + 140: return
        sc = self.sc; r = m.r; a = m.ang; ca, sa = math.cos(a), math.sin(a); bob = math.sin(m.phase) * r * .05
        pygame.draw.ellipse(sc, (6, 8, 5), (x - r * .95, y + r * .2, r * 1.9, r * .85))
        pygame.draw.circle(sc, (238, 246, 252), (int(x), int(y + bob)), int(r))
        pygame.draw.circle(sc, (178, 206, 228), (int(x), int(y + bob)), int(r), 2)
        for sgn in (-1, 1):
            ax, ay = x - sa * r * .9 * sgn, y + ca * r * .9 * sgn
            ex, ey = ax - sa * r * .75 * sgn + ca * r * .2, ay + ca * r * .75 * sgn + sa * r * .2
            pygame.draw.line(sc, (96, 74, 48), (ax, ay), (ex, ey), 2)
        hx, hy = x + ca * r * .52, y + sa * r * .52 + bob
        pygame.draw.circle(sc, (248, 252, 255), (int(hx), int(hy)), int(r * .56))
        pygame.draw.circle(sc, (186, 212, 232), (int(hx), int(hy)), int(r * .56), 2)
        pygame.draw.arc(sc, m.scarf, pygame.Rect(x - r * .8, y - r * .8 + bob, r * 1.6, r * 1.6), a - 1.1, a + 1.1, max(2, int(r * .22)))
        for sgn in (-1, 1):
            pygame.draw.circle(sc, (28, 32, 38), (int(hx + math.cos(a + sgn * .55) * r * .3), int(hy + math.sin(a + sgn * .55) * r * .3)), max(1, int(r * .11)))
        pygame.draw.polygon(sc, CARROT, [(hx + ca * r * 1.05, hy + sa * r * 1.05), (hx - sa * r * .14, hy + ca * r * .14), (hx + sa * r * .14, hy - ca * r * .14)])
        if m.tier >= 2:
            bx, by = hx - ca * r * .35, hy - sa * r * .35
            pygame.draw.polygon(sc, XMAS, [(bx - sa * r * .4, by + ca * r * .4), (bx + sa * r * .4, by - ca * r * .4), (bx - ca * r * .75, by - sa * r * .75)])
        w = r * 2; pygame.draw.rect(sc, (8, 11, 6), (x - w / 2, y - r - 12, w, 4))
        pygame.draw.rect(sc, SNOW, (x - w / 2, y - r - 12, w * clamp(m.hp / m.maxhp, 0, 1), 4))
        if m.tier >= 1: txt(sc, "★" * m.tier, 11, SNOW_D, (x, y - r - 22), "center", False)
    def draw_minion(self, m):
        x, y = self.w2s(m.x, m.y)
        if x < -150 or x > self.W + 150 or y < -150 or y > self.H + 150: return
        if m.kind == "snow": self.draw_snow(m); return
        sc = self.sc
        pygame.draw.ellipse(sc, (6, 8, 5), (x - m.r * .95, y + m.r * .35 - m.r * .5, m.r * 1.9, m.r))
        idx = int((math.degrees(m.ang) % 360) // 10) % ANG
        if m.kind == "ally":
            col = MAGE
            pygame.draw.circle(sc, mix(BG, col, .55 + .2 * math.sin(self.rt * 3 + m.seed)), (int(x), int(y)), int(m.r + 6), 2)
            spr = tinted(ZSPR[m.ztype][m.elite][int(m.phase) % FR][idx], (255, 150, 255))
            if m.flash > .4: spr = white(spr)
            sc.blit(spr, (x - spr.get_width() // 2, y - spr.get_height() // 2))
            ry = y - m.r - 13 + math.sin(self.rt * 3 + m.seed) * 2
            pygame.draw.polygon(sc, MAGE, [(x, ry - 5), (x + 5, ry + 3), (x - 5, ry + 3)])
        else:
            C = m.C; col = C["col"]
            glow = .45 + .2 * math.sin(self.rt * 3 + m.seed) + (.4 if m.ab_flash > 0 else 0)
            pygame.draw.circle(sc, mix(BG, HOLY, min(1, glow)), (int(x), int(y)), m.r + 7, 2)
            if m.buff_t > 0: pygame.draw.circle(sc, mix(BG, CYAN, .7), (int(x), int(y)), m.r + 11, 1)
            spr = PSPR[C["id"]][idx]
            if m.flash > .2: spr = white(spr)
            sc.blit(spr, (x - spr.get_width() // 2, y - spr.get_height() // 2))
            hy = y - 27 + math.sin(self.rt * 2.6 + m.seed) * 1.5
            pygame.draw.ellipse(sc, HOLY_L, (x - 9, hy - 3, 18, 6), 2)
            txt(sc, loc(C["name"]), 12, col, (x, y - m.r - 26), "center")
            rdy = m.ab_cd <= 0
            pygame.draw.circle(sc, col if rdy else (60, 66, 52), (int(x + 22), int(y - m.r - 13)), 4)
        w = max(30, m.r * 2); pygame.draw.rect(sc, (8, 11, 6), (x - w / 2, y - m.r - 15, w, 4))
        pygame.draw.rect(sc, col, (x - w / 2, y - m.r - 15, w * clamp(m.hp / m.maxhp, 0, 1), 4))
    def draw_zombie(self, z):
        x, y = self.w2s(z.x, z.y)
        if x < -140 or x > self.W + 140 or y < -140 or y > self.H + 140: return
        sc = self.sc
        pygame.draw.ellipse(sc, (6, 8, 5), (x - z.r * .95, y + z.r * .35 - z.r * .5, z.r * 1.9, z.r))
        if z.elite: pygame.draw.circle(sc, AMBER, (int(x), int(y)), int(z.r + 5), 2)
        if z.type == "boss":
            pygame.draw.circle(sc, mix(BG, BLOOD, .4 + .2 * math.sin(self.gt * 4)), (int(x), int(y)), int(z.r + 9), 3)
            if z.windup > 0: pygame.draw.circle(sc, mix(BG, BLOOD, .5), (int(x), int(y)), int(z.r * 1.15), 4)
        spr = ZSPR[z.type][z.elite][int(z.phase) % FR][int((math.degrees(z.ang) % 360) // 10) % ANG]
        frozen = z.freeze_t > 0
        if z.flash > .4: spr = white(spr)
        elif frozen: spr = tinted(spr, (165, 220, 255))
        elif z.poison_t > 0: spr = tinted(spr, (160, 255, 130) if z.contagious else (150, 255, 140))
        sc.blit(spr, (x - spr.get_width() // 2, y - spr.get_height() // 2))
        if frozen:
            sh = iceshell(z.r); sc.blit(sh, (x - sh.get_width() // 2, y - sh.get_height() // 2))
            if z.nova_t > 0 and z.nova_dmg >= 4: txt(sc, str(int(z.nova_dmg)), 14, ICE_L, (x, y - z.r - 20), "center")
            if z.convert_t > 0:
                pr = 1 - z.convert_t / .85
                pygame.draw.circle(sc, SNOW, (int(x), int(y)), int(z.r + 8 + 6 * pr), 2)
                txt(sc, tr("f_ing"), 12, SNOW, (x, y - z.r - 34), "center")
        elif z.chill > 0:
            pygame.draw.circle(sc, mix(BG, SNOW, .6), (int(x), int(y)), int(z.r + 3), 1)
            for k in range(min(8, z.chill)):
                a = self.rt * 1.5 + k * TAU / max(4, min(8, z.chill))
                pygame.draw.circle(sc, SNOW, (int(x + math.cos(a) * (z.r + 5)), int(y + math.sin(a) * (z.r + 5))), 2)
        if z.stun_t > 0 and not frozen:
            for k in range(3):
                a = self.rt * 4 + k * 2.09; sx, sy = x + math.cos(a) * 13, y - z.r - 9 + math.sin(a) * 4
                pygame.draw.circle(sc, AMBER, (int(sx), int(sy)), 2)
        if z.poison_t > 0 and not frozen: pygame.draw.circle(sc, VENOM if z.contagious else TOXIC, (int(x), int(y)), int(z.r + 4), 1)
        if z.hp < z.maxhp and z.type != "boss":
            w = z.r * 2; pygame.draw.rect(sc, (8, 11, 6), (x - w / 2, y - z.r - 11, w, 4))
            pygame.draw.rect(sc, ICE if frozen else AMBER if z.elite else BLOOD,
                             (x - w / 2, y - z.r - 11, w * clamp(z.hp / z.maxhp, 0, 1), 4))
    def draw_player(self):
        p = self.p; x, y = self.w2s(p.x, p.y); cid = p.C["id"]; sc = self.sc
        pygame.draw.ellipse(sc, (6, 8, 5), (x - 15, y - 3, 30, 16))
        step = math.sin(p.walk) * 5; ca, sa = math.cos(p.move_ang), math.sin(p.move_ang)
        for sg, st in ((-1, step), (1, -step)):
            pygame.draw.ellipse(sc, (38, 43, 32), (x + ca * st - sa * 6 * sg - 5, y + sa * st + ca * 6 * sg - 3.4, 10, 7))
        spr = PSPR[cid][int((math.degrees(p.aim) % 360) // 10) % ANG]
        if p.hurt_t > .1: spr = white(spr)
        if p.iframes > 0 and p.dash_t <= 0 and p.flight_t <= 0:
            spr = spr.copy(); spr.set_alpha(140 + int(115 * math.sin(self.rt * 30)))
        kx, ky = -math.cos(p.aim) * p.recoil * 3, -math.sin(p.aim) * p.recoil * 3
        sc.blit(spr, (x - spr.get_width() // 2 + kx, y - spr.get_height() // 2 + ky))
        if cid == "tank":
            a = p.swing_ang - 1.05 + 2.1 * (1 - p.swing_t / .22) if p.swing_t > 0 else p.aim + .55
            hx, hy = x + math.cos(a) * 34, y + math.sin(a) * 34
            pygame.draw.line(sc, (70, 52, 32), (x + math.cos(a) * 10, y + math.sin(a) * 10), (hx, hy), 5)
            pa = a + math.pi / 2; px, py = math.cos(pa) * 9, math.sin(pa) * 9
            pygame.draw.polygon(sc, (130, 136, 120), [(hx + px, hy + py), (hx - px, hy - py),
                                                       (hx - px + math.cos(a) * 12, hy - py + math.sin(a) * 12),
                                                       (hx + px + math.cos(a) * 12, hy + py + math.sin(a) * 12)])
        if cid in ("glacier", "venom", "mage", "priest", "santa"):
            col = {"glacier": ICE, "venom": VENOM, "mage": MAGE, "priest": HOLY, "santa": SNOW}[cid]
            ox, oy = x + math.cos(p.aim) * 30, y + math.sin(p.aim) * 30
            pygame.draw.circle(sc, mix(BG, col, .5 + .2 * math.sin(self.rt * 6)), (int(ox), int(oy)), 5)
    def draw_plane(self, x, y, ang, carry):
        sc = self.sc; ca, sa = math.cos(ang), math.sin(ang)
        T = lambda px, py: (x + px * ca - py * sa, y + px * sa + py * ca)
        pygame.draw.ellipse(sc, (8, 10, 6), (x - 28, y + 18, 56, 12))
        pygame.draw.polygon(sc, (96, 102, 88), [T(-26, 0), T(18, -4), T(30, 0), T(18, 4)])
        pygame.draw.polygon(sc, (76, 82, 70), [T(-4, -2), T(6, -24), T(12, -22), T(2, -1)])
        pygame.draw.polygon(sc, (76, 82, 70), [T(-4, 2), T(6, 24), T(12, 22), T(2, 1)])
        pygame.draw.circle(sc, (150, 170, 190), (int(x + 12 * ca), int(y + 12 * sa)), 4)
        if carry:
            spr = PSPR["airborne"][int((math.degrees(ang) % 360) // 10) % ANG].copy(); spr.set_alpha(230)
            px, py = T(0, 16); sc.blit(spr, (px - spr.get_width() // 2, py - spr.get_height() // 2))
    def trefoil(self, x, y, r, col):
        pygame.draw.circle(self.sc, col, (int(x), int(y)), max(1, int(r * .3)))
        for k in range(3):
            a = k * TAU / 3 - math.pi / 2
            pygame.draw.polygon(self.sc, col, [(x, y), (x + math.cos(a - .5) * r, y + math.sin(a - .5) * r),
                                               (x + math.cos(a) * r * 1.15, y + math.sin(a) * r * 1.15),
                                               (x + math.cos(a + .5) * r, y + math.sin(a + .5) * r)])
    def render_world(self):
        sc = self.sc
        sc.blit(self.ground, (int(self.W / 2 - self.cam[0] + self.shx), int(self.H / 2 - self.cam[1] + self.shy)))
        sc.blit(self.decal, (int(self.W / 2 - self.cam[0] + self.shx), int(self.H / 2 - self.cam[1] + self.shy)))
        for f in self.forts: self.draw_fort(f, 0)
        for c in self.clouds:
            x, y = self.w2s(c["x"], c["y"]); t = clamp(c["life"] / c["max"], 0, 1)
            img = pygame.transform.smoothscale(CLOUD, (int(c["r"] * 2), int(c["r"] * 2)))
            img.set_alpha(int(150 * min(1, t * 2.2))); sc.blit(img, (x - c["r"], y - c["r"]))
            pygame.draw.circle(sc, mix(BG, VENOM, .45), (int(x), int(y)), int(c["r"]), 2)
        for q in self.parts:
            if q["layer"] != 0: continue
            t = q["life"] / q["max"]; x, y = self.w2s(q["x"], q["y"])
            col = (143, 16, 28) if q["t"] == "blood" else TOXIC
            pygame.draw.circle(sc, mix(BG, col, t if q["t"] == "blood" else t * .5), (int(x), int(y)), max(1, int(q["size"] * t + .6)))
        for g in self.gems:
            bob = math.sin(self.gt * 3 + g[3]) * 3; x, y = self.w2s(g[0], g[1] + bob)
            col = AMBER if g[2] >= 5 else MAGENTA if g[2] >= 4 else CYAN if g[2] >= 3 else TOXIC
            pygame.draw.circle(sc, mix(BG, col, .25), (int(x), int(y)), 10)
            pygame.draw.polygon(sc, col, [(x, y - 6), (x + 6, y), (x, y + 6), (x - 6, y)])
        for m in self.meds:
            bob = math.sin(self.gt * 2.6 + m[2]) * 2.5; x, y = self.w2s(m[0], m[1] + bob)
            pygame.draw.rect(sc, BONE, (x - 9, y - 7, 18, 14), border_radius=3)
            pygame.draw.rect(sc, BLOOD, (x - 2, y - 5, 4, 10)); pygame.draw.rect(sc, BLOOD, (x - 5, y - 2, 10, 4))
        for sw in self.swings:
            t = 1 - sw["t"] / sw["max"]; x, y = self.w2s(sw["x"], sw["y"]); a0 = sw["ang"] - sw["arc"] / 2; a1 = a0 + sw["arc"] * t
            pts = [(x, y)] + [(x + math.cos(a0 + (a1 - a0) * k / 10) * sw["rng"], y + math.sin(a0 + (a1 - a0) * k / 10) * sw["rng"]) for k in range(11)]
            pygame.draw.polygon(sc, mix(BG, AMBER, .35 * (1 - t)), pts)
        p = self.p
        if p.glow > .02 and self.state != "menu":
            bx, by = self.w2s(p.x + math.cos(p.aim) * 18, p.y + math.sin(p.aim) * 18)
            self.draw_beam(bx, by, p.aim, p.beam_len, p.beam_arc, p.glow * (.9 + .1 * math.sin(self.rt * 22)),
                           HOLY if p.C["weapon"] == "light" else SNOW)
        ents = [("z", z) for z in self.zombies if not z.dead] + [("m", m) for m in self.minions]
        ents.sort(key=lambda e: e[1].y)
        show = self.state != "menu" and not self.dying; drawn = False
        for kind, e in ents:
            if show and not drawn and e.y > p.y: self.draw_player(); drawn = True
            if kind == "z": self.draw_zombie(e)
            else: self.draw_minion(e)
        if show and not drawn: self.draw_player()
        for f in self.forts: self.draw_fort(f, 1)
        if self.rev_target is not None and not self.rev_target.dead:
            z = self.rev_target; x, y = self.w2s(z.x, z.y)
            pygame.draw.circle(sc, HOLY_L, (int(x), int(y)), int(z.r + 14 + 6 * (.5 + .5 * math.sin(self.rt * 7))), 2)
        for a in self.acids:
            x, y = self.w2s(a["x"], a["y"])
            pygame.draw.circle(sc, mix(BG, VIOLET, .4), (int(x), int(y)), 11); pygame.draw.circle(sc, VIOLET, (int(x), int(y)), 6)
        for b in self.shots:
            x, y = self.w2s(b.x, b.y)
            if b.kind == "snow":
                pygame.draw.circle(sc, (250, 253, 255), (int(x), int(y)), 4); pygame.draw.circle(sc, (255, 255, 255), (int(x - 1), int(y - 1)), 2)
            else:
                pygame.draw.line(sc, b.col, (x - b.vx * .022, y - b.vy * .022), (x, y), 4 if b.crit else 3)
                pygame.draw.circle(sc, (255, 255, 255), (int(x), int(y)), 3 if b.crit else 2)
        for o in self.orbs:
            x, y = self.w2s(o["x"], o["y"]); r = o["r"]
            pygame.draw.circle(sc, mix(BG, MAGE, .3), (int(x), int(y)), int(r * 1.7))
            pygame.draw.circle(sc, MAGE, (int(x), int(y)), int(r))
            pygame.draw.circle(sc, (235, 215, 255), (int(x - r * .25), int(y - r * .25)), max(2, int(r * .4)))
        for pr in self.planes:
            if pr["done"]: continue
            mx, my = self.w2s(pr["bx"], pr["by"])
            pygame.draw.circle(sc, HBOMB, (int(mx), int(my)), int(28 + 10 * (.5 + .5 * math.sin(self.rt * 9))), 2)
            pygame.draw.circle(sc, mix(BG, HBOMB, .5), (int(mx), int(my)), pr["rad"], 1); self.trefoil(mx, my, 13, HBOMB)
        for b in self.bombs:
            x, y = self.w2s(b["x"], b["y"]); prog = clamp(b["fall"] / b["dur"], 0, 1); hgt = (1 - prog) * (320 if b["h"] else 220)
            sr = lerp(6, b["rad"] * .35, prog)
            pygame.draw.ellipse(sc, (10, 10, 8), (x - sr, y - sr * .6, sr * 2, sr * 1.2))
            pygame.draw.circle(sc, mix(BG, HBOMB if b["h"] else AMBER, .35), (int(x), int(y)), max(1, int(b["rad"] * prog)), 1)
            bx, by = x, y - hgt
            if b["h"]:
                pygame.draw.circle(sc, HBOMB, (int(bx), int(by)), 13); self.trefoil(bx, by, 10, (255, 220, 120))
            else: pygame.draw.ellipse(sc, (60, 60, 55), (bx - 4, by - 7, 8, 14))
        if p.flight_t > 0:
            fa = math.atan2(p.f_to[1] - p.f_from[1], p.f_to[0] - p.f_from[0]); fx, fy = self.w2s(p.x, p.y)
            self.draw_plane(fx, fy, fa, True)
        for pr in self.planes:
            tt = clamp(pr["t"] / pr["dur"], 0, 1)
            gx, gy = self.w2s(lerp(pr["fx"], pr["tx"], tt), lerp(pr["fy"], pr["ty"], tt))
            self.draw_plane(gx, gy, math.atan2(pr["ty"] - pr["fy"], pr["tx"] - pr["fx"]), False)
        for q in self.parts:
            if q["layer"] != 1: continue
            t = q["life"] / q["max"]; x, y = self.w2s(q["x"], q["y"]); tt = q["t"]
            if tt == "spark": pygame.draw.line(sc, mix(BG, q["col"], t), (x, y), (x - q["vx"] * .03, y - q["vy"] * .03), 2)
            elif tt == "link":
                x2, y2 = self.w2s(q["x2"], q["y2"]); pygame.draw.line(sc, mix(BG, q["col"], t * .9), (x, y), (x2, y2), 2)
            elif tt == "mote": pygame.draw.circle(sc, mix(BG, q["col"], min(1, t * 1.5)), (int(x), int(y)), max(1, int(q["size"])))
            elif tt == "flake": pygame.draw.circle(sc, mix(BG, ICE_L, min(1, t * 1.6)), (int(x), int(y)), max(1, int(q["size"])))
            elif tt == "smoke":
                sz = min(SMOKE, key=lambda k: abs(k - q["size"])); s = SMOKE[sz].copy(); s.set_alpha(int(70 * t)); sc.blit(s, (x - sz, y - sz))
            elif tt == "ring":
                pygame.draw.circle(sc, mix(BG, q["col"], t), (int(x), int(y)), max(1, int(lerp(q["r1"], q["r0"], t))), max(1, int(q["w"] * t + 1)))
            elif tt == "ghost":
                s = GHOST[q["cls"]][int((math.degrees(q["aim"]) % 360) // 10) % ANG].copy(); s.set_alpha(int(110 * t))
                sc.blit(s, (x - s.get_width() // 2, y - s.get_height() // 2))
        for f in self.floats:
            t = f["life"] / f["max"]; x, y = self.w2s(f["x"], f["y"])
            txt(sc, f["t"], f["s"], f["c"], (int(x), int(y)), "center", True, int(255 * min(1, t * 2)))
        self.render_light()
        for i in range(6):
            fx = (i * 467 + self.rt * (12 + i * 4)) % (WORLD_W + 600) - 300
            fy = (i * 331 + math.sin(self.rt * .1 + i) * 160) % (WORLD_H + 400) - 200
            x, y = self.w2s(fx - 310, fy - 230); self.fog.set_alpha(60 + int(30 * math.sin(self.rt * .3 + i * 2))); sc.blit(self.fog, (x, y))
        sc.blit(self.vig, (0, 0))
        if self.freeze_fx > 0: self.frost.set_alpha(int(210 * clamp(self.freeze_fx / .85, 0, 1))); sc.blit(self.frost, (0, 0))
        if self.blast > 0: self.flash.set_alpha(int(200 * clamp(self.blast, 0, 1))); sc.blit(self.flash, (0, 0))
        if self.hurt_fx > 0: self.hvig.set_alpha(int(self.hurt_fx * 255)); sc.blit(self.hvig, (0, 0))
        if self.state == "playing" and not self.dying and self.p.hp / self.p.maxhp < .3:
            self.hvig.set_alpha(int(90 + 70 * math.sin(self.rt * 5))); sc.blit(self.hvig, (0, 0))
        sc.blit(self.grain, (int(self.rt * 37) % 5 - 2, int(self.rt * 53) % 5 - 2))
    def render_light(self):
        self.dark.fill((4, 8, 5, 190 if self.state == "menu" else 205)); sub = pygame.BLEND_RGBA_SUB
        if self.state == "menu":
            self.dark.blit(light(520, .8), (self.W // 2 - 520, self.H // 2 - 520), special_flags=sub)
        else:
            p = self.p; x, y = self.w2s(p.x, p.y)
            self.dark.blit(light(260, .95 if math.sin(self.rt * 13) > -.6 else .85), (x - 260, y - 260), special_flags=sub)
            a = p.aim
            if p.glow > .02:
                for rad, st, d in ((140, .9, 50), (170, .8, 120), (210, .6, 200), (240, .45, 280), (270, .3, 350), (300, .2, 420)):
                    if d > p.beam_len + 60: continue
                    self.dark.blit(light(rad, st * p.glow), (x + math.cos(a) * d - rad, y + math.sin(a) * d - rad), special_flags=sub)
            for rad, st, d in ((110, .9, 60), (130, .8, 130), (150, .65, 200), (165, .5, 270), (180, .4, 340), (190, .3, 410), (200, .2, 480)):
                self.dark.blit(light(rad, st), (x + math.cos(a) * d - rad, y + math.sin(a) * d - rad), special_flags=sub)
            if self.pulse_fx > 0: self.dark.blit(light(420, .55 if self.pulse_fx > .35 else .3), (x - 420, y - 420), special_flags=sub)
            if self.freeze_fx > 0: self.dark.blit(light(520, .5), (x - 520, y - 520), special_flags=sub)
            for f in self.forts:
                fx, fy = self.w2s(f["x"], f["y"]); self.dark.blit(light(200, .45), (fx - 200, fy - 200), special_flags=sub)
            for o in self.orbs:
                ox, oy = self.w2s(o["x"], o["y"]); self.dark.blit(light(90, .5), (ox - 90, oy - 90), special_flags=sub)
            for c in self.clouds:
                cx, cy = self.w2s(c["x"], c["y"]); self.dark.blit(light(200, .45), (cx - 200, cy - 200), special_flags=sub)
            for m in self.minions:
                mx, my = self.w2s(m.x, m.y); self.dark.blit(light(90, .5), (mx - 90, my - 90), special_flags=sub)
            for g in self.gems[:40]:
                gx, gy = self.w2s(g[0], g[1])
                if -40 < gx < self.W + 40 and -40 < gy < self.H + 40: self.dark.blit(light(30, .5), (gx - 30, gy - 30), special_flags=sub)
            if self.wave["boss"]:
                bx, by = self.w2s(self.wave["boss"].x, self.wave["boss"].y); self.dark.blit(light(120, .5), (bx - 120, by - 120), special_flags=sub)
        self.sc.blit(self.dark, (0, 0))
    def render_hud(self):
        sc, W, H, p = self.sc, self.W, self.H, self.p; C = p.C
        panel(sc, pygame.Rect(14, 14, 264, 84)); icon(sc, "heart", 32, 36, 16, BLOOD)
        bar(sc, (48, 28, 216, 16), p.hp / p.maxhp, BLOOD_D, BLOOD, 24)
        txt(sc, f"{math.ceil(p.hp)} / {p.maxhp}", 15, BONE, (156, 36), "center", False)
        txt(sc, tr("lvl", p.level), 16, TOXIC, (24, 58), "midleft"); bar(sc, (78, 54, 186, 9), p.xp / p.xp_next, TOXIC_D, TOXIC)
        icon(sc, C["icon"], 30, 76, 14, C["col"]); txt(sc, loc(C["name"]), 14, C["col"], (44, 76), "midleft", False)
        yy = 108
        if self.forts:
            f = self.forts[-1]
            txt(sc, tr("fort", f"{f['life']:.1f}"), 14, SNOW, (14, yy), "topleft", False)
            bar(sc, (14, yy + 18, 220, 6), f["life"] / f["max"], (60, 86, 104), SNOW)
            if self.in_fort(p.x, p.y, 6): txt(sc, tr("infort"), 13, SNOW, (240, yy + 16), "topleft", False)
            yy += 34
        ns = self.count("snow")
        if ns:
            txt(sc, tr("snows", ns, CAP_SNOW), 14, SNOW, (14, yy), "topleft", False)
            for i, m in enumerate([m for m in self.minions if m.kind == "snow"][:12]):
                r = pygame.Rect(14 + i * 24, yy + 18, 20, 26); pygame.draw.rect(sc, (20, 26, 32), r); pygame.draw.rect(sc, SNOW_D, r, 1)
                pygame.draw.circle(sc, SNOW, (r.centerx, r.y + 8), 4 + m.tier)
                bar(sc, (r.x + 2, r.y + 18, 16, 3), m.hp / m.maxhp, (60, 86, 104), SNOW)
            yy += 52
        na = self.count("ally")
        if na:
            txt(sc, tr("allies", na), 14, MAGE, (14, yy), "topleft", False)
            for i, m in enumerate([m for m in self.minions if m.kind == "ally"]):
                r = pygame.Rect(14 + i * 44, yy + 18, 40, 30); pygame.draw.rect(sc, (16, 12, 22), r); pygame.draw.rect(sc, MAGE, r, 1)
                txt(sc, loc(ZTYPES[m.ztype]["letter"]), 16, MAGE, (r.centerx, r.y + 9), "center", False)
                bar(sc, (r.x + 4, r.y + 21, 32, 4), m.hp / m.maxhp, (90, 40, 140), MAGE)
            yy += 58
        nh = self.count("human")
        if nh:
            txt(sc, tr("humans", nh, CAP_HUMAN), 14, HOLY, (14, yy), "topleft", False)
            for i, m in enumerate([m for m in self.minions if m.kind == "human"]):
                r = pygame.Rect(14 + i * 62, yy + 18, 58, 38); pygame.draw.rect(sc, (24, 22, 14), r); pygame.draw.rect(sc, HOLY, r, 1)
                txt(sc, loc(m.C["tile"])[:5], 13, m.C["col"], (r.centerx, r.y + 8), "center", False)
                bar(sc, (r.x + 4, r.y + 21, 50, 4), m.hp / m.maxhp, (120, 96, 40), HOLY)
                bar(sc, (r.x + 4, r.y + 28, 50, 4), 1 - m.ab_cd / m.ab_max if m.ab_max else 1, (40, 50, 40), m.C["col"])
        if self.pandemic > 0: txt(sc, tr("pandemic", f"{self.pandemic:.1f}"), 14, VENOM, (14, H - 140), "topleft", False)
        wv = self.wave; cx = W // 2
        txt(sc, tr("wave", max(1, wv["n"])), 30, BONE, (cx, 20), "midtop")
        sub = tr("calm", math.ceil(wv["inter"])) if wv["inter"] > 0 and wv["n"] > 0 else (
            tr("killboss") if wv["boss"] else (loc(wv["flavor"]) if wv["flavor"] else tr("idle")))
        txt(sc, sub, 15, MUTED, (cx, 50), "midtop", False); bar(sc, (cx - 110, 68, 220, 4), wv["t"] / wv["dur"], AMBER, BLOOD)
        ny = 84
        if wv["boss"]:
            txt(sc, tr("boss"), 16, BLOOD, (cx, 84), "midtop")
            bar(sc, (cx - 160, 104, 320, 12), wv["boss"].hp / wv["boss"].maxhp, BLOOD_D, AMBER, 32); ny = 124
        nz = [z for z in self.zombies if not z.dead and z.nova_t > 0]
        if nz:
            txt(sc, tr("nova", len(nz), f"{max(z.nova_t for z in nz):.1f}", max(z.nova_n for z in nz), int(max(z.nova_dmg for z in nz))), 17, ICE_L, (cx, ny), "midtop")
        else:
            fz = sum(1 for z in self.zombies if not z.dead and z.freeze_t > 0)
            if fz: txt(sc, tr("frozen", fz), 17, ICE_L, (cx, ny), "midtop")
        cv = sum(1 for z in self.zombies if not z.dead and z.convert_t > 0)
        if cv: txt(sc, tr("conv", cv), 17, SNOW, (cx, ny + 22), "midtop")
        inf = sum(1 for z in self.zombies if not z.dead and z.poison_t > 0 and z.contagious)
        if inf: txt(sc, tr("inf", inf), 17, VENOM, (cx, ny + 44), "midtop")
        if any(not pr["done"] for pr in self.planes): txt(sc, tr("airstrike"), 18, HBOMB, (cx, ny + 66), "midtop")
        if p.beam: txt(sc, tr("beam_l") if C["weapon"] == "light" else tr("beam_s"), 17, HOLY_L if C["weapon"] == "light" else SNOW, (cx, ny + 88), "midtop")
        sr = pygame.Rect(W - 190, 66, 176, 86); panel(sc, sr)
        txt(sc, str(self.score), 36, AMBER, (sr.right - 12, sr.y + 8), "topright")
        icon(sc, "skull", sr.x + 22, sr.y + 56, 14, MUTED); txt(sc, str(self.kills), 17, BONE, (sr.x + 36, sr.y + 56), "midleft", False)
        icon(sc, "clock", sr.x + 96, sr.y + 56, 14, MUTED)
        txt(sc, f"{int(self.time)//60:02d}:{int(self.time)%60:02d}", 17, MUTED, (sr.x + 110, sr.y + 56), "midleft", False)
        mult = self.chain_mult()
        if mult > 1: txt(sc, tr("combo", mult, self.chain), 17, MAGENTA, (sr.right - 12, sr.bottom + 8), "topright")
        x, y = 14, H - 46; hov = None
        for u in UPGRADES:
            n = self.stacks[u["id"]]
            if n <= 0: continue
            cr = pygame.Rect(x, y, 32, 32); pygame.draw.rect(sc, SURF2, cr); pygame.draw.rect(sc, RAR_COL[u["rar"]], cr, 1)
            icon(sc, u["icon"], cr.centerx, cr.centery, 17, RAR_COL[u["rar"]])
            txt(sc, str(n), 13, BONE, (cr.right - 2, cr.bottom - 2), "bottomright", False)
            if cr.collidepoint(self.mouse): hov = (u, n, cr)
            x += 38
            if x > 380: x = 14; y -= 38
        if hov:
            u, n, cr = hov; t = tr("chip", loc(u["name"]), n, u["max"]); sf = tsurf(t, 16, BONE, False)
            rr = pygame.Rect(cr.x, cr.y - 30, sf.get_width() + 16, 24)
            pygame.draw.rect(sc, (10, 15, 8), rr); pygame.draw.rect(sc, RAR_COL[u["rar"]], rr, 1); sc.blit(sf, (rr.x + 8, rr.y + 5))
        frac = 1 - p.ab_cd / p.ab_max if p.ab_max else 1; ar = pygame.Rect(W // 2 - 140, H - 124, 280, 26)
        pygame.draw.rect(sc, (12, 17, 10), ar); pygame.draw.rect(sc, mix((20, 30, 20), C["col"], frac), (ar.x, ar.y, int(ar.w * clamp(frac, 0, 1)), ar.h))
        if p.ab_cd <= 0: pygame.draw.rect(sc, C["col"], ar.inflate(4, 4), 1)
        pygame.draw.rect(sc, LINE2, ar, 1)
        if C["weapon"] == "airstrike" and p.hbomb:
            lbl = tr("hbready")
            if int(self.rt * 4) % 2 == 0: pygame.draw.rect(sc, HBOMB, ar.inflate(4, 4), 2)
        else:
            lbl = tr("ab", loc(C["ab"])) if p.buff_t <= 0 else tr("active", f"{p.buff_t:.1f}")
            if p.ab_cd > 0: lbl += f" · {p.ab_cd:.1f}" + tr("u_sec")
        txt(sc, lbl, 15, BONE, ar.center, "center", False)
        df = 1 - p.dash_cd / p.stats["dash_cd_max"]; dr = pygame.Rect(W // 2 - 95, H - 90, 190, 22)
        pygame.draw.rect(sc, (12, 17, 10), dr); pygame.draw.rect(sc, mix((18, 80, 94), CYAN, df), (dr.x, dr.y, int(dr.w * clamp(df, 0, 1)), dr.h))
        if p.dash_cd <= 0: pygame.draw.rect(sc, CYAN, dr.inflate(4, 4), 1)
        pygame.draw.rect(sc, LINE2, dr, 1); txt(sc, tr("dash"), 14, (234, 252, 255), dr.center, "center", False)
        if self.hint > 0:
            a = 255 if self.hint > 1 else int(self.hint * 255); hx = W // 2 - 300
            keys = (("WASD", tr("c_move")), ("LMB", tr("c_hold") if C["weapon"] in ("light", "santa") else tr("c_atk")),
                    ("E", tr("c_ab")), ("SPACE", tr("c_dash")), ("P", tr("c_pause")), ("L", tr("language")))
            for k, l in keys:
                kr = keycap(sc, hx, H - 44, k, 30 + len(k) * 8); sf = tsurf(l, 15, MUTED, False); sf.set_alpha(a)
                sc.blit(sf, (kr.right + 6, H - 38)); hx += kr.w + sf.get_width() + 18
        mw, mh = 150, 110; mr = pygame.Rect(W - mw - 21, H - mh - 21, mw + 14, mh + 14); panel(sc, mr)
        mx0, my0 = mr.x + 7, mr.y + 7; pygame.draw.rect(sc, (13, 18, 11), (mx0, my0, mw, mh))
        sx, sy = mw / WORLD_W, mh / WORLD_H
        pygame.draw.rect(sc, (60, 66, 52), (mx0 + self.cam[0] * sx - self.W * sx / 2, my0 + self.cam[1] * sy - self.H * sy / 2, self.W * sx, self.H * sy), 1)
        for f in self.forts: pygame.draw.circle(sc, SNOW, (int(mx0 + f["x"] * sx), int(my0 + f["y"] * sy)), max(3, int(f["r"] * sx)), 1)
        for g in self.gems: pygame.draw.rect(sc, (70, 130, 40), (mx0 + g[0] * sx - 1, my0 + g[1] * sy - 1, 2, 2))
        for z in self.zombies:
            if z.dead: continue
            col = ICE if z.freeze_t > 0 else VENOM if z.poison_t > 0 else AMBER if z.type == "boss" else BLOOD
            rr = 4 if z.type == "boss" else 3 if z.type == "brute" else 2
            pygame.draw.rect(sc, col, (mx0 + z.x * sx - rr / 2, my0 + z.y * sy - rr / 2, rr, rr))
        for m in self.minions:
            col = MAGE if m.kind == "ally" else SNOW if m.kind == "snow" else HOLY
            pygame.draw.rect(sc, col, (mx0 + m.x * sx - 2, my0 + m.y * sy - 2, 4, 4))
        pygame.draw.circle(sc, TOXIC, (int(mx0 + p.x * sx), int(my0 + p.y * sy)), 3)
        if self.state == "playing" and not self.dying:
            cx, cy = self.mouse; spread = 9 + p.recoil * 13; wx, wy = self.cursor()
            hover = any(not z.dead and math.hypot(wx - z.x, wy - z.y) < z.r + 6 for z in self.zombies)
            col = BLOOD if hover else C["col"]
            pygame.draw.circle(sc, col, (cx, cy), int(spread), 2)
            for k in range(4):
                a = self.rt * .8 + k * math.pi / 2
                pygame.draw.line(sc, col, (cx + math.cos(a) * (spread + 3), cy + math.sin(a) * (spread + 3)),
                                 (cx + math.cos(a) * (spread + 9), cy + math.sin(a) * (spread + 9)), 2)
            pygame.draw.circle(sc, col, (cx, cy), 2)
            if C["id"] == "santa" and p.ab_cd <= 0:
                dx, dy = wx - p.x, wy - p.y; d = min(360, math.hypot(dx, dy)); a2 = math.atan2(dy, dx)
                fx, fy = self.w2s(p.x + math.cos(a2) * d, p.y + math.sin(a2) * d)
                pygame.draw.circle(sc, mix(BG, SNOW, .5), (int(fx), int(fy)), 152, 1); icon(sc, "fort", fx, fy, 26, mix(BG, SNOW, .8))
            if C["weapon"] == "airstrike" and p.flight_t <= 0:
                dx, dy = wx - p.x, wy - p.y; d = math.hypot(dx, dy) or 1
                if d > 560: wx, wy = p.x + dx / d * 560, p.y + dy / d * 560
                if d < 120: wx, wy = p.x + dx / d * 120, p.y + dy / d * 120
                sxp, syp = self.w2s(wx, wy); mc = HBOMB if p.hbomb else AMBER
                pygame.draw.circle(sc, mc, (int(sxp), int(syp)), int(18 + 6 * (.5 + .5 * math.sin(self.rt * 5))), 2)
                if p.hbomb: self.trefoil(sxp, syp, 12, mc); pygame.draw.circle(sc, mix(BG, HBOMB, .45), (int(sxp), int(syp)), 230, 1)
    def render_top(self):
        sc = self.sc; lr = self.r_lang(); hov = lr.collidepoint(self.mouse)
        pygame.draw.rect(sc, (36, 48, 28) if hov else SURF2, lr); pygame.draw.rect(sc, TOXIC if hov else LINE2, lr, 1)
        icon(sc, "globe", lr.x + 16, lr.centery, 17, TOXIC if hov else BONE)
        txt(sc, LANGS[LANG][1], 16, TOXIC if hov else BONE, (lr.x + 30, lr.centery), "midleft", False)
        for rect, name, act in ((self.r_mute(), "mute" if self.muted else "sound", True), (self.r_pause(), "pause", self.state == "playing")):
            if not act: continue
            h = rect.collidepoint(self.mouse); pygame.draw.rect(sc, (36, 48, 28) if h else SURF2, rect)
            pygame.draw.rect(sc, BLOOD_D if name == "mute" else (TOXIC if h else LINE2), rect, 1)
            icon(sc, name, rect.centerx, rect.centery, 20, BLOOD if name == "mute" else (TOXIC if h else BONE))
    def render_ann(self):
        if not self.ann: return
        a = self.ann; t = a["e"] / a["dur"]
        if t < .1: al, dy = t / .1, -16 * (1 - t / .1)
        elif t > .78: al, dy = (1 - t) / .22, 6 * (t - .78) / .22
        else: al, dy = 1, 0
        al = int(255 * clamp(al, 0, 1)); y = int(self.H * .21 + dy)
        txt(self.sc, a["t"], 54, BLOOD if a["d"] else BONE, (self.W // 2, y), "midtop", True, al)
        txt(self.sc, a["s"], 18, AMBER, (self.W // 2, y + 58), "midtop", True, al)
        hazard(self.sc, pygame.Rect(self.W // 2 - 105, y + 86, 210, 5))
    def render_toast(self):
        if not self.toast_m: return
        tm = self.toast_m; t = tm["e"] / tm["dur"]; al = t / .12 if t < .12 else (1 - t) / .2 if t > .8 else 1
        sf = tsurf(tm["m"], 18, TOXIC, False); sf.set_alpha(int(255 * clamp(al, 0, 1)))
        r = sf.get_rect(midbottom=(self.W // 2, self.H - 118)); bg = r.inflate(36, 18)
        s = pygame.Surface(bg.size, pygame.SRCALPHA); s.fill((10, 15, 8, int(230 * al))); self.sc.blit(s, bg)
        pygame.draw.rect(self.sc, mix(BG, TOXIC_D, al), bg, 1); self.sc.blit(sf, r)
    def dim(self, a=210):
        s = pygame.Surface((self.W, self.H), pygame.SRCALPHA); s.fill((5, 9, 5, a)); self.sc.blit(s, (0, 0))
    def button(self, b, hov):
        r = b["rect"]; k = b.get("kind", "normal")
        bg1, bg2, fg, bc = {"primary": (TOXIC, TOXIC_D, (8, 17, 10), (166, 255, 107)),
                            "danger": (BLOOD, BLOOD_D, BONE, (255, 128, 137)),
                            "ghost": (SURF, (17, 24, 14), BONE, LINE2)}.get(k, (SURF2, SURF, BONE, LINE2))
        rr = r.move(0, -2 if hov else 0)
        pygame.draw.rect(self.sc, mix(bg1, bg2, .5), rr)
        pygame.draw.rect(self.sc, TOXIC if hov and k not in ("primary", "danger") else bc, rr, 2 if hov else 1)
        txt(self.sc, b["label"], 21, fg, rr.center, "center", k in ("primary", "danger"))
    def lang_row(self, items, wide=False):
        for b in items:
            r = b["rect"]; sel = b["idx"] == LANG; hov = r.collidepoint(self.mouse)
            pygame.draw.rect(self.sc, (36, 48, 28) if hov else SURF, r)
            pygame.draw.rect(self.sc, TOXIC if sel else (AMBER if hov else LINE2), r, 2 if sel else 1)
            if wide:
                icon(self.sc, "globe", r.x + 16, r.centery, 14, TOXIC if sel else MUTED)
                txt(self.sc, LANGS[b["idx"]][1], 15, TOXIC if sel else BONE, (r.x + 30, r.centery), "midleft", False)
                txt(self.sc, LANGS[b["idx"]][2], 12, MUTED, (r.right - 6, r.centery), "midright", False)
            else: txt(self.sc, LANGS[b["idx"]][1], 16, TOXIC if sel else BONE, r.center, "center", False)
    def render_menu(self):
        sc, W, H = self.sc, self.W, self.H; self.dim(150)
        left, top, comp, fs = self.m_left, self.m_top, self.m_comp, self.m_fs
        tag = pygame.Rect(left, top, 330, 28); pygame.draw.rect(sc, (30, 26, 12), tag); pygame.draw.rect(sc, (92, 69, 20), tag, 1)
        pygame.draw.circle(sc, BLOOD, (tag.x + 14, tag.centery), 4); txt(sc, tr("tag"), 14, AMBER, (tag.x + 26, tag.centery), "midleft", False)
        self.lang_row(self.lang_menu)
        txt(sc, tr("t1"), fs, BONE, (left, top + 32)); txt(sc, tr("t2"), fs, BLOOD, (left, top + 32 + fs))
        dy = top + 32 + fs * 2 + 6
        for dx, ln in ((18, 16), (70, 13), (141, 21), (205, 12), (263, 15)):
            x = left + dx; pygame.draw.polygon(sc, (217, 4, 25), [(x, dy), (x + 5, dy), (x + 3, dy + ln), (x + 1, dy + ln)])
        pygame.draw.rect(sc, BLOOD_D, (left, dy - 4, 320, 5))
        for i, l in enumerate(wrap(tr("lede"), 16, 610, 2)): txt(sc, l, 16, MUTED, (left, dy + 12 + i * 19), "topleft", False)
        txt(sc, tr("pick"), 15, AMBER, (left, self.class_cards[0]["rect"].y - 20), "topleft", False)
        for b in self.class_cards:
            C = CLASSES[b["idx"]]; r = b["rect"]; sel = b["idx"] == self.cls; hov = r.collidepoint(self.mouse)
            pygame.draw.rect(sc, (34, 46, 27) if hov else SURF, r)
            pygame.draw.rect(sc, C["col"] if sel else (AMBER if hov else LINE2), r, 2 if sel else 1)
            if sel: pygame.draw.rect(sc, C["col"], (r.x, r.y, r.w, 3))
            txt(sc, str((b["idx"] + 1) % 10), 12, MUTED if not sel else C["col"], (r.right - 4, r.y + 4), "topright", False)
            txt(sc, loc(C["tile"]), 12, C["col"] if sel else BONE, (r.centerx, r.y + 17), "midtop", False)
            ps = CPORT[C["id"]]; sc.blit(ps, (r.centerx - ps.get_width() // 2, r.y + (26 if comp else 32)))
            by = r.y + (64 if comp else 78)
            txt(sc, f"HP {C['hp']}", 11, MUTED, (r.centerx, by), "midtop", False)
            txt(sc, f"DMG {C['damage']}", 11, MUTED, (r.centerx, by + 13), "midtop", False)
        C = CLASSES[self.cls]; dr = pygame.Rect(left, self.detail_y, 632, self.m_dh)
        pygame.draw.rect(sc, (16, 22, 14), dr); pygame.draw.rect(sc, mix(BG, C["col"], .55), dr, 1)
        pygame.draw.rect(sc, C["col"], (dr.x, dr.y, 4, dr.h))
        icon(sc, C["icon"], dr.x + 26, dr.y + 22, 20, C["col"])
        txt(sc, loc(C["name"]), 24, C["col"], (dr.x + 44, dr.y + 10))
        for i, l in enumerate(wrap(loc(C["wd"]), 14, 440, 1 if comp else 2)):
            txt(sc, l, 14, MUTED, (dr.x + 16, dr.y + 36 + i * 16), "topleft", False)
        for i, l in enumerate(wrap(f"[E] {loc(C['ab'])} — {loc(C['ad'])} · CD {C['ab_cd']}" + tr("u_sec"), 13, 440, 1 if comp else 2)):
            txt(sc, l, 13, C["col"], (dr.x + 16, dr.y + (54 if comp else 62) + i * 15), "topleft", False)
        for i, (k, v) in enumerate((("HP", C["hp"]), ("DMG", C["damage"]), ("SPD", C["speed"]), ("RATE", f"{C['rate']}/s"))):
            yy = dr.y + 10 + i * 19
            txt(sc, k, 13, MUTED, (dr.x + 470, yy)); txt(sc, str(v), 14, BONE, (dr.right - 14, yy), "topright", False)
        for b in self.diff_btn:
            r = b["rect"]; sel = b["idx"] == self.diff; hov = r.collidepoint(self.mouse)
            pygame.draw.rect(sc, SURF2 if not hov else (34, 46, 27), r)
            pygame.draw.rect(sc, TOXIC if sel else (AMBER if hov else LINE2), r, 2 if sel else 1)
            txt(sc, loc(DIFFS[b["idx"]]["name"]), 19, TOXIC if sel else BONE, (r.x + 12, r.y + 4))
            txt(sc, loc(DIFFS[b["idx"]]["desc"]), 13, MUTED, (r.x + 12, r.y + 25), "topleft", False)
        self.button(dict(rect=self.start_rect, label=tr("play", loc(C["name"])), kind="primary"), self.start_rect.collidepoint(self.mouse))
        hx = left
        for keys, lbl in ((("W", "A", "S", "D"), tr("c_move")), (("LMB",), tr("c_atk")), (("E",), tr("c_ab")),
                          (("SPACE",), tr("c_dash")), (("P",), tr("c_pause")), (("M",), tr("c_snd")), (("L",), tr("language"))):
            for k in keys: hx = keycap(sc, hx, self.ctrl_y, k, 28 + max(0, len(k) - 1) * 8).right + 3
            txt(sc, lbl, 14, MUTED, (hx + 3, self.ctrl_y + 13), "midleft", False); hx += font(14).size(lbl)[0] + 16
        px, py = self.right_x, self.right_y; pr = pygame.Rect(px, py, 356, 388); panel(sc, pr)
        txt(sc, tr("threats"), 18, AMBER, (pr.x + 16, pr.y + 14)); hazard(sc, (pr.x + 180, pr.y + 20, 160, 4))
        y = pr.y + 46
        for t in ("walker", "runner", "brute", "spitter", "boss"):
            pygame.draw.rect(sc, (13, 19, 11), (pr.x + 14, y, 58, 58)); pygame.draw.rect(sc, LINE, (pr.x + 14, y, 58, 58), 1)
            ps = PORT[t]; sc.blit(ps, (pr.x + 43 - ps.get_width() // 2, y + 29 - ps.get_height() // 2))
            txt(sc, loc(ZTYPES[t]["name"]), 18, BLOOD if t == "boss" else BONE, (pr.x + 84, y + 6))
            for i, l in enumerate(wrap(loc(ZTYPES[t]["desc"]), 14, 250)): txt(sc, l, 14, MUTED, (pr.x + 84, y + 28 + i * 16), "topleft", False)
            y += 66
        rr = pygame.Rect(px, pr.bottom + 16, 356, 92); panel(sc, rr)
        txt(sc, tr("best"), 18, AMBER, (rr.x + 16, rr.y + 12)); icon(sc, "trophy", rr.x + 34, rr.y + 60, 30, AMBER)
        txt(sc, str(self.best), 40, AMBER, (rr.x + 66, rr.y + 44), "midleft")
        txt(sc, tr("best_sub"), 14, MUTED, (rr.x + 66, rr.y + 72))
    def render_levelup(self):
        sc, W, H = self.sc, self.W, self.H; self.dim(225); self.lu_t += 1 / 60
        txt(sc, tr("lu_k"), 17, MUTED, (W // 2, H // 2 - 218), "midtop", False)
        txt(sc, tr("lu_t", self.p.level), 52, TOXIC, (W // 2, H // 2 - 196), "midtop")
        txt(sc, tr("lu_s"), 18, AMBER, (W // 2, H // 2 - 140), "midtop", False)
        for i, c in enumerate(self.cards):
            u, r = c["u"], c["rect"]; e = clamp((self.lu_t - i * .08) / .3, 0, 1); ease = 1 - (1 - e) ** 3
            hov = r.collidepoint(self.mouse); c["lift"] = lerp(c["lift"], 7 if hov else 0, .25)
            rr = r.move(0, int((1 - ease) * 26 - c["lift"])); sc.blit(CARD[u["rar"]], rr); rc = RAR_COL[u["rar"]]
            pygame.draw.rect(sc, rc if hov else LINE2, rr, 2 if hov else 1); pygame.draw.rect(sc, rc, (rr.x, rr.y, rr.w, 3))
            txt(sc, tr("rar")[u["rar"]], 14, rc, (rr.x + 16, rr.y + 16))
            kr = pygame.Rect(rr.right - 38, rr.y + 12, 24, 24); pygame.draw.rect(sc, (12, 17, 10), kr)
            pygame.draw.rect(sc, LINE2, kr, 1); txt(sc, str(i + 1), 16, MUTED, kr.center, "center", False)
            ir = pygame.Rect(rr.x + 16, rr.y + 44, 52, 52); pygame.draw.rect(sc, mix(BG, rc, .12), ir)
            pygame.draw.rect(sc, mix(BG, rc, .45), ir, 1); icon(sc, u["icon"], ir.centerx, ir.centery, 28, rc)
            txt(sc, loc(u["name"]), 20, BONE, (rr.x + 16, rr.y + 110))
            yy = rr.y + 140
            for l in wrap(loc(u["desc"]), 16, rr.w - 32): txt(sc, l, 16, MUTED, (rr.x + 16, yy), "topleft", False); yy += 19
            txt(sc, u["det"](self.p.stats, self.p), 16, rc, (rr.x + 16, rr.y + 218))
            if not u.get("special"):
                lvl = self.stacks[u["id"]] + 1
                for j in range(u["max"]):
                    pr = pygame.Rect(rr.x + 16 + j * 16, rr.y + 248, 12, 5)
                    pygame.draw.rect(sc, rc if j < lvl else (12, 17, 10), pr); pygame.draw.rect(sc, LINE, pr, 1)
                txt(sc, tr("lu_l", lvl, u["max"]), 14, MUTED, (rr.x + 16, rr.y + 262))
        txt(sc, tr("lu_h"), 16, MUTED, (W // 2, H // 2 + 200), "midtop", False)
    def render_revive(self):
        sc, W, H = self.sc, self.W, self.H; self.dim(228); self.rev_t += 1 / 60
        y0 = self.rev_top; z = self.rev_target
        txt(sc, tr("rv_k"), 17, HOLY, (W // 2, y0 - 92), "midtop", False)
        txt(sc, tr("rv_t"), 38, HOLY_L, (W // 2, y0 - 72), "midtop")
        info = tr("rv_tgt", loc(ZTYPES[z.type]["name"])) if z is not None and not z.dead else tr("rv_lost")
        txt(sc, info + tr("rv_sub"), 15, MUTED, (W // 2, y0 - 28), "midtop", False)
        for i, c in enumerate(self.rev_cards):
            C = CLASSES[c["idx"]]; r = c["rect"]; e = clamp((self.rev_t - i * .035) / .28, 0, 1); ease = 1 - (1 - e) ** 3
            hov = r.collidepoint(self.mouse); c["lift"] = lerp(c["lift"], 6 if hov else 0, .25)
            rr = r.move(0, int((1 - ease) * 20 - c["lift"]))
            pygame.draw.rect(sc, mix((26, 26, 18), (16, 18, 12), .5), rr)
            pygame.draw.rect(sc, C["col"] if hov else LINE2, rr, 2 if hov else 1); pygame.draw.rect(sc, C["col"], (rr.x, rr.y, rr.w, 3))
            icon(sc, C["icon"], rr.x + 26, rr.y + 30, 22, C["col"])
            txt(sc, loc(C["name"]), 19, C["col"], (rr.x + 46, rr.y + 12))
            txt(sc, tr("rv_i", C["keep"], int(70 + C["hp"] * .35)), 12, MUTED, (rr.x + 46, rr.y + 36))
            for j, l in enumerate(wrap(loc(C["wd"]), 12, rr.w - 24, 2)): txt(sc, l, 12, BONE, (rr.x + 12, rr.y + 56 + j * 14), "topleft", False)
            txt(sc, "[E] " + loc(C["ab"]), 12, C["col"], (rr.x + 12, rr.y + 88))
            kr = pygame.Rect(rr.right - 26, rr.y + 8, 20, 20); pygame.draw.rect(sc, (12, 17, 10), kr)
            pygame.draw.rect(sc, LINE2, kr, 1); txt(sc, str((i + 1) % 10), 15, HOLY, kr.center, "center", False)
        txt(sc, tr("rv_h"), 15, MUTED, (W // 2, self.rev_bot + 14), "midtop", False)
    def render_pause(self):
        sc, W, H = self.sc, self.W, self.H; self.dim(215)
        mr = pygame.Rect(W // 2 - 300, H // 2 - 240, 600, 470); panel(sc, mr)
        txt(sc, tr("p_t"), 46, CYAN, (W // 2, mr.y + 24), "midtop")
        txt(sc, tr("p_s", loc(self.p.C["name"])), 16, MUTED, (W // 2, mr.y + 74), "midtop", False)
        s = self.p.stats
        rows = [(tr("s_dmg"), fmt(s["damage"])), (tr("s_rate"), fmt(s["rate"]) + "/s"), (tr("s_bul"), str(s["bullets"])),
                (tr("s_prc"), str(s["pierce"])), (tr("s_crt"), f"{round(s['crit']*100)}%"), (tr("s_spd"), fmt(s["speed"])),
                (tr("s_mag"), fmt(s["magnet"])), (tr("s_reg"), fmt(s["regen"])),
                (tr("s_snw"), f"{self.count('snow')}/{CAP_SNOW}"), (tr("s_frn"), f"{self.count('human')} / {self.count('ally')}")]
        for i, (k, v) in enumerate(rows):
            col, row = i % 2, i // 2; x, y = mr.x + 30 + col * 280, mr.y + 110 + row * 34
            txt(sc, k, 16, MUTED, (x, y)); txt(sc, v, 17, TOXIC, (x + 240, y), "topright", False)
            pygame.draw.line(sc, LINE, (x, y + 24), (x + 240, y + 24), 1)
        x = mr.x + 30
        for u in UPGRADES:
            n = self.stacks[u["id"]]
            if n:
                cr = pygame.Rect(x, mr.y + 292, 30, 30); pygame.draw.rect(sc, SURF2, cr); pygame.draw.rect(sc, RAR_COL[u["rar"]], cr, 1)
                icon(sc, u["icon"], cr.centerx, cr.centery, 16, RAR_COL[u["rar"]])
                txt(sc, str(n), 12, BONE, (cr.right, cr.bottom), "bottomright", False); x += 36
        txt(sc, tr("language"), 14, AMBER, (W // 2 - 232, H // 2 + 114), "midleft", False)
        self.lang_row(self.lang_pause, True)
        for b in self.pause_btn: self.button(b, b["rect"].collidepoint(self.mouse))
    def render_over(self):
        sc, W, H = self.sc, self.W, self.H; self.dim(225)
        mr = pygame.Rect(W // 2 - 320, H // 2 - 250, 640, 480); panel(sc, mr)
        txt(sc, tr("o_t"), 52, BLOOD, (W // 2, mr.y + 22), "midtop")
        txt(sc, loc(self.p.C["name"]) + " · " + loc(ZTYPES[self.last_hit]["cause"]), 17, MUTED, (W // 2, mr.y + 80), "midtop", False)
        stats = [(str(self.score), tr("o_sc"), True), (f"{int(self.time)//60:02d}:{int(self.time)%60:02d}", tr("o_tm"), False),
                 (str(max(1, self.wave["n"])), tr("o_wv"), False), (str(self.kills), tr("o_kl"), False), (str(self.p.level), tr("o_lv"), False)]
        sw = 112; x0 = W // 2 - (sw * 5 + 8 * 4) // 2
        for i, (v, l, hl) in enumerate(stats):
            r = pygame.Rect(x0 + i * (sw + 8), mr.y + 116, sw, 74)
            pygame.draw.rect(sc, (12, 17, 10), r); pygame.draw.rect(sc, LINE, r, 1)
            txt(sc, v, 30, AMBER if hl else BONE, (r.centerx, r.y + 14), "midtop")
            txt(sc, l.upper(), 13, MUTED, (r.centerx, r.y + 52), "midtop", False)
        if self.record: txt(sc, tr("o_rec"), 22, AMBER, (W // 2, mr.y + 208), "midtop")
        txt(sc, tr("o_best", self.best), 17, MUTED, (W // 2, mr.y + 240), "midtop", False)
        x = mr.x + 40
        for u in UPGRADES:
            n = self.stacks[u["id"]]
            if n:
                cr = pygame.Rect(x, mr.y + 276, 30, 30); pygame.draw.rect(sc, SURF2, cr); pygame.draw.rect(sc, RAR_COL[u["rar"]], cr, 1)
                icon(sc, u["icon"], cr.centerx, cr.centery, 16, RAR_COL[u["rar"]])
                txt(sc, str(n), 12, BONE, (cr.right, cr.bottom), "bottomright", False); x += 36
        for b in self.over_btn: self.button(b, b["rect"].collidepoint(self.mouse))
        txt(sc, tr("o_h"), 16, MUTED, (W // 2, mr.bottom - 26), "midtop", False)
    # ---------- main loop ----------
    def run(self):
        clock = pygame.time.Clock(); running = True
        while running:
            dtr = min(.05, clock.tick(60) / 1000); self.rt += dtr; self.mouse = pygame.mouse.get_pos()
            for e in pygame.event.get():
                if not self.event(e): running = False
            ts = .3 if self.dying else 1.
            if self.slowmo > 0: self.slowmo -= dtr; ts = min(ts, .35)
            if self.ramp > 0: self.ramp -= dtr; ts = min(ts, 1 - max(0., self.ramp) / .35 * .9)
            dt = dtr * ts
            self.trauma = max(0., self.trauma - dtr * 2.4); sh = self.trauma ** 2 * 15
            self.shx, self.shy = rand(-sh, sh), rand(-sh, sh)
            self.hurt_fx = max(0., self.hurt_fx - dtr * 2.2); self.blast = max(0., self.blast - dtr * 1.5)
            if self.ann:
                self.ann["e"] += dtr
                if self.ann["e"] >= self.ann["dur"]: self.ann = None
            if self.toast_m:
                self.toast_m["e"] += dtr
                if self.toast_m["e"] >= self.toast_m["dur"]: self.toast_m = None
            if self.state == "playing":
                self.rehash(); self.update(dt)
                if self.dying:
                    self.death_t -= dtr
                    if self.death_t <= 0: self.dying = False; self.game_over()
                p = self.p; k = 1 - .001 ** dtr
                self.cam[0] = lerp(self.cam[0], p.x + (self.mouse[0] - self.W / 2) * .16, k)
                self.cam[1] = lerp(self.cam[1], p.y + (self.mouse[1] - self.H / 2) * .16, k)
                hw, hh = self.W / 2, self.H / 2
                self.cam[0] = clamp(self.cam[0], min(hw, WORLD_W / 2), max(WORLD_W - hw, WORLD_W / 2))
                self.cam[1] = clamp(self.cam[1], min(hh, WORLD_H / 2), max(WORLD_H - hh, WORLD_H / 2))
            elif self.state == "menu": self.update_menu(dtr)
            self.sc.fill(BG); self.render_world()
            if self.state in ("playing", "levelup", "paused", "revive"): self.render_hud()
            self.render_ann(); self.render_toast()
            if self.state == "menu": self.render_menu()
            elif self.state == "levelup": self.render_levelup()
            elif self.state == "revive": self.render_revive()
            elif self.state == "paused": self.render_pause()
            elif self.state == "over": self.render_over()
            self.render_top(); pygame.display.flip()
        pygame.quit()

def main():
    global AUDIO
    pygame.mixer.pre_init(RATE, -16, 1, 512); pygame.init()
    try:
        pygame.mixer.quit(); pygame.mixer.init(RATE, -16, 1, 512)
        pygame.mixer.set_num_channels(24); pygame.mixer.set_reserved(2)
    except pygame.error:
        AUDIO = False
    set_lang(load()["lang"])
    screen = pygame.display.set_mode((1280, 720), pygame.RESIZABLE)
    build_sprites(); build_audio(); Game(screen).run()

if __name__ == "__main__":
    main()
