import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

"""
╔══════════════════════════════════════════════════════════════╗
║           ⚔️  CARD BATTLE RPG - LEGENDS OF FATE  ⚔️           ║
║                  Advanced Python Card Game                   ║
╚══════════════════════════════════════════════════════════════╝

Features:
  - Hero selection with unique abilities
  - 40+ unique cards (Attack, Defense, Magic, Curse)
  - Mana system, status effects, combo system
  - AI enemy with smart decision making
  - Level up system + persistent high score
  - Colorful terminal UI
"""

import random
import time
import os
import json

# ─── ANSI Colors ───────────────────────────────────────────────
class C:
    RED     = "\033[91m"
    GREEN   = "\033[92m"
    YELLOW  = "\033[93m"
    BLUE    = "\033[94m"
    MAGENTA = "\033[95m"
    CYAN    = "\033[96m"
    WHITE   = "\033[97m"
    BOLD    = "\033[1m"
    DIM     = "\033[2m"
    RESET   = "\033[0m"

def color(text, *codes):
    return "".join(codes) + str(text) + C.RESET

def clear():
    os.system('cls' if os.name == 'nt' else 'clear')

def slow_print(text, delay=0.03):
    for ch in text:
        print(ch, end='', flush=True)
        time.sleep(delay)
    print()

def pause(msg="Press Enter to continue..."):
    input(color(f"\n  {msg}", C.DIM))

# ─── CARD DEFINITIONS ──────────────────────────────────────────
class Card:
    def __init__(self, name, card_type, cost, value, description, effect=None, element=None):
        self.name        = name
        self.card_type   = card_type   # attack / defense / magic / curse / heal
        self.cost        = cost        # mana cost
        self.value       = value       # damage / shield / heal amount
        self.description = description
        self.effect      = effect      # "burn","freeze","poison","stun","drain","rage"
        self.element     = element     # fire / ice / lightning / dark / holy

    def __repr__(self):
        icons = {"attack":"⚔️", "defense":"🛡️", "magic":"✨", "curse":"💀", "heal":"💚"}
        elem_colors = {"fire":C.RED, "ice":C.CYAN, "lightning":C.YELLOW,
                       "dark":C.MAGENTA, "holy":C.WHITE, None:C.WHITE}
        ec = elem_colors.get(self.element, C.WHITE)
        return (color(f"[{icons.get(self.card_type,'🃏')} {self.name}]", ec, C.BOLD) +
                color(f" Cost:{self.cost}⚡ | {self.description}", C.DIM))

