import os
from typing import List

from dotenv import load_dotenv
from openai import OpenAI


def load_client() -> OpenAI:
    """
    初始化 OpenAI 兼容客户端。
    你可以通过环境变量覆盖 base_url / api_key / model。
    """
    load_dotenv()

    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("缺少 OPENAI_API_KEY，请在项目根目录创建 .env 并配置。")

    base_url = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")

    # OpenAI 官方 SDK 的默认用法（兼容大部分 OpenAI 协议服务）
    client = OpenAI(
        api_key=api_key,
        base_url=base_url,
    )
    return client


def build_system_prompt() -> str:
    return (
        "你是一名资深本地生活营销文案策划，擅长为线下小商家（餐饮、美业、培训班等）"
        "设计接地气、容易成交的中文营销文案。"
        "要求：\n"
        "1. 文案要口语化、有画面感，适合在朋友圈/小红书/短信中使用。\n"
        "2. 避免夸大承诺和违规表述，遵守常见广告合规要求。\n"
        "3. 输出时严格按照指定的结构，不要添加多余说明文字。"
    )


def build_user_prompt(industry: str, campaign_topic: str, channels: List[str]) -> str:
    channels_str = "、".join(channels)
    return (
        f"商家行业：{industry}\n"
        f"活动主题：{campaign_topic}\n"
        f"目标渠道：{channels_str}\n\n"
        "请基于以上信息，生成适合不同渠道的多条营销文案：\n"
        "1. 朋友圈文案（3 条）：\n"
        "   - 每条 2–4 段落，可加入表情符号，但不要太多。\n"
        "2. 小红书种草文（2 条）：\n"
        "   - 每条包含：开头 Hook + 体验描述 + 亮点总结 + 引导到店/咨询。\n"
        "3. 会员短信文案（3 条）：\n"
        "   - 每条不超过 70 字，突出优惠信息和紧迫感。\n\n"
        "请使用下面的 Markdown 分组格式输出（不要加解释）：\n"
        "### 朋友圈文案\n"
        "1. ...\n"
        "2. ...\n"
        "3. ...\n\n"
        "### 小红书种草文\n"
        "1. 标题：...\n"
        "   正文：...\n"
        "2. 标题：...\n"
        "   正文：...\n\n"
        "### 会员短信\n"
        "1. ...\n"
        "2. ...\n"
        "3. ...\n"
    )


def generate_marketing_copy(
    client: OpenAI,
    industry: str,
    campaign_topic: str,
    channels: List[str],
) -> str:
    model = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")

    messages = [
        {"role": "system", "content": build_system_prompt()},
        {
            "role": "user",
            "content": build_user_prompt(industry, campaign_topic, channels),
        },
    ]

    response = client.chat.completions.create(
        model=model,
        messages=messages,
        temperature=0.9,
    )

    return response.choices[0].message.content or ""


def choose_industry() -> str:
    print("请选择商家行业：")
    options = ["餐饮", "美业", "培训", "其他"]
    for idx, name in enumerate(options, start=1):
        print(f"{idx}. {name}")

    while True:
        choice = input("请输入数字（1-4）：").strip()
        if choice in {"1", "2", "3", "4"}:
            return options[int(choice) - 1]
        print("输入无效，请重新输入 1-4。")


def choose_channels() -> List[str]:
    print("\n你希望本次生成哪些渠道的文案？")
    print("1. 朋友圈")
    print("2. 小红书")
    print("3. 会员短信")
    print("4. 全部")

    while True:
        choice = input("请输入数字（1-4），推荐 4：").strip()
        if choice == "4":
            return ["朋友圈", "小红书", "会员短信"]
        mapping = {
            "1": ["朋友圈"],
            "2": ["小红书"],
            "3": ["会员短信"],
        }
        if choice in mapping:
            return mapping[choice]
        print("输入无效，请重新输入 1-4。")


def main() -> None:
    print("=== 本地小商家 AI 营销助手（命令行版 MVP） ===\n")

    industry = choose_industry()
    campaign_topic = input("\n请输入本次活动主题（例如：38 女神节皮肤管理 8 折）：\n> ").strip()
    if not campaign_topic:
        print("活动主题不能为空，已退出。")
        return

    channels = choose_channels()

    print("\n正在为你生成营销文案，请稍等...\n")

    try:
        client = load_client()
        content = generate_marketing_copy(client, industry, campaign_topic, channels)
    except Exception as e:  # noqa: BLE001
        print(f"生成文案时出错：{e}")
        return

    print("===== 生成结果（请直接复制使用） =====\n")
    print(content)
    print("\n====================================\n")


if __name__ == "__main__":
    main()
