# ╔══════════════════════════════════════════════════════════╗
# ║   TELEGRAM PREMIUM BOT  —  PYDROID 3  (v4)            ║
# ╚══════════════════════════════════════════════════════════╝
#  O'rnatish:  pip install pyTelegramBotAPI pillow
#  Ishga tushirish: python bot.py
# ══════════════════════════════════════════════════════════

import telebot, sqlite3, io, datetime, re
from telebot.types import (InlineKeyboardMarkup, InlineKeyboardButton,
                            ReplyKeyboardMarkup, KeyboardButton,
                            ReplyKeyboardRemove)
from PIL import Image, ImageDraw

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  SOZLAMALAR
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
BOT_TOKEN  = "8913135576:AAEuXnQU4H4ZXeREtm1458I4iO1j3ck-yQM"
ADMIN_ID   = 8058389631
ADMIN_USER = "pro100_ulug"
BOT_NAME   = "fastpin_telebot"

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  EMOJI / RANG sozlamalari
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Har xizmat uchun emoji
SVC_EMOJI = {
    "telegram_premium": "💎",
    "telegram_stars":   "⭐",
    "telegram_gifts":   "🎁",
}

# Premium paketlar
PREMIUM_PLANS = {
    "1m":  "1 Oy",
    "3m":  "3 Oy",
    "6m":  "6 Oy",
    "12m": "12 Oy",
}

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  TEZKOR SAVOLLAR
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
FAQ = [
    ("Telegram Premium nima?",
     "Telegram Premium - Telegram'ning pullik obunasi. 4GB fayl yuklash, tezkor yuklab olish, maxsus emoji, stikerlar, reklama yo'qligi va boshqa imkoniyatlar."),
    ("Premium qancha vaqtda aktivlanadi?",
     "To'lov tasdiqlangandan so'ng 5-30 daqiqa ichida aktivlanadi. 1 soatdan oshsa adminga yozing."),
    ("Qaysi to'lov usullari bor?",
     "Click, Payme, UzCard va Humo. Referal bonusingiz bo'lsa balansdan ham to'lashingiz mumkin."),
    ("Akkountga kirib olib berish xavfsizmi?",
     "Ha, xavfsiz. Faqat premium ulash uchun kiramiz, so'ng chiqib ketamiz. Gift usulida username yetarli."),
    ("Referal tizimi qanday ishlaydi?",
     "Havolangiz orqali kirgan har bir kishi xarid qilganda, o'sha summasining 10% balansingizga tushadi."),
    ("Balansni qanday to'ldirish mumkin?",
     "Hisob to'ldirish bo'limidan to'ldirishingiz yoki referal bonus orqali yig'ishingiz mumkin."),
    ("Gift (kirmasdan) usuli nima?",
     "Faqat username berasiz. Biz Telegram'ning rasmiy gift tizimi orqali premiumni yuboramiz."),
    ("Telegram Stars nima uchun kerak?",
     "Botlar va kanallarda to'lov, content sotib olish va ijodkorlarga xayriya qilish uchun Telegram'ning ichki valyutasi."),
    ("Buyurtmam bekor qilindi, pul qaytariladi?",
     "Ha, bizning sababimiz bilan bekor qilinsa, to'liq pul qaytariladi. 1-3 ish kuni ichida. Adminga yozing."),
    ("Bir nechta oy olsam chegirma bormi?",
     "Ha! 3 oyda 5%, 6 oyda 10%, 12 oyda 15% chegirma. Narxlarda allaqachon hisobga olingan."),
    ("Telegram Gift nima?",
     "Do'stlaringizga yoki o'zingizga Telegram'ning maxsus giflarini yuborish imkoniyati."),
    ("Hisobim bloklanib qolsa nima qilaman?",
     "Bu juda kam uchraydi. Agar bunday bo'lsa darhol adminga yozing. Javobgarlik olamiz."),
    ("Bot ishlamay qolsa nima qilish kerak?",
     "/start yuboring yoki adminga murojaat qiling. Bot 24/7 ishlaydi."),
    ("Stars va Gifts qancha vaqtda yetkaziladi?",
     "Stars 5-15 daqiqa, Gifts 10-30 daqiqa. Ish vaqtida (9:00-23:00) tezroq."),
    ("Minimal va maksimal xarid summasi?",
     "Minimal 12,000 soum (Gift Oddiy). Maksimal cheklov yo'q. Katta miqdorlarda admin bilan gaplashing."),
]

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  DATABASE
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
conn = sqlite3.connect("bot.db", check_same_thread=False)
cur  = conn.cursor()

cur.executescript("""
CREATE TABLE IF NOT EXISTS settings (
    key   TEXT PRIMARY KEY,
    value TEXT
);
CREATE TABLE IF NOT EXISTS users (
    id        INTEGER PRIMARY KEY,
    username  TEXT,
    phone     TEXT DEFAULT NULL,
    balance   REAL DEFAULT 0,
    ref_by    INTEGER DEFAULT NULL,
    joined_at TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS orders (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id    INTEGER,
    service    TEXT,
    plan       TEXT,
    price      REAL,
    status     TEXT DEFAULT 'pending',
    target     TEXT DEFAULT '',
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS channels (
    id       INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE,
    title    TEXT
);
CREATE TABLE IF NOT EXISTS services (
    id      INTEGER PRIMARY KEY AUTOINCREMENT,
    name    TEXT UNIQUE,
    emoji   TEXT DEFAULT '',
    active  INTEGER DEFAULT 1
);
CREATE TABLE IF NOT EXISTS service_plans (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    service_id INTEGER,
    plan_key   TEXT,
    plan_name  TEXT,
    active     INTEGER DEFAULT 1
);
CREATE TABLE IF NOT EXISTS topups (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id    INTEGER,
    amount     REAL,
    method     TEXT,
    status     TEXT DEFAULT 'pending',
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS maintenance (
    section TEXT PRIMARY KEY,
    enabled INTEGER DEFAULT 0
);
""")

defaults = {
    "premium_acc_1m":"35990","premium_acc_3m":"99990",
    "premium_acc_6m":"179990","premium_acc_12m":"299990",
    "premium_gift_1m":"45990","premium_gift_3m":"119990",
    "premium_gift_6m":"199990","premium_gift_12m":"329990",
    "stars_50":"15000","stars_100":"28000","stars_250":"65000",
    "stars_500":"125000","stars_1000":"240000",
    "gifts_basic":"12000","gifts_premium":"35000",
    "ref_percent":"10",
    "click_number":"9860001234567",
    "payme_number":"9860009876543",
    "uzcard_number":"8600123456789012",
}
# Migration: eski bot.db da phone ustuni bolmasa qoshish
try:
    conn.execute("ALTER TABLE users ADD COLUMN phone TEXT DEFAULT NULL")
    conn.commit()
except:
    pass

for k,v in defaults.items():
    cur.execute("INSERT OR IGNORE INTO settings(key,value) VALUES(?,?)",(k,v))
conn.commit()

default_services = [
    (1,"Telegram Premium","💎"),
    (2,"Telegram Stars","⭐"),
    (3,"Telegram Gifts","🎁"),
]
for sid,sname,semoji in default_services:
    cur.execute("INSERT OR IGNORE INTO services(id,name,emoji,active) VALUES(?,?,?,1)",(sid,sname,semoji))

