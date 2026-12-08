import random

# ---------------------------------------------------------------
# settings
# ---------------------------------------------------------------
#This is the amount of starting statistics we all have, so using money as an exmaple everyone will start with 300 credits and then this is a variable that 
#can fluxuate based on how many packs you buy and if you win or lose a battle. Each pack will cost 100 credits, each win gives 150, each loss only gives 50
#you can only have 3 profs/tas on each team and only 2 items on the team and just in case the battle goes to a stalemate, the maximum rounds each battle can
#have is 20
START_MONEY = 300
PACK_COST = 100
WIN_REWARD = 150
LOSS_REWARD = 50
TEAM_SIZE = 3
ITEMS_PER_TEAM = 2
MAX_ROUNDS = 20
MAX_DEFENSE = 8
 
# ---------------------------------------------------------------
# card data
# ---------------------------------------------------------------

#This is the section where we listed out all the possible "fighters", which in an actual pokemon would be the pokemon but for us, it's the profs and tas that we
#as 1A-S8 chemical engineering students have. But for the code itself, this is basically mutliple libraries within a major library. We defined the health points 
#each fighter has, along with the weight of each fighter. The weight is basically how OFTEN the card will show up (not the actual weight of the profs/tas). the
#bigger the weight, the higher the chances of them appearing in a pack. and then we have their first attack being a1 and their second attack being a2. This also
#shows the name of each attack
FIGHTERS = {
    "Milad Kamkar":    {"hp": 600, "weight": 2, "a1": "All Balanced",         "a2": "Linearization"},
    "Pendar Mamoudi":  {"hp": 250, "weight": 2, "a1": "Paralyze",             "a2": "Lab Time!"},
    "Jordan Hamilton": {"hp": 400, "weight": 2, "a1": "Double Lecture Monday", "a2": "Fun Friday"},
    "Mohammed Zimmer": {"hp": 500, "weight": 2, "a1": "Soap",                 "a2": "IDEAs Clinic"},
    "Cormier":         {"hp": 300, "weight": 2, "a1": "Differentiate",        "a2": "Integrate"},
    "Zack Cramer":     {"hp": 450, "weight": 2, "a1": "Note O Clock",         "a2": "Irrational Infinity"},
    "Michael Vitelli": {"hp": 350, "weight": 2, "a1": "iClicker",             "a2": "Click Now"},
    "Haris":           {"hp": 250, "weight": 3, "a1": "Arc'teryx",            "a2": "No Patagonia"},
    "Everett":         {"hp": 250, "weight": 3, "a1": "Cuteness Overload",    "a2": "Arm Day"},
}

#once again, the MOVE_INFO is another big library that holds the information of all the moves as the name suggests. Each key is an attack name which is a string
#annd each value is a short description which is also a string. The attack names in FIGHTERS are the keys here, so you can chain the lookups, which is how the 
#battling itself works in describe(). another thing is that this part is PURELY text and nothing else. It's text display so if you change anything here, nothing
#in another section would actually change. For example in "All Balanced", it says 40 dmg but if you change it to 100 dmg, only the text would change but not the
#actual damage, so it would only deal 40 and not the changed 100
MOVE_INFO = {
    "All Balanced": "40 dmg",
    "Linearization": "33% of opponent's current HP (66% after 2 uses of Attack 1)",
    "Paralyze": "40 dmg; opponent can't attack next turn",
    "Lab Time!": "150 dmg; doubles your defense",
    "Double Lecture Monday": "75 dmg; heal 50",
    "Fun Friday": "150 dmg; heal 75",
    "Soap": "50 dmg; removes your stun",
    "IDEAs Clinic": "copies a random Attack 2 from another card",
    "Differentiate": "120 dmg, halves each time you use it",
    "Integrate": "60 dmg, doubles each time you use it",
    "Note O Clock": "flip 10 coins, 20 dmg per heads",
    "Irrational Infinity": "31.4%: 314 dmg / 27.1%: 271 dmg / 41.5%: 1.41 dmg",
    "iClicker": "0 dmg; opponent can't attack next turn",
    "Click Now": "110 dmg; double if opponent didn't attack last turn",
    "Arc'teryx": "30 dmg; defense x2",
    "No Patagonia": "60 dmg; defense x3",
    "Cuteness Overload": "75 dmg; next Arm Day's first coin is heads",
    "Arm Day": "flip 2 coins, 100 dmg per heads",
}

