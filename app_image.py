from openai import AzureOpenAI
import streamlit as st
import base64
import os

azure_endpoint = os.environ["CHATBOT_AZURE_OPENAI_ENDPOINT"]
api_key = os.environ["CHATBOT_AZURE_OPENAI_API_KEY"]
deployment_name = "gpt-4.1-mini"
api_version = "2024-10-21"

client = AzureOpenAI(
    azure_endpoint=azure_endpoint,
    api_key=api_key,
    api_version=api_version
)

st.title("📸 AI 画像SNS投稿＆タグ生成")
st.write("写真をアップロードすると、AIが画像を見てSNS用の紹介文とハッシュタグを作ります！")

# 投稿スタイルの選択
tone = st.selectbox(
    "投稿の雰囲気を選んでね",
    [
        "インスタ映え（おしゃれ・キラキラ系）",
        "X / Twitter風（短くキャッチー・ユーモアあり）",
        "グルメ・旅行レポーター風（丁寧で魅力が伝わる紹介）",
        "英語で海外向けに発信（日本語訳つき）"
    ]
)

# 画像アップローダー（スマホならカメラ撮影もその場で選べる！）
uploaded_file = st.file_uploader("画像を選んでね (JPG / PNG)", type=["jpg", "jpeg", "png"])

if uploaded_file is not None:
    # 画面にアップロードされた画像を表示
    st.image(uploaded_file, caption="アップロードされた画像", use_container_width=True)

    if st.button("✨ 投稿文とハッシュタグを生成する！"):
        with st.spinner("AIが写真を見て文章を考えています..."):
            # 画像をBase64（文字データ）に変換してAIに渡す準備
            image_bytes = uploaded_file.getvalue()
            base64_image = base64.b64encode(image_bytes).decode("utf-8")
            mime_type = uploaded_file.type

            prompt_text = f"この画像に写っているものを詳しく観察し、「{tone}」のスタイルでSNS投稿用の魅力的な紹介文と、関連するハッシュタグを5〜8個作成してください。"

            response = client.chat.completions.create(
                model=deployment_name,
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": prompt_text},
                            {
                                "type": "image_url",
                                "image_url": {"url": f"data:{mime_type};base64,{base64_image}"}
                            }
                        ]
                    }
                ]
            )

            st.subheader("📝 生成された投稿案")
            st.markdown(response.choices[0].message.content)