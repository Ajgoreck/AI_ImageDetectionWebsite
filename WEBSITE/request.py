import requests

filename = "requirements.txt"
files = {'image': (filename, open(filename, 'rb'))}

response = requests.post(
    'http://127.0.0.1:8000/detect',
    files=files,
)

print(response.json())