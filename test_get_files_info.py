from functions.get_files_info import get_files_info


def print_formatted_results(working_directory: str, directory: str) -> None:
    lines = get_files_info(working_directory, directory).split("\n")
    formatted_lines = ["  " + line for line in lines]
    formatted_text = "\n".join(formatted_lines)

    if directory == ".":
        print("Result for current directory:\n" + formatted_text)
    else:
        print(f"Result for '{directory}' directory:\n" + formatted_text)

if __name__ == "__main__":
    print_formatted_results("calculator", ".")
    print_formatted_results("calculator", "pkg")
    print_formatted_results("calculator", "/bin")
    print_formatted_results("calculator", "../")
