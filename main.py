
import flet as ft
import requests
import json

# 気象庁API

AREA_URL = "https://www.jma.go.jp/bosai/common/const/area.json"
FORECAST_URL = "https://www.jma.go.jp/bosai/forecast/data/forecast/{}.json"
ICON_URL = "https://www.jma.go.jp/bosai/forecast/img/{}"

# 天気コード読み込み

try:
    with open("weather_codes.json", "r", encoding="utf-8") as f:
        weather_codes = json.load(f)
except (FileNotFoundError, json.JSONDecodeError):
    weather_codes = {}


# 地域一覧を取得

def get_area_list():
    response = requests.get(AREA_URL, timeout=10)
    response.raise_for_status()
    return response.json()["offices"]


# 天気予報を取得

def get_weather(code):
    response = requests.get(
        FORECAST_URL.format(code),
        timeout=10
    )
    response.raise_for_status()
    return response.json()


# メインアプリ

def main(page: ft.Page):

    page.title = "天気予報アプリ"
    page.padding = 15
    page.bgcolor = "#F3F7FB"

    # 地域一覧を取得

    try:
        offices = get_area_list()

    except requests.RequestException as e:
        page.add(
            ft.Text(
                f"地域情報の取得に失敗しました：{e}",
                color="#DC2626"
            )
        )
        return

    # 天気予報の表示エリア

    forecast_content = ft.Column(
        expand=True,
        spacing=20,
        scroll=ft.ScrollMode.AUTO
    )

    # 天気予報を表示する関数

    def show_forecast(code, name):

        forecast_content.controls.clear()

        forecast_content.controls.append(
            ft.Text(
                "天気予報を取得しています...",
                size=16,
                color="#64748B"
            )
        )

        page.update()

        try:

            data = get_weather(code)

            forecast_content.controls.clear()

            # 地域名のタイトル
            forecast_content.controls.append(
                ft.Text(
                    f"{name}の天気予報",
                    size=26,
                    weight=ft.FontWeight.BOLD,
                    color="#243B64"
                )
            )

            # 最初の予報期間を取得
            time_series = data[0]["timeSeries"][0]

            dates = time_series["timeDefines"]

            # 地域ごとの天気を表示
            for area in time_series["areas"]:

                area_name = area["area"]["name"]

                weathers = area.get("weathers", [])
                codes = area.get("weatherCodes", [])

                cards = []

                # 日付ごとのカード
                for i, date in enumerate(dates):

                    weather = (
                        weathers[i]
                        if i < len(weathers)
                        else "情報なし"
                    )

                    card_content = [

                        # 日付
                        ft.Text(
                            date[:10],
                            size=14,
                            weight=ft.FontWeight.BOLD,
                            color="#64748B"
                        )

                    ]

                    # 天気アイコン
                    if i < len(codes):

                        weather_code = codes[i]

                        code_info = weather_codes.get(weather_code)

                        if code_info:

                            icon_file = code_info[0]

                            card_content.append(
                                ft.Image(
                                    src=ICON_URL.format(icon_file),
                                    width=80,
                                    height=80,
                                    fit=ft.BoxFit.CONTAIN
                                )
                            )

                    # 天気の文章
                    card_content.append(
                        ft.Text(
                            weather,
                            size=14,
                            color="#243B64",
                            weight=ft.FontWeight.W_500,
                            text_align=ft.TextAlign.CENTER
                        )
                    )

                    # カード作成
                    cards.append(
                        ft.Container(
                            content=ft.Column(
                                card_content,
                                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                                alignment=ft.MainAxisAlignment.CENTER,
                                spacing=10
                            ),
                            width=160,
                            padding=15,
                            bgcolor="#FFFFFF",
                            border_radius=15,
                            border=ft.Border.all(
                                1,
                                "#E2EAF2"
                            )
                        )
                    )

                # 地域ごとの予報
                forecast_content.controls.append(

                    ft.Column(
                        [

                            # 地域名
                            ft.Text(
                                area_name,
                                size=19,
                                weight=ft.FontWeight.BOLD,
                                color="#243B64"
                            ),

                            # 天気カード
                            ft.Row(
                                controls=cards,
                                wrap=True,
                                spacing=12,
                                run_spacing=12
                            )

                        ],
                        spacing=12
                    )

                )

        except (
            requests.RequestException,
            ValueError,
            KeyError,
            IndexError,
            TypeError
        ) as e:

            forecast_content.controls.clear()

            forecast_content.controls.append(
                ft.Text(
                    f"天気予報の取得に失敗しました：{e}",
                    color="#DC2626",
                    size=15
                )
            )

        page.update()

    # 地域選択ボタン

    area_buttons = []

    for code, area in offices.items():

        name = area["name"]

        area_buttons.append(

            ft.TextButton(
                content=ft.Text(
                    name,
                    color="#2563A6",
                    weight=ft.FontWeight.W_500,
                    size=15
                ),
                on_click=lambda e, c=code, n=name: show_forecast(c, n)
            )

        )

    # 左側の地域一覧

    sidebar = ft.Container(

        content=ft.Column(
            [

                ft.Text(
                    "地域を選択",
                    size=21,
                    weight=ft.FontWeight.BOLD,
                    color="#243B64"
                ),

                ft.ListView(
                    controls=area_buttons,
                    expand=True,
                    spacing=5
                )

            ],
            expand=True,
            spacing=15
        ),

        width=230,
        padding=15,
        bgcolor="#E7F0F8",
        border_radius=15

    )

    # 画面上部のヘッダー

    header = ft.Container(

        content=ft.Row(
            [

                ft.Icon(
                    ft.Icons.WB_SUNNY,
                    color="#FFFFFF",
                    size=32
                ),

                ft.Text(
                    "天気予報",
                    size=26,
                    color="#FFFFFF",
                    weight=ft.FontWeight.BOLD
                )

            ],
            spacing=12
        ),

        bgcolor="#243B64",
        padding=20,
        border_radius=15

    )

    # メイン画面

    page.add(

        ft.Column(
            [

                header,

                ft.Row(
                    [

                        sidebar,

                        ft.Container(
                            content=forecast_content,
                            expand=True,
                            padding=20,
                            bgcolor="#F3F7FB",
                            border_radius=15
                        )

                    ],
                    expand=True,
                    vertical_alignment=ft.CrossAxisAlignment.START,
                    spacing=15
                )

            ],
            expand=True,
            spacing=15
        )

    )

    # 最初に千葉県の予報を表示

    if "120000" in offices:

        show_forecast(
            "120000",
            offices["120000"]["name"]
        )

ft.run(main)
