"""Season plan: "Chhotu vs 10,000 Aalsi Monsters" — 6 Dec 2026 to 1 Jan 2027.

Every day one monster comes out of the 1 January gate.
  12:30 PM  -> AM episode: the monster is revealed, Chhotu needs help (like/comment/share CTA)
  07:30 PM  -> PM episode: battle with the real commenters' usernames, monster defeated, key piece won
Dec 31 night -> FINALE (gate opens at midnight), 1 Jan 12:30 PM -> THANK YOU / hall of fame.
"""
import datetime as dt
from zoneinfo import ZoneInfo

IST = ZoneInfo('Asia/Kolkata')
SEASON_START = dt.date(2026, 12, 6)
DAYS = 26
SLOTS = {'am': (12, 30), 'pm': (19, 30)}
TAG = '#ChhotuVsMonsters'
TOTAL_MONSTERS = 10000

# key, Devanagari name, Roman name, colour, eyes, prop, power(dev, rom), weakness(dev, rom), AM power-up form, finisher text
BOSSES = [
    ('aalas', 'आलस मॉन्स्टर', 'AALAS MONSTER', '#9b5de5', 1, 'pillow',
     ('ये तुम्हें बिस्तर से उठने ही नहीं देता।', 'YE TUMHE BISTAR SE UTHNE HI NAHI DETA'),
     ('छोटू ने सुबह पाँच बजे का अलार्म बजा दिया!', 'CHHOTU NE SUBAH 5 BAJE KA ALARM BAJA DIYA!'), 'gym', 'TRRRING!'),
    ('mobile', 'मोबाइल मॉन्स्टर', 'MOBILE MONSTER', '#00bbf9', 2, 'phone',
     ('ये रात भर तुम्हें रील्स में फँसा कर रखता है।', 'YE RAAT BHAR TUMHE REELS ME PHASA KAR RAKHTA HAI'),
     ('छोटू ने उसका चार्जर ही काट दिया!', 'CHHOTU NE USKA CHARGER HI KAAT DIYA!'), 'ninja', 'BATTERY LOW!'),
    ('kalse', 'कल से मॉन्स्टर', 'KAL SE MONSTER', '#ff7b54', 1, 'calendar',
     ('ये हर काम को कल पर टाल देता है।', 'YE HAR KAAM KO KAL PAR TAAL DETA HAI'),
     ('छोटू ने कहा, कल नहीं, अभी!', 'CHHOTU NE KAHA KAL NAHI ABHI!'), 'gym', 'ABHI!'),
    ('neend', 'नींद मॉन्स्टर', 'NEEND MONSTER', '#7b8cde', 1, 'clock',
     ('ये अलार्म बंद करके तुम्हें फिर सुला देता है।', 'YE ALARM BAND KARKE TUMHE PHIR SULA DETA HAI'),
     ('छोटू ने उस पर ठंडा पानी डाल दिया!', 'CHHOTU NE US PAR THANDA PAANI DAAL DIYA!'), 'ninja', 'SPLASH!'),
    ('junk', 'जंक फ़ूड मॉन्स्टर', 'JUNK FOOD MONSTER', '#f9a03f', 2, 'burger',
     ('ये तुम्हारी डाइट को पिज़्ज़ा और बर्गर से तोड़ देता है।', 'YE TUMHARI DIET KO PIZZA AUR BURGER SE TOD DETA HAI'),
     ('छोटू ने उसे सलाद खिला दिया!', 'CHHOTU NE USE SALAD KHILA DIYA!'), 'gym', 'YUCK!'),
    ('bahana', 'बहाना मॉन्स्टर', 'BAHANA MONSTER', '#f15bb5', 2, None,
     ('इसके पास हर काम के लिए एक नया बहाना है।', 'ISKE PAAS HAR KAAM KE LIYE EK NAYA BAHANA HAI'),
     ('छोटू ने कहा, बहाने नहीं, सिर्फ़ मेहनत!', 'CHHOTU NE KAHA BAHANE NAHI SIRF MEHNAT!'), 'laser', 'NO EXCUSE!'),
    ('overthinking', 'ओवरथिंकिंग मॉन्स्टर', 'OVERTHINKING MONSTER', '#c77dff', 1, 'cloud',
     ('ये एक छोटी बात को सौ बार सोचने पर मजबूर करता है।', 'YE EK CHHOTI BAAT KO 100 BAAR SOCHNE PAR MAJBOOR KARTA HAI'),
     ('छोटू ने सोचा कम, और किया ज़्यादा!', 'CHHOTU NE SOCHA KAM AUR KIYA ZYADA!'), 'ninja', 'BAS KARO!'),
    ('darr', 'डर मॉन्स्टर', 'DARR MONSTER', '#5a5a8f', 1, None,
     ('ये हर नई शुरुआत से पहले तुम्हें डरा देता है।', 'YE HAR NAYI SHURUAAT SE PEHLE TUMHE DARA DETA HAI'),
     ('छोटू ने डर की आँखों में आँखें डाल दीं!', 'CHHOTU NE DARR KI AANKHON ME AANKHEIN DAAL DI!'), 'laser', 'NO FEAR!'),
    ('gussa', 'गुस्सा मॉन्स्टर', 'GUSSA MONSTER', '#e63946', 2, 'bolt',
     ('ये छोटी बात पर भी तुम्हें आग बबूला कर देता है।', 'YE CHHOTI BAAT PAR BHI TUMHE AAG BABULA KAR DETA HAI'),
     ('छोटू ने गहरी साँस ली, और मुस्कुरा दिया!', 'CHHOTU NE GEHRI SAANS LI AUR MUSKURA DIYA!'), 'ninja', 'CHILL!'),
    ('lkk', 'लोग क्या कहेंगे मॉन्स्टर', 'LOG KYA KAHENGE MONSTER', '#00f5d4', 2, None,
     ('ये तुम्हें दूसरों की बातों से रोक देता है।', 'YE TUMHE DOOSRON KI BAATON SE ROK DETA HAI'),
     ('छोटू ने हेडफ़ोन लगाए, और आगे बढ़ गया!', 'CHHOTU NE HEADPHONE LAGAYE AUR AAGE BADH GAYA!'), 'gym', 'IGNORE!'),
    ('scroll', 'स्क्रॉल मॉन्स्टर', 'SCROLL MONSTER', '#3a86ff', 1, 'phone',
     ('ये तुम्हारा अंगूठा कभी रुकने नहीं देता।', 'YE TUMHARA ANGOOTHA KABHI RUKNE NAHI DETA'),
     ('छोटू ने फ़ोन उल्टा रखा, और किताब उठा ली!', 'CHHOTU NE PHONE ULTA RAKHA AUR KITAAB UTHA LI!'), 'laser', 'STOP!'),
    ('latenight', 'लेट नाइट मॉन्स्टर', 'LATE NIGHT MONSTER', '#4361ee', 2, 'clock',
     ('ये तुम्हें रात के तीन बजे तक जगाए रखता है।', 'YE TUMHE RAAT KE 3 BAJE TAK JAGAYE RAKHTA HAI'),
     ('छोटू दस बजे सो गया, और पाँच बजे उठ गया!', 'CHHOTU 10 BAJE SO GAYA AUR 5 BAJE UTH GAYA!'), 'ninja', 'GOOD NIGHT!'),
    ('shortcut', 'शॉर्टकट मॉन्स्टर', 'SHORTCUT MONSTER', '#fee440', 1, None,
     ('ये कहता है, मेहनत क्यों करनी, शॉर्टकट लो।', 'YE KEHTA HAI MEHNAT KYUN KARNI SHORTCUT LO'),
     ('छोटू ने लंबा रास्ता चुना, और जीत गया!', 'CHHOTU NE LAMBA RAASTA CHUNA AUR JEET GAYA!'), 'gym', 'NO SHORTCUT!'),
    ('negativity', 'नेगेटिविटी मॉन्स्टर', 'NEGATIVITY MONSTER', '#6c757d', 2, 'cloud',
     ('ये हर अच्छी चीज़ में भी कमी ढूँढ लेता है।', 'YE HAR ACHHI CHEEZ ME BHI KAMI DHOONDH LETA HAI'),
     ('छोटू की पॉज़िटिव एनर्जी से वो पिघल गया!', 'CHHOTU KI POSITIVE ENERGY SE WO PIGHAL GAYA!'), 'laser', 'POSITIVE!'),
    ('tension', 'टेंशन मॉन्स्टर', 'TENSION MONSTER', '#b5179e', 1, 'cloud',
     ('ये तुम्हारे दिमाग में बेवजह की चिंता भर देता है।', 'YE TUMHARE DIMAAG ME BEWAJAH KI CHINTA BHAR DETA HAI'),
     ('छोटू ने कहा, टेंशन नहीं लेने का!', 'CHHOTU NE KAHA TENSION NAHI LENE KA!'), 'ninja', 'NO TENSION!'),
    ('kharcha', 'फ़िज़ूलख़र्ची मॉन्स्टर', 'FIZOOLKHARCHI MONSTER', '#2a9d8f', 2, 'coin',
     ('ये तुम्हारी पूरी सैलरी पहले हफ़्ते में उड़ा देता है।', 'YE TUMHARI POORI SALARY PEHLE HAFTE ME UDA DETA HAI'),
     ('छोटू ने गुल्लक में पैसे बचा लिए!', 'CHHOTU NE GULLAK ME PAISE BACHA LIYE!'), 'gym', 'SAVED!'),
    ('gossip', 'गॉसिप मॉन्स्टर', 'GOSSIP MONSTER', '#ff6f91', 2, None,
     ('ये दिन भर दूसरों की बातें करवाता रहता है।', 'YE DIN BHAR DOOSRON KI BAATEIN KARWATA REHTA HAI'),
     ('छोटू ने कहा, बातें कम, काम ज़्यादा!', 'CHHOTU NE KAHA BAATEIN KAM KAAM ZYADA!'), 'laser', 'SILENCE!'),
    ('ghamand', 'घमंड मॉन्स्टर', 'GHAMAND MONSTER', '#d4a017', 1, 'crown',
     ('ये तुम्हें कभी सीखने नहीं देता।', 'YE TUMHE KABHI SEEKHNE NAHI DETA'),
     ('छोटू ने झुक कर सीखा, और बड़ा बन गया!', 'CHHOTU NE JHUK KAR SEEKHA AUR BADA BAN GAYA!'), 'ninja', 'HUMBLE!'),
    ('boriyat', 'बोरियत मॉन्स्टर', 'BORIYAT MONSTER', '#8d99ae', 1, None,
     ('ये हर काम को बोरिंग बना देता है।', 'YE HAR KAAM KO BORING BANA DETA HAI'),
     ('छोटू ने काम को गेम बना दिया!', 'CHHOTU NE KAAM KO GAME BANA DIYA!'), 'ninja', 'LEVEL UP!'),
    ('distraction', 'डिस्ट्रैक्शन मॉन्स्टर', 'DISTRACTION MONSTER', '#ff9f1c', 2, 'phone',
     ('ये हर पाँच मिनट में तुम्हारा ध्यान भटका देता है।', 'YE HAR 5 MINUTE ME TUMHARA DHYAAN BHATKA DETA HAI'),
     ('छोटू ने एक ही काम पर पूरा फ़ोकस किया!', 'CHHOTU NE EK HI KAAM PAR POORA FOCUS KIYA!'), 'laser', 'FOCUS!'),
    ('jalan', 'जलन मॉन्स्टर', 'JALAN MONSTER', '#38b000', 2, None,
     ('ये दूसरों की ख़ुशी देखकर तुम्हें जलाता है।', 'YE DOOSRON KI KHUSHI DEKHKAR TUMHE JALATA HAI'),
     ('छोटू ने सबको दिल से बधाई दे दी!', 'CHHOTU NE SABKO DIL SE BADHAI DE DI!'), 'gym', 'LOVE!'),
    ('bhulakkad', 'भुलक्कड़ मॉन्स्टर', 'BHULAKKAD MONSTER', '#90e0ef', 1, 'calendar',
     ('ये तुम्हारे सारे गोल्स भुला देता है।', 'YE TUMHARE SAARE GOALS BHULA DETA HAI'),
     ('छोटू ने अपने गोल्स दीवार पर लिख दिए!', 'CHHOTU NE APNE GOALS DEEWAR PAR LIKH DIYE!'), 'ninja', 'REMEMBER!'),
    ('timepass', 'टाइमपास मॉन्स्टर', 'TIMEPASS MONSTER', '#ef476f', 2, 'clock',
     ('ये तुम्हारे घंटे बिना बताए चुरा लेता है।', 'YE TUMHARE GHANTE BINA BATAYE CHURA LETA HAI'),
     ('छोटू ने हर घंटे का प्लान बना लिया!', 'CHHOTU NE HAR GHANTE KA PLAN BANA LIYA!'), 'laser', 'PLANNED!'),
    ('giveup', 'गिव अप मॉन्स्टर', 'GIVE UP MONSTER', '#495057', 1, None,
     ('ये कहता है, छोड़ दो, तुमसे नहीं होगा।', 'YE KEHTA HAI CHHOD DO TUMSE NAHI HOGA'),
     ('छोटू ने कहा, मुझसे होगा, और करके दिखाया!', 'CHHOTU NE KAHA MUJHSE HOGA AUR KARKE DIKHAYA!'), 'gym', 'NEVER GIVE UP!'),
    ('confusion', 'कन्फ़्यूज़न मॉन्स्टर', 'CONFUSION MONSTER', '#9d4edd', 2, 'cloud',
     ('ये तुम्हें कभी फ़ैसला लेने नहीं देता।', 'YE TUMHE KABHI FAISLA LENE NAHI DETA'),
     ('छोटू ने एक फ़ैसला लिया, और डट गया!', 'CHHOTU NE EK FAISLA LIYA AUR DAT GAYA!'), 'ninja', 'DECIDED!'),
    ('king', 'महा आलस किंग', 'MAHA AALAS KING', '#7209b7', 1, 'crown',
     ('ये सारे मॉन्स्टर्स का राजा है, और सबसे ताक़तवर।', 'YE SAARE MONSTERS KA RAJA HAI AUR SABSE TAAQATWAR'),
     ('छोटू और पूरी टीम ने एक साथ हमला किया!', 'CHHOTU AUR POORI TEAM NE EK SAATH HAMLA KIYA!'), 'laser', 'VICTORY!'),
]
assert len(BOSSES) == DAYS


