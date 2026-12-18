"""Extract project types and signatures. Relationships describe runtime ownership."""
import ast
from pathlib import Path

APP = Path(__file__).resolve().parents[1] / "StarDefender"
GROUPS = {
    "主迴圈與輸入": "game controls webinput timing states difficulty renderer",
    "玩家與武器": "entities weapons bullet",
    "敵人與彈幕": "entities fleet barrage",
    "波次、碰撞與道具": "managers pickups",
    "回饋與存檔": "effects soundfx scores preferences",
}
EDGES = """
Game *-- Keyboard
Game *-- "0..1" WebInput
Game *-- FixedStep
Game *-- Renderer
Game --> State
Game --> Difficulty
Game *-- Player
Game *-- "0..*" Bullet
Game *-- EnemyManager
Game *-- CollisionManager
Game *-- Drops
Game *-- Records
Game *-- Preferences
Game *-- SoundBank
Game *-- Effects
Game --> ScoreManager : active
Effects *-- "0..320" Spark
Effects ..> Impact
Player o-- Weapon
Standard ..> Bullet
TripleShot ..> Bullet
Laser ..> LaserPulse
EnemyManager *-- EnemyFactory
EnemyManager *-- "0..*" Enemy
EnemyManager *-- Barrage
EnemyManager --> Difficulty
EnemyFactory ..> Enemy : creates
Enemy ..> Barrage
Barrage *-- "0..160" Orb
Barrage ..> Player
CollisionManager ..> Impact : emits
CollisionManager --> Difficulty
CollisionManager ..> Bullet
CollisionManager ..> Enemy
CollisionManager ..> ScoreManager
Drops ..> Impact
Drops *-- "0..*" Pickup
Pickup ..> Player
Pickup ..> TripleShot
Pickup ..> Laser
Records *-- "3" ScoreManager
Records ..> Difficulty
ScoreManager --> "0..1" BrowserScores
""".strip().splitlines()


def members(node):
    fields = set()
    methods = []
    for item in node.body:
        if isinstance(item, (ast.Assign, ast.AnnAssign)):
            for name in ast.walk(item):
                if isinstance(name, ast.Name) and isinstance(name.ctx, ast.Store):
                    fields.add(name.id)
        if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
            for attr in ast.walk(item):
                if (isinstance(attr, ast.Attribute) and isinstance(attr.ctx, ast.Store)
                        and ast.unparse(attr.value) == "self"):
                    fields.add(attr.attr)
            args = [a.arg for a in item.args.args if a.arg not in ("self", "cls")]
            if item.args.vararg:
                args.append(item.args.vararg.arg)
            methods.append(item.name + "(" + ", ".join(args) + ")")
    for name in sorted(fields) + methods:
        yield ("-" if name.startswith("_") and not name.startswith("__") else "+") + name


def generate():
    classes = {}
    edges = EDGES.copy()
    for file in sorted(APP.glob("*.py")):
        for node in ast.parse(file.read_text(encoding="utf8")).body:
            if isinstance(node, ast.ClassDef):
                classes[node.name] = file.stem, node
                for base in node.bases:
                    edges.append(f"{ast.unparse(base).split('.')[-1]} <|-- {node.name}")
    lines = ["# Star Defender 類別圖", "",
             f"涵蓋 {len(classes)} 個遊戲類別。第一張圖列出繼承與主要物件關係，分圖列出欄位和方法。"
             "外部基底只標名稱。空心三角指向父類別，實心菱形表示組合，空心菱形表示聚合，虛線代表使用。", "",
             "由 scripts/generate_uml.py 讀取 Python 原始碼。物件關係人工維護，分圖只保留圖內連線。", "",
             "## 全域關係", "", "```mermaid", "classDiagram", "direction LR"]
    lines.extend(edges)
    lines.extend(["```", ""])
    seen = set()
    for title, modules in GROUPS.items():
        names = {n for n, (m, _) in classes.items() if m in modules.split()}
        seen.update(names)
        lines.extend(["## " + title, "", "、".join(
            f"[{m}.py](../{m}.py)" for m in modules.split()), "", "```mermaid", "classDiagram"])
        for name in sorted(names):
            lines.append("class " + name + " {")
            if name in ("Entity", "Enemy", "Weapon"):
                lines.append("    <<abstract>>")
            lines.extend("    " + member for member in members(classes[name][1]))
            lines.append("}")
        for edge in edges:
            ends = edge.split(" : ")[0].split()
            if {ends[0], ends[-1]} <= names:
                lines.append(edge)
        lines.extend(["```", ""])
    if seen != set(classes):
        raise ValueError(set(classes) - seen)
    return "\n".join(lines)


if __name__ == "__main__":
    (APP / "docs/UML.md").write_text(generate(), encoding="utf8", newline="\n")