#this is another dictionary that shows the text display of what each item does, each key is the item name and each value is the description of what the item does
#once again this is a text display so changing anything here wouldn't change what the actual item does but rather what it says
ITEM_INFO = {
    "Monster Energy": "1.5x attack damage this round",
    "Calculator": "1.5x defense for the whole battle",
    "Textbook": "opponent sleeps 1 turn but is fully healed",
    "Cheat Sheet": "30 dmg to opponent at the end of every round",
    "WatCard": "heal 100 HP",
}
#simple list of what the item names are
ITEM_NAMES = ["Monster Energy", "Calculator", "Textbook", "Cheat Sheet", "WatCard"]
 
 
# ---------------------------------------------------------------
# small helper functions
# ---------------------------------------------------------------

#this just asks a number and keeps asking the user any number from 1 or 0, to the high number specified in the function
def ask_number(high, allow_zero):
    valid = []
    if allow_zero:
        valid.append("0")
    for i in range(1, high + 1):
        valid.append(str(i))
    answer = input("> ")
    while answer not in valid:
        print("Please enter a number from", valid[0], "to", valid[-1])
        answer = input("> ")
    return int(answer)
 
#this is just a coin flip that gives a True for heads or False for tails. this is used for 50/50 chances in our game
def coin_flip():
    return random.randint(0, 1) == 1
 
#this builds a new copy of the fighter (prof/ta) that we are using for our battle. This is because in our main dictionary holds all the starting info of 
#each fighter and in battle, their stats can change through damage, moves and items. We can;t have each fighter in the main dictionary changing thus we have
#to create a new fighter for each battle that we have so it can refresh and the original stats don't change from battle to battle.
def make_fighter(name):
    return {
        "name": name,
        "hp": FIGHTERS[name]["hp"],
        "max_hp": FIGHTERS[name]["hp"],
        "defense": 1.0,
        "stunned": False,
        "a1_uses": 0,
        "diff_uses": 0,
        "integ_uses": 0,
        "heads_ready": False,
    }
 
#this builds the entire side (everything on your team including items, fighters and their team stats). This is ran twice because in every battle we need
#two sides, one for the user and one for the bot that the user is fighting against. 
def make_side(label, fighter_names, item_names, is_human):
    team = []
    for name in fighter_names:
        team.append(make_fighter(name))
    return {
        "label": label,           #which side this team is on
        "team": team,             #the dictionary for the fighters
        "items": item_names,      #the left is items that are stil avaliable and the right removes it from the list
        "active": 0,              #which fighter is currently fighting
        "is_human": is_human,     #who's turn it is (bot or user)
        "atk_mult": 1.0,          #everything below is for the whole team and battle
        "def_mult": 1.0,
        "drain": 0,
        "last_attacked": False,
    }
 
#It returns the fighter that is currently in battle on the side that chooses to. In pokemon terms this is the retreat button
def active(side):
    return side["team"][side["active"]]
 
#gives the position of what the bench (fighters who are not out right now) so we can send out a fighter of the users/bots choice
def bench(side):
    result = []
    for i in range(len(side["team"])):
        if side["team"][i]["hp"] > 0 and i != side["active"]:
            result.append(i)
    return result
 
#gives the position of every fighter that still has health points to fight with
def alive_positions(side):
    result = []
    for i in range(len(side["team"])):
        if side["team"][i]["hp"] > 0:
            result.append(i)
    return result
 
#gives a true or false on whether or not your team has been defeated or not. True for still fighting, False for loss 
def team_defeated(side):
    return len(alive_positions(side)) == 0
 
 
# ---------------------------------------------------------------
# damage, healing, stun and defense
# ---------------------------------------------------------------
#this is what actually does the damage, anything that hurts someone goes through here. It takes the move's damage times your attack multiplier then divides by their
#defense (and their team defense), so more defense = less damage. then it takes that off their hp (can't go below 0), prints it and returns the damage
def deal_damage(me, foe, raw):
    user = active(me)                                                       #the fighter that is attacking
    target = active(foe)                                                    #the fighter that is getting hit
    dmg = raw * me["atk_mult"] / (target["defense"] * foe["def_mult"])      #move damage x attack mult, divided by defense
    target["hp"] = max(0, target["hp"] - dmg)                               #hp can't go below 0
    print("  ->", user["name"], "hits", target["name"], "for", round(dmg, 1))
    return dmg
 
