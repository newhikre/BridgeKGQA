import os
import json
from openai import OpenAI # 如果是用 DeepSeek API
from promt_v0_1.querygraph import querygraph_prompt
# 配置你的 DeepSeek API
# 如果是本地模型（如 Ollama 或 vLLM），base_url 和 api_key 需相应修改
client = OpenAI(
    api_key=os.environ["DEEPSEEK_API_KEY"], 
    base_url="https://api.deepseek.com/v1" 
)

query=input("Enter your query: ")
def generate_question_subgraph(query):
    """
    输入自然语言问题，利用 DeepSeek 生成结构化的问题子图
    """
    
    # 定义 System Prompt (即上面的模板简化版)
    system_prompt = """
    You are an AI assistant capable of completing various complex tasks.
    """
    user_prompt = querygraph_prompt + f"\n## query: {query}"

    try:
        response = client.chat.completions.create(
            model="deepseek-chat", # 或者 deepseek-coder
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            response_format={ "type": "json_object" }, # 强制 JSON 模式（如果 API 支持）
            temperature=0.1, # 低温度保证输出稳定
        )
        
        content = response.choices[0].message.content
        return json.loads(content)
        
    except Exception as e:
        print(f"Error processing query: {query}")
        print(e)
        return None
# 2. 生成规划（问题子图）
plan = generate_question_subgraph(query)

# 3. 打印结果，这便是你的“查询子图”
if plan:
    print(f"🔹 Query: {query}")
    print("🔹 Generated Plan (Question Subgraph):")
    print(json.dumps(plan, indent=2))
    
    # 4. (后续对接) 这里你可以写代码解析这个 JSON
    # 比如：拿到 'steps' 中的 relation，去图谱里查有没有
    # first_step = plan['steps'][0]
    # relation_needed = first_step['relation']
    # print(f"下一步需要在图谱中搜索关系: {relation_needed}")