# ─── ALL CARDS POOL ────────────────────────────────────────────
ALL_CARDS = [
    # ── Attack Cards ──
    Card("Quick Strike",    "attack",  1, 6,  "Fast light blow",                element="holy"),
    Card("Heavy Slash",     "attack",  2, 12, "Powerful overhead swing",        element="holy"),
    Card("Reckless Swing",  "attack",  1, 15, "High damage, skip next defense", element="holy"),
    Card("Double Hit",      "attack",  2, 8,  "Strike twice (+8 each)",         element="holy"),
    Card("Backstab",        "attack",  2, 18, "Ignores 5 armor",                element="dark"),
    Card("Whirlwind",       "attack",  3, 10, "Hit all (splash dmg)",           element="holy"),
    Card("Execute",         "attack",  4, 35, "Massive damage blow",            element="holy"),
    Card("Thousand Cuts",   "attack",  3, 5,  "5 small strikes of 5 each",      element="holy"),

    # ── Magic Cards ──
    Card("Fireball",        "magic",   2, 14, "Burns enemy (+3/turn)",   effect="burn",    element="fire"),
    Card("Ice Shard",       "magic",   2, 10, "Freezes enemy (skip turn)",effect="freeze", element="ice"),
    Card("Thunder Bolt",    "magic",   3, 20, "Lightning strike",                           element="lightning"),
    Card("Arcane Blast",    "magic",   2, 13, "Pure arcane damage",                         element="holy"),
    Card("Void Pulse",      "magic",   3, 17, "Dark energy wave",        effect="drain",   element="dark"),
    Card("Chain Lightning", "magic",   3, 12, "Hits + bounces for 6",                      element="lightning"),
    Card("Meteor Strike",   "magic",   5, 40, "Ultimate destruction",                       element="fire"),
    Card("Frostbite",       "magic",   1, 5,  "Chill reduces armor by 3",effect="freeze",  element="ice"),

    # ── Defense Cards ──
    Card("Iron Shield",     "defense", 1, 8,  "Block 8 damage",),
    Card("Stone Wall",      "defense", 2, 15, "Block 15 damage"),
    Card("Mirror Shield",   "defense", 3, 10, "Block + reflect 5 back"),
    Card("Holy Barrier",    "defense", 2, 12, "Blessed shield",          element="holy"),
    Card("Mana Shield",     "defense", 0, 6,  "Uses HP instead of mana"),
    Card("Counter Stance",  "defense", 2, 8,  "Block + deal 8 back",     effect="rage"),
    Card("Fortress",        "defense", 4, 30, "Giant shield wall"),
    Card("Dodge Roll",      "defense", 1, 5,  "Evade + 5 block"),

    # ── Curse Cards ──
    Card("Poison Dagger",   "curse",   2, 8,  "Poison deals 4/turn",     effect="poison",  element="dark"),
    Card("Hex",             "curse",   2, 6,  "Weaken enemy (-5 attack)",effect="drain",   element="dark"),
    Card("Curse of Pain",   "curse",   3, 10, "Burn + Poison combo",     effect="burn",    element="dark"),
    Card("Shadow Bind",     "curse",   2, 0,  "Stun enemy 1 turn",       effect="stun",    element="dark"),
    Card("Soul Drain",      "curse",   3, 12, "Steal 12 HP from enemy",  effect="drain",   element="dark"),
    Card("Death Mark",      "curse",   4, 20, "Mark: next hit does x2",  element="dark"),

    # ── Heal Cards ──
    Card("Bandage",         "heal",    1, 8,  "Heal 8 HP"),
    Card("Potion",          "heal",    2, 15, "Restore 15 HP"),
    Card("Regenerate",      "heal",    3, 5,  "Heal 5 HP for 3 turns"),
    Card("Holy Light",      "heal",    3, 20, "Heal + remove 1 debuff",  element="holy"),
    Card("Mana Surge",      "heal",    0, 0,  "Restore 4 mana"),
    Card("Vampiric Touch",  "heal",    2, 10, "Heal = damage dealt",     element="dark"),
    Card("Second Wind",     "heal",    3, 25, "Big emergency heal"),
    Card("Elixir",          "heal",    4, 35, "Massive full restore"),
]

# ─── HERO CLASSES ──────────────────────────────────────────────
HEROES = {
    "1": {
        "name": "⚔️  Knight",
        "hp": 120, "mana": 8, "mana_regen": 2,
        "armor": 5,
        "passive": "Iron Will: Take 2 less damage per hit",
        "ability": "Shield Bash",
        "ability_desc": "Deal 15 damage + stun for FREE (once per battle)",
        "preferred": ["defense", "attack"],
        "color": C.YELLOW,
    },
    "2": {
        "name": "🔮  Mage",
        "hp": 80, "mana": 14, "mana_regen": 3,
        "armor": 0,
        "passive": "Spell Power: Magic cards deal +3 damage",
        "ability": "Mana Overload",
        "ability_desc": "Double mana for 1 turn (once per battle)",
        "preferred": ["magic", "curse"],
        "color": C.CYAN,
    },
    "3": {
        "name": "🗡️  Rogue",
        "hp": 95, "mana": 10, "mana_regen": 2,
        "armor": 2,
        "passive": "Combo Master: Every 3rd attack deals +10 damage",
        "ability": "Shadow Step",
        "ability_desc": "Dodge next attack + deal 20 damage (once per battle)",
        "preferred": ["attack", "curse"],
        "color": C.GREEN,
    },
}