# Default premium plans
default_plans = [
    (1,"acc_1m","1 Oy (Akkountga)"),(1,"acc_3m","3 Oy (Akkountga)"),
    (1,"acc_6m","6 Oy (Akkountga)"),(1,"acc_12m","12 Oy (Akkountga)"),
    (1,"gift_1m","1 Oy (Gift)"),(1,"gift_3m","3 Oy (Gift)"),
    (1,"gift_6m","6 Oy (Gift)"),(1,"gift_12m","12 Oy (Gift)"),
]
for svc_id,pkey,pname in default_plans:
    cur.execute("INSERT OR IGNORE INTO service_plans(service_id,plan_key,plan_name,active) VALUES(?,?,?,1)",
                (svc_id,pkey,pname))

# Maintenance sections
for sec in ["premium","stars","gifts","topup","referral"]:
    cur.execute("INSERT OR IGNORE INTO maintenance(section,enabled) VALUES(?,0)",(sec,))

conn.commit()

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  DB FUNKSIYALAR
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
def cfg(key):
    cur.execute("SELECT value FROM settings WHERE key=?",(key,))
    r=cur.fetchone(); return r[0] if r else ""

def cfg_set(key,val):
    cur.execute("INSERT OR REPLACE INTO settings(key,value) VALUES(?,?)",(key,val))
    conn.commit()

def is_maintenance(section):
    cur.execute("SELECT enabled FROM maintenance WHERE section=?",(section,))
    r=cur.fetchone(); return bool(r and r[0])

def set_maintenance(section,enabled):
    cur.execute("INSERT OR REPLACE INTO maintenance(section,enabled) VALUES(?,?)",(section,int(enabled)))
    conn.commit()

def get_maintenance_list():
    cur.execute("SELECT section,enabled FROM maintenance")
    return cur.fetchall()

def add_user(uid,uname,ref_id=None):
    cur.execute("SELECT id FROM users WHERE id=?",(uid,))
    if not cur.fetchone():
        cur.execute("INSERT INTO users(id,username,ref_by) VALUES(?,?,?)",(uid,uname,ref_id))
        conn.commit(); return True
    return False

def get_user(uid):
    cur.execute("SELECT * FROM users WHERE id=?",(uid,))
    r=cur.fetchone()
    if r: return {"id":r[0],"username":r[1],"phone":r[2],"balance":r[3],"ref_by":r[4],"joined":r[5]}
    return None

def set_phone(uid,phone):
    cur.execute("UPDATE users SET phone=? WHERE id=?",(phone,uid))
    conn.commit()

def add_balance(uid,amount):
    cur.execute("UPDATE users SET balance=balance+? WHERE id=?",(amount,uid)); conn.commit()

def deduct_balance(uid,amount):
    cur.execute("UPDATE users SET balance=balance-? WHERE id=?",(amount,uid)); conn.commit()

def get_ref_count(uid):
    cur.execute("SELECT COUNT(*) FROM users WHERE ref_by=?",(uid,)); return cur.fetchone()[0]

def create_order(uid,service,plan,price,target=""):
    cur.execute("INSERT INTO orders(user_id,service,plan,price,target) VALUES(?,?,?,?,?)",
                (uid,service,plan,price,target))
    conn.commit(); return cur.lastrowid

def get_order(oid):
    cur.execute("SELECT * FROM orders WHERE id=?",(oid,))
    r=cur.fetchone()
    if r: return {"id":r[0],"user_id":r[1],"service":r[2],"plan":r[3],
                  "price":r[4],"status":r[5],"target":r[6],"created":r[7]}
    return None

def set_order_status(oid,status):
    cur.execute("UPDATE orders SET status=? WHERE id=?",(status,oid)); conn.commit()

def user_orders(uid):
    cur.execute("SELECT id,service,plan,price,status FROM orders WHERE user_id=? ORDER BY id DESC LIMIT 8",(uid,))
    return cur.fetchall()

def all_channels():
    cur.execute("SELECT id,username,title FROM channels"); return cur.fetchall()

def all_users():
    cur.execute("SELECT id FROM users"); return [r[0] for r in cur.fetchall()]

def get_stats():
    cur.execute("SELECT COUNT(*) FROM users");             u=cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM orders");            o=cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM orders WHERE status='approved'"); ap=cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM orders WHERE status='pending'");  pe=cur.fetchone()[0]
    cur.execute("SELECT COALESCE(SUM(price),0) FROM orders WHERE status='approved'"); rev=cur.fetchone()[0]
    return {"users":u,"orders":o,"approved":ap,"pending":pe,"revenue":rev}

def get_active_services():
    cur.execute("SELECT id,name,emoji FROM services WHERE active=1"); return cur.fetchall()

def get_all_services():
    cur.execute("SELECT id,name,emoji,active FROM services ORDER BY id"); return cur.fetchall()

def get_service_plans(svc_id):
    cur.execute("SELECT id,plan_key,plan_name,active FROM service_plans WHERE service_id=?",(svc_id,))
    return cur.fetchall()

def create_topup(uid,amount,method):
    cur.execute("INSERT INTO topups(user_id,amount,method) VALUES(?,?,?)",(uid,amount,method))
    conn.commit(); return cur.lastrowid

def get_topup(tid):
    cur.execute("SELECT * FROM topups WHERE id=?",(tid,))
    r=cur.fetchone()
    if r: return {"id":r[0],"user_id":r[1],"amount":r[2],"method":r[3],"status":r[4]}
    return None

def approve_topup(tid):
    t=get_topup(tid)
    if not t: return None
    cur.execute("UPDATE topups SET status='approved' WHERE id=?",(tid,)); conn.commit()
    add_balance(t["user_id"],t["amount"])
    return t

def is_uzbek_phone(phone):
    phone=phone.replace(" ","").replace("-","").replace("(","").replace(")","")
    if phone.startswith("+"): phone=phone[1:]
    return bool(re.match(r'^998[0-9]{9}$',phone))

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  BOT
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
bot = telebot.TeleBot(BOT_TOKEN)

def check_subs(uid):
    channels=all_channels()
    if not channels: return True,[]
    missing=[]
    for _,uname2,title2 in channels:
        try:
            m=bot.get_chat_member("@"+uname2,uid)
            if m.status in ("left","kicked"):
                missing.append((uname2,title2 or uname2))
        except:
            missing.append((uname2,title2 or uname2))
    return len(missing)==0,missing

def sub_gate(uid,back_cb):
    ok,missing=check_subs(uid)
    if ok: return True
    kb=InlineKeyboardMarkup()
    for uname2,title2 in missing:
        kb.add(InlineKeyboardButton("📢 "+title2,url="https://t.me/"+uname2))
    kb.add(InlineKeyboardButton("✅ Tekshirish",callback_data=back_cb))
    bot.send_message(uid,"Davom etish uchun kanallarga obuna buling:",reply_markup=kb)
    return False

def maintenance_gate(uid,section):
    if is_maintenance(section):
        sec_names={"premium":"💎 Telegram Premium","stars":"⭐ Telegram Stars",
                   "gifts":"🎁 Telegram Gifts","topup":"💳 Hisob to'ldirish","referral":"👥 Referal"}
        bot.send_message(uid,
            f"🔧 {sec_names.get(section,section)}\n\n"
            f"Hozirda bu bo'limda texnik ishlar olib borilmoqda.\n"
            f"Iltimos biroz kutib qayta urinib ko'ring.\n\n"
            f"Uzr uchun kechirim so'raymiz! 🙏")
        return True
    return False

