import os
import json
import random
from openai import OpenAI
from promt_v0_1.querygraph import querygraph_prompt
from datetime import datetime

# 配置你的 DeepSeek API
client = OpenAI(
    api_key=os.environ["DEEPSEEK_API_KEY"], 
    base_url="https://api.deepseek.com/v1" 
)

def generate_question_subgraph(query):
    """
    输入自然语言问题，利用 DeepSeek 生成结构化的问题子图
    """
    
    # 定义 System Prompt
    system_prompt = """
    You are an AI assistant capable of completing various complex tasks.
    """
    user_prompt = querygraph_prompt + f"\n## query: {query}"

    try:
        response = client.chat.completions.create(
            model="deepseek-chat",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            response_format={ "type": "json_object" },
            temperature=0.1,
        )
        
        content = response.choices[0].message.content
        return json.loads(content)
        
    except Exception as e:
        print(f"Error processing query: {query}")
        print(e)
        return None

def batch_process_questions(input_file, output_file, num_samples=10):
    """
    从输入文件中随机抽取指定数量的问题，生成查询子图并保存结果
    
    Args:
        input_file: 输入 JSON 文件路径
        output_file: 输出 JSON 文件路径
        num_samples: 随机抽取的问题数量，默认10
    """
    # 读取输入文件
    print(f"正在读取文件: {input_file}")
    with open(input_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    print(f"总共找到 {len(data)} 个问题")
    
    # 随机抽取指定数量的问题
    if len(data) < num_samples:
        print(f"警告: 文件中的问题数量 ({len(data)}) 少于请求的数量 ({num_samples})")
        selected_data = data
    else:
        selected_data = random.sample(data, num_samples)
    
    print(f"随机抽取了 {len(selected_data)} 个问题")
    
    # 处理每个问题
    results = []
    for i, item in enumerate(selected_data, 1):
        question = item.get('question', item.get('machine_question', ''))
        if not question:
            print(f"跳过第 {i} 项：没有找到问题字段")
            continue
        
        print(f"\n[{i}/{len(selected_data)}] 处理问题: {question}")
        
        # 生成查询子图
        plan = generate_question_subgraph(question)
        
        # 保存结果
        result_item = {
            "original_data": item,  # 保存原始数据
            "question": question,
            "query_subgraph": plan,  # 生成的查询子图
            "processed_at": datetime.now().isoformat()
        }
        results.append(result_item)
        
        if plan:
            print(f"✓ 成功生成查询子图")
        else:
            print(f"✗ 生成查询子图失败")
    
    # 保存结果到文件
    print(f"\n正在保存结果到: {output_file}")
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    print(f"✓ 完成！共处理 {len(results)} 个问题，结果已保存到 {output_file}")
    
    # 打印统计信息
    success_count = sum(1 for r in results if r['query_subgraph'] is not None)
    print(f"\n统计信息:")
    print(f"  - 成功: {success_count}/{len(results)}")
    print(f"  - 失败: {len(results) - success_count}/{len(results)}")

if __name__ == "__main__":
    # 设置随机种子以便复现（可选）
    random.seed(43)
    
    # 文件路径
    input_file = "BridgeKGQA/data/cwq/cwq.json"
    output_file = f"BridgeKGQA/data/cwq/query_subgraph_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    
    # 批量处理
    batch_process_questions(input_file, output_file, num_samples=10)