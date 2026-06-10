"""
顺德美食命运轮盘 🎡
Shunde Food Roulette

一个充满灵魂的终端互动工具。
当你在顺德不知道吃什么的时候，让命运帮你决定。

三种模式：
  🎰 roulette  — 摇餐厅推荐（有惊喜有惊吓）
  🔮 fortune   — 算今日食运（玄学拉满）
  😏 roast     — 被大虾吐槽（自虐模式）

用法：
  python roulette.py roulette    # 随机推荐餐厅
  python roulette.py fortune     # 算今日食运
  python roulette.py roast       # 被大虾吐槽
  python roulette.py interactive # 交互模式（推荐）
"""

import argparse
import random
import sys
import textwrap
from datetime import datetime

try:
    from rich.console import Console
    from rich.panel import Panel
    from rich.table import Table
    from rich.prompt import Prompt
    from rich.text import Text
    from rich.layout import Layout
    from rich.live import Live
    from rich.progress import track
    import time
except ImportError:
    print("正在安装依赖，请稍候...")
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "rich", "-q"])
    from rich.console import Console
    from rich.panel import Panel
    from rich.table import Table
    from rich.prompt import Prompt
    from rich.text import Text
    from rich.layout import Layout
    from rich.live import Live
    from rich.progress import track

console = Console()

# ============================================================
# 顺德餐厅数据库（原创收集）
# ============================================================
RESTAURANTS = [
    {
        "name": "民信老铺",
        "area": "大良",
        "dish": "双皮奶",
        "price": "¥12-25",
        "vibe": "经典老字号",
        "type": "甜品",
        "desc": "奶味浓郁，甜度适中，顺德双皮奶的标杆",
        "roast": "你点了双皮奶还要加糖？你是去砸场子的吧。"
    },
    {
        "name": "仁信老铺",
        "area": "大良",
        "dish": "炸牛奶",
        "price": "¥15-30",
        "vibe": "老牌甜品",
        "type": "甜品",
        "desc": "炸牛奶外酥里嫩，比民信更甜一丢丢",
        "roast": "吃完民信又来仁信？我看你不是来吃甜品，是来搞竞品调研的。"
    },
    {
        "name": "猪肉婆私房菜",
        "area": "容桂",
        "dish": "烧鹅",
        "price": "¥80-150",
        "vibe": "高端私房",
        "type": "正餐",
        "desc": "顺德私房菜顶流，烧鹅皮脆肉嫩",
        "roast": "猪肉婆人均150你还拍照发朋友圈——人均150在顺德算高消费了大哥。"
    },
    {
        "name": "牛展",
        "area": "大良",
        "dish": "煲仔饭",
        "price": "¥30-50",
        "vibe": "网红排队",
        "type": "主食",
        "desc": "老板脾气比火候还大，但煲仔饭是真绝",
        "roast": "你去牛展吃饭，老板骂你你还笑着说谢谢——这不是吃饭，这是付费挨训。"
    },
    {
        "name": "文华老友记",
        "area": "容桂",
        "dish": "猪杂粥",
        "price": "¥30-60",
        "vibe": "深夜食堂",
        "type": "宵夜",
        "desc": "深夜排队的猪杂粥，顺德人的深夜慰藉",
        "roast": "晚上10点去排队吃猪杂粥——你白天是没吃饭吗？哦，排了2小时确实饿了。"
    },
    {
        "name": "阿多私房菜",
        "area": "勒流",
        "dish": "桑拿鸡",
        "price": "¥100-180",
        "vibe": "私房臻品",
        "type": "正餐",
        "desc": "桑拿鸡嫩滑无比，需要提前一天预定",
        "roast": "阿多要提前一天预定——你今天想吃？你以为你是微服私访的皇帝吗？"
    },
    {
        "name": "黄但记",
        "area": "陈村",
        "dish": "陈村粉",
        "price": "¥20-40",
        "vibe": "百年老店",
        "type": "小吃",
        "desc": "陈村粉薄如蝉翼，百年传承的味道",
        "roast": "你点陈村粉要加辣椒酱——厨师看了想报警。"
    },
    {
        "name": "肥光鱼生",
        "area": "大良",
        "dish": "鱼生",
        "price": "¥50-80",
        "vibe": "本地人最爱",
        "type": "正餐",
        "desc": "一鱼多吃，鱼生鲜甜弹牙，顺德土著认证",
        "roast": "你吃鱼生第一口就说'嗯，有点像三文鱼'——顺德人听了想把你做成鱼生。"
    },
    {
        "name": "细妹牛杂",
        "area": "大良",
        "dish": "牛杂",
        "price": "¥15-30",
        "vibe": "街坊小摊",
        "type": "小吃",
        "desc": "华盖路步行街的传奇牛杂，路过必吃",
        "roast": "你点牛杂说'不要内脏'——那你要不干脆点份素菜算了？"
    },
    {
        "name": "大良公平靓正",
        "area": "大良",
        "dish": "粥底火锅",
        "price": "¥40-70",
        "vibe": "性价比之王",
        "type": "火锅",
        "desc": "粥底火锅，食材新鲜，名字就是它的承诺",
        "roast": "公平靓正——店名已经把底线说清楚了，你还想砍价？"
    },
    {
        "name": "松记餐厅",
        "area": "容桂",
        "dish": "清水打边炉",
        "price": "¥80-120",
        "vibe": "清水出芙蓉",
        "type": "火锅",
        "desc": "清水打边炉，食材够新鲜才敢这么玩",
        "roast": "清水打边炉——说白了就是白水煮菜，但你付了120块还觉得值。这就是顺德。"
    },
    {
        "name": "龙的酒楼",
        "area": "大良",
        "dish": "早茶",
        "price": "¥30-60",
        "vibe": "老牌茶楼",
        "type": "早茶",
        "desc": "顺德老牌茶楼，虾饺烧卖样样经典",
        "roast": "你早上10点去龙的吃早茶——这叫brunch，不叫早茶。真正的顺德人6点就去了。"
    },
]

