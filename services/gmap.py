import googlemaps
from datetime import datetime
from services.route_plan import select_best_route

API_KEY = "API_KEY"
gmaps = googlemaps.Client(key=API_KEY)

import csv
import ast

def load_mrt_data(csv_path="C:/Users/user/PycharmProjects/MapProject/data/MRT.csv"):
    mrt_dict = {}

    with open(csv_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)

        for row in reader:
            station = row["車站名稱"].replace("站", "").strip()

            elevator = ast.literal_eval(row["電梯"]) if row["電梯"] else []
            escalator = ast.literal_eval(row["電扶梯"]) if row["電扶梯"] else []

            mrt_dict[station] = {
                "elevator": elevator,
                "escalator": escalator
            }

    return mrt_dict


# 🔥 載入捷運資料
MRT_EXITS = load_mrt_data("C:/Users/user/PycharmProjects/MapProject/data/MRT.csv")

async def get_route_info(origin: str, destination: str):
    now = datetime.now()

    # 🔹取得多條路線（重要）
    directions = gmaps.directions(
        origin,
        destination,
        mode="transit",
        language="zh-TW",
        departure_time=now,
        alternatives=True
    )

    if not directions:
        return {"error": "查無路線，請確認地點是否正確。"}

    # 🔥 呼叫 route_plan.py 選最安全的路
    best_route = select_best_route(directions)

    leg = best_route["legs"][0]

    # 抓 polyline（前端拿來畫路線）
    polyline = best_route["overview_polyline"]["points"]

    # 解析路段指示
    # 解析路段指示
    steps = []
    for step in leg["steps"]:
        instruction = (
            step["html_instructions"]
            .replace("<b>", "")
            .replace("</b>", "")
            .replace("<div style=\"font-size:0.9em\">", "")
            .replace("</div>", "")
        )

        # 如果是交通工具（公車 / 捷運）
        if "transit_details" in step:

            transit = step["transit_details"]
            line_info = transit["line"]
            vehicle_type = line_info["vehicle"]["type"]

            # 搭乘點＆下車站
            departure_stop = transit["departure_stop"]["name"]
            arrival_stop = transit["arrival_stop"]["name"]

            # 行駛方向 headsign 字串
            headsign = transit.get("headsign", "")

            # short_name = 公車號/捷運線代號
            short_name = line_info.get("short_name") or line_info.get("name")

            # 🚍公車格式化
            if vehicle_type == "BUS":
                instruction = f"🚍 從「{departure_stop}」搭乘公車 {short_name}（往 {headsign}）→ 於「{arrival_stop}」下車"

            # 🚇捷運格式化 + 出口建議
            if vehicle_type == "SUBWAY":
                station = arrival_stop.replace("站", "").strip()

                # 套用出口建議
                exit_text = None
                if station in MRT_EXITS:
                    exits = MRT_EXITS[station]
                    if exits["elevator"]:
                        exit_text = f"建議走 {exits['elevator'][0]} 號出口（電梯）"
                    elif exits["escalator"]:
                        exit_text = f"建議走 {exits['escalator'][0]} 號出口（手扶梯）"

                instruction = f"🚇 從「{departure_stop}」搭乘捷運 {short_name}（往 {headsign}）→ 於「{arrival_stop}」下車"

                if exit_text:
                    instruction += f"，{exit_text}"

        steps.append(instruction)

    return {
        "origin": {
            "lat": leg["start_location"]["lat"],
            "lng": leg["start_location"]["lng"],
            "address": leg["start_address"]
        },
        "destination": {
            "lat": leg["end_location"]["lat"],
            "lng": leg["end_location"]["lng"],
            "address": leg["end_address"]
        },
        "distance": leg["distance"]["text"],
        "duration": leg["duration"]["text"],
        "polyline": polyline,
        "steps": steps
    }