# ── Elektron chek ──
def make_receipt(order):
    W,H=800,540
    img=Image.new("RGB",(W,H),"#080818")
    d=ImageDraw.Draw(img)
    for i in range(H):
        ratio=i/H
        d.line([(0,i),(W,i)],fill=(int(8+ratio*12),int(8+ratio*5),int(24+ratio*30)))
    d.rectangle([0,0,W,90],fill="#5B2EFF")
    d.text((W//2,45),"ELEKTRON CHEK",fill="white",anchor="mm")
    d.rounded_rectangle([W//2-95,68,W//2+95,112],radius=22,fill="#FFD700")
    d.text((W//2,90),f"Buyurtma  #{order['id']}",fill="#080818",anchor="mm")
    now=datetime.datetime.now().strftime("%d.%m.%Y  %H:%M")
    items=[("Xizmat",order["service"]),("Paket",order["plan"]),
           ("Narx",f"{float(order['price'] or 0):,.0f} soum"),("Target",order["target"] or "-"),
           ("Holat","Tasdiqlandi"),("Vaqt",now)]
    y=130
    for label,val in items:
        d.text((60,y),label+":",fill="#8888AA")
        d.text((W-60,y),str(val),fill="white",anchor="ra")
        d.line([(60,y+28),(W-60,y+28)],fill="#1A1A35",width=1)
        y+=57
    d.rectangle([0,H-62,W,H],fill="#5B2EFF")
    d.text((W//2,H-31),BOT_NAME+" | Rasmiy elektron chek",fill="white",anchor="mm")
    buf=io.BytesIO()
    img.save(buf,format="PNG"); buf.seek(0)
    return buf

# ── FSM ──
user_state={}; user_data={}

def set_st(uid,state,**kw):
    user_state[uid]=state; user_data[uid]=kw

def get_st(uid):
    return user_state.get(uid),user_data.get(uid,{})

def clr_st(uid):
    user_state.pop(uid,None); user_data.pop(uid,None)

def new_order_flow(uid,service,plan,price,target):
    oid=create_order(uid,service,plan,price,target)
    try: uname="@"+(bot.get_chat(uid).username or str(uid))
    except: uname=str(uid)
    bot.send_message(ADMIN_ID,
        f"🔔 Yangi buyurtma #{oid}\n"
        f"👤 {uname}  (ID:{uid})\n"
        f"📦 {service}\n"
        f"📋 Paket: {plan}\n"
        f"💰 Narx: {float(price or 0):,.0f} soum\n"
        f"🎯 Target: {target or '-'}",
        reply_markup=kb_admin_order(oid))
    return oid

def approve_order(oid):
    order=get_order(oid)
    if not order: return
    set_order_status(oid,"approved")
    user=get_user(order["user_id"])
    if user and user["ref_by"]:
        bonus=order["price"]*int(cfg("ref_percent") or 10)/100
        add_balance(user["ref_by"],bonus)
        try:
            bot.send_message(user["ref_by"],
                f"🎉 Referal bonusi! +{float(bonus or 0):,.0f} soum\n"
                f"Referalingiz xarid qildi.")
        except: pass
    receipt=make_receipt(order)
    bot.send_photo(order["user_id"],receipt,
        caption=(f"✅ Buyurtma #{oid} tasdiqlandi!\n"
                 f"📦 {order['service']}\n"
                 f"📋 {order['plan']}\n"
                 f"🎯 {order['target'] or '-'}\n\n"
                 f"Rahmat! Tez orada aktivlanadi. 🚀"))

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  KLAVIATURALAR
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
def kb_main():
    kb=InlineKeyboardMarkup(row_width=2)
    services=get_active_services()
    row=[]
    for sid,sname,semoji in services:
        label=(semoji+" " if semoji else "")+sname
        cd="svc_"+str(sid)
        row.append(InlineKeyboardButton(label,callback_data=cd))
        if len(row)==2: kb.add(*row); row=[]
    if row: kb.add(*row)
    kb.add(
        InlineKeyboardButton("👤 Profilim",callback_data="profile"),
        InlineKeyboardButton("👥 Referal",callback_data="referral"),
    )
    kb.add(
        InlineKeyboardButton("💳 Hisob to'ldirish",callback_data="topup"),
        InlineKeyboardButton("📋 Buyurtmalarim",callback_data="my_orders"),
    )
    kb.add(InlineKeyboardButton("❓ Yordam",callback_data="help"))
    return kb

def kb_premium(svc_id=1):
    kb=InlineKeyboardMarkup(row_width=1)
    # Akkountga kirish rejimi
    plans=get_service_plans(svc_id)
    acc_plans=[p for p in plans if "acc" in p[1] and p[3]]
    gift_plans=[p for p in plans if "gift" in p[1] and p[3]]
    kb.add(InlineKeyboardButton("🔐 Akkountga kirib olib berish",callback_data="prem_mode_acc"))
    kb.add(InlineKeyboardButton("🎁 Kirmasdan (Gift) olib berish",callback_data="prem_mode_gift"))
    kb.add(InlineKeyboardButton("🔙 Orqaga",callback_data="main"))
    return kb

def kb_prem_plans(mode,svc_id=1):
    # mode: "acc" or "gift"
    plans=get_service_plans(svc_id)
    filtered=[p for p in plans if mode in p[1] and p[3]]
    kb=InlineKeyboardMarkup(row_width=1)
    for pid,pkey,pname,active in filtered:
        cfg_key="premium_"+pkey  # premium_acc_1m etc
        try: price=int(cfg(cfg_key) or 0)
        except: price=0
        kb.add(InlineKeyboardButton(
            f"{'💎' if mode=='acc' else '🎁'} {pname}  {price:,} soum",
            callback_data=f"prem_{mode}_{pkey.split('_',1)[1]}"  # prem_acc_1m
        ))
    kb.add(InlineKeyboardButton("🔙 Orqaga",callback_data="svc_1"))
    return kb

def kb_stars():
    kb=InlineKeyboardMarkup(row_width=1)
    for key,label,emoji in [
        ("stars_50","50 Stars","⭐"),("stars_100","100 Stars","⭐⭐"),
        ("stars_250","250 Stars","🌟"),("stars_500","500 Stars","✨"),
        ("stars_1000","1000 Stars","💫")
    ]:
        price=int(cfg(key) or 0)
        kb.add(InlineKeyboardButton(f"{emoji} {label}  {price:,} soum",callback_data="buy_"+key))
    kb.add(InlineKeyboardButton("🔙 Orqaga",callback_data="main"))
    return kb

def kb_gifts():
    kb=InlineKeyboardMarkup(row_width=1)
    kb.add(
        InlineKeyboardButton(f"🎀 Oddiy Gift  {int(cfg('gifts_basic') or 0):,} soum",callback_data="buy_gift_basic"),
        InlineKeyboardButton(f"💝 Premium Gift  {int(cfg('gifts_premium') or 0):,} soum",callback_data="buy_gift_premium"),
    )
    kb.add(InlineKeyboardButton("🔙 Orqaga",callback_data="main"))
    return kb

def kb_payment(oid):
    kb=InlineKeyboardMarkup(row_width=1)
    kb.add(
        InlineKeyboardButton("🟢 Click orqali",callback_data=f"pay_click_{oid}"),
        InlineKeyboardButton("🔵 Payme orqali",callback_data=f"pay_payme_{oid}"),
        InlineKeyboardButton("🟡 UzCard orqali",callback_data=f"pay_uzcard_{oid}"),
        InlineKeyboardButton("💰 Balansdan to'lash",callback_data=f"pay_balance_{oid}"),
    )
    kb.add(InlineKeyboardButton("❌ Bekor qilish",callback_data="main"))
    return kb

def kb_topup():
    kb=InlineKeyboardMarkup(row_width=2)
    amounts=[10000,25000,50000,100000,200000,500000]
    row=[]
    for a in amounts:
        row.append(InlineKeyboardButton(f"💵 {a:,}",callback_data=f"topup_amount_{a}"))
        if len(row)==2: kb.add(*row); row=[]
    if row: kb.add(*row)
    kb.add(InlineKeyboardButton("✏️ Boshqa summa",callback_data="topup_custom"))
    kb.add(InlineKeyboardButton("🔙 Orqaga",callback_data="main"))
    return kb

def kb_topup_pay(tid):
    kb=InlineKeyboardMarkup(row_width=1)
    kb.add(
        InlineKeyboardButton("🟢 Click",callback_data=f"tpay_click_{tid}"),
        InlineKeyboardButton("🔵 Payme",callback_data=f"tpay_payme_{tid}"),
        InlineKeyboardButton("🟡 UzCard",callback_data=f"tpay_uzcard_{tid}"),
    )
    kb.add(InlineKeyboardButton("❌ Bekor qilish",callback_data="main"))
    return kb

def kb_back(to="main"):
    kb=InlineKeyboardMarkup()
    kb.add(InlineKeyboardButton("🔙 Orqaga",callback_data=to))
    return kb

def kb_admin_order(oid):
    kb=InlineKeyboardMarkup(row_width=2)
    kb.add(
        InlineKeyboardButton("✅ Tasdiqlash",callback_data=f"adm_ok_{oid}"),
        InlineKeyboardButton("❌ Bekor qilish",callback_data=f"adm_no_{oid}"),
    )
    return kb

def kb_admin_topup(tid):
    kb=InlineKeyboardMarkup(row_width=2)
    kb.add(
        InlineKeyboardButton("✅ Tasdiqlash",callback_data=f"adm_tok_{tid}"),
        InlineKeyboardButton("❌ Bekor qilish",callback_data=f"adm_tno_{tid}"),
    )
    return kb

def kb_admin():
    kb=InlineKeyboardMarkup(row_width=2)
    kb.add(
        InlineKeyboardButton("💰 Narxlar",callback_data="adm_prices"),
        InlineKeyboardButton("📦 Xizmatlar",callback_data="adm_services"),
    )
    kb.add(
        InlineKeyboardButton("📢 Kanallar",callback_data="adm_channels"),
        InlineKeyboardButton("💳 Rekvizitlar",callback_data="adm_requisites"),
    )
    kb.add(
        InlineKeyboardButton("📊 Statistika",callback_data="adm_stats"),
        InlineKeyboardButton("📣 Broadcast",callback_data="adm_broadcast"),
    )
    kb.add(
        InlineKeyboardButton("📋 Buyurtmalar",callback_data="adm_all_orders"),
        InlineKeyboardButton("🔧 Texnik ish",callback_data="adm_maintenance"),
    )
    return kb

def kb_maintenance_panel():
    items=get_maintenance_list()
    sec_names={
        "premium":"💎 Telegram Premium",
        "stars":"⭐ Telegram Stars",
        "gifts":"🎁 Telegram Gifts",
        "topup":"💳 Hisob to'ldirish",
        "referral":"👥 Referal"
    }
    kb=InlineKeyboardMarkup(row_width=1)
    for sec,enabled in items:
        icon="🔴 YOQILGAN" if enabled else "🟢 O'chiq"
        label=sec_names.get(sec,sec)
        kb.add(InlineKeyboardButton(f"{label}  [{icon}]",callback_data=f"adm_maint_{sec}"))
    kb.add(InlineKeyboardButton("🔙 Orqaga",callback_data="adm_back"))
    return kb

def kb_help():
    kb=InlineKeyboardMarkup(row_width=1)
    kb.add(InlineKeyboardButton("❓ Tez-tez uchraydigan savollar",callback_data="help_faq"))
    kb.add(InlineKeyboardButton("📞 Admin bilan bog'lanish",url=f"https://t.me/{ADMIN_USER}"))
    kb.add(InlineKeyboardButton("🔙 Orqaga",callback_data="main"))
    return kb

def kb_faq():
    kb=InlineKeyboardMarkup(row_width=1)
    for i,(q,_) in enumerate(FAQ):
        short=q if len(q)<=42 else q[:39]+"..."
        kb.add(InlineKeyboardButton("❓ "+short,callback_data=f"faq_{i}"))
    kb.add(InlineKeyboardButton("🔙 Orqaga",callback_data="help"))
    return kb

def kb_phone():
    kb=ReplyKeyboardMarkup(resize_keyboard=True,one_time_keyboard=True)
    kb.add(KeyboardButton("📱 Telefon raqamni yuborish",request_contact=True))
    return kb

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  /start
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
@bot.message_handler(commands=["start"])
def cmd_start(msg):
    uid=msg.from_user.id
    uname=msg.from_user.username or ""
    parts=msg.text.split()
    ref_id=None
    if len(parts)>1 and parts[1].startswith("ref"):
        try:
            ref_id=int(parts[1][3:])
            if ref_id==uid: ref_id=None
        except: pass

    is_new=add_user(uid,uname,ref_id)
    if is_new and ref_id:
        try: bot.send_message(ref_id,"🎉 Yangi referal qo'shildi!")
        except: pass

    # Telefon raqam tekshiruvi
    user=get_user(uid)
    if not user or not user.get("phone"):
        set_st(uid,"ask_phone",ref_id=ref_id)
        bot.send_message(uid,
            "🇺🇿 Xush kelibsiz!\n\n"
            "Botdan foydalanish uchun Uzbekiston telefon raqamingizni yuboring.\n\n"
            "📱 Quyidagi tugmani bosing:",
            reply_markup=kb_phone()
        )
        return

    bot.send_message(uid,
        "🌟 Xush kelibsiz!\n\n"
        "💎 Telegram Premium, Stars va Gifts\n"
        "eng arzon narxda sotib oling.\n\n"
        "Xizmatni tanlang:",
        reply_markup=kb_main()
    )

@bot.message_handler(commands=["admin"])
def cmd_admin(msg):
    if msg.from_user.id!=ADMIN_ID: return
    bot.send_message(msg.chat.id,"🛠 Admin panel:",reply_markup=kb_admin())

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  CONTACT HANDLER (telefon raqam)
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
@bot.message_handler(content_types=["contact"])
def on_contact(msg):
    uid=msg.from_user.id
    state,data=get_st(uid)
    if state!="ask_phone": return

    contact=msg.contact
    phone=contact.phone_number or ""
    if not phone.startswith("+"): phone="+"+phone

    if not is_uzbek_phone(phone):
        bot.send_message(uid,
            "❌ Faqat O'zbekiston telefon raqamlari qabul qilinadi!\n"
            "(+998 XX XXX XX XX formatida)\n\n"
            "Iltimos, O'zbekiston raqamingizni yuboring:",
            reply_markup=kb_phone()
        )
        return

    set_phone(uid,phone)
    clr_st(uid)
    bot.send_message(uid,"✅ Telefon raqamingiz saqlandi!",reply_markup=ReplyKeyboardRemove())
    bot.send_message(uid,
        "🌟 Xush kelibsiz!\n\n"
        "💎 Telegram Premium, Stars va Gifts\n"
        "eng arzon narxda sotib oling.\n\n"
        "Xizmatni tanlang:",
        reply_markup=kb_main()
    )

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  TEXT HANDLER
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
@bot.message_handler(func=lambda m: True)
def on_text(msg):
    uid=msg.from_user.id; text=msg.text.strip()
    state,data=get_st(uid)
    if not state: return

    if state=="ask_phone":
        # Agar matn yozsa
        phone=text.replace(" ","").replace("-","")
        if not phone.startswith("+"): phone="+"+phone
        if is_uzbek_phone(phone):
            set_phone(uid,phone)
            clr_st(uid)
            bot.send_message(uid,"✅ Saqlandi!",reply_markup=ReplyKeyboardRemove())
            bot.send_message(uid,"Xizmatni tanlang:",reply_markup=kb_main())
        else:
            bot.send_message(uid,
                "❌ Faqat O'zbekiston raqami (+998...)!\n"
                "Yoki quyidagi tugmani bosing:",
                reply_markup=kb_phone()
            )

    elif state=="ask_username":
        username=text.lstrip("@")
        oid=new_order_flow(uid,data["service"],data["plan"],data["price"],target=username)
        clr_st(uid)
        bot.send_message(uid,
            f"✅ Buyurtma #{oid} qabul qilindi!\n"
            f"👤 Username: @{username}\n"
            f"💰 Narx: {float(data['price'] or 0):,.0f} soum\n\n"
            f"To'lov usulini tanlang:",
            reply_markup=kb_payment(oid)
        )

    elif state=="topup_custom":
        try:
            amount=float(text.replace(" ","").replace(",",""))
            if amount<5000:
                bot.send_message(uid,"❌ Minimal summa 5,000 soum."); return
            tid=create_topup(uid,amount,"manual")
            clr_st(uid)
            bot.send_message(uid,
                f"💳 Hisob to'ldirish #{tid}\n"
                f"💰 Summa: {float(amount or 0):,.0f} soum\n\n"
                f"To'lov usulini tanlang:",
                reply_markup=kb_topup_pay(tid)
            )
        except:
            bot.send_message(uid,"Raqam kiriting (masalan: 50000)")

    elif state=="adm_broadcast" and uid==ADMIN_ID:
        users=all_users(); sent=0
        for u in users:
            try: bot.send_message(u,text); sent+=1
            except: pass
        clr_st(uid)
        bot.send_message(uid,f"✅ Yuborildi: {sent}/{len(users)}")

    elif state=="adm_set_price" and uid==ADMIN_ID:
        try:
            val=int(text.replace(" ","").replace(",",""))
            cfg_set(data["key"],str(val)); clr_st(uid)
            bot.send_message(uid,f"✅ Saqlandi: {val:,} soum",reply_markup=kb_admin())
        except:
            bot.send_message(uid,"Raqam kiriting")

    elif state=="adm_add_channel" and uid==ADMIN_ID:
        ch=text.lstrip("@")
        try:
            info=bot.get_chat("@"+ch)
            cur.execute("INSERT OR IGNORE INTO channels(username,title) VALUES(?,?)",(ch,info.title or ch))
            conn.commit(); clr_st(uid)
            bot.send_message(uid,"✅ Kanal qo'shildi: "+(info.title or ch),reply_markup=kb_admin())
        except:
            bot.send_message(uid,"❌ Kanal topilmadi. Bot kanalda admin bo'lishi kerak.")

    elif state=="adm_set_req" and uid==ADMIN_ID:
        cfg_set(data["key"],text); clr_st(uid)
        bot.send_message(uid,"✅ Saqlandi: "+text,reply_markup=kb_admin())

    elif state=="adm_add_service" and uid==ADMIN_ID:
        parts2=text.split("|",1)
        sname=parts2[0].strip()
        semoji=parts2[1].strip() if len(parts2)>1 else ""
        cur.execute("INSERT OR IGNORE INTO services(name,emoji,active) VALUES(?,?,1)",(sname,semoji))
        conn.commit(); clr_st(uid)
        bot.send_message(uid,f"✅ Xizmat qo'shildi: {semoji} {sname}",reply_markup=kb_admin())

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  CALLBACK HANDLER
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
@bot.callback_query_handler(func=lambda c: True)
def on_cb(call):
    try:
        _on_cb_inner(call)
    except Exception as e:
        import traceback
        print(f"Callback xato: {e}")
        traceback.print_exc()
        try: bot.answer_callback_query(call.id)
        except: pass

def _on_cb_inner(call):
    uid=call.from_user.id
    cid=call.message.chat.id
    mid=call.message.message_id
    d=call.data

    # User DB da bo'lmasa avtomatik qo'shish
    if not get_user(uid):
        add_user(uid, call.from_user.username or "")

    def edit(text,markup=None):
        try: bot.edit_message_text(str(text),cid,mid,reply_markup=markup)
        except: bot.send_message(cid,str(text),reply_markup=markup)

    def ans(t=""):
        try: bot.answer_callback_query(call.id,str(t) if t else "")
        except: pass

    # ── MAIN ──
    if d=="main":
        edit("🌟 Xizmatni tanlang:",kb_main())

    # ── XIZMAT (dinamik ID) ──
    elif d.startswith("svc_"):
        svc_id_str=d[4:]
        if not svc_id_str.isdigit(): ans(); return
        svc_id=int(svc_id_str)
        cur.execute("SELECT id,name,emoji FROM services WHERE id=? AND active=1",(svc_id,))
        svc=cur.fetchone()
        if not svc: edit("Bu xizmat mavjud emas.",kb_back()); ans(); return

        sid,sname,semoji=svc
        # Premium xizmat
        if sid==1:
            if maintenance_gate(uid,"premium"): ans(); return
            if not sub_gate(uid,d): ans(); return
            edit(f"{semoji} {sname}\n\nUsulni tanlang:",kb_premium(sid))
        elif sid==2:
            if maintenance_gate(uid,"stars"): ans(); return
            if not sub_gate(uid,d): ans(); return
            edit(f"{semoji} {sname}\n\nMiqdorni tanlang:",kb_stars())
        elif sid==3:
            if maintenance_gate(uid,"gifts"): ans(); return
            if not sub_gate(uid,d): ans(); return
            edit(f"{semoji} {sname}\n\nTurini tanlang:",kb_gifts())
        else:
            edit(f"{semoji} {sname}\n\nTez kunda!")

    # ── PREMIUM MODE ──
    elif d=="prem_mode_acc":
        edit("🔐 Akkountga kirib olib berish\n\nMuddatni tanlang:",kb_prem_plans("acc"))

    elif d=="prem_mode_gift":
        edit("🎁 Kirmasdan (Gift) olib berish\n\nMuddatni tanlang:",kb_prem_plans("gift"))

    elif d.startswith("prem_acc_") or d.startswith("prem_gift_"):
        parts2=d.split("_",2); mode=parts2[1]; dur=parts2[2]
        cfg_key=f"premium_{mode}_{dur}"
        try: price=float(cfg(cfg_key) or 0)
        except: price=0
        dur_map={"1m":"1 Oy","3m":"3 Oy","6m":"6 Oy","12m":"12 Oy"}
        plan=dur_map.get(dur,dur)+(" (Akkountga)" if mode=="acc" else " (Gift)")
        service="💎 Premium (akkountga)" if mode=="acc" else "🎁 Premium (gift)"
        set_st(uid,"ask_username",service=service,plan=plan,price=price)
        edit(f"{'💎' if mode=='acc' else '🎁'} Paket: {plan}\n💰 Narx: {float(price or 0):,.0f} soum\n\n📱 Telegram username yuboring:\nMasalan: @username")

    # ── STARS ──
    elif d.startswith("buy_stars_"):
        key=d[len("buy_stars_"):]
        price=float(cfg(key) or 0); amount=key.split("_")[1]
        set_st(uid,"ask_username",service="⭐ Telegram Stars",plan=amount+" Stars",price=price)
        edit(f"⭐ {amount} Stars\n💰 {float(price or 0):,.0f} soum\n\nUsername yuboring:")

    # ── GIFTS ──
    elif d.startswith("buy_gift_"):
        gtype=d[9:]; price=float(cfg("gifts_"+gtype) or 0)
        emoji="🎀" if gtype=="basic" else "💝"
        set_st(uid,"ask_username",service=f"{emoji} Telegram Gift",plan=gtype.capitalize(),price=price)
        edit(f"{emoji} Gift {gtype.capitalize()}\n💰 {float(price or 0):,.0f} soum\n\nKimga? Username yuboring:")

    # ── TO'LOV ──
    elif d.startswith("pay_"):
        parts2=d.split("_"); method=parts2[1]; oid=int(parts2[2])
        order=get_order(oid)
        if not order: ans("Xatolik!"); return
        if method=="balance":
            user=get_user(uid)
            if not user or (user["balance"] or 0)<order["price"]:
                bal=user["balance"] if user else 0
                edit(f"❌ Balans yetarli emas!\nSizda: {bal:,.0f}\nKerak: {float(order['price'] or 0):,.0f} soum",kb_payment(oid))
                return
            deduct_balance(uid,order["price"])
            approve_order(oid)
            edit(f"✅ Balansdan to'landi!\nBuyurtma #{oid} tasdiqlandi.")
        else:
            nm={
                "click":("🟢 Click", cfg("click_number") or "Admindan so'rang"),
                "payme":("🔵 Payme", cfg("payme_number") or "Admindan so'rang"),
                "uzcard":("🟡 UzCard", cfg("uzcard_number") or "Admindan so'rang"),
            }
            name,number=nm.get(method,("?","Admindan so'rang"))
            pr=order["price"] or 0
            kb=InlineKeyboardMarkup()
            kb.add(InlineKeyboardButton("✅ Chekni yubordim",callback_data=f"sent_{oid}"))
            kb.add(InlineKeyboardButton("🔄 Boshqa usul",callback_data=f"change_{oid}"))
            edit(f"💳 To'lov: {name}\n\n🏦 Karta: {number}\n💰 Summa: {pr:,.0f} soum\n📝 Izoh: #{oid}\n\nTo'lovdan keyin chek yuboring.",kb)

    elif d.startswith("sent_"):
        oid=int(d[5:]); order=get_order(oid)
        try: uname="@"+(bot.get_chat(uid).username or str(uid))
        except: uname=str(uid)
        bot.send_message(ADMIN_ID,
            f"💸 To'lov cheki yuborildi!\n"
            f"🆔 Buyurtma #{oid}\n"
            f"👤 {uname}\n"
            f"📦 {order['service']}\n"
            f"💰 {float(order['price'] or 0):,.0f} soum",
            reply_markup=kb_admin_order(oid))
        edit(f"✅ Chek adminga yuborildi!\nBuyurtma #{oid}\n\nTez orada tasdiqlanadi. ⏳")

    elif d.startswith("change_"):
        oid=int(d[7:]); edit("💳 To'lov usulini tanlang:",kb_payment(oid))

    # ── HISOB TO'LDIRISH ──
    elif d=="topup":
        if maintenance_gate(uid,"topup"): ans(); return
        user=get_user(uid)
        if not user: add_user(uid,call.from_user.username or ""); user=get_user(uid)
        bal=user['balance'] if user else 0
        edit(f"💳 Hisob to'ldirish\n\nJoriy balans: {bal:,.0f} soum\n\nSummani tanlang:",kb_topup())

    elif d.startswith("topup_amount_"):
        amount=float(d[13:])
        tid=create_topup(uid,amount,"manual")
        edit(f"💳 Topup #{tid}\n💰 {float(amount or 0):,.0f} soum\n\nTo'lov usulini tanlang:",kb_topup_pay(tid))

    elif d=="topup_custom":
        set_st(uid,"topup_custom")
        edit("✏️ Miqdorni yuboring (soumda):\nMinimal: 5,000")

    elif d.startswith("tpay_"):
        parts2=d.split("_"); method=parts2[1]; tid=int(parts2[2])
        topup=get_topup(tid)
        if not topup: ans("Xatolik!"); return
        nm={
            "click":("🟢 Click", cfg("click_number") or "Admindan so'rang"),
            "payme":("🔵 Payme", cfg("payme_number") or "Admindan so'rang"),
            "uzcard":("🟡 UzCard", cfg("uzcard_number") or "Admindan so'rang"),
        }
        name,number=nm.get(method,("?","Admindan so'rang"))
        kb=InlineKeyboardMarkup()
        kb.add(InlineKeyboardButton("✅ To'lov qildim",callback_data=f"tsent_{tid}"))
        amt=topup["amount"] or 0
        edit(f"💳 {name}\n\n🏦 Karta: {number}\n💰 Summa: {amt:,.0f} soum\nIzoh: Topup #{tid}\n\nTo'lovdan keyin tasdiqlang.",kb)

    elif d.startswith("tsent_"):
        tid=int(d[6:]); topup=get_topup(tid)
        try: uname="@"+(bot.get_chat(uid).username or str(uid))
        except: uname=str(uid)
        bot.send_message(ADMIN_ID,
            f"💳 Hisob to'ldirish #{tid}\n👤 {uname} (ID:{uid})\n💰 {float(topup['amount'] or 0):,.0f} soum",
            reply_markup=kb_admin_topup(tid))
        edit(f"✅ Chek adminga yuborildi!\nTopup #{tid}\nTez orada balansingizga tushadi. ⏳")

    # Admin: Topup
    elif d.startswith("adm_tok_"):
        if uid!=ADMIN_ID: ans("Ruxsat yo'q!"); return
        tid=int(d[8:]); t=approve_topup(tid)
        if t:
            bot.send_message(t["user_id"],f"✅ Balansingiz to'ldirildi!\n💰 +{float(t['amount'] or 0):,.0f} soum\nTopup #{tid}")
            try: bot.edit_message_text(call.message.text+"\n\n✅ Tasdiqlandi",cid,mid)
            except: pass
        ans("Tasdiqlandi!")

    elif d.startswith("adm_tno_"):
        if uid!=ADMIN_ID: ans("Ruxsat yo'q!"); return
        tid=int(d[8:]); topup=get_topup(tid)
        cur.execute("UPDATE topups SET status='rejected' WHERE id=?",(tid,)); conn.commit()
        try: bot.send_message(topup["user_id"],f"❌ Topup #{tid} bekor qilindi.")
        except: pass
        try: bot.edit_message_text(call.message.text+"\n\n❌ Bekor qilindi",cid,mid)
        except: pass
        ans("Bekor qilindi!")

    # ── PROFIL ──
    elif d=="profile":
        user=get_user(uid)
        if not user: add_user(uid,call.from_user.username or ""); user=get_user(uid)
        refs=get_ref_count(uid)
        orders_count=len(user_orders(uid))
        try: me=bot.get_me().username
        except: me="bot"
        link=f"https://t.me/{me}?start=ref{uid}"
        bal=user['balance'] if user else 0
        phone=user.get('phone') if user else None
        edit(
            f"👤 Profilim\n\n"
            f"🆔 ID: {uid}\n"
            f"📱 Tel: {phone or 'Kiritilmagan'}\n"
            f"🔖 Username: @{call.from_user.username or 'yoq'}\n"
            f"💰 Balans: {bal:,.0f} soum\n"
            f"👥 Referallar: {refs} ta\n"
            f"📋 Buyurtmalar: {orders_count} ta\n\n"
            f"🔗 Referal havola:\n{link}",
            kb_back()
        )

    # ── REFERAL ──
    elif d=="referral":
        if maintenance_gate(uid,"referral"): ans(); return
        user=get_user(uid)
        if not user: add_user(uid,call.from_user.username or ""); user=get_user(uid)
        refs=get_ref_count(uid)
        bal=user['balance'] if user else 0
        try: me=bot.get_me().username
        except: me="bot"
        link=f"https://t.me/{me}?start=ref{uid}"
        edit(
            f"👥 Referal tizimi\n\n"
            f"💡 Har xariddan {cfg('ref_percent') or 10}% bonus!\n\n"
            f"👥 Referallaringiz: {refs} ta\n"
            f"💰 Balans: {bal:,.0f} soum\n\n"
            f"🔗 Havolangiz:\n{link}\n\n"
            f"Do'stlaringizga yuboring!",
            kb_back()
        )

    # ── BUYURTMALAR ──
    elif d=="my_orders":
        rows=user_orders(uid)
        if not rows:
            edit("📭 Hali buyurtmalar yo'q.",kb_back())
        else:
            st={"pending":"⏳","approved":"✅","rejected":"❌"}
            text="📋 Buyurtmalarim:\n\n"
            for r in rows:
                oid2,svc,plan,price,status=r
                text+=f"{st.get(status,'❓')} #{oid2} {svc} | {plan} | {float(price or 0):,.0f}\n"
            edit(text,kb_back())

    # ── YORDAM ──
    elif d=="help":
        edit("❓ Yordam bo'limi\n\nQuyidagilardan birini tanlang:",kb_help())

    elif d=="help_faq":
        edit("❓ Tez-tez uchraydigan savollar:\n\nSavolni tanlang:",kb_faq())

    elif d.startswith("faq_"):
        idx=int(d[4:])
        if 0<=idx<len(FAQ):
            q,a=FAQ[idx]
            kb=InlineKeyboardMarkup()
            kb.add(InlineKeyboardButton("🔙 Savollar",callback_data="help_faq"))
            kb.add(InlineKeyboardButton("🏠 Bosh sahifa",callback_data="main"))
            edit(f"❓ Savol:\n{q}\n\n💡 Javob:\n{a}",kb)

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # ADMIN PANEL
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    elif d=="adm_stats" and uid==ADMIN_ID:
        s=get_stats()
        edit(
            f"📊 Statistika\n\n"
            f"👥 Foydalanuvchilar: {s['users']}\n"
            f"📦 Jami buyurtmalar: {s['orders']}\n"
            f"✅ Tasdiqlangan: {s['approved']}\n"
            f"⏳ Kutilayotgan: {s['pending']}\n"
            f"💰 Daromad: {float(s['revenue'] or 0):,.0f} soum",
            kb_admin()
        )

    elif d=="adm_broadcast" and uid==ADMIN_ID:
        set_st(uid,"adm_broadcast")
        edit("📣 Broadcast xabarini yuboring:")

    elif d=="adm_prices" and uid==ADMIN_ID:
        price_keys=[
            ("premium_acc_1m","💎 Premium Acc 1 Oy"),("premium_acc_3m","💎 Premium Acc 3 Oy"),
            ("premium_acc_6m","💎 Premium Acc 6 Oy"),("premium_acc_12m","💎 Premium Acc 12 Oy"),
            ("premium_gift_1m","🎁 Premium Gift 1 Oy"),("premium_gift_3m","🎁 Premium Gift 3 Oy"),
            ("premium_gift_6m","🎁 Premium Gift 6 Oy"),("premium_gift_12m","🎁 Premium Gift 12 Oy"),
            ("stars_50","⭐ Stars 50"),("stars_100","⭐ Stars 100"),("stars_250","⭐ Stars 250"),
            ("stars_500","⭐ Stars 500"),("stars_1000","⭐ Stars 1000"),
            ("gifts_basic","🎀 Gift Oddiy"),("gifts_premium","💝 Gift Premium"),
        ]
        kb=InlineKeyboardMarkup(row_width=1)
        for key,label in price_keys:
            kb.add(InlineKeyboardButton(f"{label}: {int(cfg(key) or 0):,} soum",callback_data="adm_ep_"+key))
        kb.add(InlineKeyboardButton("🔙 Orqaga",callback_data="adm_back"))
        edit("💰 Narxni o'zgartirish:",kb)

    elif d.startswith("adm_ep_") and uid==ADMIN_ID:
        key=d[7:]; set_st(uid,"adm_set_price",key=key)
        edit(f"💰 Yangi narx:\nHozir: {int(cfg(key) or 0):,} soum")

    # ── ADMIN: XIZMATLAR ──
    elif d=="adm_services" and uid==ADMIN_ID:
        services=get_all_services()
        kb=InlineKeyboardMarkup(row_width=1)
        kb.add(InlineKeyboardButton("➕ Yangi xizmat",callback_data="adm_addservice"))
        for sid,sname,semoji,active in services:
            icon="✅" if active else "❌"
            kb.add(InlineKeyboardButton(
                f"{icon} {semoji} {sname}",
                callback_data=f"adm_svc_{sid}"
            ))
        kb.add(InlineKeyboardButton("🔙 Orqaga",callback_data="adm_back"))
        edit("📦 Xizmatlar:",kb)

    elif d.startswith("adm_svc_") and uid==ADMIN_ID:
        svc_id_str=d[8:]
        if not svc_id_str.isdigit(): ans(); return
        sid=int(svc_id_str)
        cur.execute("SELECT id,name,emoji,active FROM services WHERE id=?",(sid,))
        r=cur.fetchone()
        if not r: ans("Topilmadi!"); return
        sid2,sname,semoji,active=r
        # Get plans for this service
        plans=get_service_plans(sid2)
        kb=InlineKeyboardMarkup(row_width=1)
        toggle_lbl="🔴 Xizmatni o'chirish" if active else "🟢 Xizmatni yoqish"
        kb.add(InlineKeyboardButton(toggle_lbl,callback_data=f"adm_stog_{sid}"))
        kb.add(InlineKeyboardButton("📋 Paketlarni boshqarish",callback_data=f"adm_splans_{sid}"))
        kb.add(InlineKeyboardButton("🗑 Xizmatni o'chirish",callback_data=f"adm_sdel_{sid}"))
        kb.add(InlineKeyboardButton("🔙 Orqaga",callback_data="adm_services"))
        edit(f"📦 {semoji} {sname}\nHolat: {'✅ Faol' if active else '❌ Nofaol'}",kb)

    elif d.startswith("adm_stog_") and uid==ADMIN_ID:
        sid=int(d[9:])
        cur.execute("SELECT active FROM services WHERE id=?",(sid,))
        r=cur.fetchone()
        if r:
            cur.execute("UPDATE services SET active=? WHERE id=?",(0 if r[0] else 1,sid))
            conn.commit()
        ans("O'zgartirildi!")
        # Refresh services list
        services=get_all_services()
        kb=InlineKeyboardMarkup(row_width=1)
        kb.add(InlineKeyboardButton("➕ Yangi xizmat",callback_data="adm_addservice"))
        for sid3,sname3,semoji3,active3 in services:
            icon="✅" if active3 else "❌"
            kb.add(InlineKeyboardButton(f"{icon} {semoji3} {sname3}",callback_data=f"adm_svc_{sid3}"))
        kb.add(InlineKeyboardButton("🔙 Orqaga",callback_data="adm_back"))
        edit("📦 Xizmatlar:",kb)

    elif d.startswith("adm_splans_") and uid==ADMIN_ID:
        sid=int(d[11:])
        plans=get_service_plans(sid)
        kb=InlineKeyboardMarkup(row_width=1)
        for pid,pkey,pname,active in plans:
            icon="✅" if active else "❌"
            kb.add(InlineKeyboardButton(f"{icon} {pname}",callback_data=f"adm_plan_{pid}"))
        kb.add(InlineKeyboardButton("🔙 Orqaga",callback_data=f"adm_svc_{sid}"))
        edit(f"📋 Paketlar:",kb)

    elif d.startswith("adm_plan_") and uid==ADMIN_ID:
        pid=int(d[9:])
        cur.execute("SELECT id,plan_key,plan_name,active,service_id FROM service_plans WHERE id=?",(pid,))
        r=cur.fetchone()
        if not r: ans("Topilmadi!"); return
        pid2,pkey,pname,active,svc_id=r
        new_active=0 if active else 1
        cur.execute("UPDATE service_plans SET active=? WHERE id=?",(new_active,pid))
        conn.commit()
        ans("O'zgartirildi!")
        # Refresh plans
        plans=get_service_plans(svc_id)
        kb=InlineKeyboardMarkup(row_width=1)
        for p2id,p2key,p2name,p2active in plans:
            icon="✅" if p2active else "❌"
            kb.add(InlineKeyboardButton(f"{icon} {p2name}",callback_data=f"adm_plan_{p2id}"))
        kb.add(InlineKeyboardButton("🔙 Orqaga",callback_data=f"adm_svc_{svc_id}"))
        edit("📋 Paketlar:",kb)

    elif d.startswith("adm_sdel_") and uid==ADMIN_ID:
        sid=int(d[9:])
        cur.execute("DELETE FROM services WHERE id=?",(sid,))
        cur.execute("DELETE FROM service_plans WHERE service_id=?",(sid,))
        conn.commit(); ans("✅ O'chirildi!")
        services=get_all_services()
        kb=InlineKeyboardMarkup(row_width=1)
        kb.add(InlineKeyboardButton("➕ Yangi xizmat",callback_data="adm_addservice"))
        for sid4,sname4,semoji4,active4 in services:
            icon="✅" if active4 else "❌"
            kb.add(InlineKeyboardButton(f"{icon} {semoji4} {sname4}",callback_data=f"adm_svc_{sid4}"))
        kb.add(InlineKeyboardButton("🔙 Orqaga",callback_data="adm_back"))
        edit("📦 Xizmatlar:",kb)

    elif d=="adm_addservice" and uid==ADMIN_ID:
        set_st(uid,"adm_add_service")
        edit("➕ Xizmat nomini yuboring.\nFormat: Nom | Emoji\nMasalan: VPN | 🔒\nYoki faqat: SMS xizmati")

    # ── ADMIN: TEXNIK ISH ──
    elif d=="adm_maintenance" and uid==ADMIN_ID:
        edit("🔧 Texnik ish boshqaruvi\n\nBo'limni bosing — yoqish/o'chirish:",kb_maintenance_panel())

    elif d.startswith("adm_maint_") and uid==ADMIN_ID:
        sec=d[10:]
        cur.execute("SELECT enabled FROM maintenance WHERE section=?",(sec,))
        r=cur.fetchone()
        if r:
            new_val=0 if r[0] else 1
            set_maintenance(sec,new_val)
            sec_names={"premium":"💎 Telegram Premium","stars":"⭐ Telegram Stars",
                       "gifts":"🎁 Telegram Gifts","topup":"💳 Hisob to'ldirish","referral":"👥 Referal"}
            action="yoqildi 🔴" if new_val else "o'chirildi 🟢"
            ans(f"{sec_names.get(sec,sec)} texnik ish {action}")
        edit("🔧 Texnik ish boshqaruvi:",kb_maintenance_panel())

    elif d=="adm_channels" and uid==ADMIN_ID:
        channels=all_channels()
        kb=InlineKeyboardMarkup(row_width=1)
        kb.add(InlineKeyboardButton("➕ Kanal qo'shish",callback_data="adm_addchannel"))
        for ch_id,uname2,title2 in channels:
            kb.add(InlineKeyboardButton("❌ "+(title2 or uname2),callback_data=f"adm_delch_{ch_id}"))
        kb.add(InlineKeyboardButton("🔙 Orqaga",callback_data="adm_back"))
        edit("📢 Kanallar (❌ bosib o'chirish):",kb)

    elif d=="adm_addchannel" and uid==ADMIN_ID:
        set_st(uid,"adm_add_channel")
        edit("📢 Kanal username yuboring (@ siz ham bo'ladi):")

    elif d.startswith("adm_delch_") and uid==ADMIN_ID:
        ch_id=int(d[10:])
        cur.execute("DELETE FROM channels WHERE id=?",(ch_id,)); conn.commit()
        ans("✅ Kanal o'chirildi")
        channels=all_channels()
        kb=InlineKeyboardMarkup(row_width=1)
        kb.add(InlineKeyboardButton("➕ Kanal qo'shish",callback_data="adm_addchannel"))
        for cid2,uname2,title2 in channels:
            kb.add(InlineKeyboardButton("❌ "+(title2 or uname2),callback_data=f"adm_delch_{cid2}"))
        kb.add(InlineKeyboardButton("🔙 Orqaga",callback_data="adm_back"))
        edit("📢 Kanallar:",kb)

    elif d=="adm_requisites" and uid==ADMIN_ID:
        kb=InlineKeyboardMarkup(row_width=1)
        for key,label in [("click_number","🟢 Click"),("payme_number","🔵 Payme"),
                           ("uzcard_number","🟡 UzCard"),("ref_percent","👥 Referal %")]:
            kb.add(InlineKeyboardButton(f"{label}: {cfg(key)}",callback_data="adm_er_"+key))
        kb.add(InlineKeyboardButton("🔙 Orqaga",callback_data="adm_back"))
        edit("💳 Rekvizitlar:",kb)

    elif d.startswith("adm_er_") and uid==ADMIN_ID:
        key=d[7:]; set_st(uid,"adm_set_req",key=key)
        edit(f"Yangi qiymat:\nHozir: {cfg(key)}")

    elif d=="adm_all_orders" and uid==ADMIN_ID:
        cur.execute("SELECT id,user_id,service,price,status FROM orders ORDER BY id DESC LIMIT 10")
        rows=cur.fetchall(); text="📋 Oxirgi 10 buyurtma:\n\n"
        st2={"pending":"⏳","approved":"✅","rejected":"❌"}
        for r in rows:
            text+=f"{st2.get(r[4],'❓')} #{r[0]} uid:{r[1]} {r[2]} {float(r[3] or 0):,.0f}\n"
        edit(text,kb_admin())

    elif d=="adm_back" and uid==ADMIN_ID:
        edit("🛠 Admin panel:",kb_admin())

    elif d.startswith("adm_ok_"):
        if uid!=ADMIN_ID: ans("Ruxsat yo'q!"); return
        oid=int(d[7:]); approve_order(oid)
        try: bot.edit_message_text(call.message.text+"\n\n✅ Tasdiqlandi",cid,mid)
        except: pass
        ans("✅ Tasdiqlandi!")

    elif d.startswith("adm_no_"):
        if uid!=ADMIN_ID: ans("Ruxsat yo'q!"); return
        oid=int(d[7:]); order=get_order(oid)
        set_order_status(oid,"rejected")
        try: bot.send_message(order["user_id"],f"❌ Buyurtma #{oid} bekor qilindi.")
        except: pass
        try: bot.edit_message_text(call.message.text+"\n\n❌ Bekor qilindi",cid,mid)
        except: pass
        ans("❌ Bekor qilindi!")

    try: ans()
    except: pass

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  ISHGA TUSHIRISH
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
print("="*40)
print("  Bot ishga tushdi!")
print(f"  Admin ID: {ADMIN_ID}")
print("="*40)
bot.infinity_polling()