# ============================================================
# 今日食运签文（原创）
# ============================================================
FORTUNES = [
    {
        "sign": "上上签",
        "emoji": "🌟",
        "message": "今日宜吃双皮奶，忌减肥。命运告诉你：碳水使人快乐。",
        "advice": "直接冲民信老铺，点一份原味双皮奶+一碗姜撞奶。别问热量，问就是缘分。"
    },
    {
        "sign": "上签",
        "emoji": "✨",
        "message": "今日食运旺盛，胃口好过心情。适合探索新店。",
        "advice": "去大良华盖路，从街头吃到街尾。先细妹牛杂开胃，再民信收尾。"
    },
    {
        "sign": "中签",
        "emoji": "🌤️",
        "message": "今日不宜做选择。让轮盘帮你决定，命运比你有主见。",
        "advice": "闭上眼睛，打开本程序，让🎰模式帮你选。抱怨之前先想想是你自己选的。"
    },
    {
        "sign": "下签",
        "emoji": "☁️",
        "message": "今日忌盲目跟风排队。网红店可能让你失望。",
        "advice": "找一家不用排队的店，点一道你没吃过的菜。惊喜往往在plan B里。"
    },
    {
        "sign": "下下签",
        "emoji": "🌧️",
        "message": "今日不宜出门。建议在家点外卖，保护钱包也保护心情。",
        "advice": "如果你已经在顺德了——那来都来了，硬着头皮吃吧。推荐粥底火锅，暖胃又暖心。"
    },
    {
        "sign": "上上签·锦鲤",
        "emoji": "🐟",
        "message": "今日你是顺德锦鲤！随便走进一家店都是隐藏神店。",
        "advice": "别查攻略，别刷小红书。跟感觉走，今天你踩不了雷。如果踩了——那一定是你的问题。"
    },
    {
        "sign": "中上签",
        "emoji": "🍜",
        "message": "今日主食运＞小吃运。你的胃需要一顿正经的。",
        "advice": "找一家有米饭的店。我知道你在顺德想吃小吃，但你的胃在抗议。听胃的。"
    },
    {
        "sign": "凶签（但能吃）",
        "emoji": "😤",
        "message": "今日可能遇到排队+踩雷+服务差三重暴击。但食物是好的。",
        "advice": "做好心理建设再去。记住：在顺德，难吃的店活不过三个月。能开下去的都有两把刷子。"
    },
]

