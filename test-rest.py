import requests

url = "http://localhost:5000/machine_input"  

data = {
    "klasse": 2,
    "test" : 44,
    "AutoklavDruck": 1.2,
    "AutoklavTemperatur": 99.5,
    "BlendeKraftlinks": 5.0,
    "BlendeKraftrechts": 4.8,
    "DisplayHelligkeit": 80,
    "DisplayKraft": 1.1,
    "DisplayVakuum": 0.8,
    "ReinraumDisplayDruck": 2.0,
    "ReinraumDisplayFeucht": 30.2,
    "ReinraumDisplayTemp": 22.5,
    "fake featres": 44,
    "OCAPresskraft": 3.1,
    "OCAVakuum": 0.7,
    "ReinraumOnscreenDruck": 2.5,
    "ReinraumOnscreenFeucht": 40.0,
    "ReinraumOnscreenTemp": 23.0,
    "WaschenLeitwert": 7.8,
    "WaschenTemperatur": 60.0
}

response = requests.post(url, json=data)

print("Status code:", response.status_code)
try:
    print("Response:", response.json())
except Exception as e:
    print("Error decoding JSON:", e)
    print("Raw response:", response.text)
