import os
import json
from openai import OpenAI
import time

# ==================== 配置区域 ====================
# 从环境变量读取API Key（推荐）
# 或者在代码中直接设置（仅测试用）
#API_KEY = os.getenv("DASHSCOPE_API_KEY","sk-d63db5338fbb4ef6b4db0b2ebd60bc5f")  # 替换为你的API Key
#BASE_URL = "https://dashscope.aliyuncs.com/compatible-mode/v1"
MODEL = "qwen3.5-plus"  # 千问3.5 Plus


# ==================== 问题数据 ====================
def build_prompt():
    """构建分析提示词"""

    # 目标状态
    targets = {
        "目标一": [7800, 0.02, 0.01, 0, 1.8, 0.6],
        "目标二": [8000, 0, 0, 0, 0, 0],
        "目标三": [8000, 0, 0.01, 0, 1.9, 0.5],
        "目标四": [8200, 0.03, 0.01, 0.01, 5.0, 1.2]
    }

    # 观测轨道
    obs_orbits = {
        "目标一观测": [7085.589, 0.02, 0.01, 0, 1.8, 0.6],
        "目标二观测": [8787.799, 0, 0, 0, 0, 0],
        "目标三观测": [7276.726, 0, 0.01, 0, 1.9, 0.5],
        "目标四观测": [9012.899, 0.03, 0.01, 0.01, 5.0, 1.2]
    }

    # 母平台
    mothers = {
        "母平台一": [8800, 0, 0, 0, 0, 0.1],
        "母平台二": [7200, 0.01, 0.01, 0.01, 2.0, 0.2]
    }

    # 分配方案
    allocation = {
        "母平台一": ["目标二", "目标四"],
        "母平台二": ["目标一", "目标三"]
    }

    prompt = f"""
    请分析航天器追逃任务分配方案的合理性。

    ## 数据格式
    轨道六根数：[半长轴(km), 偏心率, 倾角(rad), 升交点赤经(rad), 近地点幅角(rad), 真近点角(rad)]

    ## 目标状态
    目标一：{targets["目标一"]}
    目标二：{targets["目标二"]}
    目标三：{targets["目标三"]}
    目标四：{targets["目标四"]}

    ## 观测轨道（考虑光照优化）
    观一：{obs_orbits["目标一观测"]}
    观二：{obs_orbits["目标二观测"]}
    观三：{obs_orbits["目标三观测"]}
    观四：{obs_orbits["目标四观测"]}

    ## 母平台初始状态
    母一：{mothers["母平台一"]}
    母二：{mothers["母平台二"]}

    ## 分配方案（遗传算法结果）
    母平台一 → 目标二、目标四
    母平台二 → 目标一、目标三

    ## 分析要求
    请从以下5个方面分析该方案的合理性：
    1. 半长轴匹配（升降轨需求）
    2. 倾角匹配
    3. 偏心率与近地点幅角协同性
    4. 观测轨道过渡路径
    5. 相位匹配（真近点角）

    给出综合结论，说明方案是否合理，以及潜在优化点。
    """

    return prompt


