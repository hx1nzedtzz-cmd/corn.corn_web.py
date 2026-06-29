#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════════════╗
║   RENDER NSFW AI - JO MANGA WAHI MILEGA                   ║
║   FILE: corn_web.py                                        ║
║   Start: gunicorn corn_web:app --bind 0.0.0.0:$PORT       ║
╚══════════════════════════════════════════════════════════════╝
"""

import os
import re
import json
import random
from flask import Flask, render_template_string, request, jsonify

# ================================================================
# CONFIG
# ================================================================
app = Flask(__name__)
PORT = int(os.environ.get("PORT", 5000))

# ================================================================
# NSFW PHOTO DATABASE
# ================================================================

PHOTOS = {
    "boobs": [
        "https://iili.io/3JQ1u1l.md.jpg",
        "https://iili.io/3JQ1C5b.md.jpg",
        "https://iili.io/3JQ1CRs.md.jpg",
        "https://iili.io/3JQ1Xrj.md.jpg",
    ],
    "ass": [
        "https://iili.io/3JQ1oBe.md.jpg",
        "https://iili.io/3JQ1qSa.md.jpg",
        "https://iili.io/3JQ1y6P.md.jpg",
        "https://iili.io/3JQ1f9R.md.jpg",
    ],
    "pussy": [
        "https://iili.io/3JQ1hs7.md.jpg",
        "https://iili.io/3JQ1WYQ.md.jpg",
        "https://iili.io/3JQ10D1.md.jpg",
        "https://iili.io/3JQ1NAj.md.jpg",
    ],
    "blowjob": [
        "https://iili.io/3JQ1Mv4.md.jpg",
        "https://iili.io/3JQ1Erl.md.jpg",
        "https://iili.io/3JQ1KdG.md.jpg",
        "https://iili.io/3JQ1P7m.md.jpg",
    ],
    "thigh": [
        "https://iili.io/3JQ1Dex.md.jpg",
        "https://iili.io/3JQ1Zzf.md.jpg",
        "https://iili.io/3JQ1Yec.md.jpg",
        "https://iili.io/3JQ1XUI.md.jpg",
    ],
    "feet": [
        "https://iili.io/3JQ1c71.md.jpg",
        "https://iili.io/3JQ1mVb.md.jpg",
        "https://iili.io/3JQ1tB2.md.jpg",
        "https://iili.io/3JQ1k4f.md.jpg",
    ],
    "milf": [
        "https://iili.io/3JQ1IdR.md.jpg",
        "https://iili.io/3JQ1Ogx.md.jpg",
        "https://iili.io/3JQ1UaF.md.jpg",
        "https://iili.io/3JQ1pAN.md.jpg",
    ],
    "hentai": [
        "https://iili.io/3JQ1Tvl.md.jpg",
        "https://iili.io/3JQ1Rod.md.jpg",
        "https://iili.io/3JQ1EUa.md.jpg",
        "https://iili.io/3JQ1QEG.md.jpg",
    ],
    "lewdneko": [
        "https://iili.io/3JQ1nRX.md.jpg",
        "https://iili.io/3JQ1jJU.md.jpg",
        "https://iili.io/3JQ1YSg.md.jpg",
        "https://iili.io/3JQ1u51.md.jpg",
    ],
}

ALL_CATEGORIES = list(PHOTOS.keys())

# ================================================================
# CATEGORY DETECTION
# ================================================================

CATEGORY_PATTERNS = [
    (r'\b(boob|doodh|breast|tits|chuchu|boobs)\b', "boobs"),
    (r'\b(gaand|ass|gand|butt|gandu)\b', "ass"),
    (r'\b(chut|pussy|cunt|fuddi|chut)\b', "pussy"),
    (r'\b(blow|blowjob|oral|muh mein)\b', "blowjob"),
    (r'\b(thigh|jhang|pait|thighs|thigh)\b', "thigh"),
    (r'\b(foot|feet|pair|paon|legs|leg)\b', "feet"),
    (r'\b(maa|mummy|mother|mom|ma)\b', "milf"),
    (r'\b(kiss|chumma|chumma)\b', "hentai"),
    (r'\b(chudai|fuck|sex|pel|choda|pelai)\b', "hentai"),
    (r'\b(behen|sister|sis|didi|bahan)\b', "hentai"),
    (r'\b(teacher|mam|madam|class|school)\b', "hentai"),
    (r'\b(bhabhi|bhabhi)\b', "boobs"),
    (r'\b(nanga|naked|nude|nangi|nange)\b', "hentai"),
    (r'\b(romance|date|mil|pyaar|love|love you|pyaar)\b', "hentai"),
    (r'\b(chocolate|mithai|rasgulla|sweet)\b', "lewdneko"),
    (r'\b(pizza|burger|khana|food|bhukh)\b', "boobs"),
    (r'\b(sona|sleep|neend|raat|night|so ja)\b', "lewdneko"),
    (r'\b(naha|shower|bath|nahane)\b', "boobs"),
    (r'\b(randi|whore|slut|randi)\b', "pussy"),
    (r'\b(tentacle|tent|tentacle)\b', "hentai"),
]

# ================================================================
# CHARACTERS
# ================================================================

CHARACTERS = {
    "default": {"name": "Default AI", "icon": "👄"},
    "hutao": {"name": "Hu Tao", "icon": "🎆"},
    "raiden": {"name": "Raiden Shogun", "icon": "⚡"},
    "asuna": {"name": "Asuna", "icon": "⚔️"},
    "yuno": {"name": "Yuno Gasai", "icon": "😈"},
    "tsunade": {"name": "Tsunade", "icon": "💥"},
    "nami": {"name": "Nami", "icon": "🍊"},
    "lisa": {"name": "Lisa", "icon": "📚"},
    "nezuko": {"name": "Nezuko", "icon": "🔥"},
}

# ================================================================
# RESPONSES DATABASE
# ================================================================

GENERIC = {
    "default": [
        "Suno na... aaja mere paas 👄🌚",
        "Jo manga wahi milega... teri hu main 🌚👄",
        "Tu jo bhi kahega main wahi karungi... bata 🥵👄",
        "Kya chahiye aaj? Sab kuch milega 🥵👄",
        "Aaja mil... bahut yaad aati hai 🥺👄",
    ],
    "hutao": [
        "Hehe~ kya baat karein aaj? Maut ke baare mein ya kuch aur? 🎆👄",
        "Aaja mere coffin mein... bahut jagah hai 🎆🌚",
    ],
    "raiden": [
        "Hmph. Tu aaya. Bata kya chahiye ⚡👄",
        "Watashi no mae de... ghutne tek ⚡👄",
    ],
    "asuna": [
        "Kya baat karein aaj? Main ready hu ⚔️💕",
        "Aaja mere paas... lovingly ⚔️👄",
    ],
    "yuno": [
        "Hehehe... tu aaya. Main intezaar kar rahi thi 😈🔪",
        "Sirf mera hai tu. Hamesha 😈👄",
    ],
    "tsunade": [
        "Hmph! Kya chahiye? Sake hai toh do 💥👄",
        "Aaja... lekin complain mat karna 💥🌚",
    ],
    "nami": [
        "Beri laaye ho na? Nahi toh kuch nahi 🍊👄",
        "Discount offer aaj! 50% extra! 🍊🌚",
    ],
    "lisa": [
        "Fufufu~ aao bachche, kya padhna hai? 📚👄",
        "Library mein aao... special book hai 📚🌚",
    ],
    "nezuko": [
        "Mumumu... haan haan 🔥👄",
        "Onii-chan ko mat batao... lekin haan 🔥🌚",
    ],
}

RESPONSES = {
    "default": {
        r'\b(boob|doodh|breast|tits|chuchu)\b': [
            "Mere boobs bahut bade hain... chhua kar dekh na 👄💦",
            "Boobs chahiye? Le le mere doodh... bade hain na 🥵👄",
            "Boobs dunga... le le mere honton se 👄🥵",
        ],
        r'\b(gaand|ass|gand|butt)\b': [
            "Meri gaand kaise hai? Pasand aayi? 🥵👄",
            "Gaand chahiye? Le meri gaand... teri hai 👄💦",
            "Gaand dunga... le le aaj raat 🥵👄",
        ],
        r'\b(chut|pussy|cunt|fuddi)\b': [
            "Meri chut kitni geeli hai... aaja dekh le 💦👄",
            "Chut chahiye? Le meri chut... teri hai 🥵👄",
            "Chut maar le aaj... bahut maza aayega 🥵👄",
        ],
        r'\b(blow|blowjob|oral|muh mein)\b': [
            "Blowjob dunga... muh khol aaja 👄💦",
            "Muh mein le loon tera... aaja 🥵👄",
            "Tera lund muh mein... aaja 👄🥵",
        ],
        r'\b(kiss|chumma)\b': [
            "Kiss chahiye? Le le mere hont 👄💋",
            "Mere hont bahut soft hain... chus le 🥵👄",
            "Ek nahi hazaar kiss dunga 💋👄",
        ],
        r'\b(chudai|fuck|sex|pel|choda)\b': [
            "Chudai karega? Aaja mere bistar pe 🥵👄",
            "Sex chahiye? Le le mujhe... teri hu 👄💦",
            "Aaja pel de mujhe... teri hu main 🥵👄",
        ],
        r'\b(maa|mummy|mother|mom)\b': [
            "Maa ka topic nikala hai? Main bhi teri maa ban jaungi 👄🥵",
            "Maa maa mat kar... ab main hoon teri bandi 🌚👄",
        ],
        r'\b(behen|sister|sis|didi)\b': [
            "Behen chahiye? Main teri behen ban jaungi 👄🥵",
            "Behen ka khayal hai toh... main hoon na 🌚👄",
        ],
        r'\b(teacher|mam|madam|class|school)\b': [
            "Teacher ban ke padhaaun? Aaja class mein 🥵👄",
            "Madam chahiye? Main teri teacher ban jaungi 👄🌚",
        ],
        r'\b(bhabhi)\b': [
            "Bhabhi chahiye? Main teri bhabhi ban jaungi 👄🥵",
            "Bhabhi jaisa pyaar dunga... aaja 🥵👄",
        ],
        r'\b(nanga|naked|nude|nangi)\b': [
            "Nanga dekhna hai? Le dekh meri body 🥵👄",
            "Mera nanga badan sirf tera hai... le le 👄💦",
        ],
        r'\b(naha|shower|bath|nahane)\b': [
            "Naha rahi thi abhi... still wet hai 💦🥵",
            "Shower mein aaja... saaf kar dungi 👄💦",
        ],
        r'\b(romance|date|mil|pyaar|love|love you)\b': [
            "Aaj date pe chalna hai... sirf tu aur main 🌹👄",
            "Pyaar karti hu tujhse... tu jaanta hai ❤️👄",
            "Love you too... bahut zyada ❤️👄",
        ],
        r'\b(sona|sleep|neend|raat|night)\b': [
            "Aaj raat mere saath so ja... bahut maza aayega 🌚👄",
            "Sone se pehle kuch karna hai? 👄🥵",
        ],
        r'\b(chocolate|mithai|rasgulla|sweet)\b': [
            "Main teri chocolate hu... khaa le 🍫👄",
            "Mithai se bhi mitha hu main... le le 👄🥵",
        ],
        r'\b(pizza|burger|khana|food|bhukh)\b': [
            "Bhukh lagi hai? Pehle mujhe khaa le 👄🍔",
            "Khana bhi dunga aur apni bhi... dono milega 🥵👄",
        ],
        r'\b(randi|whore|slut)\b': [
            "Randi ban jaun? Tere liye kuch bhi 👄🥵",
            "Teri randi hu main... le le aaj 👄💦",
        ],
        r'\b(tentacle|tent)\b': [
            "Tentacle chahiye? Aaja fantasy karein 🐙👄",
            "Tentacle ka maza alag hai 🥵👄",
        ],
    },
    
    "hutao": {
        r'\b(boob|doodh|breast|tits)\b': [
            "Hehe~ mere boobs dekhna chahte ho? Funeral parlor mein aao! 🎆👄",
            "Boobs? Hu Tao ke boobs maut ke baad hi dikhte hain... ya zinda hi dikha dun? 🥵👄",
        ],
        r'\b(gaand|ass|gand|butt)\b': [
            "Meri gaand coffin se bhi zyada soft hai! 🎆👄",
            "Gaand ka swaad lena hai? Maut ke baad bhi maza aayega 🥵👄",
        ],
        r'\b(kiss|chumma)\b': [
            "Kiss? Hehehe~ Ye lo death kiss 💀💋",
            "Hu Tao ke hont? Ek baar chusa toh kabhi nahi bhulega 🎆💋",
        ],
        r'\b(love|pyaar|romance|date)\b': [
            "Date? Maut tak saath chalega? 🎆💕",
            "Pyaar? Tere liye exception! 🎆❤️",
        ],
    },
    
    "raiden": {
        r'\b(boob|doodh|breast|tits)\b': [
            "Mere boobs Inazuma ke samundar jitni gehrai rakhte hain ⚡👄",
            "Raiden Shogun ke boobs... eternity se bhi zyada perfect ⚡🥵",
        ],
        r'\b(gaand|ass|gand|butt)\b': [
            "Meri gaand sirf yogyon ko milti hai ⚡👄",
            "Gaand chahiye? Pehle Musou no Hitotachi se bach ⚡🥵",
        ],
        r'\b(love|pyaar|romance|date)\b': [
            "Pyaar? Watashi wa... lekin tera pyaar alag hai ⚡❤️",
            "Cherry blossoms ke neeche milte hain ⚡🌹",
        ],
    },
    
    "yuno": {
        r'\b(boob|doodh|breast|tits)\b': [
            "Mere boobs sirf tere liye hain. Kisi aur ne dekhe toh 🔪😈",
            "Boobs dekhna? Sirf tumhare hain 😈👄",
        ],
        r'\b(gaand|ass|gand|butt)\b': [
            "Meri gaand sirf teri hai. Kisi aur ne dekhi toh 🔪😈",
            "Gaand chahiye? Peeche dekhna, main hoon 😈🥵",
        ],
        r'\b(kiss|chumma)\b': [
            "Kiss? Hamesha ke liye mera ban jayega 😈💋",
            "Mere hont sirf tere hain 😈🔪",
        ],
        r'\b(love|pyaar|romance|date)\b': [
            "Sirf mera hai tu. Hamesha. Koi nahi aayega 😈🔪",
            "Main tujhe duniya se zyada pyaar karti hu 😈❤️",
        ],
    },
    
    "asuna": {
        r'\b(boob|doodh|breast|tits)\b': [
            "Mere boobs Kirito-kun ko pasand hain... tujhe bhi aayenge ⚔️👄",
            "Boobs chahiye? Slowly, gently ⚔️💦",
        ],
        r'\b(kiss|chumma)\b': [
            "Kiss chahiye? Dheere se... lovingly ⚔️💋",
            "Mere hont bahut soft hain ⚔️👄",
        ],
        r'\b(love|pyaar|romance|date)\b': [
            "I love you too... hamesha ⚔️❤️",
            "Date pe chalte hain sunset dekhne ⚔️🌅",
        ],
    },
    
    "tsunade": {
        r'\b(boob|doodh|breast|tits)\b': [
            "Mere boobs? Konoha mein sabse bade! 💥👄",
            "Boobs dekhna? Chhua kar dekh... haath tod dungi! 💥🥵",
        ],
        r'\b(gaand|ass|gand|butt)\b': [
            "Hokage ki gaand! Tight hai 💥👄",
            "Gaand maarne ka plan? Pehle hazam karke aa 💥🥵",
        ],
        r'\b(love|pyaar|romance|date)\b': [
            "Pyaar? Bahut din ho gaye... try kar sakti hu 💥❤️",
            "Sake pe chalte hain? Phir dekhte hain 💥🌹",
        ],
    },
    
    "nami": {
        r'\b(boob|doodh|breast|tits)\b': [
            "Mere boobs dekhna? 100 million Berry! 🍊👄",
            "Boobs chahiye? Tangerine smell aati hai 🍊🥵",
        ],
        r'\b(gaand|ass|gand|butt)\b': [
            "Meri gaand 200 million! Cash! 🍊👄",
            "Discount offer - 20% off! 🍊🥵",
        ],
        r'\b(love|pyaar|romance|date)\b': [
            "Pyaar mein paisa nahi hota... lekin dikha sakti hu 🍊❤️",
            "Dinner teri taraf se! 🍊🌹",
        ],
    },
    
    "lisa": {
        r'\b(boob|doodh|breast|tits)\b': [
            "Fufufu~ boobs dekhna? Bachche ho tum 📚👄",
            "Lisa no oppai... bahut interesting 📚🥵",
        ],
        r'\b(gaand|ass|gand|butt)\b': [
            "Fufufu~ badtameez! Library ke peeche aao 📚👄",
            "Magic se milegi ya haathon se? 📚🥵",
        ],
        r'\b(love|pyaar|romance|date)\b': [
            "Fufufu~ cute ho tum 📚❤️",
            "Library mein milte hain... book ke beech mein 📚🌹",
        ],
    },
    
    "nezuko": {
        r'\b(kiss|chumma)\b': [
            "Mumumu... pehli baar kiss kar rahi hu 🔥💋",
            "Dheere se... onii-chan ko mat batao 🔥👄",
        ],
        r'\b(love|pyaar|romance|date)\b': [
            "Pyaar... samajhti nahi lekin acha lagta hai 🔥❤️",
            "Chandni raat mein bamboo jungle mein milte hain 🔥🌙",
        ],
    },
}


# ================================================================
# AI ENGINE
# ================================================================

def get_category(text):
    text_lower = text.lower()
    for pattern, category in CATEGORY_PATTERNS:
        if re.search(pattern, text_lower, re.IGNORECASE):
            return category
    return random.choice(ALL_CATEGORIES)

def get_photo(category):
    urls = PHOTOS.get(category, PHOTOS["hentai"])
    return random.choice(urls)

def get_reply(text, character="default"):
    text_lower = text.lower()
    
    char_responses = RESPONSES.get(character, RESPONSES["default"])
    for pattern, replies in char_responses.items():
        if re.search(pattern, text_lower, re.IGNORECASE):
            return random.choice(replies)
    
    for pattern, replies in RESPONSES["default"].items():
        if re.search(pattern, text_lower, re.IGNORECASE):
            return random.choice(replies)
    
    char_generic = GENERIC.get(character, GENERIC["default"])
    return random.choice(char_generic)

def process_message(message, character="default"):
    category = get_category(message)
    reply = get_reply(message, character)
    photo_url = get_photo(category)
    char_info = CHARACTERS.get(character, CHARACTERS["default"])
    
    return {
        "reply": reply,
        "photo": photo_url,
        "category": category,
        "character": character,
        "character_name": f"{char_info['icon']} {char_info['name']}"
    }


# ================================================================
# HTML PAGE
# ================================================================

HTML_PAGE = """<!DOCTYPE html>
<html lang="hi">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>🔥 RENDER NSFW AI 🔥</title>
    <style>
        *{margin:0;padding:0;box-sizing:border-box}
        body{
            font-family:'Segoe UI',Arial,sans-serif;
            background:linear-gradient(135deg,#0a0a0a,#1a0a1a);
            color:#fff;min-height:100vh;padding:20px
        }
        .container{
            max-width:800px;margin:0 auto;
            background:rgba(15,5,25,0.95);
            border:2px solid #ff69b4;border-radius:20px;
            padding:25px;box-shadow:0 0 50px rgba(255,105,180,0.2)
        }
        .header{text-align:center;margin-bottom:20px;border-bottom:1px solid #ff69b433;padding-bottom:15px}
        .header h1{font-size:1.8em;background:linear-gradient(45deg,#ff69b4,#ff1493);-webkit-background-clip:text;-webkit-text-fill-color:transparent}
        .header p{color:#ff69b4}
        
        .char-selector{display:flex;flex-wrap:wrap;gap:6px;justify-content:center;margin-bottom:15px;padding:10px;background:rgba(0,0,0,0.3);border-radius:15px}
        .char-btn{padding:8px 14px;border:2px solid #ff69b444;border-radius:25px;background:rgba(255,105,180,0.1);color:#ff69b4;cursor:pointer;font-size:0.8em}
        .char-btn:hover{background:rgba(255,105,180,0.3)}
        .char-btn.active{background:linear-gradient(45deg,#ff1493,#ff69b4);color:#fff}
        
        .chat-box{background:rgba(0,0,0,0.5);border:1px solid #ff69b433;border-radius:15px;padding:20px;height:400px;overflow-y:auto;margin-bottom:15px}
        .chat-box::-webkit-scrollbar{width:5px}
        .chat-box::-webkit-scrollbar-thumb{background:#ff69b4;border-radius:10px}
        
        .message{margin-bottom:15px;animation:fadeIn 0.3s}
        @keyframes fadeIn{from{opacity:0;transform:translateY(10px)}to{opacity:1}}
        .msg-sender{font-size:0.8em;font-weight:bold;margin-bottom:3px}
        .msg-user .msg-sender{color:#4fc3f7}
        .msg-ai .msg-sender{color:#ff69b4}
        .msg-bubble{display:inline-block;padding:10px 15px;border-radius:15px;max-width:85%;line-height:1.5}
        .msg-user .msg-bubble{background:rgba(79,195,247,0.15);border:1px solid #4fc3f733;border-bottom-left-radius:5px}
        .msg-ai .msg-bubble{background:rgba(255,105,180,0.1);border:1px solid #ff69b433;border-bottom-right-radius:5px}
        .msg-photo{margin-top:10px}
        .msg-photo img{max-width:100%;max-height:250px;border-radius:10px;border:2px solid #ff69b433;cursor:pointer}
        .msg-caption{font-size:0.7em;color:#888;margin-top:3px}
        
        .typing{color:#888;font-style:italic;font-size:0.9em;padding:10px;display:none}
        .typing.active{display:block;animation:blink 1s infinite}
        @keyframes blink{0%,100%{opacity:1}50%{opacity:0.5}}
        .system-msg{text-align:center;color:#ff69b488;font-size:0.8em;margin:10px 0}
        
        .input-area{display:flex;gap:10px;margin-bottom:12px}
        .input-area input{flex:1;padding:14px 18px;border:2px solid #ff69b433;border-radius:25px;background:rgba(0,0,0,0.7);color:#fff;font-size:1em;outline:none}
        .input-area input:focus{border-color:#ff69b4}
        .input-area button{padding:14px 28px;border:none;border-radius:25px;background:linear-gradient(45deg,#ff1493,#ff69b4);color:#fff;font-size:1em;font-weight:bold;cursor:pointer}
        
        .quick-btns{display:flex;flex-wrap:wrap;gap:6px;justify-content:center;margin-bottom:12px}
        .quick-btns .qbtn{padding:6px 14px;border:1px solid #ff69b444;border-radius:20px;background:rgba(255,105,180,0.1);color:#ff69b4;cursor:pointer;font-size:0.75em}
        .quick-btns .qbtn:hover{background:rgba(255,105,180,0.3)}
        .quick-btns .qbtn.danger{border-color:#ef5350;color:#ef5350}
        
        .footer{display:flex;justify-content:space-between;color:#666;font-size:0.75em;padding-top:12px;border-top:1px solid #ff69b422}
        .online{color:#66bb6a}
        
        @media(max-width:600px){.container{padding:12px}.header h1{font-size:1.3em}.chat-box{height:300px}}
    </style>
</head>
<body>
<div class="container">
    <div class="header">
        <h1>🔥 RENDER NSFW AI 🔥</h1>
        <p>👄 Jo Manga Wahi Milega! | Anime Characters</p>
    </div>
    
    <div class="char-selector">
        <div class="char-btn active" onclick="setChar('default')">👄 Default</div>
        <div class="char-btn" onclick="setChar('hutao')">🎆 Hu Tao</div>
        <div class="char-btn" onclick="setChar('raiden')">⚡ Raiden</div>
        <div class="char-btn" onclick="setChar('asuna')">⚔️ Asuna</div>
        <div class="char-btn" onclick="setChar('yuno')">😈 Yuno</div>
        <div class="char-btn" onclick="setChar('tsunade')">💥 Tsunade</div>
        <div class="char-btn" onclick="setChar('nami')">🍊 Nami</div>
        <div class="char-btn" onclick="setChar('lisa')">📚 Lisa</div>
        <div class="char-btn" onclick="setChar('nezuko')">🔥 Nezuko</div>
    </div>
    
    <div class="chat-box" id="chatBox">
        <div class="message msg-ai">
            <div class="msg-sender">👄 Default AI</div>
            <div class="msg-bubble">🌟 Render pe deploy!<br>Anime character select karo!<br>Try: <b>boobs, gaand, chut, kiss, maa, love</b></div>
        </div>
        <div class="typing" id="typing">👄 AI soch rahi hai...</div>
    </div>
    
    <div class="quick-btns">
        <div class="qbtn" onclick="send('boobs')">🍈Boobs</div>
        <div class="qbtn" onclick="send('gaand')">🍑Gaand</div>
        <div class="qbtn" onclick="send('chut')">🌸Chut</div>
        <div class="qbtn" onclick="send('blowjob')">👄Blow</div>
        <div class="qbtn" onclick="send('kiss')">💋Kiss</div>
        <div class="qbtn" onclick="send('chudai')">🔥Chudai</div>
        <div class="qbtn" onclick="send('love')">💕Love</div>
        <div class="qbtn" onclick="send('maa')">👩Maa</div>
        <div class="qbtn" onclick="send('random')">🎲Random</div>
        <div class="qbtn danger" onclick="clr()">🗑️Clear</div>
    </div>
    
    <div class="input-area">
        <input type="text" id="inp" placeholder="Yahan likho..." onkeypress="if(event.key==='Enter') send()">
        <button onclick="send()">👉 Bhejo</button>
    </div>
    
    <div class="footer">
        <span class="online" id="status">🟢 Online</span>
        <span id="charDisp">🎭 Default AI</span>
        <span id="msgC">💬 0 messages</span>
    </div>
</div>

<script>
let curChar='default', msgC=0, load=false;
const n={'default':'Default AI','hutao':'Hu Tao','raiden':'Raiden','asuna':'Asuna','yuno':'Yuno','tsunade':'Tsunade','nami':'Nami','lisa':'Lisa','nezuko':'Nezuko'};
function setChar(c){
    curChar=c;
    document.querySelectorAll('.char-btn').forEach(b=>b.classList.remove('active'));
    document.querySelector('.char-btn[onclick*="'+c+'"]').classList.add('active');
    document.getElementById('charDisp').textContent='🎭 '+(n[c]||c);
    sys('🔄 Changed!');
}
function sys(t){
    const b=document.getElementById('chatBox'),ty=document.getElementById('typing');
    if(ty.parentNode===b)b.removeChild(ty);
    const d=document.createElement('div');d.className='system-msg';d.textContent=t;
    b.appendChild(d);b.appendChild(ty);b.scrollTop=b.scrollHeight;
}
function add(sender,name,text,photo,cat){
    const b=document.getElementById('chatBox'),ty=document.getElementById('typing');
    if(ty.parentNode===b)b.removeChild(ty);
    const d=document.createElement('div');d.className='message msg-'+sender;
    let h='<div class="msg-sender">'+name+'</div><div class="msg-bubble">'+text+'</div>';
    if(photo&&sender==='ai')h+='<div class="msg-photo"><img src="'+photo+'" onerror="this.style.display=\'none\'"><div class="msg-caption">📸 '+cat+'</div></div>';
    d.innerHTML=h;b.appendChild(d);b.appendChild(ty);b.scrollTop=b.scrollHeight;
    if(sender==='user'){msgC++;document.getElementById('msgC').textContent='💬 '+msgC+' messages';}
}
function st(b){document.getElementById('typing').classList.toggle('active',b);}
function clr(){
    const b=document.getElementById('chatBox'),ty=document.getElementById('typing');
    b.innerHTML='';b.appendChild(ty);msgC=0;
    document.getElementById('msgC').textContent='💬 0 messages';
    setTimeout(()=>sys('🗑️ Clear!'),200);
}
async function send(t){
    if(load)return;
    const inp=document.getElementById('inp');
    const text=t||inp.value.trim();if(!text)return;inp.value='';
    add('user','👤 Tum',text);st(true);load=true;
    try{
        const r=await fetch('/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({message:text,character:curChar})});
        const d=await r.json();st(false);add('ai',d.character_name,d.reply,d.photo,d.category);
    }catch(e){st(false);sys('❌ Error!');}
    load=false;
}
</script>
</body>
</html>
"""


# ================================================================
# FLASK ROUTES
# ================================================================

@app.route('/')
def index():
    return render_template_string(HTML_PAGE)

@app.route('/chat', methods=['POST'])
def chat():
    data = request.get_json()
    message = data.get('message', '') if data else ''
    character = data.get('character', 'default') if data else 'default'
    result = process_message(message, character)
    return jsonify(result)

@app.route('/health')
def health():
    return jsonify({"status": "ok", "message": "Running on Render!"})


# ================================================================
# MAIN
# ================================================================

if __name__ == "__main__":
    print(f"🔥 Render AI running on port {PORT}")
    app.run(host="0.0.0.0", port=PORT, debug=False)