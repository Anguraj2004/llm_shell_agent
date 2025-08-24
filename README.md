# 🚀 LLM Command Executor with Ollama

This project is a **natural language to terminal command executor** powered by Open Source LLM model ran locally like **Ollama (LLaMA 3)**. You can type natural requests in plain English, and the assistant will:

1. Convert your request into valid **cmd / PowerShell / bash** commands depending on your OS.
2. Execute the commands.
3. Return their outputs.
4. Provide feedback and corrections if needed.

---

## 📂 Project Structure

```

llama3-shell-agent/
│── agent.py
│── README.md
│── requirements.txt
│── .gitignore

```

---

## ⚙️ Requirements

* **Python 3.9+**
* **Ollama** installed and running locally → [Ollama Installation Guide](https://ollama.ai)
* A model available in Ollama (e.g., `llama3`)

### Python Dependencies

Install the required libraries:

```bash
pip install -r requirements.txt
```

---

## ▶️ How to Run

### Step 1: Start Ollama Server

On Windows (PowerShell):

```powershell
$env:OLLAMA_HOST="0.0.0.0"
ollama serve
```

Keep this window **open**.  
Use may need to add inbound rule in public firewall to access it with another system or virtual machine .
![/images/open_llm.png](images/open_llm.png)
### Step 2: Run the Script

Open another terminal and run:

```bash
python agent.py
```

### Step 3: Start Interacting

Example:

```
📝 Enter your request (or 'exit' to quit): list all files in current directory
```

Expected flow:

* LLaMA converts this into: `{ "commands": [{"shell": "cmd", "cmd": "dir"}] }`
* The script executes it and shows the output.
* If errors occur, the assistant will retry with corrected commands.

---

## 🖥️ Example Session

![/images/example.png](images/example.png)
```
🤖 Detected OS: Windows
You can now type natural language requests. Type 'exit' to quit.

📝 Enter your request: show my IP address
🤖 Llama3 raw response:
{
  "commands": [
    {"shell": "cmd", "cmd": "ipconfig"}
  ]
}

✅ Parsed 1 commands from response.
▶️ Running command 1/1 in cmd: ipconfig
💻 Output:
--------------------------
Windows IP Configuration
...

Feedback about the IP address and connection establishment
--------------------------
```

---

## 🛠️ Features

* Conversational context maintained with `conversation_id`.
* Works across **Windows (cmd, PowerShell)** and **Linux/Mac (bash)**.
* Feedback loop for failed commands.
* Auto JSON extraction from LLaMA output.

---

## 📌 Notes

* Update `LLM_API_URL` in the script with your **Ollama server IP and port**.
* Default model is `llama3`. Change it if using another.

---

## 🤝 Contributing

Feel free to fork, improve, and submit PRs! 
Reach at anguraj636927@gmail.com for queries

---

## 📜 License

MIT License
