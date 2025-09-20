import re
import os
import sys

def remove_solidity_comments_and_blocks(code: str) -> str:
    # Regular expression to match single-line and multi-line comments
    comment_pattern = r"//.*?$|/\*.*?\*/"

    # Regular expression to match interface and library blocks
    block_pattern = r"\b(interface|library)\b[\s\S]*?\{[\s\S]*?\}"  

    # Remove comments using re.sub
    code_no_comments = re.sub(comment_pattern, "", code, flags=re.DOTALL | re.MULTILINE)

    # Remove interface and library blocks using re.sub
    code_cleaned = re.sub(block_pattern, "", code_no_comments, flags=re.DOTALL | re.MULTILINE)

    # Remove empty lines caused by removal
    cleaned_code = "\n".join(line for line in code_cleaned.splitlines() if line.strip())

    return cleaned_code

def main():
    if len(sys.argv) != 2:
        print("Usage: python script.py <input_file>")
        sys.exit(1)

    input_file = sys.argv[1]
    filename = input_file.split("/")[-1].split(".")[0]
    
    output_file = "../processed_contracts/"+filename + "/" + filename + "_cleaned.sol"

    # Check if the input file exists
    if not os.path.exists(input_file):
        print(f"Error: File '{input_file}' not found.")
        sys.exit(1)

    # Read the input file
    with open(input_file, "r", encoding="utf-8") as file:
        solidity_code = file.read()

    # Remove comments
    cleaned_code = remove_solidity_comments_and_blocks(solidity_code)

    # Write the cleaned code to the output file
    with open(output_file, "w", encoding="utf-8") as file:
        file.write(cleaned_code)

    print(f"Cleaned Solidity code written to '{output_file}'.")

if __name__ == "__main__":
    main()