# ─── ENEMIES ───────────────────────────────────────────────────
ENEMY_TEMPLATES = [
    {"name":"🐺 Forest Wolf",    "hp":60,  "mana":6,  "armor":0, "level":1, "reward":30},
    {"name":"💀 Skeleton Archer","hp":70,  "mana":7,  "armor":2, "level":1, "reward":40},
    {"name":"🧟 Zombie Brute",   "hp":90,  "mana":5,  "armor":4, "level":2, "reward":55},
    {"name":"🐲 Baby Dragon",    "hp":100, "mana":9,  "armor":3, "level":2, "reward":70},
    {"name":"🧙 Dark Wizard",    "hp":80,  "mana":12, "armor":1, "level":3, "reward":85},
    {"name":"👹 Orc Warchief",   "hp":130, "mana":8,  "armor":6, "level":3, "reward":100},
    {"name":"🔱 Demon Lord",     "hp":160, "mana":15, "armor":5, "level":4, "reward":150},
    {"name":"👑 Lich King",      "hp":200, "mana":20, "armor":8, "level":5, "reward":250},
]

# ─── FIGHTER CLASS ─────────────────────────────────────────────
class Fighter:
    def __init__(self, name, hp, mana, mana_regen, armor, is_player=False, hero_data=None):
        self.name        = name
        self.max_hp      = hp
        self.hp          = hp
        self.max_mana    = mana
        self.mana        = mana
        self.mana_regen  = mana_regen
        self.armor       = armor
        self.base_armor  = armor
        self.is_player   = is_player
        self.hero_data   = hero_data or {}
        self.shield      = 0
        self.hand        = []
        self.deck        = []
        self.discard     = []
        self.status      = {}   # burn/poison/freeze/stun/drain/rage
        self.ability_used = False
        self.combo_count  = 0
        self.level        = 1
        self.xp           = 0
        self.gold         = 0
        self.score        = 0

    def build_deck(self, size=20):
        preferred = self.hero_data.get("preferred", [])
        pool = [c for c in ALL_CARDS if c.card_type in preferred] * 2
        others = [c for c in ALL_CARDS if c.card_type not in preferred]
        pool += random.sample(others, min(10, len(others)))
        self.deck = random.sample(pool, min(size, len(pool)))
        random.shuffle(self.deck)

    def draw(self, n=1):
        for _ in range(n):
            if not self.deck:
                if not self.discard:
                    return
                self.deck = self.discard[:]
                self.discard = []
                random.shuffle(self.deck)
            if self.deck:
                self.hand.append(self.deck.pop())

    def draw_hand(self, size=5):
        while len(self.hand) < size:
            self.draw()

    def hp_bar(self, width=20):
        ratio = max(0, self.hp / self.max_hp)
        filled = int(ratio * width)
        bar_color = C.GREEN if ratio > 0.5 else C.YELLOW if ratio > 0.25 else C.RED
        bar = color("█" * filled, bar_color) + color("░" * (width - filled), C.DIM)
        return f"[{bar}] {color(str(self.hp), bar_color)}/{self.max_hp}"

    def mana_bar(self, width=10):
        ratio = max(0, self.mana / self.max_mana)
        filled = int(ratio * width)
        bar = color("◆" * filled, C.BLUE) + color("◇" * (width - filled), C.DIM)
        return f"[{bar}] {color(str(self.mana), C.BLUE)}/{self.max_mana}"

    def status_str(self):
        if not self.status:
            return color("None", C.DIM)
        parts = []
        icons = {"burn":"🔥","poison":"☠️","freeze":"❄️","stun":"💫","drain":"🌀","rage":"💢","regen":"💚"}
        for s, v in self.status.items():
            parts.append(color(f"{icons.get(s,'?')}{s}({v})", C.MAGENTA))
        return " ".join(parts)

    def is_alive(self):
        return self.hp > 0