#increases the fighters defense but will make sure it never goes above the max defense which is set to 8
def raise_defense(fighter, factor):
    fighter["defense"] = min(MAX_DEFENSE, fighter["defense"] * factor)

#opposite of deal_damage. gives hp back to whoever is out but it can't go over their max hp
def heal(me, amount):
    user = active(me)
    user["hp"] = min(user["max_hp"], user["hp"] + amount)                   #hp can't go above max hp
    print("  ->", user["name"], "heals to", round(user["hp"]), "/", user["max_hp"])
 
 
#makes the other fighter that's out unable to attack next turn (only if they're still alive). Paralyze, iClicker and Textbook use this
def stun(foe):
    target = active(foe)
    if target["hp"] > 0:                                                    #only stun them if they're still alive
        target["stunned"] = True                                            #the battle checks this to skip their attack
        print("  ->", target["name"], "can't attack next turn!")
 
 
# ---------------------------------------------------------------
# attack and items
# ---------------------------------------------------------------
#this holds what every attack actually does. It gets the name of the move and goes down the list till it finds it. The numbers here are the REAL ones, MOVE_INFO is
#just text so if you want to change a move's damage change it here
def run_move(me, foe, move):
    user = active(me)
    target = active(foe)
 
    if move == "All Balanced":
        deal_damage(me, foe, 40)
    elif move == "Linearization":
        if user["a1_uses"] >= 2:                                            #linearization gets stronger after 2 uses of attack 1
            percent = 0.66
        else:
            percent = 0.33
        deal_damage(me, foe, target["hp"] * percent)
    elif move == "Paralyze":
        deal_damage(me, foe, 40)
        stun(foe)
    elif move == "Lab Time!":
        deal_damage(me, foe, 150)
        raise_defense(user, 2)                               #doubles your defense
    elif move == "Double Lecture Monday":
        deal_damage(me, foe, 75)
        heal(me, 50)
    elif move == "Fun Friday":
        deal_damage(me, foe, 150)
        heal(me, 75)
    elif move == "Soap":
        deal_damage(me, foe, 50)
        user["stunned"] = False                                             #soap removes your stun
        print("  ->", user["name"], "is cleansed of negative effects")
    elif move == "Differentiate":
        deal_damage(me, foe, 120 / (2 ** user["diff_uses"]))                #120 and gets cut in half each time
        user["diff_uses"] = user["diff_uses"] + 1
    elif move == "Integrate":
        deal_damage(me, foe, 60 * (2 ** user["integ_uses"]))                #60 and doubles each time
        user["integ_uses"] = user["integ_uses"] + 1
    elif move == "Note O Clock":
        heads = 0
        for i in range(10):                                                 #10 coin flips
            if coin_flip():
                heads += 1
        print("  ->", heads, "/ 10 coins landed heads")
        deal_damage(me, foe, 20 * heads)
    elif move == "Irrational Infinity":
        roll = random.randint(1, 1000)                                      #random number so we can do the percents
        if roll <= 314:                                                     #31.4%
            deal_damage(me, foe, 314)
        elif roll <= 585:                                                   #27.1%
            deal_damage(me, foe, 271)
        else:                                                               #41.5%
            deal_damage(me, foe, 1.41)
    elif move == "iClicker":
        print("  -> click!")
        stun(foe)
    elif move == "Click Now":
        if foe["last_attacked"]:                                            #normal damage if they attacked, double if they didn't
            deal_damage(me, foe, 110)
        else:
            print("  -> opponent didn't attack last turn: double damage!")
            deal_damage(me, foe, 220)
    elif move == "Arc'teryx":
        deal_damage(me, foe, 30)
        raise_defense(user, 2)
    elif move == "No Patagonia":
        deal_damage(me, foe, 60)
        raise_defense(user, 3)
    elif move == "Cuteness Overload":
        deal_damage(me, foe, 75)
        user["heads_ready"] = True                                          #sets up the first coin of Arm Day to be heads
    elif move == "Arm Day":
        heads = 0
        if user["heads_ready"]:                                             #arm day first coin is guaranteed heads if cuteness overload was used
            heads += 1
            user["heads_ready"] = False
            print("  -> first coin guaranteed heads!")
        else:
            if coin_flip():
                heads += 1
        if coin_flip():
            heads += 1
        deal_damage(me, foe, 100 * heads)
 
 
