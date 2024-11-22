import subprocess

def run_command(file_name):
    try:
        # 使用 subprocess 执行命令，获取输出
        for i in range(10):
            result = subprocess.run(
                ["npx","hardhat","run",f"./scripts/{file_name}.js","--network", "gana"],  # 你想执行的命令，例如 'ls -l' 或 'node script.js'
                capture_output=True,  # 捕获输出
                text=True  # 将输出作为字符串处理
            )

            # # 打印命令的标准输出
            # if result.stdout:
            #     print("Output:\n", result.stdout)

            # # 打印命令的标准错误
            # if result.stderr:
            #     print("Errors:\n", result.stderr)

    except Exception as e:
        print(f"An error occurred: {e}")

# 执行命令
run_command("test")