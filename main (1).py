import asyncio
import random

import flet as ft

WORDS = {
    "Food": "Pizza,Burger,Sushi,Pasta,Falafel,Shawarma,Ice Cream,Chocolate,Salad,Soup,Pancake,Donut,Cheese,Rice,Bread,Steak,Taco,Hummus,Cake,Popcorn,Watermelon,Banana,Honey,Yogurt,Sandwich",
    "Places": "Airport,Hospital,School,Beach,Library,Museum,Bank,Cinema,Restaurant,Park,Zoo,Hotel,Supermarket,Stadium,Desert,Mountain,Farm,Castle,Pharmacy,Gym,Aquarium,University,Bakery,Island,Subway",
    "Movies": "Titanic,Avatar,Inception,Frozen,Shrek,Joker,Gladiator,The Matrix,Jaws,Up,Coco,Toy Story,The Lion King,Harry Potter,Star Wars,Jurassic Park,Spider-Man,Batman,Aladdin,Interstellar,Home Alone,Finding Nemo,Rocky,Cars,Dune",
    "Video Games": "Minecraft,Fortnite,Tetris,Pac-Man,Super Mario,FIFA,PUBG,Roblox,Among Us,GTA V,Call of Duty,Zelda,Pokemon,Sonic,Candy Crush,Angry Birds,Clash of Clans,Valorant,Overwatch,The Sims,Mortal Kombat,Street Fighter,Subway Surfers,Elden Ring,Rocket League",
}
WORDS = {k: v.split(",") for k, v in WORDS.items()}


def normalize(text):
    return "".join(c for c in (text or "").casefold() if c.isalnum())


