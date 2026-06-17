import os, argparse, copy

from dotenv import load_dotenv
from google import genai
from google.genai import types

from prompts import system_prompt
from call_function import available_functions, call_function

def main():
    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    if api_key == None:
        raise RuntimeError("api key not found")
    client = genai.Client(api_key=api_key)

    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()

    conversation_history, response_reached = agent_loop(client, args)
    
    if not response_reached:
        print("Error: model exceeded function call limit")
        exit(1)

    lines = conversation_history.__str__().split("Content")
    formatted_conversation_history = "\n".join(lines)
    with open("conversation_history.txt", "w") as file:
        file.write(formatted_conversation_history)
     

def agent_loop(
        client: genai.Client,
        args: argparse.Namespace,
        loop_max: int = 20,
) -> tuple[list[types.Content], bool]:
    
    conversation_history: list[types.Content] = [
        types.Content(role="user", parts=[types.Part(text=args.user_prompt)])
    ]
    
    for _ in range(loop_max):
        response = generate_response(client, args, conversation_history)
        if response[0].text:
            print(f"Final response: {response[0].text}")
            return conversation_history, True
        else:
            conversation_history.extend(response[1])

    return conversation_history, False


def generate_response(
        client: genai.Client,
        args: argparse.Namespace,
        conversation_history: list[types.Content], 
) -> tuple[types.GenerateContentResponse, list[types.Content]]:
    
    messages = copy.deepcopy(conversation_history)

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=messages,
        config=types.GenerateContentConfig(
            tools=[available_functions],
            system_instruction=system_prompt,
        ),
    )

    if response.candidates:
        for candidate in response.candidates:
            if candidate.content:
                messages.append(candidate.content)

    if response.usage_metadata != None:
        if args.verbose:
            print(f"User prompt: {args.user_prompt}")
            print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
            print(f"Response tokens: {response.usage_metadata.candidates_token_count}")
            if response.function_calls:
                results = []
                for function_call in response.function_calls:
                    function_call_result = call_function(function_call, verbose=True)
                    if not function_call_result.parts:
                        raise Exception("function call .parts list empty")
                    elif function_call_result.parts[0].function_response == None:
                        raise Exception("Expected FunctionResponse, found None")
                    elif function_call_result.parts[0].function_response.response == None:
                        raise Exception("Function result not found")
                    results.append(function_call_result.parts[0])
                    messages.append(types.Content(role="user", parts=results))
                    print(f"-> {function_call_result.parts[0].function_response.response}")
        else:
            if response.function_calls:
                results = []
                for function_call in response.function_calls:
                    function_call_result = call_function(function_call)
                    if not function_call_result.parts:
                        raise Exception("function call .parts list empty")
                    elif function_call_result.parts[0].function_response == None:
                        raise Exception("Expected FunctionResponse, found None")
                    elif function_call_result.parts[0].function_response.response == None:
                        raise Exception("Function result not found")
                    results.append(function_call_result.parts[0])
                    messages.append(types.Content(role="user", parts=results))
        
    else:
        raise Exception("An error occurred when attempting to generate a response.")
    
    new_messages = [message for message in messages if message not in conversation_history]

    return response, new_messages

if __name__ == "__main__":
    main()
