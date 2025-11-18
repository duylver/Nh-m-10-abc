import streamlit as st
import math
import folium
from streamlit_folium import st_folium
from folium.plugins import PolyLineTextPath

# 1) TOẠ ĐỘ CÁC ĐỊA ĐIỂM TẠI TP.HCM

points = [
    ("Bãi rác Đa Phước", 10.6453, 106.6375),
    ("Quận 1 – Bến Thành", 10.7720, 106.6983),
    ("Quận 2 – Thủ Thiêm", 10.7706, 106.7300),
    ("Quận 3 – Hồ Con Rùa", 10.7826, 106.6954),
    ("Quận 4 – Hoàng Diệu", 10.7622, 106.7031),
    ("Quận 5 – Chợ Lớn", 10.7543, 106.6636),
    ("Quận 7 – Phú Mỹ Hưng", 10.7240, 106.7180),
    ("Quận 8 – Bến Bình Đông", 10.7370, 106.6280),
    ("Quận 9 – Khu CNC", 10.8380, 106.8283),
    ("Thủ Đức – Vincom", 10.8490, 106.7580),
    ("Bình Thạnh – Landmark 81", 10.7944, 106.7226),
]
# 2) TÍNH KHOẢNG CÁCH (EUCLIDEAN)
def calc_distance(p1, p2):
    return math.sqrt((p1[1] - p2[1])**2 + (p1[2] - p2[2])**2)

def build_distance_matrix(points):
    n = len(points)
    mat = [[0]*n for _ in range(n)]
    for i in range(n):
        for j in range(n):
            mat[i][j] = calc_distance(points[i], points[j])
    return mat

# 3) THUẬT TOÁN TSP THAM LAM

def greedy_tsp(dist, start=0):
    n = len(dist)
    visited = [False] * n
    visited[start] = True
    route = [start]
    curr = start

    for _ in range(n - 1):
        nxt = None
        best = 1e9
        for i in range(n):
            if not visited[i] and dist[curr][i] < best:
                best = dist[curr][i]
                nxt = i
        visited[nxt] = True
        route.append(nxt)
        curr = nxt

    route.append(start)
    return route

# 4) VẼ BẢN ĐỒ + TỪNG ĐOẠN ĐƯỜNG CÓ MÀU KHÁC NHAU

def draw_google_map(points, route):

    # danh sách màu
    colors = [
        "red", "blue", "green", "orange", "purple", "brown",
        "darkred", "cadetblue", "darkgreen", "pink",
        "black", "gray", "darkblue", "lightgreen"
    ]

    m = folium.Map(location=[10.775, 106.700], zoom_start=12, tiles=None)

    folium.TileLayer(
        tiles="https://mt1.google.com/vt/lyrs=r&x={x}&y={y}&z={z}",
        attr="Google Maps",
        name="Google Roads",
        overlay=False,
        control=True
    ).add_to(m)

    # Marker
    for name, lat, lon in points:
        folium.Marker([lat, lon], tooltip=name).add_to(m)

    # Mỗi đoạn = 1 màu khác nhau
    for i in range(len(route) - 1):
        a = points[route[i]]
        b = points[route[i + 1]]

        color = colors[i % len(colors)]   # xoay vòng màu

        line = folium.PolyLine(
            locations=[[a[1], a[2]], [b[1], b[2]]],
            color=color,
            weight=6,
            opacity=0.9
        ).add_to(m)

        # Mũi tên cùng màu
        PolyLineTextPath(
            line,
            " ➤ ",
            repeat=True,
            offset=10,
            attributes={'fill': color, 'font-weight': 'bold', 'font-size': '20'}
        ).add_to(m)

    return m

# 5) STREAMLIT UI

st.title(" Thu Gom Rác TP.HCM ")

dist_matrix = build_distance_matrix(points)
route = greedy_tsp(dist_matrix)

st.subheader(" Lộ trình:")
st.write(" → ".join(points[i][0] for i in route))

total_dist = sum(dist_matrix[route[i]][route[i+1]] for i in range(len(route)-1))
st.subheader(" Tổng quãng đường ước tính:")
st.write(f"**{total_dist:.4f} đơn vị tọa độ**")

st.subheader(" Bản đồ Google Maps:")
m = draw_google_map(points, route)
st_folium(m, width=900, height=600)
