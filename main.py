import asyncio
import random
import flet as ft

APP_NAME = "The Undercover Agent"

WORD_PACKS = {
    "Food": [
        "Pizza", "Sushi", "Tacos", "Pancakes", "Lasagna", "Hamburger", "Dumplings",
        "Ice Cream", "Spaghetti", "Popcorn", "Croissant", "Falafel", "Cheesecake",
        "Burrito", "Waffles", "Ramen", "Sandwich", "Chocolate", "Salad", "Donuts",
        "Curry", "Hot Dog", "Fried Chicken", "Muffin", "Nachos"
    ],
    "Places": [
        "Airport", "Beach", "Library", "Museum", "Hospital", "Amusement Park",
        "Train Station", "Aquarium", "Desert", "Castle", "Shopping Mall", "Zoo",
        "Mountain", "Restaurant", "School", "Cinema", "Camping Site", "Stadium",
        "Hotel", "Space Station", "Waterfall", "Farm", "Theater", "Island", "Palace"
    ],
    "Movies": [
        "The Lion King", "Toy Story", "Finding Nemo", "Frozen", "Shrek", "Avatar",
        "The Incredibles", "Jaws", "Coco", "Up", "Moana", "Aladdin", "Jurassic Park",
        "Home Alone", "The Matrix", "Inside Out", "Spider-Man", "The Avengers",
        "Harry Potter", "Despicable Me", "Cars", "Ratatouille", "E.T.", "Titanic", "Mulan"
    ],
    "Video Games": [
        "Minecraft", "Roblox", "Fortnite", "Super Mario", "Among Us", "The Sims",
        "Minecraft Dungeons", "Sonic the Hedgehog", "Tetris", "Pac-Man", "Pokémon",
        "Rocket League", "Animal Crossing", "FIFA", "Street Fighter", "Zelda",
        "Stardew Valley", "Overcooked", "Fall Guys", "Call of Duty", "Mario Kart",
        "Apex Legends", "Terraria", "Subway Surfers", "Clash Royale"
    ],
}

BG = "#0B1020"
PANEL = "#151D32"
PANEL_2 = "#1D2942"
ACCENT = "#8B7CFF"
CYAN = "#5DE1D0"
TEXT = "#F5F7FF"
MUTED = "#AAB4CC"
DANGER = "#FF6B81"
SUCCESS = "#57D6A3"