def main(page: ft.Page):
    page.title = "The Undercover Agent"
    page.theme_mode = ft.ThemeMode.DARK
    page.bgcolor = "#0B1020"
    page.scroll = ft.ScrollMode.AUTO
    s = {"count": 3, "names": [""] * 10, "spies": 1, "time": 120, "cat": "Random",
         "token": 0, "giver": 0}

    def text(value, size=16, color="#FFFFFF", bold=False):
        return ft.Text(value, size=size, color=color, text_align=ft.TextAlign.CENTER,
                       weight=ft.FontWeight.BOLD if bold else ft.FontWeight.NORMAL)

    def button(label, action):
        return ft.FilledButton(content=label, width=300, height=50,
                               on_click=lambda e: action())

    def show(title, *controls):
        s["token"] += 1  # stops any running timer
        panel = ft.Container(
            content=ft.Column(
                [text(title, 24, "#7DD3FC", True), *controls],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=14,
            ),
            padding=20,
            bgcolor="#141C33",
            border=ft.Border.all(1, "#263451"),
            border_radius=16,
        )
        page.controls.clear()
        page.add(ft.SafeArea(content=panel))
        page.update()

    def setup():
        fields = [ft.TextField(label=f"Player {i + 1}", value=s["names"][i])
                  for i in range(s["count"])]
        category = ft.Dropdown(
            label="Word pack", value=s["cat"], width=300,
            options=[ft.DropdownOption(key=c, text=c) for c in ["Random", *WORDS]])
        max_spies = 2 if s["count"] >= 5 else 1
        spies = ft.Dropdown(
            label="Imposters", value=str(min(s["spies"], max_spies)), width=300,
            options=[ft.DropdownOption(key=str(n), text=str(n))
                     for n in range(1, max_spies + 1)])
        duration = ft.Dropdown(
            label="Round timer", value=str(s["time"]), width=300,
            options=[ft.DropdownOption(key=str(m * 60), text=f"{m} min")
                     for m in (1, 2, 3, 5)])
        error = text("", color="#F87171")

        def save():
            for i, f in enumerate(fields):
                s["names"][i] = (f.value or "").strip()
            s["cat"] = category.value or "Random"
            s["spies"] = int(spies.value or 1)
            s["time"] = int(duration.value or 120)

        def change(delta):
            save()
            s["count"] = max(2, min(10, s["count"] + delta))
            setup()

        def start():
            save()
            names = [s["names"][i] or f"Player {i + 1}" for i in range(s["count"])]
            if len({n.casefold() for n in names}) != len(names):
                error.value = "Names must be different"
                page.update()
                return
            new_round(names)

        extra = [spies] if s["count"] >= 3 else []
        show("The Undercover Agent",
             text(f"Players: {s['count']}", 18),
             ft.Row([ft.OutlinedButton(content="-", on_click=lambda e: change(-1)),
                     ft.OutlinedButton(content="+", on_click=lambda e: change(1))],
                    alignment=ft.MainAxisAlignment.CENTER),
             *fields, category, *extra, duration, error,
             button("Start Game", start))

    def new_round(names):
        cat = random.choice(list(WORDS)) if s["cat"] == "Random" else s["cat"]
        word = random.choice(WORDS[cat])
        if len(names) == 2:
            quick(names, cat, word)
            return
        k = s["spies"] if len(names) >= 5 else 1
        game = {"names": names, "cat": cat, "word": word,
                "spies": set(random.sample(range(len(names)), k))}
        reveal(game, 0)

    def reveal(g, i):
        if i == len(g["names"]):
            first = random.choice(g["names"])
            timer_screen("Discussion", f"{first} starts. Category: {g['cat']}",
                         s["time"],
                         [button("End Round & Vote", lambda: vote(g, 0, []))],
                         lambda: vote(g, 0, []))
            return

        def open_card():
            spy = i in g["spies"]
            show(g["names"][i],
                 text("You are the Imposter!" if spy else g["word"], 28,
                      "#F87171" if spy else "#4ADE80", True),
                 text(f"Category: {g['cat']}"),
                 button("Hide & Pass to Next Player", lambda: reveal(g, i + 1)))

        show(f"{g['names'][i]}'s Turn", text("Pass the phone, then tap", 18),
             button("Tap to Reveal", open_card))

    def timer_screen(title, info, seconds, buttons, on_end):
        clock = text("", 48, "#FBBF24", True)
        left = {"s": seconds, "paused": False}

        def draw():
            clock.value = f"{left['s'] // 60:02d}:{left['s'] % 60:02d}"

        def toggle(e):
            left["paused"] = not left["paused"]
            pause.content = "Resume" if left["paused"] else "Pause"
            page.update()

        pause = ft.OutlinedButton(content="Pause", width=300, on_click=toggle)
        draw()
        show(title, text(info), clock, pause, *buttons)
        token = s["token"]

        async def tick():
            while left["s"] > 0:
                await asyncio.sleep(1)
                if token != s["token"]:
                    return
                if not left["paused"]:
                    left["s"] -= 1
                    draw()
                    page.update()
            on_end()

        page.run_task(tick)

    def vote(g, voter, votes):
        names = g["names"]
        if voter == len(names):
            submit_votes(g, votes)
            return
        k = len(g["spies"])
        boxes = [(i, ft.Checkbox(label=n)) for i, n in enumerate(names) if i != voter]
        error = text("", color="#F87171")

        def confirm():
            chosen = [i for i, b in boxes if b.value]
            if len(chosen) != k:
                error.value = f"Choose exactly {k}"
                page.update()
                return
            vote(g, voter + 1, votes + chosen)

        def ballot():
            show(f"{names[voter]}, vote", text(f"Choose {k} suspect(s)"),
                 *[b for _, b in boxes], error, button("Confirm", confirm))

        show("Secret vote", text(f"Pass the phone to {names[voter]}", 20),
             button("Vote", ballot))

    def submit_votes(g, votes):
        counts = [votes.count(i) for i in range(len(g["names"]))]
        k = len(g["spies"])
        cutoff = sorted(counts, reverse=True)[k]
        accused = {i for i, c in enumerate(counts) if c > cutoff}  # tie = not caught
        if not g["spies"] <= accused:
            result(g, "Imposter wins!", "The imposter was not caught.")
            return
        guess = ft.TextField(label="Secret word")

        def check():
            if normalize(guess.value) == normalize(g["word"]):
                result(g, "Imposter wins!", "Caught, but guessed the word.")
            else:
                result(g, "Players win!", "Caught and guessed wrong.")

        spies = " & ".join(g["names"][i] for i in sorted(g["spies"]))
        show("Caught! Last chance", text(f"{spies}: guess the word ({g['cat']})"),
             guess, button("Submit guess", check))

    def result(g, title, reason):
        spies = ", ".join(g["names"][i] for i in sorted(g["spies"]))
        show(title, text(reason), text(f"Imposter(s): {spies}", 18),
             text(f"Word: {g['word']}", 22, "#4ADE80", True),
             button("New round", lambda: new_round(g["names"])),
             button("Settings", setup))

    def quick(names, cat, word):
        giver = names[s["giver"]]
        guesser = names[1 - s["giver"]]

        def end(won):
            s["giver"] = 1 - s["giver"]
            show("You win!" if won else "Time is up!" , text(f"Word: {word}", 24),
                 button("New round", lambda: new_round(names)),
                 button("Settings", setup))

        def play():
            timer_screen("Guess it!", f"{giver} gives clues, {guesser} guesses ({cat})",
                         s["time"], [button("Correct!", lambda: end(True))],
                         lambda: end(False))

        def secret():
            show(giver, text(word, 30, "#4ADE80", True),
                 text("Give clues without saying the word"),
                 button("Hide and start", play))

        show("Quick Challenge", text(f"Only {giver} looks. {guesser}, look away."),
             button("Show word", secret))

    setup()


ft.run(main)
