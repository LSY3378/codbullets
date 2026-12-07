from flask import Flask, render_template, request, session
import random

app = Flask(__name__)
app.secret_key = "super_secret_key"

def draw_screen(player_pos, enemy_pos, player_hp, enemy_hp, bullets, enemy_bullets):
    line = ""
    for i in range(21):
        if i == player_pos:
            line += "P"
        elif i == enemy_pos:
            line += "E"
        elif i in bullets:
            line += " >"
        elif i in enemy_bullets:
            line += "< "
        else:
            line += " . "
    return line

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST" and request.form.get("action") == "restart":
        session.clear()
        return render_template("index.html", screen="", player_hp=100, enemy_hp=100, log=[], game_over=None)

    if "player_hp" not in session:
        session["player_hp"] = 100
        session["enemy_hp"] = 100
        session["bullets"] = []
        session["enemy_bullets"] = []
        session["can_fire"] = True
        session["log"] = ["Welcome to CODBULLETS!"]
        session["game_over"] = None 
    if request.method == "POST" and session.get("game_over") is None:
        action = request.form.get("action")
        player_pos = 0
        enemy_pos = 20
        bullets = session["bullets"]
        enemy_bullets = session["enemy_bullets"]
        player_hp = session["player_hp"]
        enemy_hp = session["enemy_hp"]
        can_fire = session["can_fire"]

        if action == "f":
            if can_fire:
                bullets.append(player_pos + 1)
                session["log"].append("FIRE! 🔫")
                if random.random() < 0.5:
                    can_fire = False
                    session["log"].append("Reloading.. (You are vulnerable!)")
            else:
                session["log"].append("❌ Can't fire! You need to reload.")
        elif action == "r":
            if not can_fire:
                can_fire = True
                session["log"].append("🔫 Reload complete.")
            else:
                session["log"].append("You are already ready!")

        for i in range(len(bullets) - 1, -1, -1):
            bullets[i] += 1
            if bullets[i] == enemy_pos:
                if random.random() < 0.3:
                    enemy_hp -= 20
                    session["log"].append("💥 STRIKE! (-20 HP)")
                else:
                    enemy_hp -= 10
                    session["log"].append("HIT! (-10 HP)")
                bullets.pop(i)
            elif bullets[i] >= 21:
                bullets.pop(i)

        if random.random() < 0.6:
            enemy_bullets.append(enemy_pos - 1)
            session["log"].append("⚠️ Enemy FIRE!")

        for i in range(len(enemy_bullets) - 1, -1, -1):
            enemy_bullets[i] -= 1
            if enemy_bullets[i] == player_pos:
                if random.random() < 0.3:
                    session["log"].append("💨 Dodge!")
                else:
                    player_hp -= 10
                    session["log"].append("💔 You got hit! (-10 HP)")
                enemy_bullets.pop(i)
            elif enemy_bullets[i] < 0:
                enemy_bullets.pop(i)
        for i in range(len(bullets) - 1, -1, -1):
            if bullets[i] in enemy_bullets:
                enemy_index = enemy_bullets.index(bullets[i])
                bullets.pop(i)
                enemy_bullets.pop(enemy_index)
                session["log"].append("⚔️ CLASH!")

        if enemy_hp <= 0:
            enemy_hp = 0
            session["game_over"] = "VICTORY! 🏆"
            session["log"].append("*** YOU WIN! ***")
        elif player_hp <= 0:
            player_hp = 0
            session["game_over"] = "DEFEAT! ☠️"
            session["log"].append("*** YOU DIED! ***")

        session["bullets"] = bullets
        session["enemy_bullets"] = enemy_bullets
        session["player_hp"] = player_hp
        session["enemy_hp"] = enemy_hp
        session["can_fire"] = can_fire
        session["log"] = session["log"][-5:]

    screen_line = draw_screen(0, 20, session["player_hp"], session["enemy_hp"], session["bullets"], session["enemy_bullets"])
    return render_template("index.html", screen=screen_line, 
                           player_hp=session["player_hp"], 
                           enemy_hp=session["enemy_hp"], 
                           log=session["log"],
                           game_over=session["game_over"])

if __name__ == "__main__":
    app.run(debug=True)
