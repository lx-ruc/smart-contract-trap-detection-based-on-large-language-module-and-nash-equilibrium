import openai

# client = openai.OpenAI(
#     # defaults to os.environ.get("OPENAI_API_KEY")
#     api_key="YOUR API KEY",
#     base_url="https://api.chatanywhere.tech/v1"
#     # base_url="https://api.chatanywhere.org/v1"
# )


openai.api_key = "sk-hB7Fh1lxdGztzuCs1F19NYl2Blam7nugButTE0dFzV1Du0Ua"
def ask_chatgpt(prompt):
    try:
        # 调用 ChatGPT 模型
        response = openai.Completion.create(
            model="gpt-3.5-turbo",  # 或者 "gpt-3.5-turbo"
            messages=[
                {"role": "system", "content": "你是一个友好的助手。"},
                {"role": "user", "content": prompt}
            ],
            max_tokens=150,  # 控制回复的长度
            temperature=0.7,  # 控制生成文本的随机性
        )
        # 提取 ChatGPT 的回复内容
        reply = response['choices'][0]['message']['content']
        return reply
    except Exception as e:
        return f"发生错误: {e}"

# 示例提问
user_input = "Python 的主要应用场景有哪些？"
reply = ask_chatgpt(user_input)
print("ChatGPT 的回答：", reply)