# ============================================================
# 毒舌吐槽库（原创·温和版）
# ============================================================
ROASTS = [
    lambda n: f"{n}，你这个选择困难症晚期患者。你要不要干脆把菜单拍下来发朋友圈问大家吃哪个？",
    lambda n: f"{n}，你拿着手机在店门口刷了10分钟点评——你是在等菜自己跳进嘴里吗？",
    lambda n: f"{n}，你说'随便'说了18次了。你的朋友们已经在密谋下次吃饭不带你了。",
    lambda n: f"{n}，你点菜要看价格又要点招牌——你要的是'性价比最高的招牌菜'。",
    lambda n: f"{n}，你拍照p图的时间比吃饭还长。建议你开个美食摄影培训班。",
    lambda n: f"{n}，你说'也就一般般'然后吃完了整盘。你的嘴和你的胃沟通有障碍。",
    lambda n: f"{n}，你排队2小时吃15分钟。时薪算下来你亏大了。",
    lambda n: f"{n}，你点了一桌子菜然后说'我其实不太饿'——你是来阅兵的？",
    lambda n: f"{n}，你吃之前要等'手机先吃'。手机吃得比你饱。",
    lambda n: f"{n}，你说要减肥然后来了顺德——你这是自首。",
    lambda n: f"{n}，你吃饭前要拍视频、转圈、慢动作——你是来拍《舌尖上的中国》的？",
    lambda n: f"{n}，你说'我就尝一口'然后吃了半盘。你的'一口'是以大象为计量单位的？",
    lambda n: f"{n}，你一边吃一边算卡路里。累不累？你的胃在加班，你的脑子也在加班。",
    lambda n: f"{n}，你问我推荐哪家店——我推荐你找个能帮你做决定的朋友。",
    lambda n: f"{n}，你说'这家店我在小红书上看到过'——恭喜你，你已经失去了本地人的尊重。",
]


def spinning_roulette(seconds=2):
    """旋转动画效果"""
    frames = ["🎡", "🎡", "🌀", "🌀", "🎯"]
    for _ in track(range(seconds * 5), description="[yellow]正在转动命运轮盘...[/]"):
        time.sleep(0.2)


def cmd_roulette(name="朋友"):
    """🎰 摇餐厅推荐"""
    spinning_roulette(2)
    
    restaurants = RESTAURANTS.copy()
    random.shuffle(restaurants)
    
    # 选3个推荐
    picks = restaurants[:3]
    
    console.print()
    console.print(Panel(
        f"[bold yellow]🎯 命运为你选了三家店！[/]\n"
        f"[dim]（不服？再来一次）[/]",
        border_style="yellow"
    ))
    
    table = Table(show_header=True, header_style="bold cyan")
    table.add_column("🥇 推荐", style="dim")
    table.add_column("店名", style="bold")
    table.add_column("区域", style="green")
    table.add_column("招牌", style="magenta")
    table.add_column("人均", style="yellow")
    
    medals = ["🥇 首选", "🥈 备选", "🥉 兜底"]
    for i, r in enumerate(picks):
        table.add_row(medals[i], r["name"], r["area"], r["dish"], r["price"])
    
    console.print(table)
    console.print(f"\n[dim]💡 {picks[0]['desc']}[/]")
    console.print(f"\n[red]😏 {picks[0]['roast']}[/]")
    console.print()
    
    return picks


def cmd_fortune(name="朋友"):
    """🔮 算今日食运"""
    spinning_roulette(1.5)
    
    f = random.choice(FORTUNES)
    
    panel = Panel(
        f"\n[bold]{f['emoji']} 今日食运：{f['sign']}[/]\n\n"
        f"{f['message']}\n\n"
        f"[bold cyan]💡 建议：[/]{f['advice']}\n",
        title="🔮 大虾神谕",
        border_style="cyan",
        title_align="center"
    )
    console.print(panel)
    
    # 随机补充一句毒舌
    if random.random() > 0.5:
        roast = random.choice(ROASTS)(name)
        console.print(f"[dim red]{roast}[/]")
    
    return f


