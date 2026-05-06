import csv
import random
from flask import Flask, render_template, jsonify, request

app = Flask(__name__)

# --- lottery state ---
state = {
    "candidates": [],
    "gifts": [],
    "results": {},      # gift_name -> [winner_names]
    "drawn": set(),     # set of gift names already drawn
    "total_candidates": 0,
}


def load_data():
    state["candidates"] = get_candidates()
    state["total_candidates"] = len(state["candidates"])
    state["gifts"] = get_gift()
    state["results"] = {}
    state["drawn"] = set()


def get_candidates():
    temp = []
    with open("candidates.csv", newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row["是否参与"] == "是":
                temp.append(row["名字"])
    return list(set(temp))


def get_gift():
    temp = []
    with open("gifts.csv", newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            temp.append({
                "score": int(row["级别"]),
                "score_name": row["奖品类别"],
                "name": row["名称"],
                "number": int(row["数量"]),
            })
    temp.sort(key=lambda x: x["score"], reverse=True)
    return temp


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/status")
def api_status():
    remaining = len(state["candidates"])
    gifts_status = []
    for g in state["gifts"]:
        gifts_status.append({
            "score": g["score"],
            "score_name": g["score_name"],
            "name": g["name"],
            "number": g["number"],
            "drawn": g["score_name"] in state["drawn"],
            "winners": state["results"].get(g["score_name"], []),
            "remaining_candidates": remaining if g["score_name"] not in state["drawn"] else None,
        })
    # collect all candidate names ever (for animation, doesn't reveal draw state)
    all_names = list(state["candidates"])
    for winners in state["results"].values():
        all_names.extend(winners)
    random.shuffle(all_names)
    return jsonify({
        "total_candidates": state["total_candidates"],
        "remaining_candidates": remaining,
        "gifts": gifts_status,
        "all_drawn": len(state["drawn"]) == len(state["gifts"]),
        "candidate_names": all_names,
    })


@app.route("/api/draw", methods=["POST"])
def api_draw():
    data = request.get_json()
    score_name = data.get("score_name", "")

    gift = next((g for g in state["gifts"] if g["score_name"] == score_name), None)
    if not gift:
        return jsonify({"ok": False, "error": "奖品类别不存在"}), 400

    if score_name in state["drawn"]:
        return jsonify({"ok": False, "error": "该奖项已抽取过"}), 400

    if gift["number"] > len(state["candidates"]):
        return jsonify({"ok": False, "error": "剩余人数不足"}), 400

    pool = list(state["candidates"])
    random.shuffle(pool)
    winners = pool[: gift["number"]]

    # remove winners from candidates
    for w in winners:
        state["candidates"].remove(w)

    state["results"][score_name] = winners
    state["drawn"].add(score_name)

    return jsonify({
        "ok": True,
        "score_name": score_name,
        "winners": winners,
        "remaining": len(state["candidates"]),
    })


@app.route("/api/reset", methods=["POST"])
def api_reset():
    load_data()
    return jsonify({"ok": True, "message": "已重置"})


if __name__ == "__main__":
    load_data()
    app.run(debug=True)