def boss(day):
    b = BOSSES[day - 1]
    return {'key': b[0], 'dev': b[1], 'rom': b[2], 'color': b[3], 'eyes': b[4], 'prop': b[5],
            'power': b[6], 'weak': b[7], 'form': b[8], 'finisher': b[9], 'day': day}


def monsters_left(day):
    """Monsters behind the gate after day `day`'s monster is beaten."""
    if day >= DAYS:
        return 0
    return int(round(TOTAL_MONSTERS * (DAYS - day) / DAYS / 10.0)) * 10


def at(day, slot):
    d = SEASON_START + dt.timedelta(days=day - 1)
    h, m = SLOTS[slot]
    return dt.datetime(d.year, d.month, d.day, h, m, tzinfo=IST)


def schedule():
    eps = []
    for d in range(1, DAYS + 1):
        b = boss(d)
        eps.append({'id': f'D{d:02d}-AM', 'kind': 'am', 'day': d, 'post_at': at(d, 'am').isoformat(),
                    'title': f"Day {d}: {b['rom'].title()} aa gaya!", 'boss': b['rom']})
        eps.append({'id': f'D{d:02d}-PM', 'kind': 'pm', 'day': d, 'post_at': at(d, 'pm').isoformat(),
                    'title': f"Day {d}: Team vs {b['rom'].title()}", 'boss': b['rom']})
    eps.append({'id': 'FINALE', 'kind': 'finale', 'day': DAYS + 1,
                'post_at': dt.datetime(2027, 1, 1, 0, 0, tzinfo=IST).isoformat(), 'title': '1 January: GATE OPEN!', 'boss': ''})
    eps.append({'id': 'THANKS', 'kind': 'thanks', 'day': DAYS + 1,
                'post_at': dt.datetime(2027, 1, 1, 12, 30, tzinfo=IST).isoformat(), 'title': 'Team Chhotu Hall of Fame', 'boss': ''})
    return eps


