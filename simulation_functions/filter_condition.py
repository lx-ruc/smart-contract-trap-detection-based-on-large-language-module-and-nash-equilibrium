from collections import deque
import re
def filter_and_or(lst):
    result = []
    last_op = None  # 用于保存最后一个逻辑运算符

    for item in lst:
        if ':' in item:  # 检查是否是A:B结构
            # 如果有之前保存的逻辑运算符，先把它加入结果
            if last_op:
                result.append(last_op)
                last_op = None  # 重置
            result.append(item)  # 把A:B结构加入结果
        elif item in ['and', 'or']:
            last_op = item  # 保存逻辑运算符，但不立刻加入结果

    return result

def filter_prerequisits(s):
    if not s:
        return None
    # 正则表达式匹配 A:B 格式
    pattern = r'\d+:[a-zA-Z]+'

    tokens = re.split(r'(\s+and\s+|\s+or\s+)', s)
    
    # 用队列存储tokens
    queue = deque([token.strip() for token in tokens if token.strip()])
    tempqueue = deque()
    
    
    while queue:
        token = queue.popleft()
        
        if re.match(pattern, token) or token == "and" or token == "or":
            tempqueue.append(token)
            
    final_list = filter_and_or(tempqueue)
        
    return ' '.join(final_list)
        

input_string = "1:sat and 2:vio or 3:sat and 4:vio and notsupport or 5:sat and onlyOwner and 6:vio"

# output = filter_prerequisits(input_string)
# print("output = ",output.strip())