def main(page: ft.Page):
    page.title = APP_NAME
    page.theme_mode = ft.ThemeMode.DARK
    page.bgcolor = BG
    page.padding = 18
    page.spacing = 12
    page.horizontal_alignment = ft.CrossAxisAlignment.STRETCH
    page.scroll = ft.ScrollMode.AUTO

    state = {
        "players": 5,
        "imposters": 1,
        "duration": 60,
        "category": "Random",
        "names": [],
        "secret": "",
        "imposter_ids": [],
        "screen": "home",
        "reveal_index": 0,
        "revealed": False,
        "seconds": 60,
        "paused": False,
        "timer_task": None,
        "votes": set(),
        "guess": "",
        "winner": "",
        "quick_stage": "clue",
    }

    player_count = ft.Dropdown(
        label="Number of players",
        value="5",
        options=[ft.dropdown.Option(str(i)) for i in range(2, 11)],
        border_color="#394766",
        focused_border_color=ACCENT,
        text_size=16,
    )
    imposter_count = ft.Dropdown(
        label="Imposters",
        value="1",
        options=[ft.dropdown.Option("1"), ft.dropdown.Option("2")],
        border_color="#394766",
        focused_border_color=ACCENT,
        text_size=16,
    )
    duration = ft.Dropdown(
        label="Round timer",
        value="60",
        options=[
            ft.dropdown.Option("30", "30 seconds"),
            ft.dropdown.Option("45", "45 seconds"),
            ft.dropdown.Option("60", "60 seconds"),
            ft.dropdown.Option("90", "90 seconds"),
            ft.dropdown.Option("120", "2 minutes"),
            ft.dropdown.Option("180", "3 minutes"),
        ],
        border_color="#394766",
        focused_border_color=ACCENT,
        text_size=16,
    )
    category = ft.Dropdown(
        label="Word pack",
        value="Random",
        options=[ft.dropdown.Option(x) for x in ["Random", "Food", "Places", "Movies", "Video Games"]],
        border_color="#394766",
        focused_border_color=ACCENT,
        text_size=16,
    )
    player_name_fields = []
    timer_text = None
    pause_button = None
    guess_field = None
    quick_guess_field = None

    def txt(value, size=16, color=TEXT, weight=None, align=None):
        return ft.Text(value, size=size, color=color, weight=weight, text_align=align)

    def button(label, handler, color=ACCENT, expand=True, icon=None):
        return ft.ElevatedButton(
            label,
            on_click=handler,
            bgcolor=color,
            color=TEXT,
            icon=icon,
            height=52,
            style=ft.ButtonStyle(
                shape=ft.RoundedRectangleBorder(radius=15),
                padding=ft.padding.symmetric(horizontal=18, vertical=12),
            ),
            expand=expand,
        )

    def panel(content, padding=18):
        return ft.Container(
            content=content,
            bgcolor=PANEL,
            border_radius=20,
            padding=padding,
                        border=ft.Border.all(1, "#263451"),

    def heading(title, subtitle=None):
        items = [txt(title, 27, TEXT, ft.FontWeight.BOLD)]
        if subtitle:
            items.append(txt(subtitle, 13, MUTED))
        return ft.Column(items, spacing=5)

    def set_screen(name):
        state["screen"] = name
        render()

    def selected_players():
        try:
            return max(2, min(10, int(player_count.value or "5")))
        except ValueError:
            return 5

    def update_imposter_options(e=None):
        count = selected_players()
        if count == 2:
            imposter_count.value = "0"
            imposter_count.disabled = True
        else:
            imposter_count.disabled = False
            imposter_count.options = [ft.dropdown.Option("1"), ft.dropdown.Option("2")]
            if int(imposter_count.value or "1") not in (1, 2):
                imposter_count.value = "1"
            if int(imposter_count.value or "1") == 2 and count < 5:
                imposter_count.value = "1"
        page.update()

    def make_player_names():
        count = selected_players()
        names = []
        for i in range(count):
            field = player_name_fields[i] if i < len(player_name_fields) else None
            name = (field.value.strip() if field else "") or f"Player {i + 1}"
            names.append(name)
        return names

    def start_new_round(e=None):
        count = selected_players()
        state["players"] = count
        state["duration"] = int(duration.value or "60")
        state["category"] = category.value or "Random"
        state["names"] = make_player_names()
        if count == 2:
            state["imposters"] = 0
            state["quick_stage"] = "clue"
            state["secret"] = random.choice(sum(WORD_PACKS.values(), []))
            state["imposter_ids"] = []
            state["seconds"] = state["duration"]
            state["paused"] = False
            set_screen("quick_reveal")
            return

        imp_count = int(imposter_count.value or "1")
        if imp_count == 2 and count < 5:
            imp_count = 1
        state["imposters"] = imp_count
        pack = state["category"]
        words = sum(WORD_PACKS.values(), []) if pack == "Random" else WORD_PACKS[pack]
        state["secret"] = random.choice(words)
        state["imposter_ids"] = random.sample(range(count), imp_count)
        state["reveal_index"] = 0
        state["revealed"] = False
        state["seconds"] = state["duration"]
        state["paused"] = False
        state["votes"] = set()
        state["winner"] = ""
        set_screen("pass")

    def hide_and_next(e=None):
        state["revealed"] = False
        state["reveal_index"] += 1
        if state["reveal_index"] >= state["players"]:
            state["seconds"] = state["duration"]
            state["paused"] = False
            set_screen("round")
        else:
            render()

    async def countdown():
        while state["screen"] == "round" and state["seconds"] > 0:
            await asyncio.sleep(1)
            if state["screen"] != "round":
                return
            if not state["paused"]:
                state["seconds"] -= 1
                update_round_timer()
        if state["screen"] == "round" and state["seconds"] <= 0:
            state["paused"] = True
            render()

    def start_timer():
        if state["timer_task"] is None or state["timer_task"].done():
            state["timer_task"] = page.run_task(countdown)

    def update_round_timer():
        if state["screen"] != "round":
            return
        timer_text.value = format_time(state["seconds"])
        timer_text.color = DANGER if state["seconds"] <= 10 else CYAN
        page.update()

    def format_time(seconds):
        return f"{seconds // 60:02d}:{seconds % 60:02d}"

    def toggle_pause(e=None):
        state["paused"] = not state["paused"]
        pause_button.text = "Resume" if state["paused"] else "Pause"
        pause_button.icon = ft.Icons.PLAY_ARROW if state["paused"] else ft.Icons.PAUSE
        page.update()

    def go_vote(e=None):
        state["paused"] = True
        state["votes"] = set()
        set_screen("vote")

    def submit_votes(e=None):
        caught = set(state["imposter_ids"]).issubset(state["votes"])
        if caught:
            state["winner"] = "imposter"
            set_screen("last_chance")
        else:
            state["winner"] = "players"
            set_screen("result")

    def submit_guess(e=None):
        guess = (guess_field.value or "").strip().casefold()
        if guess == state["secret"].casefold():
            state["winner"] = "imposter"
        else:
            state["winner"] = "players"
        set_screen("result")

    def quick_seen(e=None):
        state["quick_stage"] = "guess"
        state["seconds"] = state["duration"]
        state["paused"] = False
        set_screen("quick_guess")
        start_timer()

    def quick_submit(e=None):
        if (quick_guess_field.value or "").strip().casefold() == state["secret"].casefold():
            state["winner"] = "players"
        else:
            state["winner"] = "clue_giver"
        state["paused"] = True
        set_screen("quick_result")

    def new_round(e=None):
        start_new_round()

    def home(e=None):
        state["paused"] = True
        set_screen("home")

    def render_home():
        nonlocal player_name_fields
        count = selected_players()
        while len(player_name_fields) < 10:
            idx = len(player_name_fields)
            player_name_fields.append(
                ft.TextField(
                    label=f"Player {idx + 1} name (optional)",
                    hint_text=f"Player {idx + 1}",
                    border_color="#394766",
                    focused_border_color=ACCENT,
                    text_size=15,
                    height=58,
                    visible=idx < count,
                )
            )
        for idx, field in enumerate(player_name_fields):
            field.visible = idx < count
        update_imposter_options()
        names_panel = panel(ft.Column([
            txt("PLAYER NAMES", 12, CYAN, ft.FontWeight.BOLD),
            *player_name_fields[:count],
        ], spacing=8))
        imposter_note = "Two imposters are available with 5–10 players." if count >= 5 else "With 3–4 players, one imposter is recommended."
        if count == 2:
            mode_note = "Quick Guessing Challenge: one clue giver, one guesser."
        else:
            mode_note = f"Undercover Agent: {imposter_count.value} hidden imposter(s)."
        page.add(
            ft.Column([
                ft.Container(height=12),
                ft.Row([
                    ft.Container(
                        content=ft.Icon(ft.Icons.VISIBILITY_OFF, color=CYAN, size=30),
                        bgcolor=PANEL_2, padding=13, border_radius=16
                    ),
                    ft.Column([
                        txt("THE UNDERCOVER", 24, TEXT, ft.FontWeight.BOLD),
                        txt("AGENT", 24, ACCENT, ft.FontWeight.BOLD),
                    ], spacing=0),
                ], alignment=ft.MainAxisAlignment.CENTER),
                txt("A pass-and-play party game of secrets, clues & suspicion.", 13, MUTED, align=ft.TextAlign.CENTER),
                panel(ft.Column([
                    txt("GAME SETUP", 13, CYAN, ft.FontWeight.BOLD),
                    player_count,
                    imposter_count,
                    txt(imposter_note, 11, MUTED),
                    duration,
                    category,
                    txt(mode_note, 12, ACCENT, ft.FontWeight.W_600),
                ], spacing=12)),
                names_panel,
                button("START GAME", start_new_round, CYAN, icon=ft.Icons.PLAY_ARROW),
                txt("No account. No server. No internet required.", 11, MUTED, align=ft.TextAlign.CENTER),
            ], spacing=14)
        )

    def render_pass():
        idx = state["reveal_index"]
        name = state["names"][idx]
        is_imposter = idx in state["imposter_ids"]
        if not state["revealed"]:
            content = ft.Column([
                txt(f"PLAYER {idx + 1} OF {state['players']}", 12, CYAN, ft.FontWeight.BOLD),
                ft.Icon(ft.Icons.LOCK, size=54, color=ACCENT),
                txt(f"{name}'s Turn", 25, TEXT, ft.FontWeight.BOLD, ft.TextAlign.CENTER),
                txt("Tap below to privately reveal your card.", 14, MUTED, align=ft.TextAlign.CENTER),
                button("TAP TO REVEAL", lambda e: reveal_card(), ACCENT, icon=ft.Icons.VISIBILITY),
            ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=18)
        else:
            role = "YOU ARE THE IMPOSTER!" if is_imposter else state["secret"]
            role_color = DANGER if is_imposter else CYAN
            content = ft.Column([
                txt(f"{name.upper()} — YOUR SECRET CARD", 12, MUTED, ft.FontWeight.BOLD),
                ft.Icon(ft.Icons.THEATER_COMEDY, size=48, color=role_color),
                txt(role, 27, role_color, ft.FontWeight.BOLD, ft.TextAlign.CENTER),
                txt("Keep your role secret. Do not let anyone else see this screen.", 13, MUTED, align=ft.TextAlign.CENTER),
                button("HIDE & PASS TO NEXT PLAYER", hide_and_next, CYAN, icon=ft.Icons.SWAP_HORIZ),
            ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=18)
        page.add(
            heading("Pass & Play", "Only the current player should look at the screen."),
            panel(content),
            button("BACK TO HOME", home, PANEL_2),
        )

    def reveal_card():
        state["revealed"] = True
        render()

    def render_round():
        nonlocal timer_text, pause_button
        timer_text = ft.Text(format_time(state["seconds"]), size=54, weight=ft.FontWeight.BOLD, color=CYAN)
        pause_button = ft.ElevatedButton(
            "Pause" if not state["paused"] else "Resume",
            icon=ft.Icons.PAUSE if not state["paused"] else ft.Icons.PLAY_ARROW,
            on_click=toggle_pause,
            bgcolor=PANEL_2,
            color=TEXT,
            height=50,
            expand=True,
        )
        page.add(
            heading("The Round", "Discuss, give clues and figure out who is undercover."),
            panel(ft.Column([
                txt("TIME REMAINING", 12, MUTED, ft.FontWeight.BOLD),
                timer_text,
                txt("The imposter does not know the secret word.", 13, MUTED, align=ft.TextAlign.CENTER),
                pause_button,
            ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=14)),
            button("END ROUND & VOTE", go_vote, CYAN, icon=ft.Icons.HOW_TO_VOTE),
            button("BACK TO HOME", home, PANEL_2),
        )
        start_timer()

    def render_vote():
        checks = []
        for idx, name in enumerate(state["names"]):
            cb = ft.Checkbox(
                label=name,
                value=idx in state["votes"],
                active_color=ACCENT,
                on_change=lambda e, i=idx: toggle_vote(i, e.control.value),
            )
            checks.append(cb)
        page.add(
            heading("Cast Your Vote", "Select every player your group has voted to accuse."),
            panel(ft.Column([
                txt("WHO IS THE IMPOSTER?", 13, CYAN, ft.FontWeight.BOLD),
                *checks,
                txt("For two imposters, select both to catch them.", 12, MUTED),
            ], spacing=8)),
            button("REVEAL THE TRUTH", submit_votes, CYAN, icon=ft.Icons.FACT_CHECK),
            button("BACK TO ROUND", lambda e: resume_round_screen(), PANEL_2),
        )

    def toggle_vote(index, checked):
        if checked:
            state["votes"].add(index)
        else:
            state["votes"].discard(index)

    def resume_round_screen():
        state["paused"] = False
        set_screen("round")

    def render_last_chance():
        nonlocal guess_field
        guess_field = ft.TextField(
            label="Enter your guess",
            hint_text="What was the secret word?",
            border_color="#394766",
            focused_border_color=ACCENT,
            text_size=17,
        )
        page.add(
            heading("Last Chance!", "The group caught the imposter. Can they steal the win?"),
            panel(ft.Column([
                ft.Icon(ft.Icons.KEY, size=48, color=DANGER),
                txt("IMPOSTER'S FINAL GUESS", 13, DANGER, ft.FontWeight.BOLD),
                txt("Type the secret word. One correct guess wins the game for the imposter.", 14, MUTED, align=ft.TextAlign.CENTER),
                guess_field,
            ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=15)),
            button("SUBMIT FINAL GUESS", submit_guess, DANGER),
        )

    def render_result():
        imposter_names = ", ".join(state["names"][i] for i in state["imposter_ids"])
        won = state["winner"] == "imposter"
        page.add(
            heading("The Reveal", "The secret is out."),
            panel(ft.Column([
                ft.Icon(ft.Icons.MILITARY_TECH if won else ft.Icons.GROUP, size=58, color=SUCCESS if won else CYAN),
                txt("IMPOSTER WINS!" if won else "PLAYERS WIN!", 27, SUCCESS if won else CYAN, ft.FontWeight.BOLD, ft.TextAlign.CENTER),
                txt(f"Secret word: {state['secret']}", 18, TEXT, ft.FontWeight.BOLD, ft.TextAlign.CENTER),
                txt(f"Imposter(s): {imposter_names}", 14, MUTED, align=ft.TextAlign.CENTER),
                txt("The imposter guessed the word!" if won else "The imposter was caught or failed the final guess.", 13, MUTED, align=ft.TextAlign.CENTER),
            ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=13)),
            button("NEW ROUND", new_round, CYAN, icon=ft.Icons.REFRESH),
            button("HOME / CHANGE SETTINGS", home, PANEL_2),
        )

    def render_quick_reveal():
        page.add(
            heading("Quick Guessing Challenge", "Two players • one secret word"),
            panel(ft.Column([
                txt(f"{state['names'][0]} — CLUE GIVER", 13, CYAN, ft.FontWeight.BOLD),
                ft.Icon(ft.Icons.PSYCHOLOGY, size=50, color=ACCENT),
                txt(state["secret"], 30, CYAN, ft.FontWeight.BOLD, ft.TextAlign.CENTER),
                txt("Give clues without saying the word or spelling it. Then hide the screen and pass the device.", 13, MUTED, align=ft.TextAlign.CENTER),
            ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=14)),
            button("I'VE SEEN THE WORD — PASS TO GUESSER", quick_seen, CYAN),
            button("BACK TO HOME", home, PANEL_2),
        )

    def render_quick_guess():
        nonlocal quick_guess_field, timer_text, pause_button
        quick_guess_field = ft.TextField(
            label=f"{state['names'][1]}, enter your guess",
            border_color="#394766",
            focused_border_color=ACCENT,
            text_size=17,
        )
        timer_text = ft.Text(format_time(state["seconds"]), size=48, weight=ft.FontWeight.BOLD, color=CYAN)
        pause_button = ft.ElevatedButton(
            "Pause" if not state["paused"] else "Resume",
            on_click=toggle_quick_pause,
            bgcolor=PANEL_2,
            color=TEXT,
            height=48,
            expand=True,
        )
        page.add(
            heading("Your Turn to Guess", "Listen to the clues and beat the clock."),
            panel(ft.Column([
                txt("TIME LEFT", 12, MUTED, ft.FontWeight.BOLD),
                timer_text,
                pause_button,
                quick_guess_field,
            ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=12)),
            button("SUBMIT GUESS", quick_submit, CYAN),
            button("BACK TO HOME", home, PANEL_2),
        )
        start_quick_timer()

    async def quick_countdown():
        while state["screen"] == "quick_guess" and state["seconds"] > 0:
            await asyncio.sleep(1)
            if state["screen"] != "quick_guess":
                return
            if not state["paused"]:
                state["seconds"] -= 1
                timer_text.value = format_time(state["seconds"])
                timer_text.color = DANGER if state["seconds"] <= 10 else CYAN
                page.update()
        if state["screen"] == "quick_guess" and state["seconds"] <= 0:
            state["winner"] = "clue_giver"
            set_screen("quick_result")

    def start_quick_timer():
        if state.get("quick_timer_task") is None or state["quick_timer_task"].done():
            state["quick_timer_task"] = page.run_task(quick_countdown)

    def toggle_quick_pause(e=None):
        state["paused"] = not state["paused"]
        pause_button.text = "Resume" if state["paused"] else "Pause"
        page.update()

    def render_quick_result():
        clue_won = state["winner"] == "clue_giver"
        page.add(
            heading("Challenge Complete", "The quick guessing round has ended."),
            panel(ft.Column([
                ft.Icon(ft.Icons.EMOJI_EVENTS, size=58, color=SUCCESS),
                txt("CLUE GIVER WINS!" if clue_won else "GUESSER WINS!", 26, SUCCESS if clue_won else CYAN, ft.FontWeight.BOLD, ft.TextAlign.CENTER),
                txt(f"The secret word was: {state['secret']}", 18, TEXT, ft.FontWeight.BOLD, ft.TextAlign.CENTER),
            ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=15)),
            button("NEW ROUND", new_round, CYAN, icon=ft.Icons.REFRESH),
            button("HOME / CHANGE SETTINGS", home, PANEL_2),
        )

    def render():
        page.clean()
        page.bgcolor = BG
        page.padding = 18
        screen = state["screen"]
        if screen == "home":
            render_home()
        elif screen == "pass":
            render_pass()
        elif screen == "round":
            render_round()
        elif screen == "vote":
            render_vote()
        elif screen == "last_chance":
            render_last_chance()
        elif screen == "result":
            render_result()
        elif screen == "quick_reveal":
            render_quick_reveal()
        elif screen == "quick_guess":
            render_quick_guess()
        elif screen == "quick_result":
            render_quick_result()
        page.update()

    # References assigned by screen renderers.
    player_count.on_change = lambda e: (update_imposter_options(), render())
    render()


if __name__ == "__main__":
    ft.run(main)