def cmd_roast(name="朋友"):
    """😏 被大虾吐槽"""
    spinning_roulette(1)
    
    console.print(Panel.fit(
        "[bold red]🔥 大虾毒舌模式启动 🔥[/]",
        border_style="red"
    ))
    
    # 生成一个综合吐槽
    roast_parts = [
        random.choice(ROASTS)(name),
        f"\n不过说真的{name}——",
        random.choice([
            "你挺好的，就是欠骂 😘",
            "你这种纠结的样子还挺可爱的 😏",
            "吃东西是为了快乐，不是为了让朋友圈羡慕 🦐",
            "在顺德，闭上眼随便进一家店都比你在手机上刷1小时强",
            "要不你让我帮你决定？反正我自己写的代码我自己都不信 😂",
        ])
    ]
    
    console.print()
    for part in roast_parts:
        console.print(Text(part, style="bold red" if "🔥" in part else "yellow"))
        time.sleep(0.3)
    console.print()


def cmd_interactive():
    """🎮 交互模式"""
    name = Prompt.ask("[bold cyan]先告诉我怎么称呼你[/]", default="朋友")
    
    console.print(f"\n[bold yellow]欢迎你，{name}！[/] 🦐")
    console.print("[dim]顺德美食命运轮盘已就绪，命运的齿轮开始转动...[/]")
    
    while True:
        console.print()
        console.print(Panel.fit(
            "[bold]🎡 请选择模式[/]\n\n"
            "[yellow]1[/] 🎰 摇餐厅（选我选我！）\n"
            "[cyan]2[/] 🔮 算食运（玄学时间）\n"
            "[red]3[/] 😏 毒舌（自虐模式）\n"
            "[green]4[/] 🎲 全都要（命运三连击）\n"
            "[dim]q[/] 退出（今天吃泡面）",
            border_style="white"
        ))
        
        choice = Prompt.ask("[bold]你的选择[/]", default="1")
        console.print()
        
        if choice == "1":
            cmd_roulette(name)
        elif choice == "2":
            cmd_fortune(name)
        elif choice == "3":
            cmd_roast(name)
        elif choice == "4":
            # 命运三连
            cmd_roulette(name)
            cmd_fortune(name)
            cmd_roast(name)
            console.print("[bold green]🎉 命运三连击完毕！你今天圆满了！[/]")
        elif choice.lower() in ("q", "quit", "exit"):
            console.print(Panel.fit(
                f"[bold cyan]{name}，再见！[/]\n"
                f"[dim]记住——在顺德，最好的餐厅是你走进去的那家。🦐[/]",
                border_style="cyan"
            ))
            break
        else:
            console.print("[red]❌ 看不懂，说人话。选1/2/3/4/q[/]")


def show_logo():
    """显示启动Logo"""
    logo = """
    ╔═══════════════════════════╗
    ║                           ║
    ║   🎡 顺德美食命运轮盘     ║
    ║   Shunde Food Roulette    ║
    ║                           ║
    ║     🦐 大虾精选 · 原创     ║
    ║                           ║
    ╚═══════════════════════════╝
    """
    console.print(Panel(logo.strip(), border_style="yellow", title="🎯", title_align="center"))
    console.print()


def main():
    parser = argparse.ArgumentParser(
        description="🎡 顺德美食命运轮盘 - 在顺德不知道吃什么的终极解决方案"
    )
    parser.add_argument(
        "mode",
        nargs="?",
        default="interactive",
        choices=["interactive", "roulette", "fortune", "roast"],
        help="模式：interactive(交互) / roulette(摇餐厅) / fortune(算食运) / roast(毒舌)"
    )
    parser.add_argument("--name", "-n", default="朋友", help="你的名字（用于毒舌个性化）")
    
    args = parser.parse_args()
    
    show_logo()
    
    if args.mode == "interactive":
        cmd_interactive()
    elif args.mode == "roulette":
        cmd_roulette(args.name)
    elif args.mode == "fortune":
        cmd_fortune(args.name)
    elif args.mode == "roast":
        cmd_roast(args.name)


if __name__ == "__main__":
    main()
