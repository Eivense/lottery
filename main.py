import csv
import random
from flask import Flask, render_template
app = Flask(__name__)

def get_candidates():
    temp_candidates = []
    with open('candidates.csv', newline='', encoding='utf-8') as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            if row['是否参与'] == '是':
                temp_candidates.append(row["名字"])
    # 去重
    temp_candidates = list(set(temp_candidates))
    return temp_candidates

def get_gift():
    temp_gifts = []
    with open('gifts.csv', newline='', encoding='utf-8') as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            temp_gifts.append({
                "score":int(row["级别"]),
                "score_name":row["奖品类别"],
                "name":row["名称"],
                "number":int(row["数量"])
            })
    # 排序 降序
    temp_gifts.sort(key=lambda x: x["score"],reverse=True)
    return temp_gifts


def draw(temp_candidates,temp_gifts):
    # 挨个抽
    for temp_gift in temp_gifts:
        # 获取输入
        while True:
            input_str = input("开始抽:{},输入回车开始".format(temp_gift["score_name"]))
            if input_str == "":
                break
        # 先打乱
        random.shuffle(candidates)
        # 取前number个并移出list
        number = temp_gift["number"]
        result = candidates[:number]
        print("{} {}: {}".format(temp_gift["score_name"],temp_gift["name"],','.join(result)))
        # 移除
        del temp_candidates[:number]

@app.route('/')
def index():
    name = "Alice"
    data = {'title': '首页', 'message': '欢迎使用 Flask + HTML!'}
    return render_template('index.html', name=name, data=data)

if __name__ == '__main__':
    candidates = get_candidates()
    gifts = get_gift()
    candidate_number = len(candidates)
    print("总共{}人参与抽奖".format(candidate_number))
    # 校验
    total = 0
    for gift in gifts:
        total += gift["number"]
    if total > candidate_number:
        print("奖品和候选不对，奖品总数量:{},候选总数量:{}".format(total, candidate_number))
    else:
        draw(candidates,gifts)
    # app.run(debug=True)