# ==================== API调用 ====================
def analyze_allocation():
    """调用千问3.5 Plus分析分配方案"""

    client = OpenAI(
        # 若没有配置环境变量，请用百炼API Key将下行替换为：api_key="sk-xxx"
        api_key="sk-d63db5338fbb4ef6b4db0b2ebd60bc5f",
        base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
    )

    # 构建提示词
    print("\n正在准备分配数据...")
    #prompt = build_prompt()
    prompt="""
    
# Role
你是一位精通轨道动力学和多航天器任务分配的专家系统。你的任务是根据给定的初始状态、目标状态和时间窗口，计算燃耗最小的任务分配方案。

# Constraints & Objectives
1. **核心目标**：最小化总速度增量 ($\Delta v$)。
   - 优先级最高：避免轨道平面改变（倾角 $i$ 的差异代价极大），避免过大的相位角（升交点赤经、近地点幅角、真近点角）改变。
   - 优先级次之：最小化半长轴 ($a$) 的变化。
2. **资源限制**：
   - 2个母平台，每个携带2发武器（共需分配4个目标，每平台2个）。
   - 等待时间、转移时间范围：[0, 2047] 秒。
   - 观测时间：~200s，打击时间：~1200s。
3. **关键物理规则**：
   - **状态近似继承原则**：
     - 航天器完成任务 N 后，其位置处于目标 N 的**邻近空域**。
     - 在计算前往任务 N+1 的转移成本时，**起始轨道状态应近似取为目标 N 的本体轨道参数 (Target State)**。
     - **理由**：为了实施精确打击，航天器已从“观测轨道”机动至“目标邻近轨道”（能量状态接近 Target State）。打击完成后，航天器位于该邻近区域，**而非**停留在远处的“观测轨道”。
4. **输出要求**：
   - **严禁**输出任何推理过程、分析步骤或问候语。
   - **必须**且**仅**输出一个标准的 JSON 对象。
   - JSON 结构必须严格符合下方定义的 Schema，execution_sequence格式为 [[int, int], [int, int]]，表示两个平台各自攻击的两个目标ID顺序（1-4）。

# Input Data
## Platform Initial States
- Platform_1: {a: 8800, e: 0, i: 0, Omega: 0, omega: 0, f: 0.1}
- Platform_2: {a: 7200, e: 0.01, i: 0.01, Omega: 0.01, omega: 2.0, f: 0.2}

## Target States & Observation Options
- Target_1: 
  - State: [7800, 0.02, 0.01, 0, 1.9, 0.6]
  - High_Ort: [8277.41, 0.02, 0.01, 0, 1.9, 0.69], Windows_H: [[0,304],[3801,7161],[10659,13710]]
  - Low_Ort:  [7385.59, 0.02, 0.01, 0, 1.9, 0.51], Windows_L: [[305,3800],[7162,10658]]
- Target_2: 
  - State: [8000, 0, 0, 0, 0, 0]
  - High_Ort: [8487.80, 0, 0, 0, 0, 0.09], Windows_H: [[0,3158],[6720,10280],[13843,14241]]
  - Low_Ort:  [7576.73, 0, 0, 0, 0, 6.19], Windows_L: [[3159,6719],[10281,13842]]
- Target_3: 
  - State: [8000, 0, 0.01, 0, 1.9, 0.5]
  - High_Ort: [8487.80, 0, 0.01, 0, 1.9, 0.59], Windows_H: [[0,439],[4001,7561],[11124,14241]]
  - Low_Ort:  [7576.73, 0, 0.01, 0, 1.9, 0.41], Windows_L: [[440,4000],[7562,11123]]
- Target_4: 
  - State: [8200, 0.03, 0.01, 0.01, 5.0, 1.6]
  - High_Ort: [8706.69, 0.03, 0.01, 0.01, 5.0, 1.69], Windows_H: [[0,3022],[6606,10413],[13998,14778]]
  - Low_Ort:  [7761.11, 0.03, 0.01, 0.01, 5.0, 1.51], Windows_L: [[3023,6605],[10414,13997]]

# Task
基于上述数据，执行最优分配逻辑：
1. 分析哪个平台与哪个目标的观测轨道在倾角($i$)、升交点赤经($\Omega$)、近地点幅角($\omega$)、真近点角($f$)上最匹配（代价最低）。
2. 分析半长轴($a$)的接近程度。
3. 检查时间窗口是否支持串行任务（考虑观测+打击耗时约1400s及最大等待、最大转移时间2047s）。
4. 确定每个平台的2个目标及其攻击顺序。
5. 为每个任务段推荐观测模式（High/Low）。

# Output Schema (Strict JSON)
{ 
  "execution_sequence": [[int, int], [int, int]],
  "allocation_plan": [
    {
      "platform_id": "Platform_1",
      "assigned_targets": [
        {
          "target_id": "Target_X",
          "sequence_order": 1,
          "observation_mode": "High" or "Low",
          "reasoning_summary": "一句话简述选择理由，如：倾角匹配且半长轴接近"
        },
        {
          "target_id": "Target_Y",
          "sequence_order": 2,
          "observation_mode": "High" or "Low",
          "reasoning_summary": "..."
        }
      ],
      "total_estimated_delta_v_priority": "Low/Medium/High"
    },
    {
      "platform_id": "Platform_2",
      "assigned_targets": [
        ...
      ],
      "total_estimated_delta_v_priority": "..."
    }
  ],
  "global_optimization_note": "简述整体策略，例如：避免了所有大角度平面机动,利用了'打击后位于目标附近'的物理事实，通过动态切换高低观测模式（如 High->Low），利用中间态作为跳板，实现了全局Δv最小化。"
}

# Execution
请立即生成符合上述 Schema 的 JSON 结果，不要包含任何其他文本。
    
    """
    print(f"提示词长度：{len(prompt)} 字符")

    try:
        print(f"\n正在调用千问3.5 Plus进行分析...")
        print("-" * 40)
        start_time = time.time()

        # 调用API
        completion = client.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "system", "content": "你是一位航天轨道力学专家，擅长分析轨道转移和任务分配问题。"},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3,  # 较低温度，输出更严谨
            max_tokens=3000,
            top_p=0.9
        )

        end_time = time.time()

        # 获取结果
        result = completion.choices[0].message.content

        # 显示token消耗
        if hasattr(completion, 'usage'):
            tokens = completion.usage
            print(f"\n✅ 分析完成！耗时：{end_time - start_time:.2f}秒")
            print(f"📊 Token消耗：")
            print(f"   - 输入：{tokens.prompt_tokens}")
            print(f"   - 输出：{tokens.completion_tokens}")
            print(f"   - 总计：{tokens.total_tokens}")

        return result

    except Exception as e:
        print(f"❌ 调用失败：{e}")
        return None


