import subprocess
import requests
import json
import platform
import uuid

# -------------------------------
# Configuration
# -------------------------------
LLM_API_URL = "http://[localhost|LLM running machine IP]:11434/api/generate"   # Ollama endpoint
MODEL_NAME = "llama3"                                  # Change if needed

# Global conversation ID
conversation_id = None
conversation_history = []
# -------------------------------
# Function: Call Llama3 locally (with conversation tracking)
# -------------------------------
def query_llm(prompt):
    global conversation_id
    global conversation_history
    try:
        # Initialize payload
        payload = {
            "model": MODEL_NAME,
            "prompt": prompt,
            "stream": False,
            "messages": conversation_history
        }

        # Generate new conversation_id if first request
        if conversation_id is None:
            conversation_id = str(uuid.uuid4())

        conversation_history.append({"role": "user", "content": prompt})

        headers = {"X-Conversation-ID": conversation_id}

        response = requests.post(LLM_API_URL, json=payload, headers=headers)
        response.raise_for_status()

        data = response.json()
        llm_output = data.get("response", "")

        # Add assistant response to history
        conversation_history.append({"role": "assistant", "content": llm_output})

        # If server provides a conversation ID, update ours
        if "X-Conversation-ID" in response.headers:
            conversation_id = response.headers["X-Conversation-ID"]

        return response.json()["response"]
    except Exception as e:
        return f"LLM error: {str(e)}"

# -------------------------------
# Function: Run a command
# -------------------------------
def run_command(shell, cmd):
    try:
        if shell.lower() == "powershell":
            completed = subprocess.run(
                ["powershell", "-Command", cmd],
                capture_output=True,
                text=True
            )
        else:  # default: cmd/bash
            completed = subprocess.run(
                cmd, shell=True, capture_output=True, text=True
            )
        return completed.stdout if completed.returncode == 0 else completed.stderr
    except Exception as e:
        return str(e)

# -------------------------------
# Function: Extract JSON safely from LLM response
# -------------------------------
def extract_json(text):
    try:
        start = text.find("{")
        end = text.rfind("}") + 1
        if start == -1 or end == 0:
            return None
        json_str = text[start:end]
        return json.loads(json_str)
    except json.JSONDecodeError as e:
        print(f"❌ JSON parse error: {e}")
        # print a short slice to debug
        print("Snippet:", json_str[:200], "…")
        return None


# -------------------------------
# Main Interactive Loop
# -------------------------------
def main():
    os_type = platform.system()
    print(f"🤖 Detected OS: {os_type}")
    print("You can now type natural language requests. Type 'exit' to quit.\n")

    while True:
        user_input = input("📝 Enter your request (or 'exit' to quit): ")
        if user_input.lower() == "exit":
            break

        # Step 1: Ask LLM for commands in JSON format
        system_prompt = f"""
You are a helpful assistant. 
"shell": "cmd" for Windows cmd, "powershell" for Windows PowerShell, "bash" for Linux/Mac.
The user is running on on **{os_type}** system.
Convert the following request into valid terminal commands for this OS.
Always give only the output JSON in the following format :

{{
  "commands": [
    {{"shell": "cmd", "cmd": "example command"}},
    {{"shell": "cmd", "cmd": "example command"}}
  ]
}}

Strictly follow this format and do not include any other text.

User request: {user_input}
"""

        llm_response = query_llm(system_prompt)
        print(f"\n🤖 Llama3 raw response:\n{llm_response}\n")

        # Step 2: Try parsing JSON safely
        parsed = extract_json(llm_response)

        if not parsed:
            print("⚠️ LLM did not return valid JSON, retrying with corrected prompt...")
            retry_prompt = f"Extract ONLY the valid JSON from this response, no explanation:\n{llm_response}"
            fixed_json = query_llm(retry_prompt)
            parsed = extract_json(fixed_json)

        if not parsed:
            print("❌ Still failed to parse JSON.")
            continue

        commands = parsed.get("commands", [])
        print(f"✅ Parsed {len(commands)} commands from response.")

        # Step 3: Run commands sequentially
        print(f"▶️ Executing {len(commands)} commands...\n")
        all_output = "Running in system: " + os_type + "\n"
        for i, c in enumerate(commands, start=1):
            shell = c.get("shell", "cmd")
            cmd = c.get("cmd", "")
            print(f"▶️ Running command {i}/{len(commands)} in {shell}: {cmd}\n")
            output = run_command(shell, cmd)
            all_output += f"\n--- Command {i} ({cmd}) Output ---\n{output}\n"
            print("💻 Output:\n--------------------------")
            print(output)
            print("--------------------------\n")

        # Step 4 & 5: Feedback loop until no corrected commands
        while True:
            print("🔄 Sending all outputs back to Llama3 for feedback...")
            feedback_prompt = f"""
The following commands were executed for the user's request: {user_input}

Outputs:
{all_output}

Please provide:
1. A clear explanation of the results precisely within 25 words for user.
2. If any command failed, suggest corrected commands should only be included in order with existing correct commands if there were failures in this format:
{{
  "commands": [
    {{"shell": "cmd", "cmd": "corrected command"}}
  ]
}}
"""
            feedback = query_llm(feedback_prompt)
            print(f"\n📊 Llama3 Feedback:\n{feedback}\n")

            corrected = extract_json(feedback)

            # If no corrected commands → break the loop
            if not (corrected and "commands" in corrected):
                print("✅ No corrected commands suggested. Process complete.\n")
                break  

            confirm = input("⚠️ LLM suggested corrected commands. Do you want me to run them? (yes/no): ").strip().lower()
            if confirm != "yes":
                break  

            # Execute corrected commands
            commands = corrected.get("commands", [])
            print(f"▶️ Executing {len(commands)} corrected commands...\n")
            all_output = ""
            for i, c in enumerate(commands, start=1):
                shell = c.get("shell", "cmd")
                cmd = c.get("cmd", "")
                print(f"▶️ Running corrected command {i}/{len(commands)} in {shell}: {cmd}\n")
                output = run_command(shell, cmd)
                all_output += f"\n--- Corrected Command {i} ({cmd}) Output ---\n{output}\n"
                print("💻 Output:\n--------------------------")
                print(output)
                print("--------------------------\n")
            
            # continue the loop to send new outputs back to LLM



if __name__ == "__main__":
    main()