#this runs when someone picks attack 1 or 2. IDEAs Clinic copies a random attack 2 from another fighter, everything else just goes to run_move. Using attack 1 adds
#to a1_uses (that's what unlocks attack 2) and last_attacked is for Click Now
def use_attack(me, foe, slot):
    user = active(me)
    move = FIGHTERS[user["name"]][slot]
    print(" ", user["name"], "uses", move + "!")
 
    if move == "IDEAs Clinic":
        # copy the Attack 2 of a random OTHER card
        other_moves = []
        for name in FIGHTERS:
            if name != "Mohammed Zimmer":                                   #so it can't copy itself
                other_moves.append(FIGHTERS[name]["a2"])
        copied = random.choice(other_moves)
        print("  -> IDEAs Clinic copies", copied + "!")
        run_move(me, foe, copied)
    else:
        run_move(me, foe, move)
 
    if slot == "a1":
        user["a1_uses"] = user["a1_uses"] + 1                               #this is what unlocks attack 2
    me["last_attacked"] = True                                              #Click Now looks at this
 
 
#same as run_move but for items. Monster Energy and Calculator boost the whole team, Textbook heals the enemy fully but stuns them, Cheat Sheet adds drain (damage
#at the end of every round) and WatCard heals 100
def use_item(me, foe, item):
    print(" ", me["label"], "uses", item + "!")
    if item == "Monster Energy":
        me["atk_mult"] = me["atk_mult"] * 1.5                               #whole team does more damage
        print("  -> attacks deal 1.5x damage this round")
    elif item == "Calculator":
        me["def_mult"] = me["def_mult"] * 1.5                               #whole team takes less damage
        print("  -> your team takes less damage for the rest of the battle")
    elif item == "Textbook":
        target = active(foe)
        target["hp"] = target["max_hp"]                                     #full heal for the enemy
        print("  ->", target["name"], "is fully restored")
        stun(foe)
    elif item == "Cheat Sheet":
        foe["drain"] = foe["drain"] + 30                                    #drain is damage at the end of every round
        print("  -> opponent takes 30 damage at the end of every round")
    elif item == "WatCard":
        heal(me, 100)
 
 
# ---------------------------------------------------------------
# action choosing
# ---------------------------------------------------------------
#just prints both sides' status (fighter out, hp, how many left) and only shows the extra stuff like stunned or drain if it's actually happening. doesn't change anything
def show_status(me, foe):
    print()
    for side in [me, foe]:                                                  #does your side then the enemy side
        fighter = active(side)
        line = "  " + side["label"] + ": " + fighter["name"] + "  "
        line = line + str(round(fighter["hp"], 1)) + "/" + str(fighter["max_hp"]) + " HP"
        line = line + "  (" + str(len(alive_positions(side))) + " fighters left)"
        if fighter["stunned"]:                                              #these only get added if they're actually happening
            line = line + "  STUNNED"
        if fighter["defense"] != 1:
            line = line + "  def x" + str(fighter["defense"])
        if side["atk_mult"] != 1:
            line = line + "  atk x" + str(side["atk_mult"])
        if side["def_mult"] != 1:
            line = line + "  team def x" + str(side["def_mult"])
        if side["drain"] > 0:
            line = line + "  drain " + str(side["drain"]) + "/round"
        print(line)
 
 
#this is the menu on your turn. Attack 1 is always there, attack 2 only after you've used attack 1, then your items and any alive fighters on the bench to switch to.
#it prints them numbered, asks which one and gives back (kind, number) of what you picked
def human_action(me, foe):
    show_status(me, foe)
    user = active(me)
    moves = FIGHTERS[user["name"]]
    options = []   # each option is a tuple: (kind, number, text)
    options.append(("a1", 0, moves["a1"] + ": " + MOVE_INFO[moves["a1"]]))
    if user["a1_uses"] > 0:
        options.append(("a2", 0, moves["a2"] + ": " + MOVE_INFO[moves["a2"]]))
    for i in range(len(me["items"])):
        item = me["items"][i]
        options.append(("item", i, "Use item " + item + ": " + ITEM_INFO[item]))
    for i in bench(me):
        f = me["team"][i]
        options.append(("switch", i, "Switch to " + f["name"] + " (" + str(round(f["hp"])) + " HP)"))
 
    for position, option in enumerate(options):
        print(" ", position + 1, ".", option[2])
    if user["a1_uses"] == 0:
        print("  (Attack 2 unlocks after you use Attack 1 once)")
 
    choice = ask_number(len(options), False)
    kind, number, text = options[choice - 1]
    return (kind, number)
 

 # This decides what action the bot will take during it's turn. The bot has a 20% chance to use an item if it has one,
 # otherwise it has a 60% chance of using Attack 2 if it is unlocked. 
 # If neither of those happens, then the bot will use Attack 1.