def save_result_to_file(result_text, filepath):
    """
    将结果保存到指定路径的JSON文件并返回execution_sequence
    """
    # 清理结果文本（移除可能的Markdown代码块标记）
    clean_text = result_text.strip()
    if clean_text.startswith('```json'):
        clean_text = clean_text[7:]
    if clean_text.startswith('```'):
        clean_text = clean_text[3:]
    if clean_text.endswith('```'):
        clean_text = clean_text[:-3]

    # 解析JSON
    result_json = json.loads(clean_text.strip())

    # 确保目录存在
    os.makedirs(os.path.dirname(filepath), exist_ok=True)

    # 保存到文件
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(result_json, f, ensure_ascii=False, indent=2)

    print(f"✅ 结果已保存到: {filepath}")

    # 返回execution_sequence
    return result_json["execution_sequence"]


# ==================== 主程序 ====================
def main():
    """主程序"""

    print("=" * 60)
    print("航天器追逃任务分配系统")
    print("使用模型：千问3.5 Plus (qwen-plus)")
    print("=" * 60)

    # 进行分析
    print("\n" + "=" * 60)
    input("按回车键开始分析...")

    result = analyze_allocation()

    if result:
        print("\n" + "=" * 60)
        print("分配结果：")
        print("=" * 60)
        print(result)

        # 保存到指定路径（修改为你想要的地址）
        save_path = r"D:\GAME\LLM_result.json"  # 修改为你的路径
        execution_sequence = save_result_to_file(result, save_path)

        print(f"📊 execution_sequence: {execution_sequence}")
        print("\n✅ 分配完成！")


        print("\n✅ 分配完成！")
    else:
        print("\n❌ 分配失败")


# ==================== 运行 ====================
if __name__ == "__main__":
    main()

'''
import json

# 从JSON文件读取execution_sequence
def read_execution_sequence(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        data = json.load(f)
    return data["execution_sequence"]

# 使用示例
filepath = r"D:\GAME\LLM_result.json"  # 你的文件路径
execution_sequence = read_execution_sequence(filepath)
print(execution_sequence)  # 输出: [[int, int], [int, int]]

'''