from functions.get_file_content import get_file_content

def print_formatted_results(working_directory: str, file_path: str) -> None:
    result = get_file_content(working_directory, file_path)
    file_name = file_path.split("/")[-1]
    print(result)
    print(f"{file_name} length: {len(result)}")
    print(f"{file_name} truncated: {'truncated' in result}")

if __name__ == "__main__":
    print_formatted_results("calculator", "lorem.txt")
    print_formatted_results("calculator", "main.py")
    print_formatted_results("calculator", "pkg/calculator.py")
    print_formatted_results("calculator", "/bin/cat")
    print_formatted_results("calculator", "pkg/does_not_exist.py")