# ------------------------------------------------------------------ helpers
def L(dev, rom, hi=(), fx=()):
    return {'say': dev, 'cap': rom, 'hi': list(hi), 'fx': list(fx)}


def nwords(s):
    return len(s.split())


def boss_fx(b, x=360, sc=1.5, at_=0, dt_=0.0):
    return {'op': 'boss', 'name': b['rom'], 'color': b['color'], 'eyes': b['eyes'], 'prop': b['prop'], 'x': x, 'sc': sc, 'at': at_, 'dt': dt_}


def head_fx(day, keys_have, days_left):
    fx = [{'op': 'intro_cam', 'at': 'end'}, {'op': 'chip', 'text': f'DAY {day}', 'at': 'start', 'dt': 0.2},
          {'op': 'keymeter', 'have': keys_have, 'total': DAYS, 'at': 'start', 'dt': 0.4}]
    if days_left is not None:
        fx.append({'op': 'chip', 'text': f'{days_left} DIN BAAKI', 'col': '#ff8fc8', 'at': 'start', 'dt': 0.6})
    return fx


def upgrade_form(f):
    return 'ninja' if f == 'gym' else f


# ------------------------------------------------------------------ episodes
def ep_am(day, ctx):
    b = boss(day)
    left = (dt.date(2027, 1, 1) - (SEASON_START + dt.timedelta(days=day - 1))).days
    nb = nwords(b['dev'])
    lines = []
    lines.append(L(f'दिन {day}। गेट खुलने में बस {left} दिन बाकी हैं।', f'DAY {day} GATE KHULNE ME BAS {left} DIN BAAKI HAIN',
                   ['DAY', str(day), str(left)], head_fx(day, day - 1, left)))
    lines.append(L(f'आज गेट से बाहर निकला है... {b["dev"]}!', f'AAJ GATE SE BAHAR NIKLA HAI {b["rom"]}!',
                   b['rom'].split() + [b['rom'].split()[-1] + '!'], [boss_fx(b, at_=5)]))
    pw_d, pw_r = b['power']
    lines.append(L(pw_d, pw_r, [], [{'op': 'boss_laugh', 'at': nwords(pw_d) // 2, 'comic': 'HA HA HA!'},
                                    {'op': 'shake', 'amp': 5, 'at': nwords(pw_d) - 1}]))
    if day <= 3:
        lines.append(L('और छोटू अकेला इसका सामना नहीं कर सकता।', 'AUR CHHOTU AKELA ISKA SAAMNA NAHI KAR SAKTA', ['CHHOTU', 'AKELA'],
                       [{'op': 'char', 'form': 'sust', 'x': 210, 'sc': 0.92, 'at': 'start'},
                        {'op': 'boss_move', 'x': 540, 'sc': 1.05, 'at': 'start'}]))
    else:
        lines.append(L('छोटू को आज फिर तुम्हारी ज़रूरत है।', 'CHHOTU KO AAJ PHIR TUMHARI ZAROORAT HAI', ['CHHOTU', 'ZAROORAT'],
                       [{'op': 'char', 'form': 'sust', 'x': 210, 'sc': 0.92, 'at': 'start'},
                        {'op': 'boss_move', 'x': 540, 'sc': 1.05, 'at': 'start'}]))
    f2 = upgrade_form(b['form'])
    lines.append(L('लाइक करो तो छोटू को ताक़त मिलेगी, और शेयर करो तो नई पावर।',
                   'LIKE KARO TO CHHOTU KO TAAQAT MILEGI AUR SHARE KARO TO NAYI POWER', ['LIKE', 'SHARE', 'TAAQAT', 'POWER'],
                   [{'op': 'bar', 'at': 'start'}, {'op': 'press', 'btn': 'like', 'at': 0},
                    {'op': 'char', 'form': 'gym', 'at': 6}, {'op': 'press', 'btn': 'share', 'at': 9},
                    {'op': 'char', 'form': f2, 'at': 12}]))
    lines.append(L('कमेंट करो, और तुम्हारा नाम छोटू की टीम में होगा।', 'COMMENT KARO AUR TUMHARA NAAM CHHOTU KI TEAM ME HOGA',
                   ['COMMENT', 'NAAM', 'TEAM'],
                   [{'op': 'press', 'btn': 'comment', 'at': 0}, {'op': 'badge', 'name': '@username', 'at': 4, 'y': 560},
                    {'op': 'badge_off', 'at': 'end', 'dt': -0.1}]))
    lines.append(L('शाम साढ़े सात बजे होगी असली लड़ाई। तैयार रहना!', 'SHAAM 7:30 _ BAJE HOGI ASLI LADAI TAIYAAR REHNA!',
                   ['7:30', 'LADAI'],
                   [{'op': 'press', 'btn': 'follow', 'at': 0}, {'op': 'banner', 'text': 'AAJ SHAAM 7:30 BAJE', 'at': 1, 'y': 560, 'size': 54},
                    {'op': 'boss_laugh', 'at': 'end', 'dt': -0.2, 'comic': 'AAJAO!', 'y': 760}]))
    cap = (f"DAY {day} | {b['rom']} aa gaya! 😱\n\n"
           f"Chhotu akela nahi lad sakta... ❤️ LIKE karo to power milegi, 🔁 SHARE karo to nayi power!\n"
           f"💬 COMMENT mein apna username likho — aaj shaam 7:30 ki video mein TUMHARA NAAM Chhotu ki team mein aayega! 🛡️\n\n"
           f"🔒 Gate khulne mein {left} din baaki | 🗝️ Chaabi {day - 1}/{DAYS}\n\n"
           f"{TAG} #1january #newyear2027 #newyearresolution #animation #cartoon #hindi #reels #trending #motivation")
    return {'lines': lines, 'caption': cap, 'seed': day, 'music_up_line': 4, 'thumb_line': 1}


def ep_pm(day, ctx):
    b = boss(day)
    nb = nwords(b['dev'])
    new = ctx.get('new_names', [])[:12]
    fill = ctx.get('fill_names', [])
    team = (new + [n for n in fill if n not in new])[:12]
    top = ctx.get('top_name')
    lines = []
    fx = head_fx(day, day - 1, None)
    fx[0] = {'op': 'intro_cam', 'at': 0, 'dt': 0.3}
    fx += [boss_fx(b, at_=0, dt_=0.7), {'op': 'mcrowd', 'at': nb + 1}, {'op': 'shake', 'amp': 8, 'at': nb + 3}]
    lines.append(L(f'{b["dev"]} ने गेट पर हमला कर दिया है!', f'{b["rom"]} NE GATE PAR HAMLA KAR DIYA HAI!',
                   b['rom'].split() + ['HAMLA'], fx))
    if new:
        n = len(new)
        lines.append(L(f'लेकिन इस बार छोटू के साथ हैं {n} नए योद्धा!', f'LEKIN IS BAAR CHHOTU KE SAATH HAIN {n} NAYE YODHA!',
                       [str(n), 'YODHA!', 'YODHA'],
                       [{'op': 'boss_move', 'x': 545, 'sc': 1.0, 'at': 'start'}, {'op': 'mcrowd_off', 'at': 'start'},
                        {'op': 'char', 'form': 'gym', 'x': 215, 'sc': 0.95, 'at': 'start', 'dt': 0.1},
                        {'op': 'namegrid', 'names': new, 'title': f'TEAM CHHOTU +{n}', 'at': 7, 'dur': 3.4},
                        {'op': 'supporters', 'names': team, 'at': 'end', 'dt': 0.3}]))
    else:
        lines.append(L('लेकिन इस बार छोटू के साथ है उसकी पूरी टीम!', 'LEKIN IS BAAR CHHOTU KE SAATH HAI USKI POORI TEAM!',
                       ['TEAM!', 'TEAM'],
                       [{'op': 'boss_move', 'x': 545, 'sc': 1.0, 'at': 'start'}, {'op': 'mcrowd_off', 'at': 'start'},
                        {'op': 'char', 'form': 'gym', 'x': 215, 'sc': 0.95, 'at': 'start', 'dt': 0.1},
                        {'op': 'supporters', 'names': team, 'at': 7}]))
    if top:
        lines.append(L('और शील्ड पर चमक रहा है आज के सबसे बड़े फ़ैन का नाम!', 'AUR SHIELD PAR CHAMAK RAHA HAI AAJ KE SABSE BADE FAN KA NAAM!',
                       ['SHIELD', 'FAN'],
                       [{'op': 'char', 'form': 'hero', 'at': 1}, {'op': 'badge', 'name': top, 'at': 8, 'y': 560},
                        {'op': 'badge_fly', 'at': 12, 'dt': -0.05}]))
    else:
        lines.append(L('और शील्ड पर जगह खाली है, तुम्हारे नाम के लिए!', 'AUR SHIELD PAR JAGAH KHAALI HAI TUMHARE NAAM KE LIYE!',
                       ['SHIELD', 'NAAM'],
                       [{'op': 'char', 'form': 'hero', 'at': 1}, {'op': 'badge', 'name': '@tumhara_naam', 'at': 6, 'y': 560},
                        {'op': 'badge_off', 'at': 'end'}]))
    wk_d, wk_r = b['weak']
    nw = nwords(wk_d)
    lines.append(L(wk_d, wk_r, [w for w in wk_r.split() if w.strip('!,') in ('ALARM', 'CHARGER', 'ABHI', 'SALAD', 'MEHNAT', 'FOCUS', 'PLAN', 'HAMLA', 'GAME')],
                   [{'op': 'rays', 'at': 'start'}, {'op': 'char_move', 'x': 235, 'sc': 0.92, 'at': 'start'},
                    {'op': 'horde', 'at': 1}, {'op': 'horde_poof', 'text': b['finisher'], 'at': nw - 1, 'dt': 0.1},
                    {'op': 'boss_hit', 'at': nw - 1, 'dt': 0.1, 'amp': 10}]))
    if day < DAYS:
        lines.append(L(f'{b["dev"]} हार गया! और छोटू को मिला चाबी का एक और टुकड़ा।', f'{b["rom"]} HAAR GAYA! AUR CHHOTU KO MILA CHAABI KA EK AUR TUKDA',
                       ['HAAR', 'CHAABI', 'TUKDA'],
                       [{'op': 'boss_defeat', 'at': nb, 'comic': 'K.O.!'}, {'op': 'keypiece', 'at': nb + 6, 'x': 560, 'y': 860},
                        {'op': 'rays_off', 'at': 'end'}]))
        M = monsters_left(day)
        lines.append(L(f'अब गेट के पीछे बचे हैं सिर्फ़ {M} मॉन्स्टर्स।', f'AB GATE KE PEECHHE BACHE HAIN SIRF {M:,} MONSTERS',
                       [f'{M:,}', 'MONSTERS'],
                       [{'op': 'counter', 'frm': monsters_left(day - 1) if day > 1 else TOTAL_MONSTERS, 'to': M,
                         'label': 'MONSTERS BAAKI', 'at': 6, 'dt': -0.2, 'dur': 1.0, 'y': 80}]))
        nx = boss(day + 1)
        nn = nwords(nx['dev'])
        lines.append(L(f'कल आ रहा है... {nx["dev"]}। कमेंट करो, अगली वीडियो में तुम्हारा नाम!',
                       f'KAL AA RAHA HAI {nx["rom"]} COMMENT KARO AGLI VIDEO ME TUMHARA NAAM!',
                       ['COMMENT', 'NAAM!'] + nx['rom'].split(),
                       [{'op': 'counter_off', 'at': 'start'}, {'op': 'silhouette', 'color': nx['color'], 'eyes': nx['eyes'], 'prop': nx['prop'], 'at': 3},
                        {'op': 'bar', 'at': 'start'}, {'op': 'press', 'btn': 'like', 'at': 'start', 'dt': 0.3},
                        {'op': 'press', 'btn': 'comment', 'at': 4 + nn}, {'op': 'press', 'btn': 'follow', 'at': 'end', 'dt': -0.6},
                        {'op': 'press', 'btn': 'share', 'at': 'end', 'dt': -0.2}]))
    else:
        lines.append(L(f'{b["dev"]} हार गया! और छोटू को मिला चाबी का आख़िरी टुकड़ा।', f'{b["rom"]} HAAR GAYA! AUR CHHOTU KO MILA CHAABI KA AAKHRI TUKDA',
                       ['HAAR', 'AAKHRI', 'TUKDA'],
                       [{'op': 'boss_defeat', 'at': nb, 'comic': 'K.O.!'}, {'op': 'keypiece', 'at': nb + 6, 'x': 560, 'y': 860},
                        {'op': 'rays_off', 'at': 'end'}]))
        lines.append(L('अब गेट के पीछे एक भी मॉन्स्टर नहीं बचा!', 'AB GATE KE PEECHHE EK BHI MONSTER NAHI BACHA!',
                       ['EK', 'BHI'], [{'op': 'counter', 'frm': monsters_left(day - 1), 'to': 0, 'label': 'MONSTERS BAAKI', 'at': 3, 'dur': 0.9}]))
        lines.append(L('आज रात बारह बजे... गेट खुलेगा! तैयार हो?', 'AAJ RAAT 12 BAJE GATE KHULEGA! TAIYAAR HO?',
                       ['12', 'KHULEGA!'],
                       [{'op': 'counter_off', 'at': 'start'}, {'op': 'banner', 'text': 'AAJ RAAT 12 BAJE', 'at': 2, 'y': 560, 'size': 60},
                        {'op': 'bar', 'at': 'start'}, {'op': 'press', 'btn': 'like', 'at': 1}, {'op': 'press', 'btn': 'comment', 'at': 3},
                        {'op': 'press', 'btn': 'follow', 'at': 5}, {'op': 'press', 'btn': 'share', 'at': 'end', 'dt': -0.2}]))
    names_txt = ' '.join(n for n in new[:10])
    cap = (f"DAY {day} | {b['rom']} vs TEAM CHHOTU ⚔️\n\n"
           + (f"Aaj ki team mein aaye: {names_txt} 🔥\n" if new else '')
           + (f"🛡️ Shield par: {top}\n" if top else '')
           + f"\n🗝️ Chaabi {day}/{DAYS} | 👾 {monsters_left(day):,} monsters baaki\n"
           f"💬 COMMENT mein apna username likho — agli video mein tumhara naam aayega!\n\n"
           f"{TAG} #1january #newyear2027 #animation #cartoon #hindi #reels #trending #motivation")
    return {'lines': lines, 'caption': cap, 'seed': day + 7, 'music_up_line': 1, 'thumb_line': 3}


def ep_finale(ctx):
    top = ctx.get('top_name')
    army = ctx.get('all_names', [])[:40]
    lines = []
    lines.append(L('बारह बज गए... एक जनवरी आ गई!', '12 BAJ GAYE 1 JANUARY AA GAYI!', ['12', 'JANUARY'],
                   [{'op': 'intro_cam', 'at': 'end'}, {'op': 'fireworks', 'at': 3}, {'op': 'keymeter', 'have': DAYS, 'at': 'start', 'dt': 0.3},
                    {'op': 'chip', 'text': 'FINALE', 'at': 'start', 'dt': 0.2}]))
    lines.append(L('छब्बीस दिन, छब्बीस मॉन्स्टर्स, और छब्बीस चाबी के टुकड़े।', '26 DIN 26 MONSTERS AUR 26 CHAABI KE TUKDE',
                   ['26', 'CHAABI'], [{'op': 'bigkey', 'at': 4}]))
    lines.append(L('अब वक़्त है... गेट खोलने का!', 'AB WAQT HAI GATE KHOLNE KA!', ['GATE', 'KHOLNE'],
                   [{'op': 'bigkey_fly', 'at': 3}]))
    lines.append(L('तीन, दो, एक... खुल जा गेट!', '3 2 1 KHUL JA GATE!', ['KHUL', 'GATE!'],
                   [{'op': 'comic', 'text': '3', 'size': 150, 'at': 0, 'dur': 0.5, 'y': 700, 'rot': 0},
                    {'op': 'comic', 'text': '2', 'size': 150, 'at': 1, 'dur': 0.5, 'y': 700, 'rot': 0},
                    {'op': 'comic', 'text': '1', 'size': 150, 'at': 2, 'dur': 0.5, 'y': 700, 'rot': 0},
                    {'op': 'gate_open', 'at': 3}]))
    fx5 = [{'op': 'char', 'form': 'hero', 'x': 360, 'sc': 1.0, 'at': 'start'}, {'op': 'rays', 'at': 'start'},
           {'op': 'supporters', 'names': army, 'layout': 'army', 'at': 4}]
    if top:
        fx5.append({'op': 'shield', 'name': top, 'at': 'start'})
    lines.append(L('और ये रही छोटू की पूरी टीम... जिसने ये सब मुमकिन किया!', 'AUR YE RAHI CHHOTU KI POORI TEAM JISNE YE SAB MUMKIN KIYA!',
                   ['TEAM', 'MUMKIN'], fx5))
    lines.append(L('हैप्पी न्यू ईयर! इस साल हर आलस को हराना है।', 'HAPPY NEW YEAR! IS SAAL HAR AALAS KO HARANA HAI',
                   ['HAPPY', 'NEW', 'YEAR!', 'HARANA'],
                   [{'op': 'banner', 'text': 'HAPPY NEW YEAR 2027', 'at': 0, 'y': 105, 'size': 62}]))
    lines.append(L('कमेंट करो, अगला सीज़न आ रहा है!', 'COMMENT KARO AGLA SEASON AA RAHA HAI!', ['COMMENT', 'SEASON'],
                   [{'op': 'banner_off', 'at': 'start'}, {'op': 'bar', 'at': 'start'}, {'op': 'press', 'btn': 'like', 'at': 0},
                    {'op': 'press', 'btn': 'comment', 'at': 1}, {'op': 'press', 'btn': 'follow', 'at': 3},
                    {'op': 'press', 'btn': 'share', 'at': 'end', 'dt': -0.2}]))
    cap = ("🎆 1 JANUARY — GATE OPEN! 🎆\n\n26 din, 26 monsters, 26 chaabi ke tukde... aur TEAM CHHOTU jeet gayi! 🛡️\n"
           + (f"Golden shield: {top}\n" if top else '')
           + "\nHAPPY NEW YEAR 2027! 💬 Comment karo — agla season aa raha hai!\n\n"
           f"{TAG} #happynewyear #newyear2027 #1january #animation #cartoon #hindi #reels #trending")
    return {'lines': lines, 'caption': cap, 'seed': 30, 'music_up_line': 1, 'thumb_line': 4, 'tail': 1.8}


def ep_thanks(ctx):
    top = ctx.get('top_name')
    board = ctx.get('leaderboard', [])[:8]
    team = ctx.get('all_names', [])[:12]
    lines = []
    lines.append(L('गेट खुल गया, और मॉन्स्टर्स भाग गए!', 'GATE KHUL GAYA AUR MONSTERS BHAAG GAYE!', ['KHUL', 'BHAAG'],
                   [{'op': 'gate_opened', 'at': 'start'}, {'op': 'intro_cam', 'at': 'end'}, {'op': 'fireworks', 'at': 'start'},
                    {'op': 'chip', 'text': 'HALL OF FAME', 'at': 'start', 'dt': 0.2}]))
    fx2 = [{'op': 'char', 'form': 'hero', 'x': 360, 'sc': 1.0, 'at': 'start'}]
    if top:
        fx2.append({'op': 'shield', 'name': top, 'at': 'start'})
    if board:
        fx2.append({'op': 'leaderboard', 'rows': [list(r) for r in board], 'title': 'TOP YODHA', 'at': 3})
    lines.append(L('ये हैं छोटू की टीम के टॉप योद्धा!', 'YE HAIN CHHOTU KI TEAM KE TOP YODHA!', ['TOP', 'YODHA!'], fx2))
    lines.append(L('सबसे ज़्यादा कमेंट करने वाले को मिलता है गोल्डन शील्ड!', 'SABSE ZYADA COMMENT KARNE WAALE KO MILTA HAI GOLDEN SHIELD!',
                   ['GOLDEN', 'SHIELD!'],
                   [{'op': 'leaderboard_off', 'at': 'start', 'dt': 0.6}, {'op': 'rays', 'at': 'start'}]
                   + ([{'op': 'badge', 'name': top, 'at': 7, 'y': 600}, {'op': 'badge_off', 'at': 'end'}] if top else [])))
    lines.append(L('थैंक यू टीम छोटू! अगला सीज़न जल्द आ रहा है।', 'THANK YOU TEAM CHHOTU! AGLA SEASON JALD AA RAHA HAI',
                   ['THANK', 'YOU', 'SEASON'],
                   [{'op': 'supporters', 'names': team, 'at': 2}, {'op': 'banner', 'text': 'THANK YOU!', 'at': 0, 'y': 600, 'size': 70, 'dur': 2.2}]))
    lines.append(L('फ़ॉलो कर लो, ताकि कुछ भी मिस ना हो!', 'FOLLOW KAR LO TAAKI KUCH BHI MISS NA HO!', ['FOLLOW', 'MISS'],
                   [{'op': 'bar', 'at': 'start'}, {'op': 'press', 'btn': 'follow', 'at': 0}, {'op': 'press', 'btn': 'like', 'at': 3},
                    {'op': 'press', 'btn': 'comment', 'at': 5}, {'op': 'press', 'btn': 'share', 'at': 'end', 'dt': -0.2}]))
    names = ' '.join(r[0] for r in board[:5])
    cap = ("🏆 TEAM CHHOTU — HALL OF FAME 🏆\n\n" + (f"Top yodha: {names}\n" if names else '')
           + "Thank you sabko! Agla season jald aa raha hai — FOLLOW kar lo! 🔔\n\n"
           f"{TAG} #newyear2027 #1january #animation #cartoon #hindi #reels")
    return {'lines': lines, 'caption': cap, 'seed': 31, 'music_up_line': 1, 'thumb_line': 1}


def make_spec(ep, ctx):
    k = ep['kind']
    if k == 'am':
        spec = ep_am(ep['day'], ctx)
    elif k == 'pm':
        spec = ep_pm(ep['day'], ctx)
    elif k == 'finale':
        spec = ep_finale(ctx)
    else:
        spec = ep_thanks(ctx)
    spec.update({'id': ep['id'], 'title': ep['title'], 'post_at': ep['post_at']})
    return spec


def validate():
    """Check that every spoken line and its caption have the same number of words."""
    ctx = {'new_names': ['@a', '@b'], 'fill_names': ['@c'], 'top_name': '@a', 'all_names': ['@a', '@b'], 'leaderboard': [['@a', 3]]}
    bad = []
    for ctxv in (ctx, {}):
        for ep in schedule():
            spec = make_spec(ep, ctxv)
            for i, l in enumerate(spec['lines']):
                if nwords(l['say']) != nwords(l['cap']):
                    bad.append((ep['id'], i, nwords(l['say']), nwords(l['cap']), l['say'], l['cap']))
    return bad


if __name__ == '__main__':
    b = validate()
    for x in b:
        print(x)
    print('mismatches:', len(b), 'episodes:', len(schedule()))
