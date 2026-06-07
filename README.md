# APEX
## Installation and Run
1. Download docker [image](https://drive.google.com/file/d/111fQQ-4mkoyZcHuEoMtz1H9gpc1zFdyJ/view?usp=sharing) with model
2. Load docker image with model
```shell
docker load -i trufor.tar
```
3. In **POWERSHELL** install ollama and run model
```shell
irm https://ollama.com/install.ps1 | iex
ollama run qwen3-vl:4b "Length of A4 sheet of paper"
```
4. Launch API
```shell
cd API
fastapi run .\main.py --port 8001 --host 127.0.0.1
```

5. In another terminal launch website
```shell
fastapi run .\main.py --port 8003 --host 127.0.0.1
```