def bot_action(me, foe):
 
    user = active(me)
    roll = random.randint(1, 100)
    if len(me["items"]) > 0 and roll <= 20:
        return ("item", random.randint(0, len(me["items"]) - 1))
    if user["a1_uses"] > 0 and random.randint(1, 100) <= 60:
        return ("a2", 0)
    return ("a1", 0)
 

# This chooses the next fighter to send out when the current one is knocked out. 
# If it is the player's team, they choose which living fighter to send out. 
# If it is the bot's team, one is chosen randomly.
def choose_replacement(side):

    choices = alive_positions(side)
    if side["is_human"]:
        print("Choose your next fighter:")
        for n in range(len(choices)):
            f = side["team"][choices[n]]
            print(" ", n + 1, ".", f["name"], "(" + str(round(f["hp"])) + " HP)")
        pick = ask_number(len(choices), False)
        return choices[pick - 1]
    return random.choice(choices)
 
 
# ---------------------------------------------------------------
# battling
# ---------------------------------------------------------------

# This runs one turn for a player or the bot.
# Items are free actions, so the player can use multiple items before choosing to attack or switch fighters.
# If the active fighter is stunned, they cannot do anything during that turn.
def take_turn(me, foe):

    user = active(me)
    print("\n--- " + me["label"] + "'s turn (" + user["name"] + ") ---")
 
    if user["stunned"]:
        print(" ", user["name"], "can't act this turn!")
        user["stunned"] = False
        me["last_attacked"] = False
        return
 
    while True:
        if me["is_human"]:
            kind, number = human_action(me, foe)
        else:
            kind, number = bot_action(me, foe)
        if kind != "item":
            break
        item = me["items"][number]
        del me["items"][number]          # An item can only be used once
        use_item(me, foe, item)
 
    if kind == "a1" or kind == "a2":
        use_attack(me, foe, kind)
    else:
        print(" ", user["name"], "withdraws!")
        user["diff_uses"] = 0      # Cormier's counters reset when she leaves
        user["integ_uses"] = 0
        me["active"] = number
        print(" ", me["label"], "sends out", active(me)["name"] + "!")
        me["last_attacked"] = False
 

# This checks whether the active fighter has been knocked out.
# If they are still alive, nothing happens.
# If they are knocked out, it announces it and sends out another fighter if the team still has someone alive.
def check_ko(side):

    fighter = active(side)
    if fighter["hp"] > 0:
        return
    print("\n***", fighter["name"], "is knocked out! ***")
    if not team_defeated(side):
        side["active"] = choose_replacement(side)
        print(side["label"], "sends out", active(side)["name"] + "!")
 

# This adds up the remaining HP of every fighter on the team and returns the total.
def total_hp(side):

    total = 0
    for f in side["team"]:
        total += f["hp"]
    return total
 

# This runs the battle between the player and the bot. The player takes their turn first, followed by the bot.
# After each turn, it checks for knocked-out fighters and whether either team has been defeated.
# At the end of each round, temporary effects wear off and Cheat Sheet damage is applied.
# The battle ends when a team is defeated or the maximum number of rounds is reached.
# Returns True if the player wins and False if they lose.
def run_battle(player, bot):

    round_number = 1
    while round_number <= MAX_ROUNDS:
        print("\n========== Round", round_number, "==========")
 
        # Player goes, then bot goes
        for pair in [(player, bot), (bot, player)]:
            me = pair[0]
            foe = pair[1]
            take_turn(me, foe)
            check_ko(foe)
            if team_defeated(foe):
                return me["label"] == "You"
 
        # End of round: Monster Energy wears off, Cheat Sheet drains
        player["atk_mult"] = 1.0
        bot["atk_mult"] = 1.0
        for side in [player, bot]:
            if side["drain"] > 0:
                fighter = active(side)
                fighter["hp"] = max(0, fighter["hp"] - side["drain"])
                print("  Cheat Sheet drains", side["drain"], "from", fighter["name"])
                check_ko(side)
                if team_defeated(side):
                    return side["label"] == "Bot"
        round_number += 1
 
    print("Stalemate! The team with the most HP left wins.")
    return total_hp(player) >= total_hp(bot)
 
 