# ─── GAME ENGINE ───────────────────────────────────────────────
class CardBattleGame:
    def __init__(self):
        self.player  = None
        self.enemy   = None
        self.turn    = 1
        self.log     = []
        self.score_file = "battle_scores.json"

    # ── Logging ──
    def add_log(self, msg):
        self.log.append(msg)
        if len(self.log) > 6:
            self.log.pop(0)

    def show_log(self):
        print(color("\n  ── Battle Log ──", C.DIM))
        for entry in self.log[-4:]:
            print(f"  {entry}")

    # ── Banner ──
    def banner(self):
        print(color("""
  ╔══════════════════════════════════════════════════════╗
  ║      ⚔️   LEGENDS OF FATE  —  Card Battle RPG  ⚔️     ║
  ╚══════════════════════════════════════════════════════╝
""", C.YELLOW, C.BOLD))

    # ── Hero Selection ──
    def select_hero(self):
        clear()
        self.banner()
        slow_print(color("  Choose your Hero, brave warrior!\n", C.CYAN))
        for key, h in HEROES.items():
            print(color(f"  [{key}]", C.BOLD) + color(f" {h['name']}", h['color'], C.BOLD))
            print(color(f"      HP: {h['hp']}  Mana: {h['mana']}  Armor: {h['armor']}", C.DIM))
            print(color(f"      Passive : {h['passive']}", C.GREEN))
            print(color(f"      Ability : {h['ability']} — {h['ability_desc']}", C.MAGENTA))
            print()

        while True:
            choice = input(color("  Your choice (1/2/3): ", C.YELLOW)).strip()
            if choice in HEROES:
                hd = HEROES[choice]
                self.player = Fighter(
                    hd["name"], hd["hp"], hd["mana"], hd["mana_regen"],
                    hd["armor"], is_player=True, hero_data=hd
                )
                self.player.build_deck(20)
                self.player.draw_hand(5)
                slow_print(color(f"\n  {hd['name']} chosen! Prepare for battle...", hd['color']))
                time.sleep(1)
                return
            print(color("  Invalid choice. Try 1, 2, or 3.", C.RED))

    # ── Spawn Enemy ──
    def spawn_enemy(self, level):
        pool = [e for e in ENEMY_TEMPLATES if e["level"] <= max(1, (level//2)+1)]
        ed = random.choice(pool).copy()
        # Scale with player level
        scale = 1 + (level - 1) * 0.15
        ed["hp"]    = int(ed["hp"]   * scale)
        ed["mana"]  = int(ed["mana"] * scale)
        ed["armor"] = int(ed["armor"]* scale)
        self.enemy = Fighter(ed["name"], ed["hp"], ed["mana"], 2, ed["armor"])
        self.enemy.build_deck(15)
        self.enemy.draw_hand(4)
        self.enemy._reward = ed["reward"]

    # ── HUD ──
    def show_hud(self):
        p, e = self.player, self.enemy
        print(color(f"\n{'═'*58}", C.DIM))
        # Player
        print(color(f"  {p.name}", p.hero_data.get('color', C.GREEN), C.BOLD) +
              color(f"  Lv.{p.level}  XP:{p.xp}  Gold:{p.gold}  Score:{p.score}", C.DIM))
        print(f"  HP   {p.hp_bar()}")
        print(f"  Mana {p.mana_bar()}  " + color(f"Armor:{p.armor}", C.CYAN) +
              color(f"  Shield:{p.shield}", C.BLUE))
        print(f"  Status: {p.status_str()}")
        if not p.ability_used:
            print(color(f"  ⚡ Ability [{p.hero_data.get('ability','')}] READY", C.MAGENTA))

        print(color(f"  {'─'*54}", C.DIM))

        # Enemy
        print(color(f"  {e.name}", C.RED, C.BOLD) +
              color(f"  Armor:{e.armor}  Shield:{e.shield}", C.DIM))
        print(f"  HP   {e.hp_bar()}")
        print(f"  Status: {e.status_str()}")
        print(color(f"{'═'*58}", C.DIM))

    # ── Show Hand ──
    def show_hand(self):
        p = self.player
        print(color(f"\n  Your Hand ({len(p.hand)} cards):", C.BOLD))
        for i, card in enumerate(p.hand):
            affordable = p.mana >= card.cost
            num_color = C.GREEN if affordable else C.RED
            print(f"  {color(f'[{i+1}]', num_color)} {card}")
        print()

    # ── Apply Damage ──
    def apply_damage(self, target, attacker, amount, ignore_armor=0):
        effective_armor = max(0, target.armor - ignore_armor)
        # Passive: Knight takes 2 less
        if target.is_player and "Knight" in target.name:
            effective_armor += 2
        # Shield first
        if target.shield > 0:
            absorbed = min(target.shield, amount)
            target.shield -= absorbed
            amount -= absorbed
        amount = max(0, amount - effective_armor)
        target.hp = max(0, target.hp - amount)
        return amount

    # ── Apply Card Effect ──
    def apply_card(self, card, caster, target):
        msgs = []
        val = card.value
        # Mage bonus
        if caster.is_player and "Mage" in caster.name and card.card_type == "magic":
            val += 3
        # Rogue combo
        if caster.is_player and "Rogue" in caster.name and card.card_type == "attack":
            caster.combo_count += 1
            if caster.combo_count % 3 == 0:
                val += 10
                msgs.append(color("  💥 COMBO BONUS! +10 damage!", C.YELLOW, C.BOLD))

        if card.card_type == "attack":
            dmg = self.apply_damage(target, caster, val)
            msgs.append(color(f"  ⚔️  {caster.name} attacks for {dmg} damage!", C.RED))

        elif card.card_type == "magic":
            if card.name == "Chain Lightning":
                dmg = self.apply_damage(target, caster, val)
                bounce = val // 2
                target.hp = max(0, target.hp - bounce)
                msgs.append(color(f"  ⚡ Chain Lightning: {dmg} + {bounce} bounce!", C.YELLOW))
            elif card.name == "Meteor Strike":
                dmg = self.apply_damage(target, caster, val, ignore_armor=target.armor)
                msgs.append(color(f"  ☄️  METEOR STRIKE! {dmg} damage (ignores armor)!", C.RED, C.BOLD))
            else:
                dmg = self.apply_damage(target, caster, val)
                msgs.append(color(f"  ✨ {card.name}: {dmg} magic damage!", C.CYAN))

        elif card.card_type == "defense":
            if card.name == "Mirror Shield":
                caster.shield += val
                target.hp = max(0, target.hp - 5)
                msgs.append(color(f"  🔮 Mirror Shield +{val} block, reflected 5!", C.BLUE))
            elif card.name == "Counter Stance":
                caster.shield += val
                target.hp = max(0, target.hp - val)
                msgs.append(color(f"  🛡️  Counter Stance: +{val} shield, deal {val} back!", C.CYAN))
            else:
                caster.shield += val
                msgs.append(color(f"  🛡️  {card.name}: +{val} shield!", C.BLUE))

        elif card.card_type == "curse":
            if card.name == "Soul Drain":
                dmg = self.apply_damage(target, caster, val)
                caster.hp = min(caster.max_hp, caster.hp + val)
                msgs.append(color(f"  🌀 Soul Drain: steal {val} HP!", C.MAGENTA))
            elif card.name == "Hex":
                target.armor = max(0, target.armor - 5)
                msgs.append(color(f"  🔻 Hex: Enemy armor reduced by 5!", C.MAGENTA))
            else:
                dmg = self.apply_damage(target, caster, val)
                msgs.append(color(f"  💀 {card.name}: {dmg} curse damage!", C.MAGENTA))

        elif card.card_type == "heal":
            if card.name == "Mana Surge":
                caster.mana = min(caster.max_mana, caster.mana + 4)
                msgs.append(color(f"  💙 Mana Surge: +4 mana!", C.BLUE))
            elif card.name == "Vampiric Touch":
                dmg = self.apply_damage(target, caster, 10)
                caster.hp = min(caster.max_hp, caster.hp + dmg)
                msgs.append(color(f"  🧛 Vampiric Touch: drain {dmg} HP!", C.MAGENTA))
            else:
                healed = min(val, caster.max_hp - caster.hp)
                caster.hp += healed
                msgs.append(color(f"  💚 {card.name}: heal {healed} HP!", C.GREEN))
                if card.name == "Holy Light" and caster.status:
                    removed = list(caster.status.keys())[0]
                    del caster.status[removed]
                    msgs.append(color(f"  ✝️  Cleansed {removed}!", C.WHITE))

        # Apply status effect
        if card.effect:
            eff = card.effect
            if eff == "burn":
                target.status["burn"] = target.status.get("burn", 0) + 3
                msgs.append(color(f"  🔥 {target.name} is BURNING! (3 turns)", C.RED))
            elif eff == "poison":
                target.status["poison"] = target.status.get("poison", 0) + 3
                msgs.append(color(f"  ☠️  {target.name} is POISONED! (3 turns)", C.GREEN))
            elif eff == "freeze":
                target.status["freeze"] = 1
                msgs.append(color(f"  ❄️  {target.name} is FROZEN! (skip next turn)", C.CYAN))
            elif eff == "stun":
                target.status["stun"] = 1
                msgs.append(color(f"  💫 {target.name} is STUNNED! (skip turn)", C.YELLOW))
            elif eff == "drain":
                target.status["drain"] = target.status.get("drain", 0) + 2
                msgs.append(color(f"  🌀 {target.name} mana draining! (-2/turn)", C.MAGENTA))

        return msgs

    # ── Process Status Effects ──
    def process_status(self, fighter):
        msgs = []
        to_remove = []
        for status, turns in list(fighter.status.items()):
            if status == "burn":
                fighter.hp = max(0, fighter.hp - 3)
                msgs.append(color(f"  🔥 {fighter.name} burns for 3 damage!", C.RED))
            elif status == "poison":
                fighter.hp = max(0, fighter.hp - 4)
                msgs.append(color(f"  ☠️  {fighter.name} poisoned for 4 damage!", C.GREEN))
            elif status == "drain":
                fighter.mana = max(0, fighter.mana - 2)
                msgs.append(color(f"  🌀 {fighter.name} loses 2 mana to drain!", C.MAGENTA))
            elif status == "regen":
                fighter.hp = min(fighter.max_hp, fighter.hp + 5)
                msgs.append(color(f"  💚 {fighter.name} regenerates 5 HP!", C.GREEN))

            new_turns = turns - 1
            if new_turns <= 0:
                to_remove.append(status)
            else:
                fighter.status[status] = new_turns

        for s in to_remove:
            del fighter.status[s]
            msgs.append(color(f"  ✅ {fighter.name}'s {s} has worn off.", C.DIM))
        return msgs

    # ── Enemy AI ──
    def enemy_turn(self):
        e, p = self.enemy, self.player
        print(color(f"\n  ── {e.name}'s Turn ──", C.RED, C.BOLD))
        time.sleep(0.5)

        # Check stun/freeze
        if "stun" in e.status or "freeze" in e.status:
            key = "stun" if "stun" in e.status else "freeze"
            e.status.pop(key)
            print(color(f"  💫 {e.name} is stunned and skips their turn!", C.YELLOW))
            time.sleep(1)
            return

        e.mana = min(e.max_mana, e.mana + e.mana_regen)
        e.draw_hand(4)

        # AI decision: prioritize curse if player low armor, heal if low HP
        played = 0
        attempts = 0
        while played < 2 and attempts < 10:
            attempts += 1
            if not e.hand:
                break
            # Smart AI pick
            affordable = [c for c in e.hand if c.cost <= e.mana]
            if not affordable:
                break

            # Priority logic
            if e.hp < e.max_hp * 0.3:
                heals = [c for c in affordable if c.card_type == "heal"]
                pick = random.choice(heals) if heals else random.choice(affordable)
            elif p.armor <= 2:
                attacks = [c for c in affordable if c.card_type in ("attack","magic","curse")]
                pick = random.choice(attacks) if attacks else random.choice(affordable)
            else:
                pick = random.choice(affordable)

            e.hand.remove(pick)
            e.discard.append(pick)
            e.mana -= pick.cost

            print(f"  {e.name} plays {pick}")
            time.sleep(0.5)
            msgs = self.apply_card(pick, e, p)
            for m in msgs:
                print(m)
            played += 1
            time.sleep(0.3)

        # Status effects
        s_msgs = self.process_status(e)
        for m in s_msgs:
            print(m)
        time.sleep(0.5)

    # ── Use Ability ──
    def use_ability(self):
        p, e = self.player, self.enemy
        if p.ability_used:
            print(color("  ⚠️  Ability already used this battle!", C.RED))
            return
        ability = p.hero_data.get("ability", "")
        p.ability_used = True

        if ability == "Shield Bash":
            dmg = self.apply_damage(e, p, 15)
            e.status["stun"] = 1
            print(color(f"  💥 SHIELD BASH! {dmg} damage + enemy stunned!", C.YELLOW, C.BOLD))
        elif ability == "Mana Overload":
            p.mana = min(p.max_mana * 2, p.mana + p.max_mana)
            print(color(f"  ✨ MANA OVERLOAD! Mana doubled this turn!", C.CYAN, C.BOLD))
        elif ability == "Shadow Step":
            p.status["dodge"] = 1
            dmg = self.apply_damage(e, p, 20)
            print(color(f"  🗡️  SHADOW STEP! 20 damage + dodge next attack!", C.GREEN, C.BOLD))
        self.add_log(color(f"⚡ {p.name} used {ability}!", C.MAGENTA))
        time.sleep(0.7)

    # ── Player Turn ──
    def player_turn(self):
        p, e = self.player, self.enemy
        print(color(f"\n  ── Your Turn (Turn {self.turn}) ──", C.GREEN, C.BOLD))

        # Check stun/freeze
        if "stun" in p.status or "freeze" in p.status:
            key = "stun" if "stun" in p.status else "freeze"
            p.status.pop(key)
            print(color("  💫 You are stunned and must skip your turn!", C.YELLOW))
            pause()
            return

        p.mana = min(p.max_mana, p.mana + p.mana_regen)
        p.draw_hand(5)

        cards_played = 0
        while True:
            clear()
            self.banner()
            self.show_hud()
            self.show_log()
            self.show_hand()

            options = []
            options.append(color("  [1-" + str(len(p.hand)) + "] Play a card", C.WHITE))
            if not p.ability_used:
                options.append(color(f"  [A] Use Ability: {p.hero_data.get('ability','')} ⚡", C.MAGENTA))
            options.append(color("  [D] Discard a card (draw new one)", C.YELLOW))
            options.append(color("  [E] End turn", C.RED))
            for o in options:
                print(o)

            cmd = input(color("\n  Your action: ", C.CYAN)).strip().upper()

            if cmd == "E":
                break
            elif cmd == "A":
                self.use_ability()
                pause()
            elif cmd == "D":
                idx_in = input(color("  Discard which card? (number): ", C.YELLOW)).strip()
                if idx_in.isdigit():
                    idx = int(idx_in) - 1
                    if 0 <= idx < len(p.hand):
                        discarded = p.hand.pop(idx)
                        p.discard.append(discarded)
                        p.draw()
                        print(color(f"  Discarded {discarded.name}, drew a new card.", C.DIM))
                        pause()
            elif cmd.isdigit():
                idx = int(cmd) - 1
                if 0 <= idx < len(p.hand):
                    card = p.hand[idx]
                    if p.mana < card.cost:
                        print(color(f"  ❌ Not enough mana! Need {card.cost}, have {p.mana}.", C.RED))
                        pause()
                        continue
                    p.hand.pop(idx)
                    p.discard.append(card)
                    p.mana -= card.cost
                    msgs = self.apply_card(card, p, e)
                    for m in msgs:
                        print(m)
                        self.add_log(m)
                    cards_played += 1
                    p.score += card.value
                    if not e.is_alive():
                        break
                    pause()
                else:
                    print(color("  ❌ Invalid card number.", C.RED))
                    pause()

        # Process player status at end of turn
        s_msgs = self.process_status(p)
        if s_msgs:
            for m in s_msgs:
                print(m)
            time.sleep(0.5)

    # ── Battle Loop ──
    def battle(self, enemy_num):
        self.spawn_enemy(self.player.level)
        self.turn = 1
        self.log = []
        self.player.shield = 0
        self.player.ability_used = False

        clear()
        self.banner()
        slow_print(color(f"\n  ⚔️  Battle {enemy_num}: {self.player.name} VS {self.enemy.name}!", C.YELLOW, C.BOLD))
        time.sleep(1.2)

        while self.player.is_alive() and self.enemy.is_alive():
            # Player turn
            self.player_turn()
            if not self.enemy.is_alive():
                break

            # Enemy turn
            clear()
            self.banner()
            self.show_hud()
            self.show_log()
            self.enemy_turn()
            if not self.player.is_alive():
                break

            self.turn += 1

        return self.resolve_battle()

    # ── Resolve Battle ──
    def resolve_battle(self):
        clear()
        self.banner()
        if self.player.is_alive():
            reward = self.enemy._reward
            xp_gain = reward // 2
            self.player.gold += reward
            self.player.xp   += xp_gain
            self.player.score += reward * 10

            slow_print(color(f"\n  🏆 VICTORY! You defeated {self.enemy.name}!", C.GREEN, C.BOLD))
            print(color(f"  +{reward} Gold  |  +{xp_gain} XP", C.YELLOW))

            # Level up
            xp_needed = self.player.level * 50
            if self.player.xp >= xp_needed:
                self.player.level += 1
                self.player.xp -= xp_needed
                self.player.max_hp    += 10
                self.player.hp        = min(self.player.max_hp, self.player.hp + 20)
                self.player.max_mana  += 1
                self.player.mana_regen = min(4, self.player.mana_regen + 1)
                slow_print(color(f"\n  ⬆️  LEVEL UP! Now Level {self.player.level}!", C.YELLOW, C.BOLD))
                print(color(f"  +10 Max HP | +1 Max Mana | Mana Regen improved!", C.GREEN))

            # Heal between battles
            self.player.hp = min(self.player.max_hp, self.player.hp + 15)
            print(color(f"\n  💚 Recovered 15 HP between battles.", C.GREEN))
            pause("Continue to next battle? (Enter)")
            return True
        else:
            slow_print(color(f"\n  💀 DEFEAT! You were slain by {self.enemy.name}...", C.RED, C.BOLD))
            print(color(f"\n  Final Score: {self.player.score}", C.YELLOW, C.BOLD))
            self.save_score()
            pause("Return to main menu? (Enter)")
            return False

    # ── Save/Load Score ──
    def save_score(self):
        scores = []
        if os.path.exists(self.score_file):
            try:
                with open(self.score_file) as f:
                    scores = json.load(f)
            except:
                scores = []
        scores.append({
            "hero": self.player.name,
            "level": self.player.level,
            "score": self.player.score,
            "gold": self.player.gold
        })
        scores.sort(key=lambda x: x["score"], reverse=True)
        scores = scores[:10]
        with open(self.score_file, "w") as f:
            json.dump(scores, f, indent=2)

    def show_scores(self):
        clear()
        self.banner()
        print(color("  🏆 HIGH SCORES\n", C.YELLOW, C.BOLD))
        if not os.path.exists(self.score_file):
            print(color("  No scores yet. Play a game!", C.DIM))
        else:
            try:
                with open(self.score_file) as f:
                    scores = json.load(f)
                for i, s in enumerate(scores, 1):
                    print(color(f"  #{i}  {s['hero']}  Lv.{s['level']}  "
                                f"Score: {s['score']}  Gold: {s['gold']}", C.WHITE))
            except:
                print(color("  Could not load scores.", C.RED))
        pause()

    # ── Main Menu ──
    def main_menu(self):
        while True:
            clear()
            self.banner()
            print(color("  [1] New Game", C.GREEN, C.BOLD))
            print(color("  [2] High Scores", C.YELLOW))
            print(color("  [3] How to Play", C.CYAN))
            print(color("  [4] Quit\n", C.RED))
            choice = input(color("  Choose: ", C.WHITE)).strip()

            if choice == "1":
                self.start_game()
            elif choice == "2":
                self.show_scores()
            elif choice == "3":
                self.how_to_play()
            elif choice == "4":
                print(color("\n  Thanks for playing! ⚔️\n", C.YELLOW))
                break

    def how_to_play(self):
        clear()
        self.banner()
        slow_print(color("""
  HOW TO PLAY
  ───────────────────────────────────────────────
  • Each turn, you draw cards and gain mana
  • Play cards by typing their number (1, 2, 3...)
  • Cards cost ⚡ mana to play
  • End your turn with [E], then enemy attacks
  • Use [A] to trigger your hero's special ability
  • Use [D] to discard and draw a fresh card

  CARD TYPES:
  ⚔️  Attack  — Direct damage to enemy
  ✨  Magic   — Powerful spells + status effects
  🛡️  Defense — Build up shield to block damage
  💀  Curse   — Debuffs: poison, burn, stun, drain
  💚  Heal    — Restore HP or mana

  STATUS EFFECTS:
  🔥 Burn    — 3 damage per turn
  ☠️  Poison  — 4 damage per turn
  ❄️  Freeze  — Skip your next turn
  💫 Stun    — Skip your next turn
  🌀 Drain   — Lose 2 mana per turn

  WIN by reducing enemy HP to 0!
  ───────────────────────────────────────────────
""", C.WHITE))
        pause()

    # ── Start Game ──
    def start_game(self):
        self.select_hero()
        battle_num = 1
        while True:
            result = self.battle(battle_num)
            if not result:
                break
            battle_num += 1
        # Reset player for next game
        self.player = None


# ─── ENTRY POINT ───────────────────────────────────────────────
if __name__ == "__main__":
    game = CardBattleGame()
    game.main_menu()
