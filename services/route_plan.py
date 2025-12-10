import csv
import ast


# ===================== 參數設定 ===================== #
WEIGHTS = {
    "distance": 0.15,
    "mrt_accessibility": 0.45,
    "traffic_safety": 0.25,
    "bus_accessibility": 0.15
}


# ===================== 讀 MRT.csv ===================== #
MRT_INFO = {}

def load_mrt_data():
    global MRT_INFO
    with open("C:/Users/user/PycharmProjects/MapProject/data/MRT.csv", encoding="utf-8") as f:
        reader = csv.reader(f)
        next(reader)

        for row in reader:
            station = row[0].replace("站", "").strip()
            elevator = ast.literal_eval(row[1]) if row[1] else []
            escalator = ast.literal_eval(row[2]) if row[2] else []

            MRT_INFO[station] = {
                "elevator": elevator,
                "escalator": escalator
            }

load_mrt_data()



# ===================== 讀 公車資料 (低底盤/坡道) ===================== #
BUS_ACCESSIBLE = {}

def load_bus_data():
    """轉成 {路線名稱: True/False}"""
    global BUS_ACCESSIBLE
    with open("C:/Users/user/PycharmProjects/MapProject/data/taipei_bus.csv", encoding="utf-8") as f:
        reader = csv.DictReader(f)

        for row in reader:
            route = row["路線名稱"].strip()
            low = row["是否低底盤"].strip() == "是"
            ramp = row["是否有坡道"].strip() == "是"

            BUS_ACCESSIBLE[route] = low or ramp  # 只要其中一項即可算友善


load_bus_data()



# ===================== 讀車流量 ===================== #
TRAFFIC_DATA = {}

def load_traffic_data():
    global TRAFFIC_DATA
    with open("C:/Users/user/PycharmProjects/MapProject/data/traffic.csv", encoding="utf-8") as f:
        reader = csv.DictReader(f)

        temp = {}
        for row in reader:
            road = row["RoadName"].strip()
            vol = float(row["Volume"])

            temp.setdefault(road, []).append(vol)

        for road, values in temp.items():
            avg_vol = sum(values) / len(values)

            if avg_vol <= 20:
                level = "low"
            elif avg_vol <= 60:
                level = "medium"
            else:
                level = "high"

            TRAFFIC_DATA[road] = level

load_traffic_data()



# ===================== 捷運評分 ===================== #
def score_mrt(route):
    score = 0
    used = False

    for step in route["legs"][0]["steps"]:
        if "transit_details" not in step:
            continue

        if step["transit_details"]["line"]["vehicle"]["type"] != "SUBWAY":
            continue

        used = True
        name = step["transit_details"]["arrival_stop"]["name"].replace("站", "").strip()

        if name not in MRT_INFO:
            score -= 4
            continue

        data = MRT_INFO[name]
        score += 10 if data["elevator"] else (5 if data["escalator"] else -6)

    return score if used else 0



# =====================  車流量評分（只算 WALKING） ===================== #
def score_traffic(route):
    score = 0

    for step in route["legs"][0]["steps"]:
        if step["travel_mode"] != "WALKING":
            continue

        text = step["html_instructions"].replace("<b>", "").replace("</b>", "").strip()

        hit = next((level for road, level in TRAFFIC_DATA.items() if road in text), None)

        if not hit:
            score -= 1
        elif hit == "low":
            score += 3
        elif hit == "medium":
            score -= 2
        else:
            score -= 6

    return score



# =====================  公車友善度評分 ===================== #
import requests

TDX_TOKEN = "TDX_TOKEN"

def check_low_floor_bus(route_name, stop_name):
    """查詢 TDX 即時資料，判斷近期即將到站的公車是否為低底盤"""

    url = f"https://tdx.transportdata.tw/api/basic/v2/Bus/EstimatedTimeOfArrival/City/Taipei/{route_name}?%24format=JSON"
    headers = {"Authorization": f"Bearer {TDX_TOKEN}"}

    try:
        resp = requests.get(url, headers=headers, timeout=5)
        data = resp.json()
    except:
        return None  # API 失敗 → 不扣不加

    # 找該站的資料
    relevant = [item for item in data if stop_name in item["StopName"]["Zh_tw"]]

    if not relevant:
        return None

    # 找最近會到站的班次
    relevant.sort(key=lambda x: x.get("EstimateTime", 9999))

    # 取第一筆最近的車
    eta = relevant[0]
    wheelchair_flag = eta.get("WheelchairAccessible", None)

    if wheelchair_flag == 1:
        return True   # 有低底盤
    elif wheelchair_flag == 2:
        return False  # 明確不是低底盤
    else:
        return None   # 不確定

def score_bus(route):
    score = 0
    used = False

    for step in route["legs"][0]["steps"]:
        if "transit_details" not in step:
            continue

        transit = step["transit_details"]
        if transit["line"]["vehicle"]["type"].upper() != "BUS":
            continue

        used = True

        route_name = transit["line"]["short_name"] or transit["line"]["name"]
        stop_name = transit["departure_stop"]["name"]

        low_floor = check_low_floor_bus(route_name, stop_name)

        if low_floor is True:
            score += 10
        elif low_floor is False:
            score -= 5
        else:
            score -= 1   # 無資料 → 微扣

        # 評估走到公車站距離（越近越好）
        walk = transit["departure_time"]["value"] - route["legs"][0]["duration"]["value"]
        if walk < 100:
            score += 3
        elif walk < 300:
            score += 1
        else:
            score -= 3

    return score if used else 0



# =====================  最終路線選擇 ===================== #
def select_best_route(routes):

    results = []

    for route in routes:
        leg = route["legs"][0]

        dist = leg["distance"]["value"]
        score_dist = max(0, 1 - dist / 3000)

        total = (
            score_dist * WEIGHTS["distance"] +
            score_mrt(route) * WEIGHTS["mrt_accessibility"] +
            score_bus(route) * WEIGHTS["bus_accessibility"] +
            score_traffic(route) * WEIGHTS["traffic_safety"]
        )

        results.append((total, route))

    return max(results, key=lambda x: x[0])[1]