# ---------------------------------------------------------------
# packs, inventory  and menus
# ---------------------------------------------------------------
#makes a list for opening packs, fighters with a more rare chance of being pulled will show up less in the list

    pool = []   #starts as an empty list
    for name in FIGHTERS:   #go through every fighters name
        #FIGHTERS[name][weight] is a number
        #doing the name times that number for example if fighters[name]["weight"] is 5 then the name of that fighter will show up 5 times in the pool
        #this way more common fighters have a higher chance of being opened because their names appear more often in the list of fighters able to be obtained
        pool = pool + [name] * FIGHTERS[name]["weight"]     
    return pool
# example for this would be like alex having a weight of 3 and then henry having a weight of 1
#the list created would be something like ["alex", "alex", "alex", "henry"] meaning alex is more common in the pool and henry is more rare
 

#opens a pack of cards, choosing 2 fighters and 1 item
def open_pack():

    pool = make_pool()  #gets the list of fighters with each ones chance being taken into account from the pool
    #random.choice(pool) picks a random item out of the pool, with the fighters coming from the weighted pools meaning rarer fighters are less likely pulled
    #the item comes from  with each item having an equal chance of being pulled
    #the 3 results are then returned being the 2 fighters and item
    return [random.choice(pool), random.choice(pool), random.choice(ITEM_NAMES)]
 

#turns the card name into its printable text form showing the stats
def describe(name):

    if name in FIGHTERS: #checks if the card is a fighter
        f = FIGHTERS[name] # f is a shorcut for seeing the fighters info
        return (name + " [" + str(f["hp"]) + " HP]\n" # line 1, being the name of the fighter and the number of hitpoints it has, \n to start a new line
                + "      1) " + f["a1"] + ": " + MOVE_INFO[f["a1"]] + "\n" #2nd line of the card, having attack 1 and what it does
                + "      2) " + f["a2"] + ": " + MOVE_INFO[f["a2"]])    # 3rd line of the card, having attack 2 and what it does
    #if it gets to this point in the function it means that the card is not a fighter, meaning it must be an item
    #showing the item and the description of the item 
    return name + " [Item]: " + ITEM_INFO[name]
 

# spending money to buy packs, opening a pack and adding the opened cards to the players inventory
def buy_pack(player):

    if player["money"] < PACK_COST: #checking if the player can afford the pack by comparing the amount of money they have to the amount the pack costs
        print("Not enough money (a pack costs $" + str(PACK_COST) + ").")
        return
    player["money"] -= PACK_COST #takes the cost of the pack out of the players money using the +=augmented assignemnt operator
    print("\nYou opened a pack:")   #tell user that they opened a pack
    for name in open_pack():    # opening a pack and going through each of the 3 cards in the pack
#player["inv"].get(name,0) means that it checks how many of the card the player has, if they have none then use zero and if not add 1 more to that number as they just got another one
        player["inv"][name] = player["inv"].get(name, 0) + 1 
        print("  *", describe(name)) # shows the card that they just opened
 

#shows the players inventory, being their money and every card the player owns
def show_inventory(player):

    print("\nMoney: $" + str(player["money"])) # shows the amount of money that the player has
    if len(player["inv"]) == 0: #this checks if the inventory is empty, if it is then it tells to buy a pack
        print("No cards yet. Buy a pack!")
        return
    print("\nFIGHTERS")
    for name in sorted(player["inv"]):  #sorted() organizes the inventory by putting all of the cards alphabetically
        if name in FIGHTERS:    #showing the cards that are fighters
            print("  x" + str(player["inv"][name]), describe(name)) # x + count shows the amount of a card that the player has for example if they have 2 then its printing x2
    print("\nITEMS")
    for name in sorted(player["inv"]):  #looping through the sorted list thats in alphabetical
        if name in ITEM_INFO:   #this only shows the cards that are items not fighters
            print("  x" + str(player["inv"][name]), describe(name))
 

