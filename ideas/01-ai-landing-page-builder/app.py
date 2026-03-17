"""
强AI 一键生成营销落地页 — MVP
使用能写代码的强AI，根据行业+活动主题生成完整可运行的 HTML 文件，并保存、预览。
"""
import os
import re
import webbrowser
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

# 本脚本所在目录与 output 目录
SCRIPT_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = SCRIPT_DIR / "output"
OUTPUT_FILE = OUTPUT_DIR / "landing.html"


def load_client() -> OpenAI:
    load_dotenv(SCRIPT_DIR.parent.parent / ".env")
    load_dotenv()

    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("缺少 OPENAI_API_KEY，请在项目根目录创建 .env 并配置。")

    base_url = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")
    return OpenAI(api_key=api_key, base_url=base_url)


def build_system_prompt() -> str:
    return (
        "你是一个能写前端代码的强AI。你的任务是**只输出一份完整、可运行的 HTML 文档**，"
        "不要输出任何解释、不要用 markdown 代码块包裹。要求：\n"
        "1. 单文件，包含 <!DOCTYPE html>，内联 <style> 和 <script>。\n"
        "2. 响应式布局，移动端友好，风格现代、适合营销落地页。\n"
        "3. 内容包含：主标题、副标题、活动/产品卖点列表、至少一个 CTA 按钮、可选的联系方式或表单占位。\n"
        "4. 文案用中文，与用户给的行业和活动主题一致。\n"
        "5. 不要引用外部 CDN 或图片 URL，可用纯色或渐变背景、占位图用 data URI 或省略。\n"
        "6. 直接输出整份 HTML，从 <!DOCTYPE 开始到 </html> 结束，不要前后加 ``` 或说明。"
    )


def build_user_prompt(industry: str, topic: str, brand: str) -> str:
    brand_line = f"品牌/店铺名：{brand}\n" if brand else ""
    return (
        f"请为以下需求生成一份完整的单文件营销落地页 HTML：\n\n"
        f"行业：{industry}\n"
        f"活动/营销主题：{topic}\n"
        f"{brand_line}\n"
        "只输出这一份 HTML 文档内容，不要其他任何文字。"
    )


def extract_html(raw: str) -> str:
    """从模型输出中提取 HTML，去掉可能的 markdown 代码块包裹。"""
    text = raw.strip()
    # 去掉 ```html ... ``` 或 ``` ... ```
    for pattern in (r"```(?:html)?\s*\n?(.*?)\n?```", r"```\s*\n?(.*?)\n?```"):
        m = re.search(pattern, text, re.DOTALL)
        if m:
            text = m.group(1).strip()
    # 确保以 doctype 开头
    start = re.search(r"<!DOCTYPE\s+html>", text, re.IGNORECASE)
    if start:
        text = text[start.start() :]
    if "</html>" in text.lower():
        end = text.lower().rindex("</html>") + len("</html>")
        text = text[:end]
    return text.strip()


def generate_landing_html(client: OpenAI, industry: str, topic: str, brand: str) -> str:
    model = os.getenv("OPENAI_MODEL", "gpt-4o")
    messages = [
        {"role": "system", "content": build_system_prompt()},
        {"role": "user", "content": build_user_prompt(industry, topic, brand)},
    ]
    response = client.chat.completions.create(
        model=model,
        messages=messages,
        temperature=0.6,
    )
    raw = response.choices[0].message.content or ""
    return extract_html(raw)


def main() -> None:
    print("=== 强AI 一键生成营销落地页 ===\n")

    industry = input("行业（如 餐饮/美业/培训/其他）：").strip() or "餐饮"
    topic = input("活动/营销主题（如 38女神节8折）：").strip()
    if not topic:
        print("活动主题不能为空。")
        return
    brand = input("品牌/店铺名（可回车跳过）：").strip()

    print("\n正在用强AI 生成落地页代码...\n")

    try:
        client = load_client()
        html = generate_landing_html(client, industry, topic, brand)
    except Exception as e:
        print(f"生成失败：{e}")
        return

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_DIR.joinpath("landing.html").write_text(html, encoding="utf-8")

    print(f"已保存到：{OUTPUT_FILE}\n")
    try:
        webbrowser.open(OUTPUT_FILE.as_uri())
        print("已在默认浏览器中打开预览。")
    except Exception:
        print("请用浏览器直接打开该文件进行预览。")
    print()


if __name__ == "__main__":
    main()