#makes a menu so that the player can choose the cards 
# inv is the players invetory, allowed is which cars the picked, how many is the most cards they can pick, label is a word for menu title and optional is a boolean, the player can leave early by choosing 0
def pick_cards(inv, allowed, how_many, label, optional):
#making a copy of the inventory with only the allowed cards, a copy is used here because then it doenst change the player actual inventory
    pool = {}
    for name in inv:    # going through eveyr card they own
        if name in allowed: # only keep if its an allowed type
            pool[name] = inv[name]  #copy the name of the card and the amount they have
    chosen = []
    while len(chosen) < how_many:   #while loop to make sure they keep picking cards until they choose enough
        #make a list of cards that still have copies that can be picked
        available = []
        for name in sorted(pool):   #in alphabetical order
            if pool[name] > 0:  #only if theres at least 1 copy left available to pick
                available.append(name)
        if len(available) == 0: #if theres nothing left to pick then break the loop
            break
#printing which pick the user is on, like "pick fighter 1 of 3"
        print("\nPick", label, "(" + str(len(chosen) + 1) + "/" + str(how_many) + "):")
#printing the numbered menu
        for i in range(len(available)):
            #i + 1 so the menu starts at 1 instead of 0
            print(" ", i + 1, ".", available[i], "x" + str(pool[available[i]]))
        if optional:
            print("  0 . Done") # checking if picking is optional
    #asking the player for a number, ask_number makes sure that its a valid number
        number = ask_number(len(available), optional)
        if number == 0: #they chose done and to stop picking, break the loop
            break
        name = available[number - 1] #has to be number -1 because the list starts at 0
        chosen.append(name) #adding the card that they picked
        pool[name] -= 1 #one less copy of the card so they cant pick more of the card than they own
    return chosen # returning the list of cards that the user chose
 
# count how many battling cards the player has in total
def start_battle(player):
    count = 0
    for name in player["inv"]:
        if name in FIGHTERS:
#adds the quanitity of that fighting card that the player owns if they own that card and its a fighter
            count += player["inv"][name]
#if the player doesnt have enough cards then the battle cannot happen, so print a message to cancel battle
    if count < TEAM_SIZE:
        print("You need at least", TEAM_SIZE, "fighter cards to battle.")
        return
#allowing the player to choose their characters from inventory
#the last argument is for if its optional or can be skipped so choosing items is skippable but not choosing fighting cards
    team = pick_cards(player["inv"], FIGHTERS, TEAM_SIZE, "a fighter", False)
    items = pick_cards(player["inv"], ITEM_INFO, ITEMS_PER_TEAM, "an item", True)
 
    # the bot gets a random team
    #creating the pool of cards for the bot to draw cards from
    pool = make_pool()
    #choosing a random team for the bot with duplicates allwed
    #start with an empty list and then loop through the number of figthers in the team/team size, appending a random fighter for each position in the range of team size
    bot_team = []
    for i in range(TEAM_SIZE):
        bot_team.append(random.choice(pool))
    bot_items = []
    #same logic for picking random items for the bots loadout
    for i in range(ITEMS_PER_TEAM):
        bot_items.append(random.choice(ITEM_NAMES))
 #creating the sides of the battle for the player and the bot
 # the last boolean argument is choosing if it is controlled by the human or the bot
    me = make_side("You", team, items, True)
    foe = make_side("Bot", bot_team, bot_items, False)
    #showing the player what cards theyre up against by looping through the other teams list
    print("\nBot's team:")
    for name in bot_team:
        print("  -", name)
 #run_battle returns true if the player wins, it gives them the money reward
    if run_battle(me, foe):
        print("\nYOU WIN! +$" + str(WIN_REWARD))
        player["money"] += WIN_REWARD
    else:
    #opposite case if run_battle is false the player has lost and they will be punished
        print("\nYou lost. Consolation: +$" + str(LOSS_REWARD))
        player["money"] += LOSS_REWARD
 
 
# ---------------------------------------------------------------
# MAIN PROGRAM
# ---------------------------------------------------------------
def main():
#setting up a new player with starting oney and an empty inventory
    player = {"money": START_MONEY, "inv": {}}
#main menu loop, keeps running until player chooses to quit
    running = True
    while running:
        print("\n===== PROF PACKS =====  ($" + str(player["money"]) + ")")
        print("1. Buy a pack   2. Inventory   3. Battle   4. Quit")
# get a menu choice from 1 to 5
        choice = ask_number(4, False)
# defining each menu choice and running the correct action based off the choice
        if choice == 1:
            buy_pack(player)
        elif choice == 2:
            show_inventory(player)
        elif choice == 3:
            start_battle(player)
        else:
    # exiting the loop/quitting
            running = False
    
    print("Thanks for playing!")
 
#starting the game
main()